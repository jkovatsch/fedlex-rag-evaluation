"""
tools_macro.py – Macro-Finder Toolkit (SPARQL/JOLux)
=====================================================
Alles was der Macro-Finder braucht:
- SPARQL-Hilfsfunktionen
- 6 Tool-Implementierungen (search_law, get_law_metadata, get_related_laws,
  get_law_versions, find_laws_by_type, get_law_status_and_validity)
- Tool-Deklarationen für Gemini API (MACRO_FINDER_TOOLS)
- Dispatcher (execute_tool)
"""

import json
import re
import requests


# ═══════════════════════════════════════════
# SPARQL-Basis
# ═══════════════════════════════════════════

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"


def _sparql(query: str, timeout: int = 30) -> list[dict]:
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "ansV/1.0"}
    res = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers, timeout=timeout)
    res.raise_for_status()
    return res.json().get("results", {}).get("bindings", [])


def _val(binding: dict, key: str, default: str = "") -> str:
    return binding.get(key, {}).get("value", default)


def _extract_law_eli(uri: str) -> str:
    """Extrahiert die ConsolidationAbstract-ELI aus einer Subdivisions-URI."""
    m = re.match(r'(https://fedlex\.data\.admin\.ch/eli/cc/\d+/[\d_]+)', uri)
    return m.group(1) if m else ""


# ═══════════════════════════════════════════
# TOOL-IMPLEMENTIERUNGEN
# ═══════════════════════════════════════════

def get_law_by_sr(sr_number: str) -> dict | None:
    """Findet ein Gesetz exakt nach SR-Nummer. Bevorzugt das aktuell gültige.

    Kein LLM-Tool – wird nur intern von micro_group.py verwendet.
    Kombiniert SR-Suche + In-Kraft-Status + XML-URL in einer einzigen SPARQL-Query.
    """
    safe_sr = sr_number.replace('"', '')
    sparql = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT ?eli ?title ?url ?date ?statusUri WHERE {{
      ?eli a jolux:ConsolidationAbstract ;
           jolux:historicalLegalId "{safe_sr}" .
      OPTIONAL {{ ?eli jolux:inForceStatus ?statusUri . }}
      ?cons jolux:isMemberOf ?eli .
      ?cons jolux:dateApplicability ?date .
      ?cons jolux:isRealizedBy ?expr .
      ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
      ?expr jolux:isEmbodiedBy ?manif .
      ?manif jolux:isExemplifiedBy ?url .
      FILTER(CONTAINS(STR(?url), "xml"))
      OPTIONAL {{
        ?eli jolux:isRealizedBy ?titleExpr .
        ?titleExpr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
                   jolux:title ?title .
      }}
    }}
    ORDER BY DESC(?date) LIMIT 5
    """
    results = _sparql(sparql)
    if not results:
        return None

    # Bevorzuge "In Kraft" (enforcement-status/0)
    in_kraft = "https://fedlex.data.admin.ch/vocabulary/enforcement-status/0"
    best = None
    for r in results:
        eli = _val(r, "eli")
        url = _val(r, "url")
        status = _val(r, "statusUri")
        if not eli or not url:
            continue
        entry = {
            "eli": eli,
            "sr_number": safe_sr,
            "title": _val(r, "title", "Unbekannt"),
            "xml_url": url,
            "in_force_status": "In Kraft" if status == in_kraft else "",
        }
        if status == in_kraft:
            return entry  # Sofort zurück wenn in Kraft
        if not best:
            best = entry

    return best


def search_law(query_text: str, limit: int = 20) -> list[dict]:
    """Sucht Gesetze nach Titel, Abkürzung oder SR-Nummer."""
    safe_query = query_text.replace('"', '\\"')
    sparql = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT DISTINCT ?eli ?sr ?title ?abbrev WHERE {{
      ?eli a jolux:ConsolidationAbstract ;
           jolux:isRealizedBy ?expr .
      ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
            jolux:title ?title .
      OPTIONAL {{ ?eli jolux:historicalLegalId ?sr . }}
      OPTIONAL {{
        ?eli jolux:titleShort ?abbrevRaw .
        FILTER(LANG(?abbrevRaw) = "de")
        BIND(STR(?abbrevRaw) AS ?abbrev)
      }}
      FILTER(
        CONTAINS(LCASE(STR(?title)), LCASE("{safe_query}"))
        || CONTAINS(LCASE(STR(?sr)), LCASE("{safe_query}"))
        || CONTAINS(LCASE(STR(?abbrev)), LCASE("{safe_query}"))
        || CONTAINS(LCASE(STR(?eli)), LCASE("{safe_query}"))
      )
    }} LIMIT {limit}
    """
    return [
        {
            "eli": _val(b, "eli"),
            "sr_number": _val(b, "sr"),
            "title": _val(b, "title"),
            "abbreviation": _val(b, "abbrev"),
        }
        for b in _sparql(sparql)
    ]


