"""
06_test_understanding/_test_all_doctypes.py
=============================================
Validiert das Rulebook gegen ALLE Dokumenttypen im CC.
Bisher getestet: nur Bundesgesetze (10.2% des CC).
Jetzt: Verordnung BR, Departementsverordnung, Amtsverordnung,
       Int. Text bilateral/multilateral, Staatsvertrag, FGA, OC.

Fuer jeden Typ wird geprueft:
  T1: FRBR-Kette → XML-URL erreichbar?
  T2: Metadaten (SR-Nr, Titel, Datum) vorhanden?
  T3: Subdivisions vorhanden?
  T4: Impacts vorhanden?
  T5: Mehrsprachigkeit (DE/FR/IT)?
  T6: Vocabulary-Aufloesung funktioniert?
  T7: Zitationen vorhanden?
"""

import json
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
# TEIL 1: Repraesentative Testdokumente finden
# ============================================================

print("=" * 70)
print("TEIL 1: Repraesentative Testdokumente pro Typ finden")
print("=" * 70)

FIND_SAMPLES = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>

SELECT ?type ?typeLabel ?eli ?sr ?title (COUNT(?sub) AS ?subs) WHERE {
  ?eli a jolux:ConsolidationAbstract ;
       jolux:typeDocument ?type ;
       jolux:inForceStatus <https://fedlex.data.admin.ch/vocabulary/enforcement-status/0> .
  ?type skos:prefLabel ?typeLabel .
  FILTER(LANG(?typeLabel) = "de")
  OPTIONAL { ?eli jolux:historicalLegalId ?sr . }
  ?eli jolux:isRealizedBy ?expr .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:title ?title .
  OPTIONAL {
    ?sub jolux:legalResourceSubdivisionIsPartOf ?eli .
  }
}
GROUP BY ?type ?typeLabel ?eli ?sr ?title
ORDER BY ?type
LIMIT 500
"""

print("\nSPARQL: Suche Beispieldokumente pro Typ...")
results = query(FIND_SAMPLES, timeout=120)

# Gruppieren nach Typ, je 1 Beispiel mit moeglichst vielen Subdivisions
by_type = {}
for r in results:
    t = val(r, "typeLabel")
    subs = int(val(r, "subs") or "0")
    if t not in by_type or subs > by_type[t]["subs"]:
        by_type[t] = {
            "type_uri": val(r, "type"),
            "type_label": t,
            "eli": val(r, "eli"),
            "sr": val(r, "sr"),
            "title": val(r, "title")[:80],
            "subs": subs,
        }

print(f"\n{len(by_type)} Dokumenttypen gefunden:\n")
print(f"{'Typ':<45} {'SR':<12} {'Subs':<6} {'Titel':<60}")
print("-" * 125)
for t in sorted(by_type.keys()):
    d = by_type[t]
    print(f"{t:<45} {d['sr']:<12} {d['subs']:<6} {d['title'][:60]}")

# ============================================================
# TEIL 2: Fuer jeden Typ die 7 Tests durchfuehren
# ============================================================

print("\n" + "=" * 70)
print("TEIL 2: 7 Tests pro Dokumenttyp")
print("=" * 70)

TEST_RESULTS = []

for typ_name in sorted(by_type.keys()):
    doc = by_type[typ_name]
    eli = doc["eli"]
    sr = doc["sr"]
    results_row = {
        "type": typ_name,
        "sr": sr,
        "eli": eli,
        "title": doc["title"],
    }

    print(f"\n{'─' * 70}")
    print(f"Teste: {typ_name} | SR {sr} | {doc['title'][:50]}")
    print(f"  ELI: {eli}")
    print(f"{'─' * 70}")

    time.sleep(0.3)

    # --- T1: FRBR-Kette → XML-URL ---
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
        r = query(q_frbr)
        xml_url = val(r[0], "url") if r else ""
        xml_date = val(r[0], "date") if r else ""
        t1 = "PASS" if xml_url else "FAIL"
    except Exception as e:
        xml_url, xml_date, t1 = "", "", f"ERROR: {e}"
    results_row["T1_frbr"] = t1
    results_row["xml_url"] = xml_url[:80] if xml_url else ""
    results_row["xml_date"] = xml_date
    print(f"  T1 FRBR→XML:      {t1}  {xml_date}")

    time.sleep(0.3)

    # --- T2: Metadaten (SR, Titel, Datum, Status) ---
    q_meta = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?sr ?title ?dateDoc ?dateEIF ?status ?genre ?resp WHERE {{
      OPTIONAL {{ <{eli}> jolux:historicalLegalId ?sr . }}
      OPTIONAL {{ <{eli}> jolux:dateDocument ?dateDoc . }}
      OPTIONAL {{ <{eli}> jolux:dateEntryInForce ?dateEIF . }}
      OPTIONAL {{ <{eli}> jolux:inForceStatus ?status . }}
      OPTIONAL {{ <{eli}> jolux:legalResourceGenre ?genre . }}
      OPTIONAL {{ <{eli}> jolux:responsibilityOf ?resp . }}
      <{eli}> jolux:isRealizedBy ?expr .
      ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
            jolux:title ?title .
    }}
    LIMIT 1
    """
    try:
        r = query(q_meta)
        if r:
            has_sr = bool(val(r[0], "sr"))
            has_title = bool(val(r[0], "title"))
            has_date = bool(val(r[0], "dateDoc") or val(r[0], "dateEIF"))
            has_status = bool(val(r[0], "status"))
            has_genre = bool(val(r[0], "genre"))
            has_resp = bool(val(r[0], "resp"))
            fields = sum([has_sr, has_title, has_date, has_status, has_genre, has_resp])
            t2 = f"PASS ({fields}/6 Felder)"
            meta_detail = f"SR={'✓' if has_sr else '✗'} Title={'✓' if has_title else '✗'} Date={'✓' if has_date else '✗'} Status={'✓' if has_status else '✗'} Genre={'✓' if has_genre else '✗'} Resp={'✓' if has_resp else '✗'}"
        else:
            t2 = "FAIL"
            meta_detail = ""
    except Exception as e:
        t2, meta_detail = f"ERROR: {e}", ""
    results_row["T2_meta"] = t2
    print(f"  T2 Metadaten:      {t2}  {meta_detail}")

    time.sleep(0.3)

    # --- T3: Subdivisions ---
    q_subs = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>
    SELECT ?subType ?typeLabel (COUNT(?sub) AS ?cnt) WHERE {{
      ?sub jolux:legalResourceSubdivisionIsPartOf+ <{eli}> .
      OPTIONAL {{
        ?sub jolux:legalResourceSubdivisionType ?subType .
        ?subType skos:prefLabel ?typeLabel .
        FILTER(LANG(?typeLabel) = "de")
      }}
    }}
    GROUP BY ?subType ?typeLabel
    ORDER BY DESC(?cnt)
    """
    try:
        r = query(q_subs)
        total_subs = sum(int(val(row, "cnt")) for row in r)
        sub_types = ", ".join(f"{val(row, 'typeLabel') or '?'}:{val(row, 'cnt')}" for row in r[:5])
        t3 = f"PASS ({total_subs} subs)" if total_subs > 0 else "FAIL (0 subs)"
    except Exception as e:
        t3, total_subs, sub_types = f"ERROR: {e}", 0, ""
    results_row["T3_subs"] = t3
    results_row["T3_detail"] = sub_types
    print(f"  T3 Subdivisions:   {t3}  {sub_types}")

    time.sleep(0.3)

    # --- T4: Impacts ---
    q_impacts = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT (COUNT(?impact) AS ?cnt) WHERE {{
      ?impact jolux:impactToLegalResource ?target .
      ?target jolux:legalResourceSubdivisionIsPartOf* <{eli}> .
    }}
    """
    try:
        r = query(q_impacts, timeout=90)
        impact_count = int(val(r[0], "cnt")) if r else 0
        t4 = f"PASS ({impact_count} impacts)" if impact_count > 0 else "FAIL (0 impacts)"
    except Exception as e:
        t4, impact_count = f"ERROR: {e}", 0
    results_row["T4_impacts"] = t4
    print(f"  T4 Impacts:        {t4}")

    time.sleep(0.3)

    # --- T5: Mehrsprachigkeit (DE/FR/IT) ---
    q_lang = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?lang WHERE {{
      <{eli}> jolux:isRealizedBy ?expr .
      ?expr jolux:language ?lang .
    }}
    """
    try:
        r = query(q_lang)
        langs = [val(row, "lang").split("/")[-1] for row in r]
        has_de = "DEU" in langs
        has_fr = "FRA" in langs
        has_it = "ITA" in langs
        lang_str = ", ".join(sorted(langs))
        t5 = f"PASS ({len(langs)} Sprachen: {lang_str})" if has_de else f"FAIL ({lang_str})"
    except Exception as e:
        t5, lang_str = f"ERROR: {e}", ""
    results_row["T5_lang"] = t5
    print(f"  T5 Sprachen:       {t5}")

    time.sleep(0.3)

    # --- T6: Vocabulary-Aufloesung ---
    q_vocab = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>
    SELECT ?typeUri ?typeLabel ?statusUri ?statusLabel WHERE {{
      <{eli}> jolux:typeDocument ?typeUri .
      ?typeUri skos:prefLabel ?typeLabel .
      FILTER(LANG(?typeLabel) = "de")
      <{eli}> jolux:inForceStatus ?statusUri .
      ?statusUri skos:prefLabel ?statusLabel .
      FILTER(LANG(?statusLabel) = "de")
    }}
    LIMIT 1
    """
    try:
        r = query(q_vocab)
        if r:
            type_label = val(r[0], "typeLabel")
            status_label = val(r[0], "statusLabel")
            t6 = f"PASS (Typ='{type_label}', Status='{status_label}')"
        else:
            t6 = "FAIL (SKOS-Lookup leer)"
    except Exception as e:
        t6 = f"ERROR: {e}"
    results_row["T6_vocab"] = t6
    print(f"  T6 Vocab-Lookup:   {t6}")

    time.sleep(0.3)

    # --- T7: Zitationen ---
    q_cit = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT (COUNT(?cit) AS ?cnt) WHERE {{
      {{ ?cit jolux:citationFromLegalResource ?src .
         ?src jolux:legalResourceSubdivisionIsPartOf* <{eli}> . }}
      UNION
      {{ ?cit jolux:citationToLegalResource ?tgt .
         ?tgt jolux:legalResourceSubdivisionIsPartOf* <{eli}> . }}
    }}
    """
    try:
        r = query(q_cit, timeout=90)
        cit_count = int(val(r[0], "cnt")) if r else 0
        t7 = f"PASS ({cit_count} cit)" if cit_count > 0 else "NONE (0 cit)"
    except Exception as e:
        t7, cit_count = f"ERROR: {e}", 0
    results_row["T7_citations"] = t7
    print(f"  T7 Zitationen:     {t7}")

    TEST_RESULTS.append(results_row)
    time.sleep(0.5)

# ============================================================
# TEIL 3: OC- und FGA-Dokumente separat testen
# ============================================================

print("\n" + "=" * 70)
print("TEIL 3: OC- und FGA-Dokumente testen")
print("=" * 70)

# OC: Ein Aenderungserlass
Q_OC_SAMPLE = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?eli ?title ?date ?url WHERE {
  ?eli a jolux:Act ;
       jolux:publicationDate ?date ;
       jolux:isRealizedBy ?expr .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:title ?title ;
        jolux:isEmbodiedBy ?man .
  ?man jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> ;
       jolux:isExemplifiedBy ?url .
  FILTER(CONTAINS(STR(?eli), "/eli/oc/"))
  FILTER(?date > "2023-01-01"^^<http://www.w3.org/2001/XMLSchema#date>)
}
ORDER BY DESC(?date)
LIMIT 1
"""

