"""
tools.py – Micro-GraphRAG Toolkit (AKN XML, lokale Datei)
==========================================================
Adaptiert von macro-graphRAG-fedlex/src/tools_micro.py
für ein einzelnes Gesetz (Energiegesetz, SR 730.0).

Unterschiede zum Macro-Pendant:
- Liest lokale XML-Datei statt URL-Fetch
- Keine eli_uri / xml_url Parameter (fix pro Gesetz)
- Kein get_preamble / get_all_references (für Micro unnötig)
"""

import json
import re
import xml.etree.ElementTree as ET
from copy import deepcopy
from html import escape as html_escape
from pathlib import Path

# ═══════════════════════════════════════════
# KONSTANTEN
# ═══════════════════════════════════════════

XML_PATH = Path(__file__).parent / "data" / "xml" / "sr730_0_energiegesetz.xml"
ELI_URI = "https://fedlex.data.admin.ch/eli/cc/2017/762"

NS = {"akn": "http://docs.oasis-open.org/legaldocml/ns/akn/3.0"}
NS_PREFIX = "{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}"


# ═══════════════════════════════════════════
# AKN XML – Hilfsfunktionen
# ═══════════════════════════════════════════

_CACHED_ROOT: ET.Element | None = None


def _get_root() -> ET.Element:
    """Gibt eine Kopie des geparsten XML-Baums zurück (einmal geladen, dann gecacht)."""
    global _CACHED_ROOT
    if _CACHED_ROOT is None:
        tree = ET.parse(str(XML_PATH))
        _CACHED_ROOT = tree.getroot()
        ET.register_namespace("", NS["akn"])
        if not _CACHED_ROOT.get("eId"):
            _CACHED_ROOT.set("eId", "document_root")
    return deepcopy(_CACHED_ROOT)


def _normalize_eid(eid: str) -> str:
    if not eid:
        return ""
    if eid in ("document_root", "main-text", "maintext_"):
        return "text"
    return re.sub(r"_([a-z])($|/)", r"\1\2", eid)


def _hollow_out(element):
    for child in list(element):
        if child.get("eId"):
            idx = list(element).index(child)
            placeholder = ET.Comment(f" CHILD: {child.get('eId')} ")
            placeholder.tail = child.tail
            element.insert(idx, placeholder)
            element.remove(child)
        else:
            _hollow_out(child)


def _strip_notes(element):
    for child in list(element):
        if child.tag == f"{NS_PREFIX}authorialNote":
            idx = list(element).index(child)
            if child.tail:
                if idx > 0:
                    prev = list(element)[idx - 1]
                    prev.tail = (prev.tail or "") + child.tail
                else:
                    element.text = (element.text or "") + child.tail
            element.remove(child)
        else:
            _strip_notes(child)


def _collect_notes(element) -> list[dict]:
    notes = []
    for note in element.findall(f".//{NS_PREFIX}authorialNote"):
        marker = note.get("marker", "")
        text = _rich_text(note)
        if text:
            notes.append({"marker": marker, "text": text})
    return notes


_INLINE_TAGS = {f"{NS_PREFIX}{t}" for t in ("b", "i", "sub", "sup")}
_INLINE_HTML = {
    f"{NS_PREFIX}b": "b",
    f"{NS_PREFIX}i": "i",
    f"{NS_PREFIX}sub": "sub",
    f"{NS_PREFIX}sup": "sup",
}


def _rich_text(element) -> str:
    parts = []
    if element.text:
        parts.append(html_escape(element.text))
    for child in element:
        if child.tag in _INLINE_TAGS:
            html_tag = _INLINE_HTML[child.tag]
            inner = _rich_text(child)
            if inner:
                parts.append(f"<{html_tag}>{inner}</{html_tag}>")
        else:
            inner = _rich_text(child)
            if inner:
                parts.append(inner)
        if child.tail:
            parts.append(html_escape(child.tail))
    return "".join(parts).strip()


def _extract_heading(element) -> str:
    parts = []
    for child in element:
        if not isinstance(child.tag, str):
            continue
        local = child.tag.replace(NS_PREFIX, "")
        if local in ("num", "heading"):
            copy = deepcopy(child)
            _strip_notes(copy)
            parts.append(_rich_text(copy))
    return " ".join(parts)


# ═══════════════════════════════════════════
# TOOL-IMPLEMENTIERUNGEN
# ═══════════════════════════════════════════

