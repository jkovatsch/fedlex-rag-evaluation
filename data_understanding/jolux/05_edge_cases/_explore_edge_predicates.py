"""
Phase 05 – Randpraedikate: Nicht-getestete JOLux-Praedikate und Randbereiche.

Fragen:
  1. foreseenImpactToLegalResource – geplante Aenderungen die nie kamen?
  2. legalResourcePublicationCompleteness – Verteilung?
  3. hasSubTask – hierarchische Draft-Strukturen?
  4. Gesetzestypen: Verordnungen, Notrecht, sehr alte Erlasse
  5. Gesetze mit Anhaengen (Annexes) in JOLux?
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

# ── 1. foreseenImpactToLegalResource ──
print("=" * 70)
print("1. GEPLANTE IMPACTS: foreseenImpactToLegalResource")
print("=" * 70)

q1_count = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(?impact) AS ?cnt) WHERE {
    ?impact jolux:foreseenImpactToLegalResource ?target .
}
"""
q1_examples = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?impact ?target ?type ?date WHERE {
    ?impact jolux:foreseenImpactToLegalResource ?target .
    OPTIONAL { ?impact jolux:legalResourceImpactHasType ?type . }
    OPTIONAL { ?impact jolux:legalResourceImpactHasDateEntryInForce ?date . }
}
LIMIT 20
"""
cnt = int(sparql(q1_count)[0]["cnt"])
print(f"\n  Geplante Impacts total: {cnt}")

examples = sparql(q1_examples)
print(f"\n  Beispiele (max 20):")
for e in examples[:10]:
    target = e.get("target", "?").split("/eli/")[-1][:40]
    typ = e.get("type", "?").split("/")[-1]
    d = e.get("date", "?")[:10]
    print(f"    {d}  {typ:<25}  → {target}")

# Vergleich: geplante vs. tatsaechliche Impacts
q1_actual = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(?impact) AS ?cnt) WHERE {
    ?impact jolux:impactToLegalResource ?target .
}
"""
cnt_actual = int(sparql(q1_actual)[0]["cnt"])
print(f"\n  Vergleich:")
print(f"    Tatsaechliche Impacts (impactToLegalResource):   {cnt_actual:,}")
print(f"    Geplante Impacts (foreseenImpactToLegalResource): {cnt:,}")
print(f"    Ratio geplant/tatsaechlich: {cnt/max(cnt_actual,1):.1%}")

# ── 2. legalResourcePublicationCompleteness ──
print("\n" + "=" * 70)
print("2. PUBLICATION COMPLETENESS")
print("=" * 70)

q2 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?comp ?label (COUNT(?act) AS ?cnt) WHERE {
    ?act jolux:legalResourcePublicationCompleteness ?comp .
    OPTIONAL { ?comp skos:prefLabel ?label . FILTER(lang(?label) = "de") }
}
GROUP BY ?comp ?label
ORDER BY DESC(?cnt)
"""
rows = sparql(q2)
print(f"\n  Verteilung legalResourcePublicationCompleteness:")
total = sum(int(r["cnt"]) for r in rows)
for r in rows:
    label = r.get("label", r["comp"].split("/")[-1])
    cnt = int(r["cnt"])
    print(f"    {label:<40} {cnt:>8}  ({100*cnt/total:.1f}%)")

# ── 3. hasSubTask – Draft-Hierarchie ──
print("\n" + "=" * 70)
print("3. DRAFT-HIERARCHIE: hasSubTask")
print("=" * 70)

q3 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(?task) AS ?cnt) WHERE {
    ?parent jolux:hasSubTask ?task .
}
"""
cnt_sub = int(sparql(q3)[0]["cnt"])
print(f"\n  Gesamt hasSubTask-Beziehungen: {cnt_sub:,}")

