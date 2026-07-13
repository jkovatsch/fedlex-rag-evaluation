"""
Tool Definitions – Zentrale FunctionDeclarations + Dispatcher
=============================================================
DRY: Alle Tool-Schemas und Dispatcher einmal definieren,
von allen Agenten importiert.

Drei Tool-Sets:
- JOLUX_TOOLS (12): Für Norm-Finder, Context Agent
- AKN_TOOLS (5): Für Rule Extractor, Scope Agent
- EXTENDED_BRIDGE (5 JOLux): Für AKN-Agenten (Reference-Following)
"""

import json
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

import src.backend.jolux_tools as jolux
import src.backend.akn_tools as akn


# ═══════════════════════════════════════════
# JOLUX TOOLS (12) – SPARQL-basiert
# ═══════════════════════════════════════════

JOLUX_TOOLS = [
    {
        "type": "function",
        "name": "search_law",
        "description": "Sucht Schweizer Gesetze nach Titel, Kurzbezeichnung (z.B. EnG, OR, ZGB) oder SR-Nummer. Immer zuerst verwenden, um die ELI-URI eines Gesetzes zu finden.",
        "parameters": {
            "type": "object",
            "properties": {
                "query_text": {"type": "string", "description": "Suchbegriff: Gesetzesname, Abkürzung oder SR-Nummer"},
                "limit": {"type": "integer", "description": "Max. Anzahl Resultate (default: 10)"},
            },
            "required": ["query_text"],
        },
    },
    {
        "type": "function",
        "name": "get_law_metadata",
        "description": "Holt die Kern-Metadaten eines Gesetzes: SR-Nummer, Titel, Inkrafttretungsdatum, Status, Rechtsgebiet, Dokumenttyp, Verantwortlichkeit, XML-URL.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes (z.B. https://fedlex.data.admin.ch/eli/cc/2017/762)"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_impacts",
        "description": "Holt alle Änderungs-Impacts (Historie) für ein Gesetz: Wer hat wann welchen Artikel wie geändert.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_article_history",
        "description": "Holt die komplette Änderungshistorie eines einzelnen Artikels.",
        "parameters": {
            "type": "object",
            "properties": {
                "article_uri": {"type": "string", "description": "URI des Artikels (z.B. https://fedlex.data.admin.ch/eli/cc/2017/762/art_14a)"},
            },
            "required": ["article_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_citations",
        "description": "Holt alle formellen Zitationen die ein Gesetz betreffen (ein- und ausgehend).",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_subdivisions",
        "description": "Holt die in JOLux erfassten Subdivisions (Artikel, Absätze) eines Gesetzes. ACHTUNG: Nur Artikel mit mindestens einem Impact (Änderungserlass) sind modelliert. Unveränderte Artikel existieren in JOLux NICHT. Für eine vollständige Artikelliste verwende get_document_structure (AKN-XML).",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "explore_triples",
        "description": "Generischer Triple-Explorer: zeigt alle JOLux-Relationen (ein- und ausgehend) einer URI. Nützlich zum Debugging und Entdecken.",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {"type": "string", "description": "Beliebige Fedlex-URI"},
            },
            "required": ["uri"],
        },
    },
    {
        "type": "function",
        "name": "get_relations_tree",
        "description": "Baut einen Beziehungsbaum: Grundakt, ändernde Erlasse, zitierte/zitierende Gesetze, Entwürfe, Vernehmlassungen.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_consultations",
        "description": "Holt Vernehmlassungsinformationen (Consultation) zu einem Gesetz: Status, Phasen, Aufgaben, Stellungnahmen, Institutionen.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_drafts",
        "description": "Holt parlamentarische Entwürfe (Drafts) und legislative Aufgaben: Draft-IDs, Parlamentsgeschäft-Nummern, Prozesstyp.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_oc_details",
        "description": "Holt Details zur Amtlichen Sammlung (AS/OC): Publikationsdatum, Jahresnummer, Vollständigkeit, Format.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes oder eines OC-Acts"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_treaty_info",
        "description": "Holt Informationen zu Staatsverträgen (Treaties): Unterzeichnung, beteiligte Länder, Genehmigungsakt, Vertragstyp.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Treaty-Dokuments oder Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
]


# ═══════════════════════════════════════════
# AKN TOOLS (5) – XML-basiert
# ═══════════════════════════════════════════

AKN_TOOLS = [
    {
        "type": "function",
        "name": "get_document_structure",
        "description": "Gibt die komplette Dokumentstruktur als Baum zurück (Bücher, Teile, Kapitel, Abschnitte, Artikel, Absätze) mit eId und Typ.",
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
        "name": "get_article_text",
        "description": "Holt den vollständigen Text eines bestimmten Artikels inkl. Fussnoten und Referenzen.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
                "xml_url": {"type": "string", "description": "URL zum XML-Dokument"},
                "article_eid": {"type": "string", "description": "eId des Artikels (z.B. 'art_14' oder 'art_14a')"},
            },
            "required": ["eli_uri", "xml_url", "article_eid"],
        },
    },
    {
        "type": "function",
        "name": "get_all_references",
        "description": "Extrahiert alle Inline-Referenzen (akn:ref) aus dem Dokument mit Quelle, Zieltext und URI.",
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
        "description": "Volltextsuche im Gesetzestext. Findet Artikel die den Suchbegriff enthalten.",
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
        "name": "get_readable_document",
        "description": "Gibt das gesamte Gesetz als lesbaren, hierarchisch strukturierten Textauszug zurück. ACHTUNG: Kann sehr lang sein bei grossen Gesetzen.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
                "xml_url": {"type": "string", "description": "URL zum XML-Dokument"},
            },
            "required": ["eli_uri", "xml_url"],
        },
    },
]


