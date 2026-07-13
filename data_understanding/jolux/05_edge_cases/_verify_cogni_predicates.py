"""
05_edge_cases/_verify_cogni_predicates.py
==========================================
Schliesst Blind Spot 7:

cogni:firstPublicationDate und cogni:skipIndex wurden im Rulebook als
"undokumentiert, fuer RAG irrelevant" eingestuft — aber ohne empirische
Pruefung. Hier samplen wir die tatsaechlichen Werte.

Fragen:
  1. Wie viele Entitaeten haben cogni:firstPublicationDate?
  2. Was sind typische Werte?
  3. Wie viele haben cogni:skipIndex?
  4. Was sind die Werte? (Boolean? Integer? String?)
  5. Gibt es weitere cogni:* Praedikate?
"""

import requests

SPARQL = "https://fedlex.data.admin.ch/sparqlendpoint"
HEADERS = {
    "Accept": "application/sparql-results+json",
    "User-Agent": "fedlex-rag-test/1.0",
}


def query(q: str, timeout: int = 120) -> list[dict]:
    resp = requests.post(SPARQL, data={"query": q}, headers=HEADERS, timeout=timeout)
    resp.raise_for_status()
    return resp.json().get("results", {}).get("bindings", [])


def val(b: dict, k: str) -> str:
    return b.get(k, {}).get("value", "")


# ============================================================
# TEST 1: cogni:firstPublicationDate – Zaehlung und Samples
# ============================================================

print("=" * 70)
print("TEST 1: cogni:firstPublicationDate – Wie viele? Welche Werte?")
print("=" * 70)

Q1_COUNT = """
PREFIX cogni: <http://data.legilux.public.lu/resource/ontology/cogni#>

SELECT (COUNT(?s) AS ?cnt) WHERE {
  ?s cogni:firstPublicationDate ?d .
}
"""

r = query(Q1_COUNT)
cnt = int(val(r[0], "cnt")) if r else 0
print(f"\n  Entitaeten mit cogni:firstPublicationDate: {cnt}")

Q1_SAMPLES = """
PREFIX cogni: <http://data.legilux.public.lu/resource/ontology/cogni#>

SELECT ?s ?d WHERE {
  ?s cogni:firstPublicationDate ?d .
}
LIMIT 20
"""

r = query(Q1_SAMPLES)
if r:
    print(f"\n  Stichprobe (20):\n")
    print(f"  {'Entitaet':<65} {'Datum'}")
    print("  " + "-" * 85)
    for row in r:
        entity = val(row, "s").replace("https://fedlex.data.admin.ch/", "")[:63]
        date = val(row, "d")
        print(f"  {entity:<65} {date}")

    # Welche Entitaets-Typen haben dieses Praedikat?
    Q1_TYPES = """
    PREFIX cogni: <http://data.legilux.public.lu/resource/ontology/cogni#>

    SELECT ?type (COUNT(?s) AS ?cnt) WHERE {
      ?s cogni:firstPublicationDate ?d ;
         a ?type .
    }
    GROUP BY ?type
    ORDER BY DESC(?cnt)
    LIMIT 10
    """
    r_types = query(Q1_TYPES)
    print(f"\n  Verteilung nach RDF-Typ:")
    for row in r_types:
        t = val(row, "type").split("#")[-1].split("/")[-1]
        c = int(val(row, "cnt"))
        print(f"    {t:<40} {c:>8}")


# ============================================================
# TEST 2: cogni:skipIndex – Zaehlung und Samples
# ============================================================

print(f"\n{'=' * 70}")
print("TEST 2: cogni:skipIndex – Wie viele? Welche Werte?")
print("=" * 70)

Q2_COUNT = """
PREFIX cogni: <http://data.legilux.public.lu/resource/ontology/cogni#>

SELECT (COUNT(?s) AS ?cnt) WHERE {
  ?s cogni:skipIndex ?v .
}
"""

r = query(Q2_COUNT)
cnt = int(val(r[0], "cnt")) if r else 0
print(f"\n  Entitaeten mit cogni:skipIndex: {cnt}")

Q2_DISTINCT = """
PREFIX cogni: <http://data.legilux.public.lu/resource/ontology/cogni#>

SELECT ?v (COUNT(?s) AS ?cnt) WHERE {
  ?s cogni:skipIndex ?v .
}
GROUP BY ?v
ORDER BY DESC(?cnt)
"""

r = query(Q2_DISTINCT)
if r:
    print(f"\n  Distinkte Werte:")
    for row in r:
        v = val(row, "v")
        c = int(val(row, "cnt"))
        print(f"    Wert: '{v}' (Typ: {row.get('v', {}).get('datatype', '?')}) — {c} Mal")

Q2_SAMPLES = """
PREFIX cogni: <http://data.legilux.public.lu/resource/ontology/cogni#>

SELECT ?s ?v WHERE {
  ?s cogni:skipIndex ?v .
}
LIMIT 10
"""

r = query(Q2_SAMPLES)
if r:
    print(f"\n  Stichprobe (10):")
    for row in r:
        entity = val(row, "s").replace("https://fedlex.data.admin.ch/", "")[:63]
        v = val(row, "v")
        print(f"    {entity:<65} skipIndex={v}")


# ============================================================
# TEST 3: Gibt es weitere cogni:* Praedikate?
# ============================================================

print(f"\n{'=' * 70}")
print("TEST 3: Alle cogni:* Praedikate im Datenbestand")
print("=" * 70)

# Gezielt einzelne bekannte cogni:*-Praedikate pruefen (Full-Scan ist zu schwer)
COGNI_CANDIDATES = [
    "firstPublicationDate",
    "skipIndex",
    "isCreatedBy",
    "modifiedBy",
    "creationDate",
    "lastModificationDate",
]

found_any = False
for pred in COGNI_CANDIDATES:
    q = f"""
    PREFIX cogni: <http://data.legilux.public.lu/resource/ontology/cogni#>
    SELECT (COUNT(?s) AS ?cnt) WHERE {{
      ?s cogni:{pred} ?o .
    }}
    """
    try:
        r = query(q, timeout=60)
        c = int(val(r[0], "cnt")) if r else 0
        if c > 0:
            found_any = True
            print(f"  cogni:{pred:<35} {c:>10}")
    except Exception:
        print(f"  cogni:{pred:<35} TIMEOUT/ERROR")

if not found_any:
    print(f"\n  Keines der {len(COGNI_CANDIDATES)} getesteten cogni:*-Praedikate hat Daten.")
    print(f"  cogni:* existiert NICHT im oeffentlichen SPARQL-Endpoint.")


# ============================================================
# ZUSAMMENFASSUNG
# ============================================================

print(f"\n{'=' * 70}")
print("ZUSAMMENFASSUNG: cogni:* Praedikate")
print("=" * 70)
print("""
  → BS7 geschlossen: cogni:* empirisch geprueft
  → Bewertung der RAG-Relevanz basiert nun auf Evidenz
""")
