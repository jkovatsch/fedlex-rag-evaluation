"""
CRISP-DM Phase 04: Consultations (Vernehmlassungen)
====================================================
Exploriert den Vernehmlassungsprozess – das formale Anhoerungsverfahren
vor der Gesetzgebung. 4 Phasen: Vorbereitung, Vernehmlassung,
Stellungnahmen, Ergebnisbericht.

Quelle: fedlex-jolux/doc/consultations.md (239 Zeilen)
"""

import requests

ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
HEADERS = {"Accept": "application/sparql-results+json", "User-Agent": "CRISP-DM/JOLux-Exploration"}

def sparql(query: str) -> list[dict]:
    r = requests.get(ENDPOINT, params={"query": query}, headers=HEADERS, timeout=30)
    r.raise_for_status()
    return r.json()["results"]["bindings"]

print("=" * 70)
print("  CONSULTATIONS – Vernehmlassungen")
print("=" * 70)

# ── 1. Vernehmlassungen die das EnG betreffen ──
ENG = "https://fedlex.data.admin.ch/eli/cc/2017/762"

print(f"\n--- Vernehmlassungen zum Energiegesetz ---\n")

q_cons = f"""
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?consultation ?status ?start ?end
WHERE {{
    ?consultation jolux:foreseenImpactToLegalResource <{ENG}> .
    ?consultation a jolux:Consultation .
    OPTIONAL {{ ?consultation jolux:consultationStatus ?status . }}
    OPTIONAL {{ ?consultation jolux:eventStartDate ?start . }}
    OPTIONAL {{ ?consultation jolux:eventEndDate ?end . }}
}}
ORDER BY ?start
"""

cons = sparql(q_cons)
print(f"  Gefunden: {len(cons)} Vernehmlassungen\n")
for c in cons:
    uri = c["consultation"]["value"].replace("https://fedlex.data.admin.ch/", "")
    status = c.get("status", {}).get("value", "–").split("/")[-1]
    start = c.get("start", {}).get("value", "–")
    end = c.get("end", {}).get("value", "–")
    print(f"  {uri}")
    print(f"    Status: {status:<30} Zeitraum: {start} – {end}")

# ── 2. Phasen einer Vernehmlassung (SubTasks) ──
if cons:
    first_cons = cons[0]["consultation"]["value"]
    print(f"\n--- SubTasks der ersten Vernehmlassung ---\n")
    print(f"  URI: {first_cons.replace('https://fedlex.data.admin.ch/', '')}\n")

    q_tasks = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?task ?type ?institution ?start ?end
    WHERE {{
        <{first_cons}> jolux:hasSubTask ?task .
        ?task a ?type .
        FILTER(?type != <http://www.w3.org/2000/01/rdf-schema#Resource>)
        OPTIONAL {{ ?task jolux:institutionInChargeOfTheEvent ?institution . }}
        OPTIONAL {{ ?task jolux:eventStartDate ?start . }}
        OPTIONAL {{ ?task jolux:eventEndDate ?end . }}
    }}
    ORDER BY ?start
    """
    tasks = sparql(q_tasks)
    for t in tasks:
        ttype = t["type"]["value"].split("#")[-1]
        inst = t.get("institution", {}).get("value", "–").split("/")[-1]
        start = t.get("start", {}).get("value", "–")
        end = t.get("end", {}).get("value", "–")
        print(f"  Phase: {ttype}")
        print(f"    Institution: {inst}  Zeitraum: {start} – {end}")

# ── 3. Gesamtstatistik Vernehmlassungen ──
print(f"\n--- Gesamtstatistik: Vernehmlassungen pro Status ---\n")

q_stats = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?status ?label (COUNT(?c) AS ?count)
WHERE {
    ?c a jolux:Consultation .
    OPTIONAL {
        ?c jolux:consultationStatus ?status .
        OPTIONAL { ?status skos:prefLabel ?label . FILTER(LANG(?label) = "de") }
    }
}
GROUP BY ?status ?label
ORDER BY DESC(?count)
"""

stats = sparql(q_stats)
total = 0
for s in stats:
    label = s.get("label", {}).get("value", s.get("status", {}).get("value", "unbekannt").split("/")[-1])
    count = int(s["count"]["value"])
    total += count
    print(f"  {count:>5}  {label}")
print(f"  {'─' * 30}")
print(f"  {total:>5}  TOTAL")