# EnG-spezifisch
q3b = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?parent ?task ?taskType WHERE {
    ?draft jolux:hasResultingLegalResource <https://fedlex.data.admin.ch/eli/oc/2017/762> ;
           jolux:draftHasLegislativeTask ?ltask .
    ?ltask jolux:hasSubTask* ?task .
    OPTIONAL { ?task a ?taskType . }
}
LIMIT 30
"""
rows = sparql(q3b)
print(f"  EnG Draft Sub-Tasks: {len(rows)}")
for r in rows[:15]:
    task_id = r["task"].split("/")[-1]
    task_type = r.get("taskType", "?").split("#")[-1]
    print(f"    {task_type:<30} {task_id}")

# ── 4. Gesetzestypen-Verteilung (typeDocument) ──
print("\n" + "=" * 70)
print("4. GESETZESTYPEN: typeDocument-Verteilung")
print("=" * 70)

q4 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?type ?label (COUNT(?law) AS ?cnt) WHERE {
    ?law a jolux:ConsolidationAbstract ;
         jolux:typeDocument ?type .
    OPTIONAL { ?type skos:prefLabel ?label . FILTER(lang(?label) = "de") }
}
GROUP BY ?type ?label
ORDER BY DESC(?cnt)
LIMIT 20
"""
rows = sparql(q4)
total = sum(int(r["cnt"]) for r in rows)
print(f"\n  Top 20 Gesetzestypen (total {total:,}):")
for r in rows:
    label = r.get("label", r["type"].split("/")[-1])
    cnt = int(r["cnt"])
    print(f"    {label:<50} {cnt:>6}  ({100*cnt/total:.1f}%)")

# ── 5. Sehr alte Gesetze (vor 1900) ──
print("\n" + "=" * 70)
print("5. SEHR ALTE GESETZE (vor 1900)")
print("=" * 70)

q5 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?law ?sr ?date ?type WHERE {
    ?law a jolux:ConsolidationAbstract ;
         jolux:historicalLegalId ?sr ;
         jolux:dateDocument ?date .
    OPTIONAL { ?law jolux:typeDocument ?type . }
    FILTER(?date < "1900-01-01"^^xsd:date)
}
ORDER BY ?date
LIMIT 20
"""
rows = sparql(q5)
print(f"\n  Gesetze vor 1900: {len(rows)} (max 20)")
for r in rows[:15]:
    typ = r.get("type", "?").split("/")[-1]
    print(f"    {r['date']}  {r['sr']:<18}  Typ: {typ}")

# ── 6. Subdivision-Typ 'annex' (Anhaenge) ──
print("\n" + "=" * 70)
print("6. ANHAENGE: Subdivisions vom Typ 'annex'")
print("=" * 70)

q6 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(?sub) AS ?cnt) WHERE {
    ?sub jolux:legalResourceSubdivisionType
         <https://fedlex.data.admin.ch/vocabulary/subdivision-type/annex> .
}
"""
cnt_annex = int(sparql(q6)[0]["cnt"])
print(f"\n  Subdivisions vom Typ 'annex': {cnt_annex:,}")

q6b = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?law ?sr ?sub WHERE {
    ?sub jolux:legalResourceSubdivisionType
         <https://fedlex.data.admin.ch/vocabulary/subdivision-type/annex> ;
         jolux:legalResourceSubdivisionIsPartOf ?law .
    ?law jolux:historicalLegalId ?sr .
}
LIMIT 15
"""
rows = sparql(q6b)
print(f"  Beispiele (max 15):")
for r in rows[:10]:
    sub_id = r["sub"].split("/")[-1]
    print(f"    {r['sr']:<18} → {sub_id}")

# ── 7. legalResourceGenre (Gesetzesgenre) ──
print("\n" + "=" * 70)
print("7. GESETZESGENRE: legalResourceGenre")
print("=" * 70)

q7 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?genre ?label (COUNT(?law) AS ?cnt) WHERE {
    ?law a jolux:ConsolidationAbstract ;
         jolux:legalResourceGenre ?genre .
    OPTIONAL { ?genre skos:prefLabel ?label . FILTER(lang(?label) = "de") }
}
GROUP BY ?genre ?label
ORDER BY DESC(?cnt)
"""
rows = sparql(q7)
total = sum(int(r["cnt"]) for r in rows)
print(f"\n  Gesetzesgenres (total {total:,}):")
for r in rows:
    label = r.get("label", r["genre"].split("/")[-1])
    cnt = int(r["cnt"])
    print(f"    {label:<50} {cnt:>6}  ({100*cnt/total:.1f}%)")

print("\n✅ Randpraedikate-Analyse abgeschlossen.")
