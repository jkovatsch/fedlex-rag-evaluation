"""
06_test_understanding/_test_missing_types.py
=============================================
Ergaenzung: Die erste Query fand nur 8 Typen.
Fehlende grosse Kategorien gezielt testen:
  - Verordnung (Bundesverordnung) ~40%
  - Amtsverordnung ~5%
  - Internationaler Text multilateral ~12%
  - Internationaler Text bilateral ~11%
  - Verordnung der Bundesversammlung
"""

import requests
import time

SPARQL = "https://fedlex.data.admin.ch/sparqlendpoint"
HEADERS = {
    "Accept": "application/sparql-results+json",
    "User-Agent": "fedlex-rag-test/1.0",
}


def query(q: str, timeout: int = 60) -> list[dict]:
    resp = requests.post(SPARQL, data={"query": q}, headers=HEADERS, timeout=timeout)
    resp.raise_for_status()
    return resp.json().get("results", {}).get("bindings", [])


def val(b: dict, k: str) -> str:
    return b.get(k, {}).get("value", "")


# ============================================================
# TEIL 1: Alle typeDocument-Werte zaehlen
# ============================================================

print("=" * 70)
print("TEIL 1: Alle typeDocument-Werte im CC zaehlen")
print("=" * 70)

Q_ALL_TYPES = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>

SELECT ?type ?typeLabel (COUNT(?eli) AS ?cnt) WHERE {
  ?eli a jolux:ConsolidationAbstract ;
       jolux:typeDocument ?type .
  ?type skos:prefLabel ?typeLabel .
  FILTER(LANG(?typeLabel) = "de")
}
GROUP BY ?type ?typeLabel
ORDER BY DESC(?cnt)
"""

r = query(Q_ALL_TYPES, timeout=120)
print(f"\n{'Dokumenttyp':<55} {'URI (letzter Teil)':<35} {'Anzahl':>8}")
print("-" * 100)
total = 0
for row in r:
    label = val(row, "typeLabel")
    uri = val(row, "type").split("/")[-1]
    cnt = int(val(row, "cnt"))
    total += cnt
    pct = cnt / 4300 * 100  # Schaetzung
    print(f"{label:<55} {uri:<35} {cnt:>6}  ({pct:.1f}%)")
print(f"\nTotal: {total}")

# ============================================================
# TEIL 2: Je ein Beispiel der Top-20 Typen finden und testen
# ============================================================

print("\n" + "=" * 70)
print("TEIL 2: Je ein Beispiel der grossen Typen finden und FRBR-Kette testen")
print("=" * 70)

Q_SAMPLE_PER_TYPE = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>

SELECT ?typeLabel ?eli ?sr ?title WHERE {
  ?eli a jolux:ConsolidationAbstract ;
       jolux:typeDocument ?type ;
       jolux:inForceStatus <https://fedlex.data.admin.ch/vocabulary/enforcement-status/0> .
  ?type skos:prefLabel ?typeLabel .
  FILTER(LANG(?typeLabel) = "de")
  OPTIONAL { ?eli jolux:historicalLegalId ?sr . }
  ?eli jolux:isRealizedBy ?expr .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:title ?title .
}
LIMIT 2000
"""

results = query(Q_SAMPLE_PER_TYPE, timeout=120)

# Gruppieren — ein Beispiel pro Typ
samples = {}
for row in results:
    t = val(row, "typeLabel")
    if t not in samples:
        samples[t] = {
            "eli": val(row, "eli"),
            "sr": val(row, "sr"),
            "title": val(row, "title")[:70],
        }

print(f"\n{len(samples)} Typen mit Beispielen gefunden.\n")