# ═══════════════════════════════════════════
# EXTENDED BRIDGE (5 JOLux Tools für AKN-Agenten)
# Ermöglicht autonomes Reference-Following
# ═══════════════════════════════════════════

EXTENDED_BRIDGE = [
    next(t for t in JOLUX_TOOLS if t["name"] == "search_law"),
    next(t for t in JOLUX_TOOLS if t["name"] == "get_law_metadata"),
    next(t for t in JOLUX_TOOLS if t["name"] == "get_citations"),
    next(t for t in JOLUX_TOOLS if t["name"] == "get_subdivisions"),
    next(t for t in JOLUX_TOOLS if t["name"] == "get_article_history"),
]


# ═══════════════════════════════════════════
# TOOL-SETS PRO AGENT (fertig zusammengestellt)
# ═══════════════════════════════════════════

NORM_FINDER_TOOLS = JOLUX_TOOLS          # 12 JOLux Tools
RULE_EXTRACTOR_TOOLS = AKN_TOOLS + EXTENDED_BRIDGE  # 5 AKN + 5 Bridge = 10
CONTEXT_AGENT_TOOLS = JOLUX_TOOLS        # 12 JOLux Tools
SCOPE_AGENT_TOOLS = AKN_TOOLS + EXTENDED_BRIDGE     # 5 AKN + 5 Bridge = 10


# ═══════════════════════════════════════════
# DISPATCHER – Tool-Name → Funktion
# ═══════════════════════════════════════════

TOOL_DISPATCHER = {
    # JOLux (12)
    "search_law": lambda **kw: jolux.search_law(kw["query_text"], kw.get("limit", 10)),
    "get_law_metadata": lambda **kw: jolux.get_law_metadata(kw["eli_uri"]),
    "get_impacts": lambda **kw: jolux.get_impacts(kw["eli_uri"]),
    "get_article_history": lambda **kw: jolux.get_article_history(kw["article_uri"]),
    "get_citations": lambda **kw: jolux.get_citations(kw["eli_uri"]),
    "get_subdivisions": lambda **kw: jolux.get_subdivisions(kw["eli_uri"]),
    "explore_triples": lambda **kw: jolux.explore_triples(kw["uri"]),
    "get_relations_tree": lambda **kw: jolux.get_relations_tree(kw["eli_uri"]),
    "get_consultations": lambda **kw: jolux.get_consultations(kw["eli_uri"]),
    "get_drafts": lambda **kw: jolux.get_drafts(kw["eli_uri"]),
    "get_oc_details": lambda **kw: jolux.get_oc_details(kw["eli_uri"]),
    "get_treaty_info": lambda **kw: jolux.get_treaty_info(kw["eli_uri"]),
    # AKN (5)
    "get_document_structure": lambda **kw: akn.get_document_structure(kw["eli_uri"], kw["xml_url"]),
    "get_article_text": lambda **kw: akn.get_article_text(kw["eli_uri"], kw["xml_url"], kw["article_eid"]),
    "get_all_references": lambda **kw: akn.get_all_references(kw["eli_uri"], kw["xml_url"]),
    "search_text": lambda **kw: akn.search_text(kw["eli_uri"], kw["xml_url"], kw["query"]),
    "get_readable_document": lambda **kw: akn.get_readable_document(kw["eli_uri"], kw["xml_url"]),
}