def get_law_metadata(eli_uri: str) -> dict | None:
    """Holt Kern-Metadaten eines Gesetzes: SR-Nr., Titel, XML-URL, Status.

    Verwendet das dokumentierte J2.2-Pattern: ORDER BY DESC(?date) LIMIT 1
    um die neueste Fassung automatisch zu bekommen.
    """
    # Schritt 1: Neueste XML-URL via Rulebook-Pattern J2.2
    url_query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?url ?date WHERE {{
      ?cons jolux:isMemberOf <{eli_uri}> .
      ?cons jolux:dateApplicability ?date .
      ?cons jolux:isRealizedBy ?expr .
      ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
      ?expr jolux:isEmbodiedBy ?manif .
      ?manif jolux:isExemplifiedBy ?url .
      FILTER(CONTAINS(STR(?url), "xml"))
    }}
    ORDER BY DESC(?date) LIMIT 1
    """
    url_results = _sparql(url_query)
    if not url_results:
        return None

    # Schritt 2: Metadaten vom ConsolidationAbstract (SR, Status, Titel)
    meta_query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT ?sr_num ?title ?inForceLabel ?taxonomyLabel WHERE {{
      OPTIONAL {{ <{eli_uri}> jolux:historicalLegalId ?sr_num . }}
      OPTIONAL {{ <{eli_uri}> jolux:inForceStatus/skos:prefLabel ?inForceLabel . FILTER(LANG(?inForceLabel)="de") }}
      OPTIONAL {{ <{eli_uri}> jolux:classifiedByTaxonomyEntry/skos:prefLabel ?taxonomyLabel . FILTER(LANG(?taxonomyLabel)="de") }}
      OPTIONAL {{
        <{eli_uri}> jolux:isRealizedBy ?expr .
        ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
              jolux:title ?title .
      }}
    }} LIMIT 1
    """
    meta_results = _sparql(meta_query)
    meta = meta_results[0] if meta_results else {}

    b = url_results[0]
    return {
        "eli": eli_uri,
        "sr_number": _val(meta, "sr_num"),
        "title": _val(meta, "title", "Unbekannt"),
        "xml_url": _val(b, "url"),
        "in_force_status": _val(meta, "inForceLabel"),
        "taxonomy": _val(meta, "taxonomyLabel"),
    }