def get_document_structure() -> dict:
    """Gibt die Dokumentstruktur als flache Knotenliste zurück."""
    root = _get_root()
    tree_obj = ET.ElementTree(root)
    parent_map = {c: p for p in tree_obj.iter() for c in p}

    def get_logical_parent(elem):
        p = parent_map.get(elem)
        while p is not None:
            if p.get("eId"):
                return p.get("eId")
            p = parent_map.get(p)
        return None

    nodes = []
    for element in root.iter():
        raw_eid = element.get("eId")
        if not raw_eid:
            continue
        norm_eid = _normalize_eid(raw_eid)
        tag = element.tag.replace(NS_PREFIX, "")
        raw_parent = get_logical_parent(element)
        parent_uri = f"{ELI_URI}/{_normalize_eid(raw_parent)}" if raw_parent else None
        nodes.append({
            "uri": f"{ELI_URI}/{norm_eid}",
            "tag": tag,
            "eId": raw_eid,
            "parent_uri": parent_uri,
        })
    return {"eli": ELI_URI, "total_nodes": len(nodes), "nodes": nodes}


def search_text(query: str) -> list[dict]:
    """Volltextsuche im Gesetzestext (case-insensitive)."""
    root = _get_root()
    _strip_notes(root)
    query_lower = query.lower()
    results = []

    for element in root.iter():
        raw_eid = element.get("eId")
        if not raw_eid:
            continue
        full_text = "".join(element.itertext()).strip()
        if query_lower not in full_text.lower():
            continue
        norm_eid = _normalize_eid(raw_eid)
        tag = element.tag.replace(NS_PREFIX, "")
        idx = full_text.lower().find(query_lower)
        start = max(0, idx - 80)
        end = min(len(full_text), idx + len(query) + 80)
        snippet = ("..." if start > 0 else "") + full_text[start:end] + ("..." if end < len(full_text) else "")
        results.append({
            "uri": f"{ELI_URI}/{norm_eid}",
            "tag": tag,
            "eId": raw_eid,
            "text_snippet": snippet,
        })
    return results


def get_article_text(article_eid: str) -> dict | None:
    """Holt den vollständigen Text eines Artikels inkl. Absätze und Referenzen."""
    root = _get_root()
    norm_target = _normalize_eid(article_eid)

    for element in root.iter():
        raw_eid = element.get("eId")
        if not raw_eid:
            continue
        if _normalize_eid(raw_eid) == norm_target:
            tag = element.tag.replace(NS_PREFIX, "")
            footnotes = _collect_notes(element)
            elem_copy = deepcopy(element)
            _hollow_out(elem_copy)
            _strip_notes(elem_copy)

            refs = []
            for ref in elem_copy.findall(".//akn:ref", NS):
                href = ref.get("href")
                if not href:
                    continue
                ref_text = "".join(ref.itertext()).strip()
                if href.startswith("#"):
                    target = f"{ELI_URI}/{_normalize_eid(href.lstrip('#'))}"
                else:
                    target = href
                refs.append({"target": target, "text": ref_text})

            heading_parts = []
            for child in elem_copy:
                if not isinstance(child.tag, str):
                    continue
                local = child.tag.replace(NS_PREFIX, "")
                if local in ("num", "heading"):
                    heading_parts.append(_rich_text(child))

            paragraphs = []
            struct_copy = deepcopy(element)
            _strip_notes(struct_copy)
            for child in struct_copy:
                if not isinstance(child.tag, str):
                    continue
                child_tag = child.tag.replace(NS_PREFIX, "")
                if child_tag in ("paragraph", "item", "point", "alinea", "list"):
                    p_eid = child.get("eId", "")
                    p_text = _rich_text(child)
                    if p_text:
                        paragraphs.append({"eId": p_eid, "text": p_text})

            if not paragraphs:
                full_copy = deepcopy(element)
                _strip_notes(full_copy)
                full_text = _rich_text(full_copy)
                heading_str = " ".join(heading_parts)
                if heading_str and full_text.startswith(heading_str):
                    body = full_text[len(heading_str):].strip()
                else:
                    body = full_text
                if body:
                    paragraphs.append({"eId": raw_eid, "text": body})

            result = {
                "uri": f"{ELI_URI}/{norm_target}",
                "tag": tag,
                "eId": raw_eid,
                "heading": " ".join(heading_parts),
                "paragraphs": paragraphs,
                "references": refs,
            }
            if footnotes:
                result["footnotes"] = footnotes
            return result
    return None


def get_section_articles(section_eid: str) -> dict:
    """Listet alle Artikel innerhalb eines Kapitels/Abschnitts auf."""
    root = _get_root()
    norm_target = _normalize_eid(section_eid)

    section_el = None
    for element in root.iter():
        raw_eid = element.get("eId")
        if raw_eid and _normalize_eid(raw_eid) == norm_target:
            section_el = element
            break

    if section_el is None:
        return {"error": f"Abschnitt '{section_eid}' nicht gefunden"}

    articles = []
    for child in section_el.iter():
        child_tag = child.tag.replace(NS_PREFIX, "")
        if child_tag == "article":
            raw_eid = child.get("eId", "")
            articles.append({
                "eId": raw_eid,
                "heading": _extract_heading(child),
            })

    return {
        "section_eId": section_el.get("eId", ""),
        "section_tag": section_el.tag.replace(NS_PREFIX, ""),
        "section_heading": _extract_heading(section_el),
        "article_count": len(articles),
        "articles": articles,
    }


