"""
AKN Tools – Stateless XML-basierte Funktionen
===============================================
Jede Funktion fetcht ein XML on-demand, parst es im Speicher
und gibt strukturierte Python-Dicts zurück.

Kein State, keine Datenbank, keine Seiteneffekte.
"""

import re
import requests
import xml.etree.ElementTree as ET
from copy import deepcopy
from html import escape as html_escape
from io import BytesIO

NS = {'akn': 'http://docs.oasis-open.org/legaldocml/ns/akn/3.0'}
NS_PREFIX = '{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}'


# ==========================================
# HILFSFUNKTIONEN (intern)
# ==========================================

def _normalize_eid(eid: str) -> str:
    """Normalisiert XML eIds zu JOLux-kompatiblen URI-Suffixen."""
    if not eid:
        return ""
    if eid in ("document_root", "main-text", "maintext_"):
        return "text"
    return re.sub(r'_([a-z])($|/)', r'\1\2', eid)


def _hollow_out(element):
    """Ersetzt Kinder mit eId durch Platzhalter (für isolierten Text-Extrakt)."""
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
    """Entfernt authorialNote-Elemente in-place (Fussnoten aus Kopie strippen)."""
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
    """Sammelt alle authorialNote-Einträge als Fussnoten."""
    notes = []
    for note in element.findall(f'.//{NS_PREFIX}authorialNote'):
        marker = note.get("marker", "")
        text = _rich_text(note)
        if text:
            notes.append({"marker": marker, "text": text})
    return notes


# Inline-Tags die als HTML erhalten bleiben
_INLINE_TAGS = {f'{NS_PREFIX}{t}' for t in ('b', 'i', 'sub', 'sup')}
_INLINE_HTML = {f'{NS_PREFIX}b': 'b', f'{NS_PREFIX}i': 'i',
                f'{NS_PREFIX}sub': 'sub', f'{NS_PREFIX}sup': 'sup'}

def _rich_text(element) -> str:
    """Extrahiert Text und behält <b>, <i>, <sub>, <sup> als HTML bei."""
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
            # Rekursiv durch Nicht-Inline-Kinder (z.B. <span>, <ref>, <inline>)
            inner = _rich_text(child)
            if inner:
                parts.append(inner)
        if child.tail:
            parts.append(html_escape(child.tail))
    return "".join(parts).strip()


def _fetch_xml(xml_url: str) -> ET.Element:
    """Lädt ein XML von einer URL und gibt das Root-Element zurück."""
    res = requests.get(xml_url, headers={"User-Agent": "ansV/1.0"}, timeout=30)
    res.raise_for_status()
    tree = ET.parse(BytesIO(res.content))
    root = tree.getroot()
    ET.register_namespace('', NS['akn'])
    if not root.get("eId"):
        root.set("eId", "document_root")
    return root


def _parse_tree(root: ET.Element, eli_uri: str) -> list[dict]:
    """
    Parst einen AKN-Baum komplett durch und gibt eine flache Liste
    aller Knoten mit ihren Properties zurück.
    """
    tree_for_parents = ET.ElementTree(root)
    parent_map = {c: p for p in tree_for_parents.iter() for c in p}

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
        node_uri = f"{eli_uri}/{norm_eid}"

        # Parent
        raw_parent_eid = get_logical_parent(element)
        parent_uri = f"{eli_uri}/{_normalize_eid(raw_parent_eid)}" if raw_parent_eid else None

        # Hollowing für isolierten Text, Fussnoten entfernen
        elem_copy = deepcopy(element)
        _hollow_out(elem_copy)
        _strip_notes(elem_copy)

        # Inline-Referenzen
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

        snippet = ET.tostring(elem_copy, encoding='unicode', method='xml').strip()
        text_content = _rich_text(elem_copy)

        nodes.append({
            "uri": node_uri,
            "tag": tag,
            "eId": raw_eid,
            "norm_eId": norm_eid,
            "parent_uri": parent_uri,
            "text_content": text_content,
            "xml_snippet": snippet,
            "references": refs,
        })

    return nodes