def get_related_laws(eli_uri: str) -> dict:
    """Findet verwandte Gesetze: welche Gesetze dieses Gesetz zitiert und welche es zitieren."""
    cites_set, cited_by_set = set(), set()

    try:
        cites_q = f"""
        PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
        SELECT DISTINCT ?otherSub WHERE {{
          ?fromSub jolux:legalResourceSubdivisionIsPartOf <{eli_uri}> .
          ?c a jolux:Citation ;
             jolux:citationFromLegalResource ?fromSub ;
             jolux:citationToLegalResource ?otherSub .
        }} LIMIT 200
        """
        for b in _sparql(cites_q, timeout=45):
            other_law = _extract_law_eli(_val(b, "otherSub"))
            if other_law and other_law != eli_uri:
                cites_set.add(other_law)

        cited_q = f"""
        PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
        SELECT DISTINCT ?otherSub WHERE {{
          ?toSub jolux:legalResourceSubdivisionIsPartOf <{eli_uri}> .
          ?c a jolux:Citation ;
             jolux:citationToLegalResource ?toSub ;
             jolux:citationFromLegalResource ?otherSub .
        }} LIMIT 200
        """
        for b in _sparql(cited_q, timeout=45):
            other_law = _extract_law_eli(_val(b, "otherSub"))
            if other_law and other_law != eli_uri:
                cited_by_set.add(other_law)
    except requests.exceptions.ReadTimeout:
        pass

    all_related = list(cites_set | cited_by_set)
    related_info: dict[str, dict] = {}
    if all_related:
        values = " ".join(f"<{uri}>" for uri in all_related[:50])
        info_q = f"""
        PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
        SELECT ?law ?sr ?title WHERE {{
          VALUES ?law {{ {values} }}
          OPTIONAL {{ ?law jolux:historicalLegalId ?sr . }}
          OPTIONAL {{
            ?law jolux:isRealizedBy ?expr .
            ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
                  jolux:title ?title .
          }}
        }}
        """
        for b in _sparql(info_q):
            uri = _val(b, "law")
            related_info[uri] = {
                "eli": uri,
                "title": _val(b, "title", "Unbekannt"),
                "sr_number": _val(b, "sr"),
            }

    def _build_related(uri_set):
        result = []
        for uri in uri_set:
            info = related_info.get(uri, {"eli": uri, "title": "Unbekannt", "sr_number": ""})
            result.append(info)
        return sorted(result, key=lambda x: x.get("sr_number", ""))

    return {
        "eli": eli_uri,
        "cites": _build_related(cites_set),
        "cited_by": _build_related(cited_by_set),
    }


def get_law_versions(eli_uri: str) -> list[dict]:
    """Listet alle zeitlichen Versionen eines Gesetzes auf (neueste zuerst)."""
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?consolidation ?dateApplicability ?xml_url WHERE {{
      ?consolidation jolux:isMemberOf <{eli_uri}> ;
                     jolux:dateApplicability ?dateApplicability ;
                     jolux:isRealizedBy ?expr .
      ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
            jolux:isEmbodiedBy ?manif .
      ?manif jolux:isExemplifiedBy ?xml_url .
      FILTER(CONTAINS(STR(?xml_url), "xml"))
    }}
    ORDER BY DESC(?dateApplicability)
    """
    results = _sparql(query)
    versions = []
    seen_dates = set()
    for b in results:
        date = _val(b, "dateApplicability")
        if date in seen_dates:
            continue
        seen_dates.add(date)
        versions.append({
            "consolidation_uri": _val(b, "consolidation"),
            "date_applicable": date,
            "xml_url": _val(b, "xml_url"),
        })
    return versions


def find_laws_by_type(doc_type_label: str, limit: int = 50) -> list[dict]:
    """Sucht Gesetze nach Dokumenttyp (z.B. 'Bundesgesetz', 'Verordnung')."""
    safe_label = doc_type_label.replace('"', '\\"')
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT DISTINCT ?eli ?sr ?title ?typeLabel WHERE {{
      ?eli a jolux:ConsolidationAbstract ;
           jolux:typeDocument ?type ;
           jolux:inForceStatus <https://fedlex.data.admin.ch/vocabulary/enforcement-status/0> .
      ?type skos:prefLabel ?typeLabel .
      FILTER(LANG(?typeLabel) = "de" && CONTAINS(LCASE(?typeLabel), LCASE("{safe_label}")))
      OPTIONAL {{ ?eli jolux:historicalLegalId ?sr . }}
      ?eli jolux:isRealizedBy ?expr .
      ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
            jolux:title ?title .
    }}
    ORDER BY ?sr
    LIMIT {limit}
    """
    return [
        {
            "eli": _val(b, "eli"),
            "sr_number": _val(b, "sr"),
            "title": _val(b, "title"),
            "type": _val(b, "typeLabel"),
        }
        for b in _sparql(query, timeout=45)
    ]


