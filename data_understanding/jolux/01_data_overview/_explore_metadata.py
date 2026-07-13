"""
CRISP-DM Phase 2: Data Understanding
01 Data Overview – JOLux Metadaten Explorer
=============================================
Holt gezielt die Kern-Metadaten eines Gesetzes:
SR-Nummer, deutscher Titel, Abkürzung.

Zweck: Versteht die Expression-Schicht (Sprache → Titel/Abkürzung).

Beispiel-Gesetz: Energiegesetz (SR 730.0)
  ELI: https://fedlex.data.admin.ch/eli/cc/2017/762

Aufruf:
    python data_understanding/jolux/01_data_overview/_explore_metadata.py
"""

import requests

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"


def explore_metadata(eli_uri):
    """Holt SR-Nummer, Titel und Abkürzung via SPARQL."""
    print(f"\nFrage Fedlex SPARQL Endpoint fuer: {eli_uri} ...\n")

    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>

    SELECT ?sr_number ?title ?abbreviation WHERE {{
      OPTIONAL {{ <{eli_uri}> jolux:historicalLegalId ?sr_number . }}

      <{eli_uri}> jolux:isRealizedBy ?expression .
      ?expression jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .

      OPTIONAL {{ ?expression jolux:title ?title . }}
      OPTIONAL {{ ?expression jolux:abbreviation ?abbreviation . }}
    }}
    LIMIT 1
    """

    headers = {
        "Accept": "application/sparql-results+json",
        "Content-Type": "application/x-www-form-urlencoded",
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)

    if response.status_code == 200:
        data = response.json()
        bindings = data.get("results", {}).get("bindings", [])

        if bindings:
            result = bindings[0]
            sr_num = result.get("sr_number", {}).get("value", "Nicht gefunden")
            title = result.get("title", {}).get("value", "Nicht gefunden")
            abbr = result.get("abbreviation", {}).get("value", "Keine Abkürzung")

            print("ERGEBNIS: JOLUX METADATEN GEFUNDEN!")
            print(f"Gesetz URI  : {eli_uri}")
            print(f"SR-Nummer   : {sr_num}")
            print(f"Titel (DE)  : {title}")
            print(f"Abkürzung   : {abbr}")
            print("==========================================\n")
        else:
            print("Query war erfolgreich, aber das Ergebnis ist leer.")
    else:
        print(f"Fehler: {response.status_code} - {response.text}")


if __name__ == "__main__":
    ENG_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
    explore_metadata(ENG_ELI)