def list_articles_by_prefix(article_prefix: str) -> list[dict]:
    """Findet alle Artikelvarianten mit gleichem Präfix (z.B. art_29 → art_29, art_29a, art_29b)."""
    root = _get_root()
    norm_prefix = _normalize_eid(article_prefix)
    pattern = re.compile(rf"^{re.escape(norm_prefix)}([a-z])?$")
    results = []
    seen = set()

    for element in root.iter():
        child_tag = element.tag.replace(NS_PREFIX, "")
        if child_tag != "article":
            continue
        raw_eid = element.get("eId", "")
        norm_eid = _normalize_eid(raw_eid)
        if not pattern.match(norm_eid):
            continue
        if norm_eid in seen:
            continue
        seen.add(norm_eid)
        results.append({
            "eId": raw_eid,
            "heading": _extract_heading(element),
        })

    return results


# ═══════════════════════════════════════════
# GEMINI FUNCTION CALLING – TOOL-DEKLARATIONEN
# ═══════════════════════════════════════════

AGENT_TOOLS = [
    {
        "type": "function",
        "name": "get_document_structure",
        "description": "Gibt die vollständige Struktur des Energiegesetzes (Kapitel, Abschnitte, Artikel) als Knotenliste zurück. Nützlich als Übersicht.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "type": "function",
        "name": "search_text",
        "description": "Volltextsuche im Energiegesetz. Findet Artikel die den Suchbegriff enthalten. Case-insensitive.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Suchbegriff (z.B. 'Einspeisevergütung', 'Netzkosten')"},
            },
            "required": ["query"],
        },
    },
    {
        "type": "function",
        "name": "get_article_text",
        "description": "Holt den vollständigen Text eines bestimmten Artikels inkl. Absätze und Referenzen.",
        "parameters": {
            "type": "object",
            "properties": {
                "article_eid": {"type": "string", "description": "eId des Artikels (z.B. 'art_14' oder 'art_14_a')"},
            },
            "required": ["article_eid"],
        },
    },
    {
        "type": "function",
        "name": "get_section_articles",
        "description": "Listet alle Artikel innerhalb eines bestimmten Kapitels oder Abschnitts auf. Nützlich um zu sehen welche Artikel ein Kapitel enthält (z.B. alle Artikel in Kapitel 5 oder Abschnitt 2).",
        "parameters": {
            "type": "object",
            "properties": {
                "section_eid": {"type": "string", "description": "eId des Kapitels/Abschnitts (z.B. 'chap_5' oder 'chap_5/sec_2')"},
            },
            "required": ["section_eid"],
        },
    },
    {
        "type": "function",
        "name": "list_articles_by_prefix",
        "description": "Findet alle Varianten eines Artikels (Hauptartikel + bis/ter/quater-Artikel). Z.B. bei Eingabe 'art_29' werden art_29, art_29a, art_29b etc. zurückgegeben.",
        "parameters": {
            "type": "object",
            "properties": {
                "article_prefix": {"type": "string", "description": "Basis-eId des Artikels (z.B. 'art_29' oder 'art_45')"},
            },
            "required": ["article_prefix"],
        },
    },
]


# ═══════════════════════════════════════════
# DISPATCHER
# ═══════════════════════════════════════════

_TOOL_DISPATCHER = {
    "get_document_structure": lambda **kw: get_document_structure(),
    "search_text": lambda **kw: search_text(kw["query"]),
    "get_article_text": lambda **kw: get_article_text(kw["article_eid"]),
    "get_section_articles": lambda **kw: get_section_articles(kw["section_eid"]),
    "list_articles_by_prefix": lambda **kw: list_articles_by_prefix(kw["article_prefix"]),
}


def execute_tool(name: str, arguments: dict) -> str:
    """Führt ein Tool aus und gibt das Ergebnis als JSON-String zurück."""
    fn = _TOOL_DISPATCHER.get(name)
    if not fn:
        return json.dumps({"error": f"Unknown tool: {name}"})
    try:
        result = fn(**arguments)
    except Exception as e:
        return json.dumps({"error": f"Tool '{name}' fehlgeschlagen: {str(e)}"})
    if result is None and name == "get_article_text":
        eid = arguments.get("article_eid", "?")
        return json.dumps({"error": f"Artikel '{eid}' existiert NICHT im Energiegesetz."})
    return json.dumps(result, ensure_ascii=False, default=str)