def get_law_status_and_validity(eli_uri: str) -> dict:
    """Prüft ob ein Gesetz in Kraft ist, wann es in Kraft trat und wann es ggf. aufgehoben wurde."""
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT ?dateEntryInForce ?dateNoLongerInForce ?inForceLabel WHERE {{
      OPTIONAL {{ <{eli_uri}> jolux:dateEntryInForce ?dateEntryInForce . }}
      OPTIONAL {{ <{eli_uri}> jolux:dateNoLongerInForce ?dateNoLongerInForce . }}
      OPTIONAL {{
        <{eli_uri}> jolux:inForceStatus ?statusUri .
        ?statusUri skos:prefLabel ?inForceLabel .
        FILTER(LANG(?inForceLabel) = "de")
      }}
    }}
    LIMIT 1
    """
    results = _sparql(query)
    if not results:
        return {"eli": eli_uri, "status": "unbekannt", "date_entry_in_force": "", "date_no_longer_in_force": ""}
    b = results[0]
    date_start = _val(b, "dateEntryInForce")
    date_end = _val(b, "dateNoLongerInForce")
    status = _val(b, "inForceLabel", "unbekannt")
    return {
        "eli": eli_uri,
        "status": status,
        "date_entry_in_force": date_start,
        "date_no_longer_in_force": date_end,
        "is_currently_in_force": status == "In Kraft" or (bool(date_start) and not bool(date_end)),
    }


def find_sibling_laws(eli_uri: str) -> list[dict]:
    """Findet Geschwister-Bundesgesetze über die SR-Taxonomie.

    Geht 2 Ebenen in der SKOS-Taxonomie nach oben (z.B. StromVG → Elektrische Anlagen → Energie)
    und findet alle in Kraft stehenden Bundesgesetze unter derselben Oberkategorie.
    Gibt nur Gesetze mit verfügbarem XML zurück.

    Kein LLM-Tool – wird intern von micro_group.py verwendet.
    """
    sparql = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT DISTINCT ?law ?sr ?title ?url ?date WHERE {{
      <{eli_uri}> jolux:classifiedByTaxonomyEntry ?myTax .
      ?myTax skos:broader ?parent .
      ?parent skos:broader ?grandparent .
      ?grandparent skos:narrower+ ?siblingTax .
      ?law jolux:classifiedByTaxonomyEntry ?siblingTax ;
           a jolux:ConsolidationAbstract ;
           jolux:inForceStatus <https://fedlex.data.admin.ch/vocabulary/enforcement-status/0> ;
           jolux:typeDocument ?type .
      ?type skos:prefLabel ?typeLabel .
      FILTER(LANG(?typeLabel) = "de" && CONTAINS(LCASE(?typeLabel), "bundesgesetz"))
      FILTER(?law != <{eli_uri}>)
      OPTIONAL {{ ?law jolux:historicalLegalId ?sr . }}
      OPTIONAL {{
        ?law jolux:isRealizedBy ?exprTitle .
        ?exprTitle jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
                   jolux:title ?title .
      }}
      ?cons jolux:isMemberOf ?law .
      ?cons jolux:dateApplicability ?date .
      ?cons jolux:isRealizedBy ?expr .
      ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
      ?expr jolux:isEmbodiedBy ?manif .
      ?manif jolux:isExemplifiedBy ?url .
      FILTER(CONTAINS(STR(?url), "xml"))
    }}
    ORDER BY ?sr DESC(?date)
    """
    try:
        results = _sparql(sparql, timeout=60)
    except Exception:
        return []

    # Deduplizieren: pro Gesetz nur die neueste Fassung (erstes Ergebnis dank ORDER BY DESC(?date))
    seen = set()
    siblings = []
    for r in results:
        eli = _val(r, "law")
        if eli in seen:
            continue
        seen.add(eli)
        siblings.append({
            "eli": eli,
            "sr_number": _val(r, "sr"),
            "title": _val(r, "title", "Unbekannt"),
            "xml_url": _val(r, "url"),
        })

    return siblings


