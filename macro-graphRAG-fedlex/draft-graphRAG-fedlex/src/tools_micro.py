"""
tools_micro.py – Micro-Finder Toolkit (AKN XML)
=================================================
Alles was der Micro-Finder braucht:
- XML-Hilfsfunktionen (AKN-Parsing, lxml-Fallback)
- 6 Tool-Implementierungen (get_document_structure, search_text,
  get_article_text, get_all_references,
  get_section_articles, list_articles_by_prefix)
- get_preamble (nur für micro_group.py, nicht als LLM-Tool)
- Tool-Deklarationen für Gemini API (MICRO_FINDER_TOOLS)
- Dispatcher (execute_tool)
"""

import json
import re
import requests
import xml.etree.ElementTree as ET
from copy import deepcopy
from functools import lru_cache
from html import escape as html_escape
from io import BytesIO

try:
    from lxml import etree as lxml_etree
except ImportError:
    lxml_etree = None


# ═══════════════════════════════════════════
# AKN XML – Hilfsfunktionen
# ═══════════════════════════════════════════

NS = {'akn': 'http://docs.oasis-open.org/legaldocml/ns/akn/3.0'}
NS_PREFIX = '{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}'


def _normalize_eid(eid: str) -> str:
    if not eid:
        return ""
    if eid in ("document_root", "main-text", "maintext_"):
        return "text"
    return re.sub(r'_([a-z])($|/)', r'\1\2', eid)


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
        if child.tag == f'{NS_PREFIX}authorialNote':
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
    for note in element.findall(f'.//{NS_PREFIX}authorialNote'):
        marker = note.get("marker", "")
        text = _rich_text(note)
        if text:
            notes.append({"marker": marker, "text": text})
    return notes


_INLINE_TAGS = {f'{NS_PREFIX}{t}' for t in ('b', 'i', 'sub', 'sup')}
_INLINE_HTML = {f'{NS_PREFIX}b': 'b', f'{NS_PREFIX}i': 'i',
                f'{NS_PREFIX}sub': 'sub', f'{NS_PREFIX}sup': 'sup'}


def _rich_text(element) -> str:
    parts = []
    if element.text:
        parts.append(html_escape(element.text))
    for child in element:
        if child.tag in _INLINE_TAGS:
            html_tag = _INLINE_HTML[child.tag]
            inner = _rich_text(child)
            if inner:
                parts.append(f'<{html_tag}>{inner}</{html_tag}>')
        else:
            inner = _rich_text(child)
            if inner:
                parts.append(inner)
        if child.tail:
            parts.append(html_escape(child.tail))
    return "".join(parts).strip()


def _fetch_xml(xml_url: str) -> ET.Element:
    root = _fetch_xml_cached(xml_url)
    return deepcopy(root)


@lru_cache(maxsize=64)
def _fetch_xml_cached(xml_url: str) -> ET.Element:
    res = requests.get(xml_url, headers={"User-Agent": "ansV/1.0"}, timeout=30)
    res.raise_for_status()
    content = res.content
    try:
        tree = ET.parse(BytesIO(content))
    except ET.ParseError:
        if lxml_etree is not None:
            lxml_tree = lxml_etree.fromstring(content)
            xml_str = lxml_etree.tostring(lxml_tree, encoding="unicode")
            tree = ET.ElementTree(ET.fromstring(xml_str))
        else:
            text = content.decode("utf-8", errors="replace")
            text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
            tree = ET.parse(BytesIO(text.encode("utf-8")))
    root = tree.getroot()
    ET.register_namespace('', NS['akn'])
    if not root.get("eId"):
        root.set("eId", "document_root")
    return root


# ═══════════════════════════════════════════
# TOOL-IMPLEMENTIERUNGEN
# ═══════════════════════════════════════════

def get_document_structure(eli_uri: str, xml_url: str) -> dict:
    """Gibt die Dokumentstruktur als flache Knotenliste zurück."""
    root = _fetch_xml(xml_url)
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
        parent_uri = f"{eli_uri}/{_normalize_eid(raw_parent)}" if raw_parent else None
        nodes.append({
            "uri": f"{eli_uri}/{norm_eid}",
            "tag": tag,
            "eId": raw_eid,
            "parent_uri": parent_uri,
        })
    return {"eli": eli_uri, "total_nodes": len(nodes), "nodes": nodes}


def search_text(eli_uri: str, xml_url: str, query: str) -> list[dict]:
    """Volltextsuche im Gesetzestext (case-insensitive)."""
    root = _fetch_xml(xml_url)
    clean_root = deepcopy(root)
    _strip_notes(clean_root)
    query_lower = query.lower()
    results = []

    for element in clean_root.iter():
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
            "uri": f"{eli_uri}/{norm_eid}",
            "tag": tag,
            "eId": raw_eid,
            "text_snippet": snippet,
        })
    return results