print("\n--- OC-Test ---")
try:
    r = query(Q_OC_SAMPLE)
    if r:
        oc_eli = val(r[0], "eli")
        oc_title = val(r[0], "title")[:70]
        oc_url = val(r[0], "url")
        print(f"  ELI:   {oc_eli}")
        print(f"  Titel: {oc_title}")
        print(f"  XML:   {'✓ vorhanden' if oc_url else '✗ fehlt'}")
        print(f"  URL:   {oc_url[:80]}")
        # Pruefen ob XML downloadbar
        if oc_url:
            resp = requests.head(oc_url, timeout=10, allow_redirects=True)
            print(f"  HTTP:  {resp.status_code} ({resp.headers.get('Content-Type', '?')[:40]})")
    else:
        print("  Kein OC-Eintrag mit XML gefunden!")
except Exception as e:
    print(f"  ERROR: {e}")

# FGA: Ein Bundesblatt-Eintrag
Q_FGA_SAMPLE = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?eli ?title ?date ?url ?genre WHERE {
  ?eli a jolux:Act ;
       jolux:publicationDate ?date ;
       jolux:isRealizedBy ?expr .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:title ?title ;
        jolux:isEmbodiedBy ?man .
  ?man jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> ;
       jolux:isExemplifiedBy ?url .
  OPTIONAL { ?eli jolux:legalResourceGenre ?genre . }
  FILTER(CONTAINS(STR(?eli), "/eli/fga/"))
  FILTER(?date > "2023-01-01"^^<http://www.w3.org/2001/XMLSchema#date>)
}
ORDER BY DESC(?date)
LIMIT 1
"""

print("\n--- FGA-Test ---")
try:
    r = query(Q_FGA_SAMPLE)
    if r:
        fga_eli = val(r[0], "eli")
        fga_title = val(r[0], "title")[:70]
        fga_url = val(r[0], "url")
        fga_genre = val(r[0], "genre")
        print(f"  ELI:   {fga_eli}")
        print(f"  Titel: {fga_title}")
        print(f"  Genre: {fga_genre.split('/')[-1] if fga_genre else '?'}")
        print(f"  XML:   {'✓ vorhanden' if fga_url else '✗ fehlt'}")
        print(f"  URL:   {fga_url[:80]}")
        if fga_url:
            resp = requests.head(fga_url, timeout=10, allow_redirects=True)
            print(f"  HTTP:  {resp.status_code} ({resp.headers.get('Content-Type', '?')[:40]})")
    else:
        print("  Kein FGA-Eintrag mit XML gefunden!")
except Exception as e:
    print(f"  ERROR: {e}")

# ============================================================
# TEIL 4: Zusammenfassung
# ============================================================

print("\n" + "=" * 70)
print("TEIL 4: ZUSAMMENFASSUNG")
print("=" * 70)

print(f"\n{'Dokumenttyp':<40} {'T1':<6} {'T2':<8} {'T3':<8} {'T4':<8} {'T5':<6} {'T6':<6} {'T7':<6}")
print("-" * 90)
for tr in TEST_RESULTS:
    t1 = "✓" if "PASS" in tr.get("T1_frbr", "") else "✗"
    t2 = "✓" if "PASS" in tr.get("T2_meta", "") else "✗"
    t3 = "✓" if "PASS" in tr.get("T3_subs", "") else "✗"
    t4 = "✓" if "PASS" in tr.get("T4_impacts", "") else "✗"
    t5 = "✓" if "PASS" in tr.get("T5_lang", "") else "✗"
    t6 = "✓" if "PASS" in tr.get("T6_vocab", "") else "✗"
    t7 = "✓" if "PASS" in tr.get("T7_citations", "") else "—"
    print(f"{tr['type']:<40} {t1:<6} {t2:<8} {t3:<8} {t4:<8} {t5:<6} {t6:<6} {t7:<6}")

# Zaehle Ergebnisse
total = len(TEST_RESULTS)
t1_pass = sum(1 for tr in TEST_RESULTS if "PASS" in tr.get("T1_frbr", ""))
t2_pass = sum(1 for tr in TEST_RESULTS if "PASS" in tr.get("T2_meta", ""))
t3_pass = sum(1 for tr in TEST_RESULTS if "PASS" in tr.get("T3_subs", ""))
t4_pass = sum(1 for tr in TEST_RESULTS if "PASS" in tr.get("T4_impacts", ""))
t5_pass = sum(1 for tr in TEST_RESULTS if "PASS" in tr.get("T5_lang", ""))
t6_pass = sum(1 for tr in TEST_RESULTS if "PASS" in tr.get("T6_vocab", ""))

print(f"\n{'Test':<30} {'Bestanden':<15} {'Rate':<10}")
print("-" * 55)
print(f"{'T1 FRBR→XML':<30} {t1_pass}/{total:<13} {t1_pass/total*100:.0f}%")
print(f"{'T2 Metadaten':<30} {t2_pass}/{total:<13} {t2_pass/total*100:.0f}%")
print(f"{'T3 Subdivisions':<30} {t3_pass}/{total:<13} {t3_pass/total*100:.0f}%")
print(f"{'T4 Impacts':<30} {t4_pass}/{total:<13} {t4_pass/total*100:.0f}%")
print(f"{'T5 Mehrsprachigkeit':<30} {t5_pass}/{total:<13} {t5_pass/total*100:.0f}%")
print(f"{'T6 Vocab-Aufloesung':<30} {t6_pass}/{total:<13} {t6_pass/total*100:.0f}%")
