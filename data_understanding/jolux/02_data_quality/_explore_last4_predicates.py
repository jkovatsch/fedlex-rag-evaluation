"""
Letzte 4 Praedikate: Empirische Pruefung der verbleibenden JOLux-Praedikate.

1. institutionInChargeOfTheEventLevel2
2. legalResourceFamilyType
3. opinionHasDraftRelatedDocument
4. legalResourceWasPublishedByPublicationProcess
"""

import urllib.request
import urllib.parse
import json

ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
HEADERS = {"Accept": "application/sparql-results+json", "User-Agent": "Fedlex-CRISP/1.0"}

def sparql(query: str) -> list[dict]:
    url = f"{ENDPOINT}?query={urllib.parse.quote(query)}"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read())
    return [
        {k: v["value"] for k, v in b.items()}
        for b in data["results"]["bindings"]
    ]

# ── 1. institutionInChargeOfTheEventLevel2 ──
print("=" * 70)
print("1. institutionInChargeOfTheEventLevel2")
print("=" * 70)

q1_count = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(*) AS ?cnt) WHERE {
    ?s jolux:institutionInChargeOfTheEventLevel2 ?o .
}
"""
q1_examples = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?s ?o ?label ?sType WHERE {
    ?s jolux:institutionInChargeOfTheEventLevel2 ?o .
    OPTIONAL { ?o skos:prefLabel ?label . FILTER(lang(?label) = "de") }
    OPTIONAL { ?s a ?sType . }
}
LIMIT 15
"""
cnt = int(sparql(q1_count)[0]["cnt"])
print(f"\n  Total Verwendungen: {cnt:,}")
rows = sparql(q1_examples)
print(f"  Beispiele (max 15):")
for r in rows:
    s_id = r["s"].split("/")[-1]
    s_type = r.get("sType", "?").split("#")[-1]
    label = r.get("label", r["o"].split("/")[-1])
    print(f"    {s_type:<30} {s_id:<20} → {label}")

# Vergleich mit Level1
q1_l1 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(*) AS ?cnt) WHERE {
    ?s jolux:institutionInChargeOfTheEvent ?o .
}
"""
cnt_l1 = int(sparql(q1_l1)[0]["cnt"])
print(f"\n  Vergleich: Level1 = {cnt_l1:,} vs. Level2 = {cnt:,}")

# ── 2. legalResourceFamilyType ──
print("\n" + "=" * 70)
print("2. legalResourceFamilyType")
print("=" * 70)

q2_dist = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?family ?label (COUNT(?s) AS ?cnt) WHERE {
    ?s jolux:legalResourceFamilyType ?family .
    OPTIONAL { ?family skos:prefLabel ?label . FILTER(lang(?label) = "de") }
}
GROUP BY ?family ?label
ORDER BY DESC(?cnt)
"""
rows = sparql(q2_dist)
total = sum(int(r["cnt"]) for r in rows)
print(f"\n  Total Verwendungen: {total:,}")
print(f"  Verteilung:")
for r in rows:
    label = r.get("label", r["family"].split("/")[-1])
    cnt = int(r["cnt"])
    print(f"    {label:<50} {cnt:>8}  ({100*cnt/total:.1f}%)")

# Welche Klasse nutzt es?
q2_class = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?type (COUNT(*) AS ?cnt) WHERE {
    ?s jolux:legalResourceFamilyType ?family ;
       a ?type .
}
GROUP BY ?type
ORDER BY DESC(?cnt)
LIMIT 5
"""
rows = sparql(q2_class)
print(f"\n  Genutzt von Klassen:")
for r in rows:
    print(f"    {r['type'].split('#')[-1]:<35} {int(r['cnt']):>8}")

# ── 3. opinionHasDraftRelatedDocument ──
print("\n" + "=" * 70)
print("3. opinionHasDraftRelatedDocument")
print("=" * 70)

q3_count = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(*) AS ?cnt) WHERE {
    ?s jolux:opinionHasDraftRelatedDocument ?o .
}
"""
q3_examples = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?s ?o ?sType WHERE {
    ?s jolux:opinionHasDraftRelatedDocument ?o .
    OPTIONAL { ?s a ?sType . }
}
LIMIT 15
"""
cnt = int(sparql(q3_count)[0]["cnt"])
print(f"\n  Total Verwendungen: {cnt:,}")
rows = sparql(q3_examples)
print(f"  Beispiele (max 15):")
for r in rows:
    s_id = "/".join(r["s"].split("/")[-4:])
    o_id = "/".join(r["o"].split("/")[-4:])
    s_type = r.get("sType", "?").split("#")[-1]
    print(f"    {s_type:<35} {s_id:<40} → {o_id}")

# Vergleich mit opinionIsAboutDraftDocument
q3_about = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(*) AS ?cnt) WHERE {
    ?s jolux:opinionIsAboutDraftDocument ?o .
}
"""
cnt_about = int(sparql(q3_about)[0]["cnt"])
print(f"\n  Vergleich: opinionIsAboutDraftDocument = {cnt_about:,} vs. opinionHasDraftRelatedDocument = {cnt:,}")

# ── 4. legalResourceWasPublishedByPublicationProcess ──
print("\n" + "=" * 70)
print("4. legalResourceWasPublishedByPublicationProcess")
print("=" * 70)

q4_count = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(*) AS ?cnt) WHERE {
    ?s jolux:legalResourceWasPublishedByPublicationProcess ?o .
}
"""
q4_examples = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?s ?o ?sType ?sr WHERE {
    ?s jolux:legalResourceWasPublishedByPublicationProcess ?o .
    OPTIONAL { ?s a ?sType . }
    OPTIONAL { ?s jolux:historicalLegalId ?sr . }
}
LIMIT 15
"""
cnt = int(sparql(q4_count)[0]["cnt"])
print(f"\n  Total Verwendungen: {cnt:,}")
rows = sparql(q4_examples)
print(f"  Beispiele (max 15):")
for r in rows:
    sr = r.get("sr", "–")
    s_type = r.get("sType", "?").split("#")[-1]
    o_id = "/".join(r["o"].split("/")[-3:])
    print(f"    {s_type:<30} SR {sr:<18} → {o_id}")

# EnG-spezifisch
q4_eng = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?process ?processType WHERE {
    <https://fedlex.data.admin.ch/eli/cc/2017/762>
        jolux:legalResourceWasPublishedByPublicationProcess ?process .
    OPTIONAL { ?process a ?processType . }
}
"""
rows = sparql(q4_eng)
print(f"\n  EnG Publikationsprozesse: {len(rows)}")
for r in rows:
    p_id = "/".join(r["process"].split("/")[-3:])
    p_type = r.get("processType", "?").split("#")[-1]
    print(f"    {p_type:<30} {p_id}")

print("\n✅ Alle 65/65 Praedikate empirisch getestet.")
