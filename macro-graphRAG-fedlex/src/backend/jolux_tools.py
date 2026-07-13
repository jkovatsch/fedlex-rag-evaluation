"""
JOLux Tools – Stateless SPARQL-basierte Funktionen
====================================================
Jede Funktion macht einen API-Call gegen die Fedlex SPARQL-API
und gibt strukturierte Python-Dicts zurück.

Kein State, keine Datenbank, keine Seiteneffekte.
"""

import re
import requests
from typing import Optional

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"


def _sparql(query: str, timeout: int = 30) -> list[dict]:
    """Führt eine SPARQL-Query gegen Fedlex aus und gibt die Bindings zurück."""
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "ansV/1.0"}
    res = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers, timeout=timeout)
    res.raise_for_status()
    return res.json().get("results", {}).get("bindings", [])


def _val(binding: dict, key: str, default: str = "") -> str:
    """Extrahiert einen Wert aus einem SPARQL-Binding."""
    return binding.get(key, {}).get("value", default)


# ==========================================
# TOOL 1: Gesetz-Metadaten (FRBR Makro)
# ==========================================

def get_law_metadata(eli_uri: str) -> dict:
    """
    Holt die Kern-Metadaten eines Gesetzes: SR-Nummer, Titel, BasicAct, XML-URL,
    alle Datumswerte, Status, Rechtsgebiet, Dokumenttyp, Verantwortlichkeit.
    
    Args:
        eli_uri: Die ELI-URI des Gesetzes (z.B. https://fedlex.data.admin.ch/eli/cc/2017/762)
    
    Returns:
        Dict mit allen verfügbaren Metadaten (oder None wenn nicht gefunden)
    """
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT ?sr_num ?title ?basicAct ?url
           ?dateEntry ?dateDoc ?dateAppl ?dateEndAppl ?dateNoLonger ?pubDate
           ?inForceLabel ?taxonomyLabel ?typeLabel ?histTypeLabel
           ?genreLabel ?responsibleLabel ?familyLabel
    WHERE {{
      {{ ?consolidation jolux:isMemberOf <{eli_uri}> ; jolux:isRealizedBy ?expr . }} 
      UNION {{ <{eli_uri}> jolux:isRealizedBy ?expr . }}
      OPTIONAL {{ <{eli_uri}> jolux:historicalLegalId ?sr_num . }}
      OPTIONAL {{ <{eli_uri}> jolux:basicAct ?basicAct . }}
      OPTIONAL {{ <{eli_uri}> jolux:dateEntryInForce ?dateEntry . }}
      OPTIONAL {{ <{eli_uri}> jolux:dateDocument ?dateDoc . }}
      OPTIONAL {{ <{eli_uri}> jolux:dateApplicability ?dateAppl . }}
      OPTIONAL {{ <{eli_uri}> jolux:dateEndApplicability ?dateEndAppl . }}
      OPTIONAL {{ <{eli_uri}> jolux:dateNoLongerInForce ?dateNoLonger . }}
      OPTIONAL {{ <{eli_uri}> jolux:publicationDate ?pubDate . }}
      OPTIONAL {{ <{eli_uri}> jolux:inForceStatus/skos:prefLabel ?inForceLabel . FILTER(LANG(?inForceLabel)="de") }}
      OPTIONAL {{ <{eli_uri}> jolux:classifiedByTaxonomyEntry/skos:prefLabel ?taxonomyLabel . FILTER(LANG(?taxonomyLabel)="de") }}
      OPTIONAL {{ <{eli_uri}> jolux:typeDocument/skos:prefLabel ?typeLabel . FILTER(LANG(?typeLabel)="de") }}
      OPTIONAL {{ <{eli_uri}> jolux:historicalTypeDocument/skos:prefLabel ?histTypeLabel . FILTER(LANG(?histTypeLabel)="de") }}
      OPTIONAL {{ <{eli_uri}> jolux:legalResourceGenre/skos:prefLabel ?genreLabel . FILTER(LANG(?genreLabel)="de") }}
      OPTIONAL {{ <{eli_uri}> jolux:responsibilityOf/skos:prefLabel ?responsibleLabel . FILTER(LANG(?responsibleLabel)="de") }}
      OPTIONAL {{ <{eli_uri}> jolux:legalResourceFamilyType/skos:prefLabel ?familyLabel . FILTER(LANG(?familyLabel)="de") }}
      ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
            jolux:title ?title ;
            jolux:isEmbodiedBy ?man .
      ?man jolux:isExemplifiedBy ?url .
      FILTER(CONTAINS(STR(?url), "xml"))
    }} LIMIT 1
    """
    results = _sparql(query)
    if not results:
        return None
    b = results[0]
    return {
        "eli": eli_uri,
        "sr_number": _val(b, "sr_num"),
        "title": _val(b, "title", "Unbekannt"),
        "basic_act": _val(b, "basicAct"),
        "xml_url": _val(b, "url"),
        "date_entry_in_force": _val(b, "dateEntry"),
        "date_document": _val(b, "dateDoc"),
        "date_applicability": _val(b, "dateAppl"),
        "date_end_applicability": _val(b, "dateEndAppl"),
        "date_no_longer_in_force": _val(b, "dateNoLonger"),
        "publication_date": _val(b, "pubDate"),
        "in_force_status": _val(b, "inForceLabel"),
        "taxonomy": _val(b, "taxonomyLabel"),
        "type_document": _val(b, "typeLabel"),
        "historical_type_document": _val(b, "histTypeLabel"),
        "genre": _val(b, "genreLabel"),
        "responsible": _val(b, "responsibleLabel"),
        "family_type": _val(b, "familyLabel"),
    }


# ==========================================
# TOOL 2: Änderungshistorie (Impacts)
# ==========================================

def get_impacts(eli_uri: str) -> list[dict]:
    """
    Holt alle LegalResourceImpacts für ein Gesetz.
    Wer hat wann welchen Artikel wie geändert? Inkl. Konsolidierung, Kommentar,
    und geplante Impacts.
    
    Args:
        eli_uri: ELI-URI des Ziel-Gesetzes (CC)
    
    Returns:
        Liste von Dicts mit allen Impact-Feldern
    """
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT DISTINCT ?impact ?sourceAct ?targetSub ?date ?typeLabel ?sourceTitle
                    ?consolidatedBy ?comment ?foreseen WHERE {{
      ?targetSub jolux:legalResourceSubdivisionIsPartOf <{eli_uri}> .
      ?impact a jolux:LegalResourceImpact ;
              jolux:impactToLegalResource ?targetSub ;
              jolux:impactFromLegalResource/jolux:legalResourceSubdivisionIsPartOf ?sourceAct .
      OPTIONAL {{ ?impact jolux:legalResourceImpactHasDateEntryInForce ?date . }}
      OPTIONAL {{ 
        ?impact jolux:legalResourceImpactHasType ?typeUri . 
        ?typeUri skos:prefLabel ?typeLabel . 
        FILTER(LANG(?typeLabel) = "de")
      }}
      OPTIONAL {{
        ?sourceAct jolux:isRealizedBy ?expr .
        ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
              jolux:title ?sourceTitle .
      }}
      OPTIONAL {{ ?impact jolux:impactConsolidatedBy ?consolidatedBy . }}
      OPTIONAL {{ ?impact jolux:impactToLegalResourceComment ?comment . }}
      OPTIONAL {{ ?impact jolux:foreseenImpactToLegalResource ?foreseen . }}
    }} ORDER BY DESC(?date)
    """
    return [
        {
            "impact_id": _val(b, "impact"),
            "source_act": _val(b, "sourceAct"),
            "target_subdivision": _val(b, "targetSub"),
            "date": _val(b, "date"),
            "type": _val(b, "typeLabel"),
            "source_title": _val(b, "sourceTitle", "Unbekannt"),
            "consolidated_by": _val(b, "consolidatedBy"),
            "comment": _val(b, "comment"),
            "foreseen": _val(b, "foreseen"),
        }
        for b in _sparql(query)
    ]


