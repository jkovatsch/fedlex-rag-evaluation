"""
CRISP-DM Phase 01: Federal Gazette (FGA/BBl)
=============================================
Exploriert das Bundesblatt – Botschaften, Berichte, Bekanntmachungen.
Groesste Sammlung mit 9'193 XML-Dateien.

Quelle: fedlex-jolux/doc/federal_gazette.md (120 Zeilen)
Testdaten: 9'193 XML-Dateien in data/xml/fga/
"""

import requests

ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
HEADERS = {"Accept": "application/sparql-results+json", "User-Agent": "CRISP-DM/JOLux-Exploration"}

def sparql(query: str) -> list[dict]:
    r = requests.get(ENDPOINT, params={"query": query}, headers=HEADERS, timeout=30)
    r.raise_for_status()
    return r.json()["results"]["bindings"]

print("=" * 70)
print("  FGA/BBl EXPLORATION – Bundesblatt")
print("=" * 70)

# ── 1. Beispiel-Eintrag: Botschaft zum Energiegesetz ──
# Die Botschaft zum EnG hat die Geschaeftsnummer 16.083 / BBl 2013 7561
# Wir suchen ueber den EnG-Bezug

print("\n--- Suche FGA-Eintraege die auf das EnG verweisen ---\n")

q_fga = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?act ?title ?date ?genre
WHERE {
    ?act a jolux:Act .
    ?act jolux:isPartOf ?memorial .
    ?memorial jolux:isPartOf ?year .
    FILTER(CONTAINS(STR(?act), "/fga/"))
    ?act jolux:isRealizedBy ?expr .
    ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
    OPTIONAL { ?expr jolux:title ?title . }
    OPTIONAL { ?act jolux:publicationDate ?date . }
    OPTIONAL { ?act jolux:legalResourceGenre ?genre . }
    FILTER(CONTAINS(LCASE(STR(?title)), "energiegesetz") || CONTAINS(LCASE(STR(?title)), "energiestrategie"))
}
ORDER BY ?date
LIMIT 15
"""

fga_results = sparql(q_fga)
if fga_results:
    for f in fga_results:
        uri = f["act"]["value"].replace("https://fedlex.data.admin.ch/", "")
        title = f.get("title", {}).get("value", "–")[:80]
        date = f.get("date", {}).get("value", "–")
        genre = f.get("genre", {}).get("value", "–").split("/")[-1]
        print(f"  {date}  {genre:<10}  {uri}")
        print(f"           {title}")
else:
    print("  Keine FGA-Eintraege gefunden.")

# ── 2. Dokumenttypen im Bundesblatt ──
print(f"\n--- FGA-Dokumenttypen (legalResourceGenre) ---\n")

q_genres = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?genre ?label (COUNT(?act) AS ?count)
WHERE {
    ?act a jolux:Act .
    FILTER(CONTAINS(STR(?act), "/fga/"))
    ?act jolux:legalResourceGenre ?genre .
    OPTIONAL { ?genre skos:prefLabel ?label . FILTER(LANG(?label) = "de") }
}
GROUP BY ?genre ?label
ORDER BY DESC(?count)
LIMIT 20
"""

genres = sparql(q_genres)
for g in genres:
    label = g.get("label", {}).get("value", g["genre"]["value"].split("/")[-1])
    count = int(g["count"]["value"])
    print(f"  {count:>6}  {label}")

# ── 3. FGA pro Jahr ──
print(f"\n--- FGA-Eintraege pro Jahr (letzte 10 Jahre) ---\n")

q_years = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (SUBSTR(STR(?date), 1, 4) AS ?year) (COUNT(?act) AS ?count)
WHERE {
    ?act a jolux:Act .
    FILTER(CONTAINS(STR(?act), "/fga/"))
    ?act jolux:publicationDate ?date .
    FILTER(?date >= "2016-01-01"^^xsd:date)
}
GROUP BY (SUBSTR(STR(?date), 1, 4))
ORDER BY ?year
"""

years = sparql(q_years)
for y in years:
    year = y["year"]["value"]
    count = int(y["count"]["value"])
    bar = "█" * (count // 20)
    print(f"  {year}: {count:>5} {bar}")

# ── 4. Praedikate auf einem FGA-Eintrag ──
print(f"\n--- Praedikate auf einem Beispiel-FGA-Eintrag ---\n")

q_sample = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?act WHERE {
    ?act a jolux:Act .
    FILTER(CONTAINS(STR(?act), "/fga/2021/"))
    ?act jolux:publicationDate ?d .
}
ORDER BY ?d
LIMIT 1
"""
sample = sparql(q_sample)
if sample:
    sample_uri = sample[0]["act"]["value"]
    print(f"  Beispiel: {sample_uri.replace('https://fedlex.data.admin.ch/', '')}\n")

    q_props = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?p ?o WHERE {{
        <{sample_uri}> ?p ?o .
        FILTER(STRSTARTS(STR(?p), STR(jolux:)) || ?p = <http://www.w3.org/1999/02/22-rdf-syntax-ns#type>)
    }}
    ORDER BY ?p
    """
    props = sparql(q_props)
    for p in props:
        pred = p["p"]["value"].split("#")[-1]
        val = p["o"]["value"]
        if "fedlex.data.admin.ch" in val:
            val = val.replace("https://fedlex.data.admin.ch/", "")
        print(f"  {pred:<45} {val}")
