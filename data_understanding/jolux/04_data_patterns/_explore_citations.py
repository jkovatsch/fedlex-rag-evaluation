"""
CRISP-DM Phase 2: Data Understanding
04 Data Patterns – Zitationen (Citations)
==========================================
Exploriert formale Querverweise (Citations) in JOLux:
  - Welche Gesetze verweisen auf das Energiegesetz?
  - Auf welcher Ebene (Gesetz, Artikel) wird zitiert?
  - Gibt es beschreibende Texte zu den Verweisen?

Zweck: Versteht das Citation-Modell als Grundlage fuer Graph-Traversierung.

Aufruf:
    python data_understanding/jolux/04_data_patterns/_explore_citations.py
"""

import requests

BASE_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"


def explore_citations(eli_uri):
    """Sucht bidirektionale Citations fuer ein Gesetz."""
    print(f"\nSuche nach Verweisen (Citations) fuer {eli_uri}...\n")

    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>

    SELECT DISTINCT ?citation ?fromNode ?toNode ?fromDesc ?toDesc WHERE {{
      ?citation a jolux:Citation ;
                jolux:citationFromLegalResource ?fromNode ;
                jolux:citationToLegalResource ?toNode .

      OPTIONAL {{ ?citation jolux:descriptionFrom ?fromDesc . FILTER(LANG(?fromDesc) = "de") }}
      OPTIONAL {{ ?citation jolux:descriptionTo ?toDesc . FILTER(LANG(?toDesc) = "de") }}

      FILTER (
        CONTAINS(STR(?fromNode), "{eli_uri}") ||
        CONTAINS(STR(?toNode), "{eli_uri}")
      )
    }}
    LIMIT 20
    """

    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)

    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])

        if not bindings:
            print("Keine Citations in JOLux gefunden.")
        else:
            print(f"JOLux hat {len(bindings)} (oder mehr) Citations gefunden:")

            for i, b in enumerate(bindings):
                from_node = b.get("fromNode", {}).get("value")
                to_node = b.get("toNode", {}).get("value")
                from_desc = b.get("fromDesc", {}).get("value", "[Keine Beschreibung]")

                print(f"\n--- Zitat {i+1} ---")
                print(f"VON : {from_node}")
                print(f"ZU  : {to_node}")
                print(f"Text: \"{from_desc}\"")

                if "art_" in from_node or "art_" in to_node:
                    print("  HINWEIS: Hier wird auf Artikel-Ebene zitiert!")
    else:
        print(f"Fehler bei SPARQL: {response.status_code}")


if __name__ == "__main__":
    explore_citations(BASE_ELI)