# ==========================================
# TOOL 3: Artikel-Historie
# ==========================================

def get_article_history(article_uri: str) -> list[dict]:
    """
    Holt die komplette Änderungshistorie eines einzelnen Artikels.
    
    Args:
        article_uri: URI des Artikels (z.B. .../eli/cc/2017/762/art_14a)
    
    Returns:
        Liste von Dicts mit date, type, source_act, source_title
    """
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT ?date ?typeLabel ?sourceAct ?sourceTitle WHERE {{
      ?impact a jolux:LegalResourceImpact ;
              jolux:impactToLegalResource <{article_uri}> ;
              jolux:impactFromLegalResource/jolux:legalResourceSubdivisionIsPartOf ?sourceAct .
      OPTIONAL {{ ?impact jolux:legalResourceImpactHasDateEntryInForce ?date . }}
      OPTIONAL {{ 
        ?impact jolux:legalResourceImpactHasType ?typeUri .
        ?typeUri skos:prefLabel ?typeLabel .
        FILTER(LANG(?typeLabel) = "de")
      }}
      OPTIONAL {{
        ?sourceAct jolux:isRealizedBy ?expr .
        ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
              jolux:title ?sourceTitle .
      }}
    }} ORDER BY DESC(?date)
    """
    return [
        {
            "date": _val(b, "date"),
            "type": _val(b, "typeLabel"),
            "source_act": _val(b, "sourceAct"),
            "source_title": _val(b, "sourceTitle", "Unbekannt"),
        }
        for b in _sparql(query)
    ]


# ==========================================
# TOOL 4: Formelle Zitationen
# ==========================================

def get_citations(eli_uri: str) -> list[dict]:
    """
    Holt alle formellen Zitationen die ein Gesetz betreffen (ein- und ausgehend).
    
    Args:
        eli_uri: ELI-URI des Gesetzes
    
    Returns:
        Liste von Dicts mit citation_id, from_subdivision, to_subdivision, description
    """
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?citation ?fromSub ?toSub ?descFrom WHERE {{
      ?citation a jolux:Citation ;
                jolux:citationFromLegalResource ?fromSub ;
                jolux:citationToLegalResource ?toSub .
      FILTER(STRSTARTS(STR(?fromSub), "{eli_uri}") || STRSTARTS(STR(?toSub), "{eli_uri}"))
      OPTIONAL {{ ?citation jolux:descriptionFrom ?descFrom . FILTER(LANG(?descFrom) = "de") }}
    }}
    """
    return [
        {
            "citation_id": _val(b, "citation"),
            "from_subdivision": _val(b, "fromSub"),
            "to_subdivision": _val(b, "toSub"),
            "description": _val(b, "descFrom"),
        }
        for b in _sparql(query)
    ]