# ═══════════════════════════════════════════
# TOOL-DEKLARATIONEN für Gemini API
# ═══════════════════════════════════════════

MACRO_FINDER_TOOLS = [
    {
        "type": "function",
        "name": "search_law",
        "description": "Sucht Schweizer Gesetze nach Titel, Kurzbezeichnung (z.B. EnG, OR, ZGB) oder SR-Nummer. Immer zuerst verwenden um die ELI-URI eines Gesetzes zu finden.",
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
        "description": "Holt die Kern-Metadaten eines Gesetzes: SR-Nummer, Titel, XML-URL, Status, Rechtsgebiet.",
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
        "name": "get_related_laws",
        "description": "Findet verwandte Gesetze über Zitationen: welche Gesetze dieses Gesetz zitiert (cites) und welche es zitieren (cited_by). Nützlich wenn die Frage auf ein anderes Gesetz verweist.",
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
        "name": "get_law_versions",
        "description": "Listet alle zeitlichen Versionen (Fassungen) eines Gesetzes auf, sortiert nach Datum (neueste zuerst). Jede Version hat ein Gültigkeitsdatum und eine eigene XML-URL. Nützlich um die aktuellste Version zu finden oder um zu prüfen welche Version zu einem bestimmten Datum galt.",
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
        "name": "find_laws_by_type",
        "description": "Sucht aktuell gültige Gesetze nach Dokumenttyp (z.B. 'Bundesgesetz', 'Verordnung', 'Departementsverordnung'). Nützlich wenn man alle Gesetze eines bestimmten Typs sucht.",
        "parameters": {
            "type": "object",
            "properties": {
                "doc_type_label": {"type": "string", "description": "Dokumenttyp-Label auf Deutsch (z.B. 'Bundesgesetz', 'Verordnung des Bundesrates')"},
                "limit": {"type": "integer", "description": "Max. Anzahl Resultate (default: 50)"},
            },
            "required": ["doc_type_label"],
        },
    },
    {
        "type": "function",
        "name": "get_law_status_and_validity",
        "description": "Prüft ob ein Gesetz in Kraft ist, wann es in Kraft trat und wann es ggf. aufgehoben wurde. Nützlich um veraltete Gesetze auszufiltern.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
]


# ═══════════════════════════════════════════
# DISPATCHER
# ═══════════════════════════════════════════

_TOOL_DISPATCHER = {
    "search_law": lambda **kw: search_law(kw["query_text"], kw.get("limit", 10)),
    "get_law_metadata": lambda **kw: get_law_metadata(kw["eli_uri"]),
    "get_related_laws": lambda **kw: get_related_laws(kw["eli_uri"]),
    "get_law_versions": lambda **kw: get_law_versions(kw["eli_uri"]),
    "find_laws_by_type": lambda **kw: find_laws_by_type(kw["doc_type_label"], kw.get("limit", 50)),
    "get_law_status_and_validity": lambda **kw: get_law_status_and_validity(kw["eli_uri"]),
}


def execute_tool(name: str, arguments: dict) -> str:
    """Führt ein Macro-Finder Tool aus und gibt das Ergebnis als JSON-String zurück."""
    fn = _TOOL_DISPATCHER.get(name)
    if not fn:
        return json.dumps({"error": f"Unknown tool: {name}"})
    try:
        result = fn(**arguments)
    except Exception as e:
        return json.dumps({"error": f"Tool '{name}' fehlgeschlagen: {str(e)}"})
    return json.dumps(result, ensure_ascii=False, default=str)
