"""
CRISP-DM Phase 2: Data Understanding
01 Data Overview – JOLux Triple Explorer
=========================================
Exploriert die JOLux-Ontologie für ein gegebenes Gesetz:
Alle ein- und ausgehenden JOLux-Prädikate werden aufgelistet.

Zweck: Erste Orientierung – welche RDF-Triples existieren?

Beispiel-Gesetz: Energiegesetz (SR 730.0)
  ELI: https://fedlex.data.admin.ch/eli/cc/2017/762

Aufruf:
    python data_understanding/jolux/01_data_overview/_explore_triples.py
"""

import requests
import json

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"


def explore_legal_work(eli_uri):
    """Listet alle JOLux-Triples eines Gesetzes auf (ein- und ausgehend)."""
    print(f"\nPinge Fedlex SPARQL Endpoint fuer: {eli_uri} ...\n")

    query = f"""
    SELECT ?subject ?predicate ?object
    WHERE {{
      {{
        <{eli_uri}> ?predicate ?object .
        BIND(<{eli_uri}> AS ?subject)
      }}
      UNION
      {{
        ?subject ?predicate <{eli_uri}> .
        BIND(<{eli_uri}> AS ?object)
      }}
      FILTER(CONTAINS(STR(?predicate), "jolux"))
    }}
    """

    headers = {
        "Accept": "application/sparql-results+json",
        "Content-Type": "application/x-www-form-urlencoded"
    }

    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)

    if response.status_code == 200:
        data = response.json()
        print("=== GEFUNDENE JOLUX DATEN ===")
        print(f"{'KNOTEN / WERT':<60} | KANTE (PRAEDIKAT)")
        print("-" * 100)

        for row in data["results"]["bindings"]:
            subj = row["subject"]["value"]
            pred = row["predicate"]["value"]
            obj = row["object"]["value"]

            pred_short = "jolux:" + (pred.split("#")[-1] if "#" in pred else pred.split("/")[-1])

            if subj == eli_uri:
                print(f"[Ausgehend] {obj:<49} | {pred_short}")
            else:
                print(f"[Eingehend] {subj:<49} | {pred_short}")

        print("-" * 100 + "\n")
    else:
        print(f"Fehler: {response.status_code} - {response.text}")


if __name__ == "__main__":
    ENG_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
    explore_legal_work(ENG_ELI)