# ==========================================
# TOOL 5: Subdivisions eines Gesetzes
# ==========================================

def get_subdivisions(eli_uri: str) -> list[dict]:
    """
    Holt die in JOLux erfassten Subdivisions (Artikel, Absätze, etc.) eines Gesetzes.
    Inkl. Subdivision-Typ und direkter Eltern-Beziehung (isPartOf).
    
    ⚠️ WICHTIG: JOLux modelliert nur Artikel, die mindestens einen Impact
    (Änderungserlass) haben. Unveränderte Artikel existieren NICHT in JOLux.
    Für die vollständige Artikelliste: akn_tools.get_document_structure() verwenden.
    
    Args:
        eli_uri: ELI-URI des Gesetzes
    
    Returns:
        Liste von Dicts mit uri, suffix, type, parent (NUR geänderte Artikel!)
    """
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT DISTINCT ?sub ?typeLabel ?parent WHERE {{
      {{ ?sub jolux:legalResourceSubdivisionIsPartOf+ <{eli_uri}> . }}
      UNION {{
        ?consolidation jolux:isMemberOf <{eli_uri}> .
        ?sub jolux:legalResourceSubdivisionIsPartOf+ ?consolidation .
      }}
      OPTIONAL {{
        ?sub a jolux:LegalResourceSubdivision .
        ?sub jolux:legalResourceSubdivisionType/skos:prefLabel ?typeLabel .
        FILTER(LANG(?typeLabel) = "de")
      }}
      OPTIONAL {{ ?sub jolux:isPartOf ?parent . }}
    }}
    """
    results = []
    for b in _sparql(query):
        uri = _val(b, "sub")
        suffix = uri.split("/")[-1] if uri else ""
        results.append({
            "uri": uri,
            "suffix": suffix,
            "type": _val(b, "typeLabel"),
            "parent": _val(b, "parent"),
        })
    return results


# ==========================================
# TOOL 6: Triples Explorer (Debugging)
# ==========================================

def explore_triples(uri: str) -> dict:
    """
    Generischer Explorer: Holt alle JOLux-Triples (ein- und ausgehend) für eine URI.
    Nützlich zum Debugging und Entdecken unbekannter Relationen.
    
    Args:
        uri: Beliebige Fedlex-URI
    
    Returns:
        Dict mit outgoing und incoming Triple-Listen
    """
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?direction ?predicate ?other WHERE {{
      {{ <{uri}> ?predicate ?other . BIND("out" AS ?direction) }}
      UNION
      {{ ?other ?predicate <{uri}> . BIND("in" AS ?direction) }}
      FILTER(CONTAINS(STR(?predicate), "jolux") || CONTAINS(STR(?predicate), "skos"))
    }}
    """
    outgoing = []
    incoming = []
    for b in _sparql(query):
        entry = {"predicate": _val(b, "predicate"), "other": _val(b, "other")}
        if _val(b, "direction") == "out":
            outgoing.append(entry)
        else:
            incoming.append(entry)
    return {"uri": uri, "outgoing": outgoing, "incoming": incoming}


# ==========================================
# TOOL 7: Gesetzessuche (nach Name / Abkürzung / SR-Nummer)
# ==========================================

def search_law(query_text: str, limit: int = 20) -> list[dict]:
    """
    Sucht Gesetze nach Titel, Kurzbezeichnung (EnG, OR, ZGB) oder SR-Nummer.
    Case-insensitive Volltextsuche in den deutschen Titeln und IDs.

    Args:
        query_text: Suchbegriff (z.B. "Energiegesetz", "EnG", "730.0")
        limit: Max. Anzahl Resultate

    Returns:
        Liste von Dicts mit eli, sr_number, title, abbreviation
    """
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


# ==========================================
# TOOL 8: Beziehungsbaum (Relation Tree)
# ==========================================

def _extract_law_eli(uri: str) -> str:
    """Extrahiert die Gesetz-ELI aus einer Subdivision-URI."""
    m = re.match(r'(https://fedlex\.data\.admin\.ch/eli/\w+/\d+/\d+)', uri)
    return m.group(1) if m else ""


