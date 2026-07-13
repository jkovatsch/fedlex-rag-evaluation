"""
CRISP-DM Phase 04: Drafts (Entwuerfe)
======================================
Exploriert den parlamentarischen Entwurfsprozess – der Weg von der
Botschaft zum fertigen Gesetz.

Quelle: fedlex-jolux/doc/drafts.md (151 Zeilen)
"""

import requests

ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
HEADERS = {"Accept": "application/sparql-results+json", "User-Agent": "CRISP-DM/JOLux-Exploration"}

def sparql(query: str) -> list[dict]:
    r = requests.get(ENDPOINT, params={"query": query}, headers=HEADERS, timeout=30)
    r.raise_for_status()
    return r.json()["results"]["bindings"]

print("=" * 70)
print("  DRAFTS – Parlamentarische Entwuerfe")
print("=" * 70)

# ── 1. Drafts die zum Energiegesetz gefuehrt haben ──
ENG_OC = "https://fedlex.data.admin.ch/eli/oc/2017/762"

print(f"\n--- Drafts die zum EnG (OC 2017/762) fuehrten ---\n")

q_drafts = f"""
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?draft ?draftId ?parlId ?processType
WHERE {{
    ?draft jolux:hasResultingLegalResource <{ENG_OC}> .
    OPTIONAL {{ ?draft jolux:draftId ?draftId . }}
    OPTIONAL {{ ?draft jolux:parliamentDraftId ?parlId . }}
    OPTIONAL {{ ?draft jolux:processType ?processType . }}
}}
"""

drafts = sparql(q_drafts)
if drafts:
    for d in drafts:
        uri = d["draft"]["value"].replace("https://fedlex.data.admin.ch/", "")
        did = d.get("draftId", {}).get("value", "–")
        pid = d.get("parlId", {}).get("value", "–")
        ptype = d.get("processType", {}).get("value", "–").split("/")[-1]
        print(f"  URI:           {uri}")
        print(f"  Draft-ID:      {did}")
        print(f"  Parlament-ID:  {pid}")
        print(f"  Prozesstyp:    {ptype}")
else:
    print("  Keine Drafts gefunden fuer diesen OC-Eintrag.")

# ── 2. Legislative Tasks eines Drafts ──
if drafts:
    draft_uri = drafts[0]["draft"]["value"]
    print(f"\n--- Legislative Tasks ---\n")

    q_tasks = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?task ?type ?source
    WHERE {{
        <{draft_uri}> jolux:draftHasLegislativeTask ?task .
        OPTIONAL {{ ?task a ?type . FILTER(?type != <http://www.w3.org/2000/01/rdf-schema#Resource>) }}
        OPTIONAL {{ ?task jolux:informationSource ?source . }}
    }}
    """
    tasks = sparql(q_tasks)
    for t in tasks:
        task = t["task"]["value"].replace("https://fedlex.data.admin.ch/", "")
        ttype = t.get("type", {}).get("value", "–").split("#")[-1]
        source = t.get("source", {}).get("value", "–").split("/")[-1]
        print(f"  {task}")
        print(f"    Typ: {ttype}  Quelle: {source}")

# ── 3. Gesamtstatistik Drafts ──
print(f"\n--- Gesamtstatistik: Drafts nach Prozesstyp ---\n")

q_stats = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?processType ?label (COUNT(?d) AS ?count)
WHERE {
    ?d a jolux:Draft .
    OPTIONAL {
        ?d jolux:processType ?processType .
        OPTIONAL { ?processType skos:prefLabel ?label . FILTER(LANG(?label) = "de") }
    }
}
GROUP BY ?processType ?label
ORDER BY DESC(?count)
"""

stats = sparql(q_stats)
total = 0
for s in stats:
    label = s.get("label", {}).get("value", s.get("processType", {}).get("value", "unbekannt").split("/")[-1])
    count = int(s["count"]["value"])
    total += count
    print(f"  {count:>5}  {label}")
print(f"  {'─' * 30}")
print(f"  {total:>5}  TOTAL")
