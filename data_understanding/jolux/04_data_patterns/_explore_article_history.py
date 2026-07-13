"""
CRISP-DM Phase 2: Data Understanding
04 Data Patterns – Aenderungshistorie (Article History)
========================================================
Untersucht die Impact-Historie eines einzelnen Artikels:
  - Welche Erlasse haben den Artikel geaendert?
  - Wann traten die Aenderungen in Kraft?
  - Welche Art von Aenderung (Einfuegung, Aenderung, Aufhebung)?

Zweck: Versteht das LegalResourceImpact-Modell als Grundlage fuer
       zeitliche Artikel-Versionierung.

Beispiel: Artikel 19 des Energiegesetzes (SR 730.0)

Aufruf:
    python data_understanding/jolux/04_data_patterns/_explore_article_history.py
"""

import requests
from collections import defaultdict

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

# Artikel 19 des Energiegesetzes
ART_URI = "https://fedlex.data.admin.ch/eli/cc/2017/762/art_19"


def clean_uri(uri):
    """Macht URIs lesbarer."""
    if "data.legilux.public.lu/resource/ontology/jolux#" in uri:
        return "jolux:" + uri.split("#")[-1]
    if "fedlex.data.admin.ch/vocabulary/" in uri:
        return "vocab:" + uri.split("vocabulary/")[-1]
    if "fedlex.data.admin.ch/eli/" in uri:
        return "eli:" + uri.split("eli/")[-1]
    return uri


def explore_article_history(art_uri):
    """Zeigt alle historischen Aenderungen (Impacts) an einem Artikel."""
    print(f"\nMIKROSKOP AUF ARTIKEL: {art_uri}\n")
    print("Suche nach juristischen 'Operationen' (Impacts) an diesem Artikel...\n")

    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

    SELECT DISTINCT ?impact ?sourceAct ?date ?impactTypeLabel ?sourceTitle WHERE {{
      ?impact a jolux:LegalResourceImpact ;
              jolux:impactToLegalResource <{art_uri}> ;
              jolux:impactFromLegalResource/jolux:legalResourceSubdivisionIsPartOf ?sourceAct .

      OPTIONAL {{ ?impact jolux:legalResourceImpactHasDateEntryInForce ?date . }}

      OPTIONAL {{
        ?impact jolux:legalResourceImpactHasType ?impactTypeUri .
        ?impactTypeUri skos:prefLabel ?impactTypeLabel .
        FILTER(LANG(?impactTypeLabel) = "de")
      }}

      OPTIONAL {{
        ?sourceAct jolux:isRealizedBy ?expr .
        ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
              jolux:title ?sourceTitle .
      }}
    }}
    ORDER BY DESC(?date)
    """

    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)

    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])

        if not bindings:
            print("Keine Impacts fuer diesen Artikel gefunden.")
        else:
            print(f"JOLux kennt {len(bindings)} historische Aenderungs-Ereignisse:")

            for i, b in enumerate(bindings):
                date = b.get("date", {}).get("value", "[Kein Datum]")
                impact_type = b.get("impactTypeLabel", {}).get("value", "[Unbekannte Operation]")
                source_act = clean_uri(b.get("sourceAct", {}).get("value"))
                source_title = b.get("sourceTitle", {}).get("value", "[Kein Titel gefunden]")

                print(f"\n--- Aenderung {i+1} ---")
                print(f"Datum der Aenderung : {date}")
                print(f"Art der Aenderung   : {impact_type}")
                print(f"Verursacht durch    : {source_act}")
                print(f"Titel des Erlasses  : {source_title}")

    else:
        print(f"Fehler bei SPARQL: {response.status_code}")


if __name__ == "__main__":
    explore_article_history(ART_URI)