def get_relations_tree(eli_uri: str) -> dict | None:
    """
    Baut einen Beziehungsbaum rund um ein Gesetz:
    Dokumenttyp, Grundakt, ändernde Erlasse, zitierte/zitierende Gesetze.

    Args:
        eli_uri: ELI-URI des Gesetzes

    Returns:
        Dict mit law, basic_act, modified_by, cites, cited_by
    """
    # 1) Metadaten + Dokumenttyp + Grundakt-Titel
    meta_q = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT ?sr ?title ?basicAct ?typeLabel ?basicTitle WHERE {{
      OPTIONAL {{ <{eli_uri}> jolux:historicalLegalId ?sr . }}
      OPTIONAL {{
        <{eli_uri}> jolux:isRealizedBy ?expr .
        ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
              jolux:title ?title .
      }}
      OPTIONAL {{ <{eli_uri}> jolux:basicAct ?basicAct . }}
      OPTIONAL {{
        <{eli_uri}> jolux:typeDocument ?type .
        ?type skos:prefLabel ?typeLabel .
        FILTER(LANG(?typeLabel) = "de")
      }}
      OPTIONAL {{
        <{eli_uri}> jolux:basicAct ?ba .
        ?ba jolux:isRealizedBy ?baExpr .
        ?baExpr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
                jolux:title ?basicTitle .
      }}
    }} LIMIT 1
    """
    meta = _sparql(meta_q)
    if not meta:
        return None
    m = meta[0]

    # 2) Ändernde Erlasse (unique source acts)
    mod_q = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT DISTINCT ?sourceAct (SAMPLE(?t) AS ?sourceTitle) (MIN(?d) AS ?date) WHERE {{
      ?sub jolux:legalResourceSubdivisionIsPartOf <{eli_uri}> .
      ?impact a jolux:LegalResourceImpact ;
              jolux:impactToLegalResource ?sub ;
              jolux:impactFromLegalResource/jolux:legalResourceSubdivisionIsPartOf ?sourceAct .
      OPTIONAL {{ ?impact jolux:legalResourceImpactHasDateEntryInForce ?d . }}
      OPTIONAL {{
        ?sourceAct jolux:isRealizedBy ?expr .
        ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
              jolux:title ?t .
      }}
    }} GROUP BY ?sourceAct ORDER BY ?date
    """
    modifiers = _sparql(mod_q)

    # 3) Zitationen – mit indexierten Graph-Patterns statt CONTAINS
    cites_set, cited_by_set = set(), set()
    try:
        # 3a) Ausgehend: dieses Gesetz verweist auf andere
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

        # 3b) Eingehend: andere Gesetze verweisen auf dieses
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
        pass  # Zitationen sind optional – bei Timeout einfach leer lassen

    # 4) Titel + SR für alle verwandten CC-Gesetze in einem Batch auflösen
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
        "law": {
            "eli": eli_uri,
            "title": _val(m, "title", "Unbekannt"),
            "sr_number": _val(m, "sr"),
            "type": _val(m, "typeLabel"),
        },
        "basic_act": {
            "eli": _val(m, "basicAct"),
            "title": _val(m, "basicTitle", ""),
        } if _val(m, "basicAct") else None,
        "modified_by": [
            {
                "eli": _val(b, "sourceAct"),
                "title": _val(b, "sourceTitle", "Unbekannt"),
                "date": _val(b, "date"),
            }
            for b in modifiers
        ],
        "cites": _build_related(cites_set),
        "cited_by": _build_related(cited_by_set),
        "drafts": _tree_drafts(eli_uri),
        "consultations": _tree_consultations(eli_uri),
        "oc_details": _tree_oc(eli_uri),
        "treaty": _tree_treaty(eli_uri),
        "context": _tree_context(eli_uri),
    }