# ── Arbeitsmappe: Pipeline-weiter Tool-Cache ──────────────────
_tool_cache: dict[str, str] = {}
_last_was_cached: bool = False
_verified_sources: list[dict] = []  # {eli, eid, tool} from successful article lookups
_tool_log: list[dict] = []  # Chronologisches Log aller Tool-Aufrufe


def _cache_key(name: str, arguments: dict) -> str:
    return f"{name}:{json.dumps(arguments, sort_keys=True, ensure_ascii=False)}"


def reset_tool_cache():
    """Cache leeren (wird am Pipeline-Start aufgerufen)."""
    global _last_was_cached
    _tool_cache.clear()
    _verified_sources.clear()
    _tool_log.clear()
    _last_was_cached = False


def was_cached() -> bool:
    """War der letzte execute_tool/cache_put-Aufruf ein Cache-Hit?"""
    return _last_was_cached


def cache_put(name: str, arguments: dict, result: str):
    """Ergebnis manuell in den Cache legen (für Middleware-Tools)."""
    global _last_was_cached
    _tool_cache[_cache_key(name, arguments)] = result
    _last_was_cached = False


def cache_get(name: str, arguments: dict) -> str | None:
    """Cache-Lookup (für Middleware-Tools). Setzt was_cached() Flag."""
    global _last_was_cached
    key = _cache_key(name, arguments)
    if key in _tool_cache:
        _last_was_cached = True
        return _tool_cache[key]
    _last_was_cached = False
    return None


def cache_stats() -> dict:
    """Cache-Statistiken."""
    return {"entries": len(_tool_cache)}


def get_tool_log() -> list[dict]:
    """Gibt das chronologische Tool-Call-Log zurück."""
    return list(_tool_log)


def get_verified_sources() -> list[dict]:
    """Gibt alle verifizierten Quellen zurück (aus erfolgreichen Tool-Aufrufen)."""
    return list(_verified_sources)


def _record_source(name: str, arguments: dict, result):
    """Zeichnet erfolgreiche Artikel-Lookups als verifizierte Quellen auf."""
    if name == "get_article_text" and result is not None:
        eli = arguments.get("eli_uri", "")
        if isinstance(result, dict):
            eid = result.get("eId", arguments.get("article_eid", ""))
            heading = result.get("heading", "")
        else:
            # Middleware returns markdown string — extract info from arguments
            eid = arguments.get("article_eid", "")
            heading = ""
        # Deduplicate
        for s in _verified_sources:
            if s["eli"] == eli and s["eid"] == eid:
                return
        _verified_sources.append({"eli": eli, "eid": eid, "heading": heading})
    elif name == "search_law" and isinstance(result, list):
        for entry in result:
            eli = entry.get("eli", "")
            if eli:
                for s in _verified_sources:
                    if s["eli"] == eli and not s.get("eid"):
                        break
                else:
                    _verified_sources.append({"eli": eli, "eid": "", "heading": entry.get("title", "")})


def record_source(name: str, arguments: dict, result=None):
    """Public API für Middleware-Agents um verifizierte Quellen zu registrieren."""
    _record_source(name, arguments, result)


def execute_tool(name: str, arguments: dict) -> str:
    """Führt ein Tool aus und gibt das Ergebnis als JSON-String zurück.
    Nutzt die Arbeitsmappe: bei Cache-Hit wird sofort zurückgegeben."""
    global _last_was_cached
    key = _cache_key(name, arguments)
    if key in _tool_cache:
        _last_was_cached = True
        _tool_log.append({
            "tool": name,
            "arguments": arguments,
            "cached": True,
            "result_chars": len(_tool_cache[key]),
            "duration_s": 0.0,
        })
        return _tool_cache[key]
    _last_was_cached = False
    func = TOOL_DISPATCHER.get(name)
    if not func:
        return json.dumps({"error": f"Unknown tool: {name}"})
    t0 = time.time()
    try:
        result = func(**arguments)
        _record_source(name, arguments, result)
        result_str = json.dumps(result, ensure_ascii=False, default=str)
        if len(result_str) > 30000:
            result_str = result_str[:30000] + "... [truncated]"
        _tool_cache[key] = result_str
        _tool_log.append({
            "tool": name,
            "arguments": arguments,
            "cached": False,
            "result_chars": len(result_str),
            "duration_s": round(time.time() - t0, 2),
        })
        return result_str
    except Exception as e:
        _tool_log.append({
            "tool": name,
            "arguments": arguments,
            "cached": False,
            "error": str(e),
            "duration_s": round(time.time() - t0, 2),
        })
        return json.dumps({"error": str(e)})
