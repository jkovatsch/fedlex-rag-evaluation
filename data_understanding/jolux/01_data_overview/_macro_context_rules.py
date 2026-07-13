"""
CRISP-DM Phase 2: Data Understanding
01 Data Overview – Makro-Kontext Regeln
========================================
Extrahiert die entscheidenden Makro-Metadaten aus JOLux:
SR-Nummer, Titel, BasicAct-URI und den Download-Link zur aktuellsten
AKN-XML-Fassung.

Regelwerk:
  1. JOLux ist die alleinige Ground Truth (Master) für Metadaten eines Gesetzes.
  2. Ein Gesetz wird als URI der Systematischen Sammlung (cc) abstrahiert
     (ConsolidationAbstract).
  3. Wir benötigen die SR-Nummer (Taxonomie), den Ursprungserlass (BasicAct) und
     den wahren Download-Link zum Akoma Ntoso XML der aktuellsten Fassung.

Aufruf:
    python data_understanding/jolux/01_data_overview/_macro_context_rules.py
"""

import requests

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"


def extract_macro_context(eli_uri):
    """
    Extrahiert die entscheidenden Makro-Metadaten aus JOLux.
    Traversiert die FRBR-Kette: ConsolidationAbstract → Consolidation
    → Expression → Manifestation → Exemplification (XML-URL).
    """

    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

    SELECT DISTINCT ?srNumber ?shortTitle ?basicActUri ?xmlUrl WHERE {{

      # 1. Metadaten des abstrakten Gesetzes
      OPTIONAL {{ <{eli_uri}> jolux:historicalLegalId ?srNumber . }}
      OPTIONAL {{ <{eli_uri}> jolux:basicAct ?basicActUri . }}

      # Den Titel der deutschen Ursprungsfassung holen
      OPTIONAL {{
        <{eli_uri}> jolux:isRealizedBy ?expr .
        ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
              jolux:title ?shortTitle .
      }}

      # 2. Aktuellste zeitliche Fassung suchen, um die XML-Datei zu finden
      OPTIONAL {{
        ?consolidation jolux:isMemberOf <{eli_uri}> ;
                       jolux:dateApplicability ?date ;
                       jolux:isRealizedBy ?consExpr .
        ?consExpr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
                  jolux:isEmbodiedBy ?manifestation .
        ?manifestation jolux:isExemplifiedBy ?xmlUrl .
        FILTER(CONTAINS(STR(?xmlUrl), "xml"))
      }}
    }}
    ORDER BY DESC(?date)
    LIMIT 1
    """

    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)

    macro_data = {
        "id": eli_uri,
        "type": "LegalWork",
        "sr_number": None,
        "title": None,
        "basic_act": None,
        "xml_download_url": None,
        "is_stub": False
    }

    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])
        if bindings:
            b = bindings[0]
            macro_data["sr_number"] = b.get("srNumber", {}).get("value")
            macro_data["title"] = b.get("shortTitle", {}).get("value")
            macro_data["basic_act"] = b.get("basicActUri", {}).get("value")
            macro_data["xml_download_url"] = b.get("xmlUrl", {}).get("value")

    return macro_data


if __name__ == "__main__":
    ENG_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
    result = extract_macro_context(ENG_ELI)

    print("=== CRISP-DM: JOLUX MACRO CONTEXT EXTRACTED ===")
    for k, v in result.items():
        print(f"{k}: {v}")