def _tree_context(eli_uri: str) -> dict:
    """Kontextuelle Einordnung: Sammlung, Normenhierarchie, Taxonomie-Pfad,
    übergeordnete / untergeordnete / verwandte Erlasse."""

    # --- Sammlung aus der ELI-URI ableiten ---
    collection = "cc"
    if "/eli/oc/" in eli_uri:
        collection = "oc"
    elif "/eli/fga/" in eli_uri:
        collection = "fga"
    elif "/eli/treaty/" in eli_uri:
        collection = "treaty"

    # --- Taxonomie-Eintrag + Dokumenttyp + Typ-Kategorie ---
    meta_q = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT ?taxEntry ?typeLabel ?typeCatLabel WHERE {{
      OPTIONAL {{ <{eli_uri}> jolux:classifiedByTaxonomyEntry ?taxEntry . }}
      OPTIONAL {{ <{eli_uri}> jolux:typeDocument/skos:prefLabel ?typeLabel . FILTER(LANG(?typeLabel)="de") }}
      OPTIONAL {{ <{eli_uri}> jolux:typeDocument/skos:broader/skos:prefLabel ?typeCatLabel . FILTER(LANG(?typeCatLabel)="de") }}
    }} LIMIT 1
    """
    meta = _sparql(meta_q)
    tax_entry = _val(meta[0], "taxEntry") if meta else ""
    type_document = _val(meta[0], "typeLabel") if meta else ""
    type_category = _val(meta[0], "typeCatLabel") if meta else ""

    # --- Taxonomie-Pfad (Vorfahren) ---
    taxonomy_path = []
    if tax_entry:
        path_q = f"""
        PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
        SELECT ?entry ?label ?notation WHERE {{
          <{tax_entry}> skos:broaderTransitive ?entry .
          OPTIONAL {{ ?entry skos:prefLabel ?label . FILTER(LANG(?label)="de") }}
          OPTIONAL {{ ?entry skos:notation ?notation . }}
        }}
        """
        entries = _sparql(path_q)
        taxonomy_path = sorted(
            [{"notation": _val(b, "notation"), "label": _val(b, "label")} for b in entries],
            key=lambda x: x["notation"],
        )

    # --- Untergeordnete Erlasse (narrower) ---
    child_laws = []
    if tax_entry:
        child_q = f"""
        PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
        PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
        SELECT DISTINCT ?notation ?label ?ccUri ?typeLabel WHERE {{
          <{tax_entry}> skos:narrower ?entry .
          ?entry skos:notation ?notation .
          OPTIONAL {{ ?entry skos:prefLabel ?label . FILTER(LANG(?label)="de") }}
          OPTIONAL {{
            ?ccUri jolux:classifiedByTaxonomyEntry ?entry .
            FILTER(CONTAINS(STR(?ccUri), "/eli/cc/"))
            OPTIONAL {{ ?ccUri jolux:typeDocument/skos:prefLabel ?typeLabel . FILTER(LANG(?typeLabel)="de") }}
          }}
        }} ORDER BY ?notation LIMIT 30
        """
        seen = set()
        for b in _sparql(child_q):
            n = _val(b, "notation")
            if n in seen:
                continue
            seen.add(n)
            child_laws.append({
                "eli": _val(b, "ccUri"),
                "sr_number": n,
                "title": _val(b, "label"),
                "type": _val(b, "typeLabel"),
            })

    # --- Verwandte Erlasse (Geschwister: selber Eltern-Taxonomie-Eintrag) ---
    sibling_laws = []
    if tax_entry:
        sib_q = f"""
        PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
        PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
        SELECT DISTINCT ?notation ?label ?ccUri ?typeLabel WHERE {{
          <{tax_entry}> skos:broader ?parent .
          ?parent skos:narrower ?entry .
          FILTER(?entry != <{tax_entry}>)
          ?entry skos:notation ?notation .
          OPTIONAL {{ ?entry skos:prefLabel ?label . FILTER(LANG(?label)="de") }}
          OPTIONAL {{
            ?ccUri jolux:classifiedByTaxonomyEntry ?entry .
            FILTER(CONTAINS(STR(?ccUri), "/eli/cc/"))
            OPTIONAL {{ ?ccUri jolux:typeDocument/skos:prefLabel ?typeLabel . FILTER(LANG(?typeLabel)="de") }}
          }}
        }} ORDER BY ?notation LIMIT 30
        """
        seen = set()
        for b in _sparql(sib_q):
            n = _val(b, "notation")
            if n in seen:
                continue
            seen.add(n)
            sibling_laws.append({
                "eli": _val(b, "ccUri"),
                "sr_number": n,
                "title": _val(b, "label"),
                "type": _val(b, "typeLabel"),
            })

    return {
        "collection": collection,
        "type_document": type_document,
        "type_category": type_category,
        "taxonomy_path": taxonomy_path,
        "child_laws": child_laws,
        "sibling_laws": sibling_laws,
    }


def _tree_drafts(eli_uri: str) -> list[dict]:
    """Kompakte Entwurfs-Infos für den Beziehungsbaum."""
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT DISTINCT ?draft ?draftId ?parlId ?processLabel WHERE {{
      {{
        ?draft a jolux:Draft ;
               jolux:hasResultingLegalResource <{eli_uri}> .
      }} UNION {{
        <{eli_uri}> jolux:basicAct ?ba .
        ?draft a jolux:Draft ;
               jolux:hasResultingLegalResource ?ba .
      }}
      OPTIONAL {{ ?draft jolux:draftId ?draftId . }}
      OPTIONAL {{ ?draft jolux:parliamentDraftId ?parlId . }}
      OPTIONAL {{ ?draft jolux:processType/skos:prefLabel ?processLabel . FILTER(LANG(?processLabel)="de") }}
    }} LIMIT 20
    """
    seen = set()
    results = []
    for b in _sparql(query):
        uri = _val(b, "draft")
        if uri in seen:
            continue
        seen.add(uri)
        results.append({
            "uri": uri,
            "draft_id": _val(b, "draftId"),
            "parliament_id": _val(b, "parlId"),
            "process_type": _val(b, "processLabel"),
        })
    return results