# ==========================================
# TOOL 1: Komplette Dokumentenstruktur
# ==========================================

def get_document_structure(eli_uri: str, xml_url: str) -> dict:
    """
    Holt das XML eines Gesetzes und gibt die komplette Baumstruktur zurück.
    Jeder Knoten hat: uri, tag, eId, parent_uri, children_count.
    
    Args:
        eli_uri: ELI-URI des Gesetzes
        xml_url: Download-URL des AKN-XML
    
    Returns:
        Dict mit eli, total_nodes und nodes (flache Liste mit Hierarchie-Info)
    """
    root = _fetch_xml(xml_url)
    all_nodes = _parse_tree(root, eli_uri)

    structure = [
        {
            "uri": n["uri"],
            "tag": n["tag"],
            "eId": n["eId"],
            "parent_uri": n["parent_uri"],
            "has_text": bool(n["text_content"]),
            "ref_count": len(n["references"]),
        }
        for n in all_nodes
    ]
    return {"eli": eli_uri, "total_nodes": len(structure), "nodes": structure}


# ==========================================
# TOOL 2: Artikel-Text holen
# ==========================================

def get_article_text(eli_uri: str, xml_url: str, article_eid: str) -> dict | None:
    """
    Holt den Text eines bestimmten Artikels (oder beliebigen Knotens via eId).
    
    Args:
        eli_uri: ELI-URI des Gesetzes
        xml_url: Download-URL des AKN-XML
        article_eid: Die eId des Artikels (z.B. 'art_14' oder 'art_14_a')
    
    Returns:
        Dict mit uri, tag, text_content, xml_snippet, references (oder None)
    """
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

            snippet = ET.tostring(elem_copy, encoding='unicode', method='xml').strip()
            text_content = _rich_text(elem_copy)

            # Auch Kinder-Texte sammeln (vollständiger Artikeltext)
            full_copy = deepcopy(element)
            _strip_notes(full_copy)
            full_text = _rich_text(full_copy)

            # Strukturierte Absätze (wie get_readable_document)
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
                "text_content": text_content,
                "full_text": full_text,
                "xml_snippet": snippet,
                "references": refs,
            }
            if footnotes:
                result["footnotes"] = footnotes
            return result
    return None


# ==========================================
# TOOL 3: Alle Inline-Referenzen
# ==========================================

def get_all_references(eli_uri: str, xml_url: str) -> list[dict]:
    """
    Extrahiert alle Inline-Referenzen (akn:ref) aus dem gesamten Dokument.
    
    Args:
        eli_uri: ELI-URI des Gesetzes
        xml_url: Download-URL des AKN-XML
    
    Returns:
        Liste von Dicts mit source_uri, source_tag, target, text
    """
    root = _fetch_xml(xml_url)
    all_nodes = _parse_tree(root, eli_uri)

    refs = []
    for node in all_nodes:
        for ref in node["references"]:
            refs.append({
                "source_uri": node["uri"],
                "source_tag": node["tag"],
                "target": ref["target"],
                "text": ref["text"],
            })
    return refs


# ==========================================
# TOOL 4: Textsuche im Dokument
# ==========================================

def search_text(eli_uri: str, xml_url: str, query: str) -> list[dict]:
    """
    Durchsucht alle Textbausteine nach einem Suchbegriff (case-insensitive).
    
    Args:
        eli_uri: ELI-URI des Gesetzes
        xml_url: Download-URL des AKN-XML
        query: Suchbegriff
    
    Returns:
        Liste von Treffern mit uri, tag, eId, text_snippet (Kontext um den Treffer)
    """
    root = _fetch_xml(xml_url)
    # Saubere Kopie ohne Fussnoten für Textsuche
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

        # Kontext um den Treffer schneiden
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


# ==========================================
# TOOL 5: Lesbares Gesamtdokument
# ==========================================