def get_article_text(eli_uri: str, xml_url: str, article_eid: str) -> dict | None:
    """Holt den vollständigen Text eines Artikels inkl. Absätze und Referenzen."""
    root = _fetch_xml(xml_url)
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
            for ref in elem_copy.findall('.//akn:ref', NS):
                href = ref.get("href")
                if not href:
                    continue
                ref_text = "".join(ref.itertext()).strip()
                if href.startswith("#"):
                    target = f"{eli_uri}/{_normalize_eid(href.lstrip('#'))}"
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
                "uri": f"{eli_uri}/{norm_target}",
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


def _extract_heading(element) -> str:
    """Extrahiert num + heading ohne authorialNote-Fussnoten."""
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


def get_section_articles(eli_uri: str, xml_url: str, section_eid: str) -> dict:
    """Listet alle Artikel innerhalb eines Kapitels/Abschnitts auf."""
    root = _fetch_xml(xml_url)
    norm_target = _normalize_eid(section_eid)

    # Sektion finden
    section_el = None
    for element in root.iter():
        raw_eid = element.get("eId")
        if raw_eid and _normalize_eid(raw_eid) == norm_target:
            section_el = element
            break

    if section_el is None:
        return {"error": f"Abschnitt '{section_eid}' nicht gefunden"}

    # Alle Artikel innerhalb dieser Sektion sammeln
    articles = []
    for child in section_el.iter():
        child_tag = child.tag.replace(NS_PREFIX, "")
        if child_tag == "article":
            raw_eid = child.get("eId", "")
            articles.append({
                "eId": raw_eid,
                "heading": _extract_heading(child),
            })

    section_tag = section_el.tag.replace(NS_PREFIX, "")

    return {
        "section_eId": section_el.get("eId", ""),
        "section_tag": section_tag,
        "section_heading": _extract_heading(section_el),
        "article_count": len(articles),
        "articles": articles,
    }


def list_articles_by_prefix(eli_uri: str, xml_url: str, article_prefix: str) -> list[dict]:
    """Findet alle Artikelvarianten mit gleichem Präfix (z.B. art_29 → art_29, art_29a, art_29b)."""
    root = _fetch_xml(xml_url)
    norm_prefix = _normalize_eid(article_prefix)

    # Pattern: exakter Match ODER Prefix gefolgt von Buchstabe (bis-Artikel)
    pattern = re.compile(rf'^{re.escape(norm_prefix)}([a-z])?$')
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


def get_preamble(eli_uri: str, xml_url: str) -> dict:
    """Extrahiert den Ingress (Präambel) eines Gesetzes inkl. Rechtsgrundlagen."""
    root = _fetch_xml(xml_url)

    # Preamble finden (direkt unter act, bill, etc.)
    preamble = root.find('.//akn:preamble', NS)
    if preamble is None:
        return {"eli": eli_uri, "preamble_text": "", "legal_bases": [],
                "note": "Kein Ingress gefunden (Bundesgesetz haben oft keinen 'gestützt auf'-Ingress)"}

    # Volltext extrahieren (ohne authorialNote)
    preamble_copy = deepcopy(preamble)
    _strip_notes(preamble_copy)
    full_text = " ".join("".join(p.itertext()).strip()
                         for p in preamble_copy
                         if isinstance(p.tag, str)).strip()
    if not full_text:
        full_text = "".join(preamble_copy.itertext()).strip()

    # Referenzen aus dem Ingress extrahieren (SR-Nummern / ELI-URIs)
    legal_bases = []
    for ref in preamble.findall('.//akn:ref', NS):
        href = ref.get("href", "")
        ref_text = "".join(ref.itertext()).strip()
        if ref_text:
            legal_bases.append({"target": href, "text": ref_text})

    return {
        "eli": eli_uri,
        "preamble_text": full_text,
        "legal_bases": legal_bases,
    }


def get_all_references(eli_uri: str, xml_url: str) -> list[dict]:
    """Extrahiert alle Inline-Referenzen (akn:ref) aus dem Dokument."""
    root = _fetch_xml(xml_url)
    refs = []
    for element in root.iter():
        raw_eid = element.get("eId")
        if not raw_eid:
            continue
        for ref in element.findall('.//akn:ref', NS):
            href = ref.get("href")
            if not href:
                continue
            ref_text = "".join(ref.itertext()).strip()
            if href.startswith("#"):
                target = f"{eli_uri}/{_normalize_eid(href.lstrip('#'))}"
            else:
                target = href
            refs.append({
                "source_eId": raw_eid,
                "target": target,
                "text": ref_text,
            })
    return refs