def _tree_consultations(eli_uri: str) -> list[dict]:
    """Kompakte Vernehmlassungs-Infos für den Beziehungsbaum."""
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT DISTINCT ?consultation ?statusLabel ?startDate ?endDate ?institutionLabel WHERE {{
      {{
        ?consultation a jolux:Consultation ;
                      jolux:hasResultingLegalResource <{eli_uri}> .
      }} UNION {{
        <{eli_uri}> jolux:basicAct ?ba .
        ?consultation a jolux:Consultation ;
                      jolux:hasResultingLegalResource ?ba .
      }}
      OPTIONAL {{ ?consultation jolux:consultationStatus/skos:prefLabel ?statusLabel . FILTER(LANG(?statusLabel)="de") }}
      OPTIONAL {{ ?consultation jolux:eventStartDate ?startDate . }}
      OPTIONAL {{ ?consultation jolux:eventEndDate ?endDate . }}
      OPTIONAL {{ ?consultation jolux:institutionInChargeOfTheEvent/skos:prefLabel ?institutionLabel . FILTER(LANG(?institutionLabel)="de") }}
    }} LIMIT 20
    """
    seen = set()
    results = []
    for b in _sparql(query):
        uri = _val(b, "consultation")
        if uri in seen:
            continue
        seen.add(uri)
        results.append({
            "uri": uri,
            "status": _val(b, "statusLabel"),
            "start_date": _val(b, "startDate"),
            "end_date": _val(b, "endDate"),
            "institution": _val(b, "institutionLabel"),
        })
    return results


def _tree_oc(eli_uri: str) -> dict | None:
    """Kompakte OC/AS-Info für den Beziehungsbaum."""
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT ?act ?pubDate ?seqYear ?familyLabel WHERE {{
      {{
        BIND(<{eli_uri}> AS ?act) ?act a jolux:Act .
      }} UNION {{
        <{eli_uri}> jolux:basicAct ?act . ?act a jolux:Act .
      }}
      OPTIONAL {{ ?act jolux:publicationDate ?pubDate . }}
      OPTIONAL {{ ?act jolux:sequenceInTheYearOfPublication ?seqYear . }}
      OPTIONAL {{ ?act jolux:legalResourceFamilyType/skos:prefLabel ?familyLabel . FILTER(LANG(?familyLabel)="de") }}
    }} LIMIT 1
    """
    results = _sparql(query)
    if not results:
        return None
    b = results[0]
    return {
        "act": _val(b, "act"),
        "publication_date": _val(b, "pubDate"),
        "sequence_in_year": _val(b, "seqYear"),
        "family_type": _val(b, "familyLabel"),
    }