# Strukturelle Tags die als Überschrift/Gliederung dargestellt werden
_HEADING_TAGS = {"chapter", "section", "part", "book", "title",
                 "subdivision", "proviso", "transitional"}
_CONTENT_TAGS = {"article", "paragraph", "item", "point", "list", "alinea"}

def get_readable_document(eli_uri: str, xml_url: str) -> dict:
    """
    Gibt das Gesetz als lesbares, hierarchisch gegliedertes Dokument zurück.
    Ideal für die Darstellung in der UI (Dokumenten-Ansicht).

    Args:
        eli_uri: ELI-URI des Gesetzes
        xml_url: Download-URL des AKN-XML

    Returns:
        Dict mit eli und sections (verschachtelte Gliederung mit Text)
    """
    root = _fetch_xml(xml_url)

    def _heading_text(el):
        """Extrahiert den Überschriftstext (num + heading) eines Gliederungselements."""
        parts = []
        for child in el:
            local = child.tag.replace(NS_PREFIX, "")
            if local in ("num", "heading"):
                parts.append(_rich_text(child))
        return " ".join(parts).strip()

    def _article_content(el):
        """Extrahiert den Text eines Artikels inkl. aller Absätze/Aufzählungen."""
        tag = el.tag.replace(NS_PREFIX, "")
        eid = el.get("eId", "")
        norm = _normalize_eid(eid)

        # Fussnoten sammeln, dann aus Kopie entfernen
        footnotes = _collect_notes(el)
        clean = deepcopy(el)
        _strip_notes(clean)

        # Nummer + Überschrift des Artikels
        heading_parts = []
        for child in clean:
            local = child.tag.replace(NS_PREFIX, "")
            if local in ("num", "heading"):
                heading_parts.append(_rich_text(child))

        # Absätze sammeln
        paragraphs = []
        for child in clean:
            child_tag = child.tag.replace(NS_PREFIX, "")
            if child_tag in ("paragraph", "item", "point", "alinea", "list"):
                p_eid = child.get("eId", "")
                p_text = _rich_text(child)
                if p_text:
                    paragraphs.append({"eId": p_eid, "text": p_text})

        # Wenn keine Sub-Elemente, den ganzen Artikeltext nehmen
        if not paragraphs:
            full = _rich_text(clean)
            # Heading-Text abziehen
            heading_str = " ".join(heading_parts)
            if heading_str and full.startswith(heading_str):
                full = full[len(heading_str):].strip()
            if full:
                paragraphs.append({"eId": eid, "text": full})

        result = {
            "type": tag,
            "eId": eid,
            "uri": f"{eli_uri}/{norm}",
            "heading": " ".join(heading_parts),
            "paragraphs": paragraphs,
        }
        if footnotes:
            result["footnotes"] = footnotes
        return result

    def _walk_section(el):
        """Rekursiv durch Gliederungselemente laufen."""
        tag = el.tag.replace(NS_PREFIX, "")
        eid = el.get("eId", "")
        norm = _normalize_eid(eid)
        heading = _heading_text(el)

        children = []
        articles = []
        for child in el:
            child_tag = child.tag.replace(NS_PREFIX, "")
            if child_tag in _HEADING_TAGS:
                children.append(_walk_section(child))
            elif child_tag in _CONTENT_TAGS:
                articles.append(_article_content(child))

        return {
            "type": tag,
            "eId": eid,
            "uri": f"{eli_uri}/{norm}",
            "heading": heading,
            "articles": articles,
            "children": children,
        }

    # Einstiegspunkt: <body> oder <act> finden
    body = root.find('.//akn:body', NS) or root.find('.//akn:act', NS) or root

    sections = []
    top_articles = []
    for child in body:
        child_tag = child.tag.replace(NS_PREFIX, "")
        if child_tag in _HEADING_TAGS:
            sections.append(_walk_section(child))
        elif child_tag in _CONTENT_TAGS:
            top_articles.append(_article_content(child))

    return {
        "eli": eli_uri,
        "sections": sections,
        "top_articles": top_articles,
    }