# ═══════════════════════════════════════════
# TOOL-DEKLARATIONEN für Gemini API
# ═══════════════════════════════════════════

MICRO_FINDER_TOOLS = [
    {
        "type": "function",
        "name": "get_document_structure",
        "description": "Gibt die komplette Dokumentstruktur zurück (Kapitel, Abschnitte, Artikel) mit eId und Typ. Nützlich um alle Artikel eines Gesetzes zu sehen.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
                "xml_url": {"type": "string", "description": "URL zum XML-Dokument"},
            },
            "required": ["eli_uri", "xml_url"],
        },
    },
    {
        "type": "function",
        "name": "search_text",
        "description": "Volltextsuche im Gesetzestext. Findet Artikel die den Suchbegriff enthalten. Case-insensitive.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
                "xml_url": {"type": "string", "description": "URL zum XML-Dokument"},
                "query": {"type": "string", "description": "Suchbegriff"},
            },
            "required": ["eli_uri", "xml_url", "query"],
        },
    },
    {
        "type": "function",
        "name": "get_article_text",
        "description": "Holt den vollständigen Text eines bestimmten Artikels inkl. Absätze und Referenzen.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
                "xml_url": {"type": "string", "description": "URL zum XML-Dokument"},
                "article_eid": {"type": "string", "description": "eId des Artikels (z.B. 'art_14' oder 'art_14_a')"},
            },
            "required": ["eli_uri", "xml_url", "article_eid"],
        },
    },
    {
        "type": "function",
        "name": "get_all_references",
        "description": "Extrahiert alle Inline-Referenzen (Querverweise) aus dem Gesetzestext. Zeigt welche anderen Gesetze und Artikel referenziert werden.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
                "xml_url": {"type": "string", "description": "URL zum XML-Dokument"},
            },
            "required": ["eli_uri", "xml_url"],
        },
    },
    {
        "type": "function",
        "name": "get_section_articles",
        "description": "Listet alle Artikel innerhalb eines bestimmten Kapitels oder Abschnitts auf. Nützlich um zu sehen welche Artikel ein Kapitel enthält (z.B. alle Artikel in Kapitel 5 oder Abschnitt 2).",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
                "xml_url": {"type": "string", "description": "URL zum XML-Dokument"},
                "section_eid": {"type": "string", "description": "eId des Kapitels/Abschnitts (z.B. 'chap_5' oder 'chap_5/sec_2')"},
            },
            "required": ["eli_uri", "xml_url", "section_eid"],
        },
    },
    {
        "type": "function",
        "name": "list_articles_by_prefix",
        "description": "Findet alle Varianten eines Artikels (Hauptartikel + bis/ter/quater-Artikel). Z.B. bei Eingabe 'art_29' werden art_29, art_29a, art_29b etc. zurückgegeben. Nützlich wenn ein Artikel Unterartikel haben könnte.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
                "xml_url": {"type": "string", "description": "URL zum XML-Dokument"},
                "article_prefix": {"type": "string", "description": "Basis-eId des Artikels (z.B. 'art_29' oder 'art_45')"},
            },
            "required": ["eli_uri", "xml_url", "article_prefix"],
        },
    },
]


# ═══════════════════════════════════════════
# DISPATCHER
# ═══════════════════════════════════════════

_TOOL_DISPATCHER = {
    "get_document_structure": lambda **kw: get_document_structure(kw["eli_uri"], kw["xml_url"]),
    "search_text": lambda **kw: search_text(kw["eli_uri"], kw["xml_url"], kw["query"]),
    "get_article_text": lambda **kw: get_article_text(kw["eli_uri"], kw["xml_url"], kw["article_eid"]),
    "get_all_references": lambda **kw: get_all_references(kw["eli_uri"], kw["xml_url"]),
    "get_section_articles": lambda **kw: get_section_articles(kw["eli_uri"], kw["xml_url"], kw["section_eid"]),
    "list_articles_by_prefix": lambda **kw: list_articles_by_prefix(kw["eli_uri"], kw["xml_url"], kw["article_prefix"]),
}


def execute_tool(name: str, arguments: dict) -> str:
    """Führt ein Micro-Finder Tool aus und gibt das Ergebnis als JSON-String zurück."""
    fn = _TOOL_DISPATCHER.get(name)
    if not fn:
        return json.dumps({"error": f"Unknown tool: {name}"})
    try:
        result = fn(**arguments)
    except Exception as e:
        return json.dumps({"error": f"Tool '{name}' fehlgeschlagen: {str(e)}"})
    if result is None and name == "get_article_text":
        eid = arguments.get("article_eid", "?")
        return json.dumps({"error": f"Artikel '{eid}' existiert NICHT in diesem Dokument."})
    return json.dumps(result, ensure_ascii=False, default=str)