def _tree_treaty(eli_uri: str) -> dict | None:
    """Kompakte Treaty-Info für den Beziehungsbaum.
    Kette: CC → basicAct → OC act ← approbationAct ← TreatyProcess → TreatyDocument.
    approbationAct ist eine Property auf dem TreatyProcess selbst."""
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT ?titleTreaty ?sigDate ?bilateral ?typeLabel ?countryLabel WHERE {{
      <{eli_uri}> jolux:basicAct ?ba .
      ?process jolux:approbationAct ?ba ;
               jolux:treatyProcessHasResultingTreatyDocument ?doc .
      OPTIONAL {{ ?process jolux:titleTreaty ?titleTreaty . FILTER(LANG(?titleTreaty)="de") }}
      OPTIONAL {{ ?process jolux:treatySignatureDate ?sigDate . }}
      OPTIONAL {{ ?process jolux:bilateral ?bilateral . }}
      OPTIONAL {{ ?process jolux:treatyType/skos:prefLabel ?typeLabel . FILTER(LANG(?typeLabel)="de") }}
      OPTIONAL {{ ?process jolux:treatyPartyCountry/skos:prefLabel ?countryLabel . FILTER(LANG(?countryLabel)="de") }}
    }} LIMIT 1
    """
    results = _sparql(query)
    if not results:
        return None
    b = results[0]
    if not _val(b, "titleTreaty") and not _val(b, "sigDate"):
        return None
    return {
        "title": _val(b, "titleTreaty"),
        "signature_date": _val(b, "sigDate"),
        "bilateral": _val(b, "bilateral"),
        "type": _val(b, "typeLabel"),
        "party_country": _val(b, "countryLabel"),
    }


# ==========================================
# TOOL 9: Vernehmlassungen (Consultations)
# ==========================================

def get_consultations(eli_uri: str) -> list[dict]:
    """
    Holt Vernehmlassungsinformationen zu einem Gesetz.
    Vernehmlassungen durchlaufen Phasen und haben Aufgaben, Stellungnahmen und Ergebnisse.

    Args:
        eli_uri: ELI-URI des Gesetzes (oder des Grundakts)

    Returns:
        Liste von Dicts mit Vernehmlassungs-Details
    """
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT DISTINCT ?consultation ?statusLabel ?startDate ?endDate
                    ?taskUri ?phaseUri ?prepUri
                    ?institutionLabel ?institutionL2Label
                    ?opinionOf ?opinionDraft ?opinionDoc
                    ?positionPub ?resultPub WHERE {{
      {{
        ?consultation a jolux:Consultation ;
                      jolux:hasResultingLegalResource <{eli_uri}> .
      }} UNION {{
        <{eli_uri}> jolux:basicAct ?ba .
        ?consultation a jolux:Consultation ;
                      jolux:hasResultingLegalResource ?ba .
      }}
      OPTIONAL {{ ?consultation jolux:consultationStatus/skos:prefLabel ?statusLabel . FILTER(LANG(?statusLabel)="de") }}
      OPTIONAL {{ ?consultation jolux:eventStartDate ?startDate . }}
      OPTIONAL {{ ?consultation jolux:eventEndDate ?endDate . }}
      OPTIONAL {{ ?consultation jolux:hasSubTask ?taskUri . ?taskUri a jolux:ConsultationTask . }}
      OPTIONAL {{
        ?phaseUri a jolux:ConsultationPhase .
        ?phaseUri jolux:isPartOf ?consultation .
      }}
      OPTIONAL {{
        ?prepUri a jolux:ConsultationPreparation .
        ?prepUri jolux:isPartOf ?consultation .
      }}
      OPTIONAL {{ ?consultation jolux:institutionInChargeOfTheEvent/skos:prefLabel ?institutionLabel . FILTER(LANG(?institutionLabel)="de") }}
      OPTIONAL {{ ?consultation jolux:institutionInChargeOfTheEventLevel2/skos:prefLabel ?institutionL2Label . FILTER(LANG(?institutionL2Label)="de") }}
      OPTIONAL {{
        ?opinion jolux:isOpinionOf ?consultation .
        BIND(?opinion AS ?opinionOf)
      }}
      OPTIONAL {{ ?opinion jolux:opinionIsAboutDraftDocument ?opinionDraft . }}
      OPTIONAL {{ ?opinion jolux:opinionHasDraftRelatedDocument ?opinionDoc . }}
      OPTIONAL {{
        ?posPub a jolux:PositionStatementPublication .
        ?posPub jolux:isPartOf ?consultation .
        BIND(?posPub AS ?positionPub)
      }}
      OPTIONAL {{
        ?resPub a jolux:ResultOfAConsultationPublication .
        ?resPub jolux:isPartOf ?consultation .
        BIND(?resPub AS ?resultPub)
      }}
    }} LIMIT 100
    """
    return [
        {
            "consultation": _val(b, "consultation"),
            "status": _val(b, "statusLabel"),
            "start_date": _val(b, "startDate"),
            "end_date": _val(b, "endDate"),
            "task": _val(b, "taskUri"),
            "phase": _val(b, "phaseUri"),
            "preparation": _val(b, "prepUri"),
            "institution": _val(b, "institutionLabel"),
            "institution_l2": _val(b, "institutionL2Label"),
            "opinion_of": _val(b, "opinionOf"),
            "opinion_draft": _val(b, "opinionDraft"),
            "opinion_doc": _val(b, "opinionDoc"),
            "position_publication": _val(b, "positionPub"),
            "result_publication": _val(b, "resultPub"),
        }
        for b in _sparql(query)
    ]


# ==========================================
# TOOL 10: Entwürfe (Drafts)
# ==========================================

def get_drafts(eli_uri: str) -> list[dict]:
    """
    Holt parlamentarische Entwürfe (Drafts) und legislative Aufgaben zu einem Gesetz.

    Args:
        eli_uri: ELI-URI des Gesetzes

    Returns:
        Liste von Dicts mit Draft-Details
    """
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT DISTINCT ?draft ?draftId ?parlId ?taskUri ?subTaskUri
                    ?processLabel ?resultLR ?infoSource WHERE {{
      {{
        ?draft a jolux:Draft ;
               jolux:hasResultingLegalResource <{eli_uri}> .
      }} UNION {{
        <{eli_uri}> jolux:basicAct ?ba .
        ?draft a jolux:Draft ;
               jolux:hasResultingLegalResource ?ba .
      }}
      OPTIONAL {{ ?draft jolux:draftId ?draftId . }}
      OPTIONAL {{ ?draft jolux:parliamentDraftId ?parlId . }}
      OPTIONAL {{ ?draft jolux:draftHasLegislativeTask ?taskUri . }}
      OPTIONAL {{ ?draft jolux:hasSubTask ?subTaskUri . }}
      OPTIONAL {{ ?draft jolux:processType/skos:prefLabel ?processLabel . FILTER(LANG(?processLabel)="de") }}
      OPTIONAL {{ ?draft jolux:hasResultingLegalResource ?resultLR . }}
      OPTIONAL {{ ?draft jolux:informationSource ?infoSource . }}
    }} LIMIT 50
    """
    return [
        {
            "draft": _val(b, "draft"),
            "draft_id": _val(b, "draftId"),
            "parliament_draft_id": _val(b, "parlId"),
            "legislative_task": _val(b, "taskUri"),
            "sub_task": _val(b, "subTaskUri"),
            "process_type": _val(b, "processLabel"),
            "resulting_legal_resource": _val(b, "resultLR"),
            "information_source": _val(b, "infoSource"),
        }
        for b in _sparql(query)
    ]


# ==========================================
# TOOL 11: Amtliche Sammlung (OC/AS Details)
# ==========================================

def get_oc_details(eli_uri: str) -> dict | None:
    """
    Holt Details zur Amtlichen Sammlung (Official Compilation) für einen Act.
    Nutzt den basicAct-Link um den AS-Eintrag zu finden.

    Args:
        eli_uri: ELI-URI des Gesetzes (CC) oder direkt eines OC-Acts

    Returns:
        Dict mit OC-Details oder None
    """
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT ?act ?pubDate ?seqYear ?completenessLabel ?formatLabel
           ?familyLabel ?pubProcess WHERE {{
      {{
        BIND(<{eli_uri}> AS ?act)
        ?act a jolux:Act .
      }} UNION {{
        <{eli_uri}> jolux:basicAct ?act .
        ?act a jolux:Act .
      }}
      OPTIONAL {{ ?act jolux:publicationDate ?pubDate . }}
      OPTIONAL {{ ?act jolux:sequenceInTheYearOfPublication ?seqYear . }}
      OPTIONAL {{ ?act jolux:legalResourcePublicationCompleteness/skos:prefLabel ?completenessLabel . FILTER(LANG(?completenessLabel)="de") }}
      OPTIONAL {{ ?act jolux:userFormat/skos:prefLabel ?formatLabel . FILTER(LANG(?formatLabel)="de") }}
      OPTIONAL {{ ?act jolux:legalResourceFamilyType/skos:prefLabel ?familyLabel . FILTER(LANG(?familyLabel)="de") }}
      OPTIONAL {{ ?act jolux:legalResourceWasPublishedByPublicationProcess ?pubProcess . }}
    }} LIMIT 1
    """
    results = _sparql(query)
    if not results:
        return None
    b = results[0]
    return {
        "act": _val(b, "act"),
        "publication_date": _val(b, "pubDate"),
        "sequence_in_year": _val(b, "seqYear"),
        "completeness": _val(b, "completenessLabel"),
        "user_format": _val(b, "formatLabel"),
        "family_type": _val(b, "familyLabel"),
        "publication_process": _val(b, "pubProcess"),
    }


