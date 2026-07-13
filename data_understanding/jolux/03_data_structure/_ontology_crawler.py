"""
CRISP-DM Phase 2: Data Understanding
03 Data Structure – Ontologie-Crawler
=======================================
Crawlt die komplette RDF-Umgebung eines Gesetzes:
  1. Ausgehende Kanten (Eigenschaften auf dem Gesetz)
  2. Eingehende Kanten (wer referenziert das Gesetz?)
  3. Anatomie einer Consolidation (zeitliche Fassung)

Zweck: Empirisch erfassen welche Praedikate und Typen in der Praxis
       auf einem CC-Gesetz vorkommen.

Aufruf:
    python data_understanding/jolux/03_data_structure/_ontology_crawler.py
"""

import requests
from collections import defaultdict

BASE_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"


def clean_uri(uri):
    """Macht URIs lesbarer durch Entfernen von langen Prefixen."""
    if "data.legilux.public.lu/resource/ontology/jolux#" in uri:
        return "jolux:" + uri.split("#")[-1]
    if "fedlex.data.admin.ch/vocabulary/" in uri:
        return "vocab:" + uri.split("vocabulary/")[-1]
    if "www.w3.org/1999/02/22-rdf-syntax-ns#" in uri:
        return "rdf:" + uri.split("#")[-1]
    if "www.w3.org/2004/02/skos/core#" in uri:
        return "skos:" + uri.split("#")[-1]
    if "fedlex.data.admin.ch/eli/" in uri:
        return "eli:" + uri.split("eli/")[-1]
    return uri


def execute_query(query):
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    if response.status_code == 200:
        return response.json().get("results", {}).get("bindings", [])
    else:
        print(f"Fehler bei SPARQL: {response.status_code}\n{response.text}")
        return []


def explore_total_ontology(eli_uri):
    print(f"\n{'='*80}")
    print(f"  FEDLEX ONTOLOGIE-CRAWLER: Die Anatomie von {eli_uri}")
    print(f"{'='*80}\n")

    # 1. Ausgehende Kanten
    print("--- 1. AUSGEHENDE KANTEN (Eigenschaften des Gesetzes) ---")
    query_out = f"""
    SELECT ?p ?o (datatype(?o) AS ?dtype) WHERE {{
      <{eli_uri}> ?p ?o .
    }}
    """
    results_out = execute_query(query_out)

    out_map = defaultdict(list)
    for b in results_out:
        p = clean_uri(b['p']['value'])
        o_val = b['o']['value']

        if b['o']['type'] == 'uri':
            out_map[p].append(f"URI: {clean_uri(o_val)}")
        else:
            dtype = clean_uri(b.get('dtype', {}).get('value', 'string'))
            out_map[p].append(f"Wert: '{o_val}' ({dtype})")

    for p, values in sorted(out_map.items()):
        print(f"\n{p}:")
        for v in values[:5]:
            print(f"  -> {v}")
        if len(values) > 5:
            print(f"  -> ... und {len(values)-5} weitere")

    # 2. Eingehende Kanten
    print("\n\n--- 2. EINGEHENDE KANTEN (Wer referenziert das Gesetz?) ---")
    query_in = f"""
    SELECT ?p ?s_type (COUNT(?s) AS ?count) WHERE {{
      ?s ?p <{eli_uri}> .
      OPTIONAL {{ ?s a ?s_type_raw }}
      BIND(COALESCE(?s_type_raw, "Unbekannter Typ") AS ?s_type)
    }}
    GROUP BY ?p ?s_type
    ORDER BY DESC(?count)
    """
    results_in = execute_query(query_in)

    for b in results_in:
        p = clean_uri(b['p']['value'])
        s_type = clean_uri(b['s_type']['value'])
        count = b['count']['value']
        print(f"[{count}x] Knoten vom Typ <{s_type}> zeigen via <{p}> auf das Gesetz.")

    # 3. Anatomie einer Consolidation
    print("\n\n--- 3. DIE ANATOMIE EINER FASSUNG (Consolidation) ---")
    query_consolidation = f"""
    SELECT ?p (COUNT(?o) AS ?count) WHERE {{
      ?consolidation <http://data.legilux.public.lu/resource/ontology/jolux#isMemberOf> <{eli_uri}> .
      ?consolidation ?p ?o .
    }}
    GROUP BY ?p
    ORDER BY DESC(?count)
    """
    results_cons = execute_query(query_consolidation)

    print("Praedikate auf den zeitlichen Fassungen (Consolidation):")
    for b in results_cons:
        p = clean_uri(b['p']['value'])
        count = b['count']['value']
        print(f" - {p} (kommt {count}x vor)")


if __name__ == "__main__":
    explore_total_ontology(BASE_ELI)
