"""
AKN Middleware – XML → Markdown Token-Reduktion
================================================
Wraps die bestehenden AKN Tools und konvertiert die Ausgabe
in kompaktes, strukturiertes Markdown.

Zweck:
- Token-Reduktion für Gemini (XML/HTML → Markdown)
- eId-Metadaten beibehalten (für Quellenangaben)
- Hollowing-Platzhalter als Markdown-Links

Alle Funktionen sind stateless und rufen die AKN Tools direkt auf.
"""

import src.backend.akn_tools as akn


def structure_to_markdown(eli_uri: str, xml_url: str) -> str:
    """
    Konvertiert get_document_structure() in kompaktes Markdown.
    Zeigt den Baum mit Einrückung statt JSON.
    """
    data = akn.get_document_structure(eli_uri, xml_url)

    lines = [f"# Struktur: {data['eli']}", f"Knoten: {data['total_nodes']}", ""]

    # Parent → Kinder-Map für Einrückung
    parent_map = {}
    uri_to_node = {}
    for node in data["nodes"]:
        uri_to_node[node["uri"]] = node
        parent = node["parent_uri"]
        if parent not in parent_map:
            parent_map[parent] = []
        parent_map[parent].append(node)

    def _walk(parent_uri, depth=0):
        children = parent_map.get(parent_uri, [])
        for node in children:
            indent = "  " * depth
            tag = node["tag"]
            eid = node["eId"]
            refs = f" [{node['ref_count']} refs]" if node["ref_count"] > 0 else ""
            text_marker = " ✦" if node["has_text"] else ""
            lines.append(f"{indent}- **{tag}** `{eid}`{refs}{text_marker}")
            _walk(node["uri"], depth + 1)

    # Finde Root-Knoten (parent_uri ist None oder nicht in uri_to_node)
    roots = [n for n in data["nodes"] if n["parent_uri"] is None or n["parent_uri"] not in uri_to_node]
    for root_node in roots:
        tag = root_node["tag"]
        eid = root_node["eId"]
        lines.append(f"- **{tag}** `{eid}`")
        _walk(root_node["uri"], 1)

    return "\n".join(lines)


def article_to_markdown(eli_uri: str, xml_url: str, article_eid: str) -> str:
    """
    Konvertiert get_article_text() in Markdown.
    Entfernt XML-Snippets, behält Text + Referenzen + Fussnoten.
    """
    data = akn.get_article_text(eli_uri, xml_url, article_eid)
    if data is None:
        return f"⚠️ Artikel `{article_eid}` nicht gefunden."

    lines = [
        f"## {data['tag']} `{data['eId']}`",
        f"URI: `{data['uri']}`",
        "",
        data.get("full_text", data.get("text_content", "")),
    ]

    if data.get("references"):
        lines.append("")
        lines.append("### Referenzen")
        for ref in data["references"]:
            lines.append(f"- [{ref['text']}]({ref['target']})")

    if data.get("footnotes"):
        lines.append("")
        lines.append("### Fussnoten")
        for fn in data["footnotes"]:
            lines.append(f"- {fn['marker']}: {fn['text']}")

    return "\n".join(lines)


def references_to_markdown(eli_uri: str, xml_url: str) -> str:
    """
    Konvertiert get_all_references() in Markdown-Tabelle.
    """
    refs = akn.get_all_references(eli_uri, xml_url)
    if not refs:
        return "Keine Referenzen gefunden."

    lines = [
        f"# Referenzen: {eli_uri}",
        f"Total: {len(refs)}",
        "",
        "| Quelle | Tag | Ziel | Text |",
        "|--------|-----|------|------|",
    ]
    for ref in refs:
        source = ref["source_uri"].split("/")[-1]
        lines.append(f"| `{source}` | {ref['source_tag']} | `{ref['target']}` | {ref['text']} |")

    return "\n".join(lines)


def search_to_markdown(eli_uri: str, xml_url: str, query: str) -> str:
    """
    Konvertiert search_text() in Markdown mit Snippets.
    """
    results = akn.search_text(eli_uri, xml_url, query)
    if not results:
        return f"Keine Treffer für «{query}»."

    lines = [
        f"# Suche: «{query}» in {eli_uri}",
        f"Treffer: {len(results)}",
        "",
    ]
    for r in results:
        lines.append(f"### `{r['eId']}` ({r['tag']})")
        lines.append(f"> {r['text_snippet']}")
        lines.append("")

    return "\n".join(lines)


def readable_to_markdown(eli_uri: str, xml_url: str, max_tokens: int = 0) -> str:
    """
    Konvertiert get_readable_document() in Markdown.
    Optional mit Token-Budget (max_tokens > 0 trunciert bei Überschreitung).
    """
    data = akn.get_readable_document(eli_uri, xml_url)

    lines = [f"# {data['eli']}", ""]

    def _format_article(art, depth=0):
        indent = "  " * depth
        heading = art.get("heading", "")
        eid = art.get("eId", "")
        if heading:
            lines.append(f"{indent}**{heading}** `{eid}`")
        for para in art.get("paragraphs", []):
            p_eid = para.get("eId", "")
            lines.append(f"{indent}  {para['text']}  `{p_eid}`")
        if art.get("footnotes"):
            for fn in art["footnotes"]:
                lines.append(f"{indent}  _{fn['marker']}: {fn['text']}_")

    def _format_section(section, depth=0):
        prefix = "#" * min(depth + 2, 6)
        heading = section.get("heading", "")
        eid = section.get("eId", "")
        if heading:
            lines.append(f"{prefix} {heading} `{eid}`")
            lines.append("")
        for art in section.get("articles", []):
            _format_article(art, depth)
        for child in section.get("children", []):
            _format_section(child, depth + 1)

    # Top-Level-Artikel (ohne Gliederung)
    for art in data.get("top_articles", []):
        _format_article(art, 0)

    # Gliederung
    for section in data.get("sections", []):
        _format_section(section, 0)

    result = "\n".join(lines)

    # Token-Budget (grobe Schätzung: 1 Token ≈ 4 Zeichen)
    if max_tokens > 0:
        char_limit = max_tokens * 4
        if len(result) > char_limit:
            result = result[:char_limit] + "\n\n... [Token-Budget überschritten, truncated]"

    return result