# ==========================================
# TOOL 12: Staatsverträge (Treaties)
# ==========================================

def get_treaty_info(eli_uri: str) -> dict | None:
    """
    Holt Informationen zu Staatsverträgen (Treaties).

    Args:
        eli_uri: ELI-URI eines Treaty-Dokuments oder eines Gesetzes das einen Vertrag betrifft

    Returns:
        Dict mit Treaty-Details oder None
    """
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT ?process ?treatyDoc ?titleTreaty ?sigDate ?sigPlace ?bilateral
           ?typeLabel ?subjectLabel ?countryLabel ?approvalAct
           ?taskUri WHERE {{
      {{
        BIND(<{eli_uri}> AS ?process)
        ?process a jolux:TreatyProcess ;
                 jolux:treatyProcessHasResultingTreatyDocument ?treatyDoc .
      }} UNION {{
        ?process a jolux:TreatyProcess ;
                 jolux:treatyProcessHasResultingTreatyDocument ?treatyDoc .
        FILTER(?treatyDoc = <{eli_uri}>)
      }} UNION {{
        <{eli_uri}> jolux:basicAct ?ba .
        ?process jolux:approbationAct ?ba ;
                 jolux:treatyProcessHasResultingTreatyDocument ?treatyDoc .
      }}
      OPTIONAL {{ ?process jolux:titleTreaty ?titleTreaty . FILTER(LANG(?titleTreaty)="de") }}
      OPTIONAL {{ ?process jolux:treatySignatureDate ?sigDate . }}
      OPTIONAL {{ ?process jolux:treatySignaturePlace ?sigPlace . }}
      OPTIONAL {{ ?process jolux:bilateral ?bilateral . }}
      OPTIONAL {{ ?process jolux:treatyType/skos:prefLabel ?typeLabel . FILTER(LANG(?typeLabel)="de") }}
      OPTIONAL {{ ?process jolux:treatySubject/skos:prefLabel ?subjectLabel . FILTER(LANG(?subjectLabel)="de") }}
      OPTIONAL {{ ?process jolux:treatyPartyCountry/skos:prefLabel ?countryLabel . FILTER(LANG(?countryLabel)="de") }}
      OPTIONAL {{ ?process jolux:approbationAct ?approvalAct . }}
      OPTIONAL {{
        ?process jolux:treatyProcessHasTask ?taskUri .
        ?taskUri a jolux:TaskForTreaty .
      }}
    }} LIMIT 10
    """
    results = _sparql(query)
    if not results:
        return None
    b = results[0]
    return {
        "process": _val(b, "process"),
        "treaty_document": _val(b, "treatyDoc"),
        "title": _val(b, "titleTreaty"),
        "signature_date": _val(b, "sigDate"),
        "signature_place": _val(b, "sigPlace"),
        "bilateral": _val(b, "bilateral"),
        "type": _val(b, "typeLabel"),
        "subject": _val(b, "subjectLabel"),
        "party_country": _val(b, "countryLabel"),
        "approbation_act": _val(b, "approvalAct"),
        "task": _val(b, "taskUri"),
    }