# Jetzt fuer jeden Typ FRBR testen
test_summary = []
for typ_name in sorted(samples.keys()):
    doc = samples[typ_name]
    eli = doc["eli"]
    sr = doc["sr"]

    print(f"\n--- {typ_name} ---")
    print(f"  ELI: {eli}")
    print(f"  SR:  {sr}")
    time.sleep(0.3)

    # T1: FRBR → XML?
    q_frbr = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?url ?date WHERE {{
      ?cons jolux:isMemberOf <{eli}> .
      ?cons jolux:dateApplicability ?date .
      ?cons jolux:isRealizedBy ?expr .
      ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
      ?expr jolux:isEmbodiedBy ?manif .
      ?manif jolux:isExemplifiedBy ?url .
      FILTER(CONTAINS(STR(?url), "xml"))
    }}
    ORDER BY DESC(?date) LIMIT 1
    """
    try:
        res = query(q_frbr)
        xml_url = val(res[0], "url") if res else ""
        t1 = "XML ✓" if xml_url else "kein XML"
    except Exception as e:
        t1, xml_url = f"ERROR", ""
    print(f"  FRBR→XML: {t1}")

    time.sleep(0.3)

    # T2: Sprachen?
    q_lang = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?lang WHERE {{
      <{eli}> jolux:isRealizedBy ?expr .
      ?expr jolux:language ?lang .
    }}
    """
    try:
        res = query(q_lang)
        langs = sorted([val(row, "lang").split("/")[-1] for row in res])
        t2 = ", ".join(langs)
    except Exception as e:
        t2 = f"ERROR"
    print(f"  Sprachen: {t2}")

    time.sleep(0.3)

    # T3: Subdivisions?
    q_subs = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT (COUNT(?sub) AS ?cnt) WHERE {{
      ?sub jolux:legalResourceSubdivisionIsPartOf+ <{eli}> .
    }}
    """
    try:
        res = query(q_subs, timeout=90)
        subs = int(val(res[0], "cnt")) if res else 0
        t3 = f"{subs} subs"
    except Exception as e:
        t3 = f"ERROR"
    print(f"  Subs:     {t3}")

    time.sleep(0.3)

    # T4: Metadaten-Vollstaendigkeit (dateDocument, dateEntryInForce, responsibilityOf, legalResourceGenre)
    q_meta = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?dateDoc ?dateEIF ?resp ?genre WHERE {{
      OPTIONAL {{ <{eli}> jolux:dateDocument ?dateDoc . }}
      OPTIONAL {{ <{eli}> jolux:dateEntryInForce ?dateEIF . }}
      OPTIONAL {{ <{eli}> jolux:responsibilityOf ?resp . }}
      OPTIONAL {{ <{eli}> jolux:legalResourceGenre ?genre . }}
    }}
    LIMIT 1
    """
    try:
        res = query(q_meta)
        if res:
            dd = "dateDoc" if val(res[0], "dateDoc") else ""
            de = "dateEIF" if val(res[0], "dateEIF") else ""
            rp = "resp" if val(res[0], "resp") else ""
            gn = "genre" if val(res[0], "genre") else ""
            meta_fields = [f for f in [dd, de, rp, gn] if f]
            t4 = ", ".join(meta_fields) if meta_fields else "keine extras"
        else:
            t4 = "keine Daten"
    except Exception as e:
        t4 = f"ERROR"
    print(f"  Meta:     {t4}")

    test_summary.append({
        "type": typ_name,
        "sr": sr,
        "frbr_xml": t1,
        "langs": t2,
        "subs": t3,
        "meta": t4,
    })

    time.sleep(0.5)

# ============================================================
# TEIL 3: Zusammenfassung
# ============================================================

print("\n" + "=" * 70)
print("TEIL 3: ZUSAMMENFASSUNG — alle Typen")
print("=" * 70)

print(f"\n{'Typ':<45} {'SR':<12} {'FRBR→XML':<12} {'Sprachen':<20} {'Subs':<12} {'Extras'}")
print("-" * 115)
for ts in test_summary:
    print(f"{ts['type']:<45} {ts['sr']:<12} {ts['frbr_xml']:<12} {ts['langs']:<20} {ts['subs']:<12} {ts['meta']}")

xml_count = sum(1 for ts in test_summary if "✓" in ts["frbr_xml"])
print(f"\nFRBR→XML: {xml_count}/{len(test_summary)} Typen haben XML")
print(f"Typen ohne XML: {[ts['type'] for ts in test_summary if '✓' not in ts['frbr_xml']]}")
