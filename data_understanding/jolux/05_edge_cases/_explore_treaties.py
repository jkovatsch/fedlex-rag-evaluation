"""
CRISP-DM Phase 05: Treaties (Staatsvertraege)
=============================================
Exploriert die Staatsvertrags-Domaene – bilaterale und multilaterale
Abkommen der Schweiz.

Quelle: fedlex-jolux/doc/treaties.md (171 Zeilen)
"""

import requests

ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
HEADERS = {"Accept": "application/sparql-results+json", "User-Agent": "CRISP-DM/JOLux-Exploration"}

def sparql(query: str) -> list[dict]:
    r = requests.get(ENDPOINT, params={"query": query}, headers=HEADERS, timeout=30)
    r.raise_for_status()
    return r.json()["results"]["bindings"]

print("=" * 70)
print("  TREATIES – Staatsvertraege")
print("=" * 70)

# ── 1. Gesamtzahl und Bilateral/Multilateral ──
print(f"\n--- Gesamtstatistik ---\n")

q_bilateral = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?bilateral (COUNT(?t) AS ?count)
WHERE {
    ?t a jolux:TreatyProcess .
    OPTIONAL { ?t jolux:bilateral ?bilateral . }
}
GROUP BY ?bilateral
"""

bilateral = sparql(q_bilateral)
for b in bilateral:
    flag = b.get("bilateral", {}).get("value", "unbekannt")
    count = int(b["count"]["value"])
    label = "Bilateral" if flag == "true" else ("Multilateral" if flag == "false" else "Unbekannt")
    print(f"  {count:>5}  {label}")

# ── 2. Treaty-Typen ──
print(f"\n--- Vertragstypen ---\n")

q_types = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?type ?label (COUNT(?t) AS ?count)
WHERE {
    ?t a jolux:TreatyProcess .
    ?t jolux:treatyType ?type .
    OPTIONAL { ?type skos:prefLabel ?label . FILTER(LANG(?label) = "de") }
}
GROUP BY ?type ?label
ORDER BY DESC(?count)
LIMIT 15
"""

types = sparql(q_types)
for t in types:
    label = t.get("label", {}).get("value", t["type"]["value"].split("/")[-1])
    count = int(t["count"]["value"])
    print(f"  {count:>5}  {label}")

# ── 3. Treaty-Themen (Subjects) ──
print(f"\n--- Vertragsthemen (Top 15) ---\n")

q_subjects = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?subject ?label (COUNT(?t) AS ?count)
WHERE {
    ?t a jolux:TreatyProcess .
    ?t jolux:treatySubject ?subject .
    OPTIONAL { ?subject skos:prefLabel ?label . FILTER(LANG(?label) = "de") }
}
GROUP BY ?subject ?label
ORDER BY DESC(?count)
LIMIT 15
"""

subjects = sparql(q_subjects)
for s in subjects:
    label = s.get("label", {}).get("value", s["subject"]["value"].split("/")[-1])
    count = int(s["count"]["value"])
    print(f"  {count:>5}  {label}")

# ── 4. Beispiel-Vertrag mit allen Praedikaten ──
print(f"\n--- Beispiel: Ein aktueller Vertrag ---\n")

q_sample = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?treaty ?title ?signDate ?signPlace ?bilateral
WHERE {
    ?treaty a jolux:TreatyProcess .
    ?treaty jolux:treatySignatureDate ?signDate .
    OPTIONAL { ?treaty jolux:titleTreaty ?title . FILTER(LANG(?title) = "de") }
    OPTIONAL { ?treaty jolux:treatySignaturePlace ?signPlace . }
    OPTIONAL { ?treaty jolux:bilateral ?bilateral . }
    FILTER(?signDate >= "2020-01-01"^^xsd:date)
}
ORDER BY DESC(?signDate)
LIMIT 3
"""

samples = sparql(q_sample)
for s in samples:
    uri = s["treaty"]["value"].replace("https://fedlex.data.admin.ch/", "")
    title = s.get("title", {}).get("value", "–")[:80]
    date = s.get("signDate", {}).get("value", "–")
    place = s.get("signPlace", {}).get("value", "–")
    bi = "Bilateral" if s.get("bilateral", {}).get("value") == "true" else "Multilateral"
    print(f"  {uri}")
    print(f"    Titel: {title}")
    print(f"    Datum: {date}  Ort: {place}  {bi}")
    print()
