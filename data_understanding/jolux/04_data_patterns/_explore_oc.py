"""
CRISP-DM Phase 04: Official Compilation (OC/AS)
================================================
Exploriert die Amtliche Sammlung – die chronologisch publizierten
Erlasse die als "Deltas" (Aenderungen) auf die CC wirken.

Quelle: fedlex-jolux/doc/official_compilation.md (116 Zeilen)
Testdaten: 3'204 XML-Dateien in data/xml/oc/
"""

import requests

ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
HEADERS = {"Accept": "application/sparql-results+json", "User-Agent": "CRISP-DM/JOLux-Exploration"}

def sparql(query: str) -> list[dict]:
    r = requests.get(ENDPOINT, params={"query": query}, headers=HEADERS, timeout=30)
    r.raise_for_status()
    return r.json()["results"]["bindings"]

# ── 1. Struktur eines OC-Eintrags (der basicAct des EnG) ──
print("=" * 70)
print("  OC/AS EXPLORATION – Amtliche Sammlung")
print("=" * 70)

ENG_OC = "https://fedlex.data.admin.ch/eli/oc/2017/762"

print(f"\n--- Alle Praedikate auf {ENG_OC} ---\n")

q_triples = f"""
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?p ?o
WHERE {{
    <{ENG_OC}> ?p ?o .
    FILTER(STRSTARTS(STR(?p), STR(jolux:)) || ?p = <http://www.w3.org/1999/02/22-rdf-syntax-ns#type>)
}}
ORDER BY ?p
"""

triples = sparql(q_triples)
for t in triples:
    pred = t["p"]["value"].split("#")[-1].split("/")[-1]
    val = t["o"]["value"]
    if "fedlex.data.admin.ch" in val:
        val = val.replace("https://fedlex.data.admin.ch/", "")
    print(f"  {pred:<45} {val}")

# ── 2. FRBR-Kette eines OC-Eintrags ──
print(f"\n--- FRBR-Kette: Expressions + Manifestations ---\n")

q_frbr = f"""
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?expr ?lang ?manif ?url
WHERE {{
    <{ENG_OC}> jolux:isRealizedBy ?expr .
    ?expr jolux:language ?lang .
    OPTIONAL {{
        ?expr jolux:isEmbodiedBy ?manif .
        OPTIONAL {{ ?manif jolux:isExemplifiedBy ?url . }}
    }}
}}
ORDER BY ?lang
"""

frbr = sparql(q_frbr)
for f in frbr:
    lang = f["lang"]["value"].split("/")[-1]
    manif = f.get("manif", {}).get("value", "–").replace("https://fedlex.data.admin.ch/", "")
    url = f.get("url", {}).get("value", "–")
    if "fedlex" in url:
        url = "..." + url[-50:]
    print(f"  {lang:<5} Manif: {manif:<60} URL: {url}")

# ── 3. Welche CC-Gesetze hat dieser OC-Erlass beeinflusst? ──
print(f"\n--- Impacts: Welche CC-Gesetze wurden beeinflusst? ---\n")

q_impacts = f"""
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?target ?type ?date
WHERE {{
    ?impact jolux:impactFromLegalResource ?fromSub .
    ?fromSub jolux:legalResourceSubdivisionIsPartOf <{ENG_OC}> .
    ?impact jolux:impactToLegalResource ?toSub .
    ?toSub jolux:legalResourceSubdivisionIsPartOf ?target .
    OPTIONAL {{ ?impact jolux:legalResourceImpactHasType ?type . }}
    OPTIONAL {{ ?impact jolux:legalResourceImpactHasDateEntryInForce ?date . }}
}}
ORDER BY ?target
LIMIT 30
"""

impacts = sparql(q_impacts)
if impacts:
    for i in impacts:
        target = i["target"]["value"].replace("https://fedlex.data.admin.ch/", "")
        itype = i.get("type", {}).get("value", "–").split("/")[-1]
        date = i.get("date", {}).get("value", "–")
        print(f"  {target:<50} Typ: {itype:<15} Datum: {date}")
else:
    print("  Keine Impacts gefunden (OC-Erlass ist der Ursprungserlass, kein Aenderungserlass)")

# ── 4. OC-Statistik: Wie viele OC-Eintraege pro Jahr? ──
print(f"\n--- OC-Statistik: Eintraege pro Jahr (letzte 10 Jahre) ---\n")

q_stats = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (SUBSTR(STR(?date), 1, 4) AS ?year) (COUNT(?act) AS ?count)
WHERE {
    ?act a jolux:Act .
    ?act jolux:publicationDate ?date .
    FILTER(?date >= "2016-01-01"^^xsd:date)
}
GROUP BY (SUBSTR(STR(?date), 1, 4))
ORDER BY ?year
"""

stats = sparql(q_stats)
for s in stats:
    year = s["year"]["value"]
    count = int(s["count"]["value"])
    bar = "█" * (count // 20)
    print(f"  {year}: {count:>5} {bar}")
