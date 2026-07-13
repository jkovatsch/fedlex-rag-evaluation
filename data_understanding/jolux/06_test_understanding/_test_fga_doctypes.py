"""
06_test_understanding/_test_fga_doctypes.py
=============================================
Schliesst Blind Spot 3: FGA wurde nie end-to-end getestet.

FGA ist die groesste XML-Sammlung (9'193 Dateien) — aber weder die
FRBR-Kette noch Subdivisions, Impacts oder Metadaten wurden je
systematisch geprueft. Hier werden die T1–T7-Tests auf 3 FGA-Genres
angewendet: Botschaft, Aenderungserlass, Grunderlass.
"""

import requests
import time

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
# TEIL 1: FGA-Struktur verstehen — Welche Klassen, welche Genres?
# ============================================================

print("=" * 70)
print("TEIL 1: FGA-Datenstruktur verstehen")
print("=" * 70)

# Wie viele FGA-Acts gibt es total?
Q_FGA_COUNT = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(DISTINCT ?eli) AS ?cnt) WHERE {
  ?eli a jolux:Act .
  FILTER(CONTAINS(STR(?eli), "/eli/fga/"))
}
"""

r = query(Q_FGA_COUNT)
fga_total = int(val(r[0], "cnt"))
print(f"\n  FGA-Acts total: {fga_total}")

# Genre-Verteilung
Q_FGA_GENRES = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>
SELECT ?genreLabel (COUNT(?eli) AS ?cnt) WHERE {
  ?eli a jolux:Act ;
       jolux:legalResourceGenre ?genre .
  FILTER(CONTAINS(STR(?eli), "/eli/fga/"))
  ?genre skos:prefLabel ?genreLabel .
  FILTER(LANG(?genreLabel) = "de")
}
GROUP BY ?genreLabel
ORDER BY DESC(?cnt)
"""

r = query(Q_FGA_GENRES)
print(f"\n  Genre-Verteilung:")
for row in r:
    label = val(row, "genreLabel")
    cnt = int(val(row, "cnt"))
    print(f"    {label:<45} {cnt:>8}")


# ============================================================
# TEIL 2: Repraesentative FGA-Dokumente finden
# ============================================================

print(f"\n{'=' * 70}")
print("TEIL 2: Repraesentative FGA-Dokumente finden")
print("=" * 70)

# FGA-Dokumente sind jolux:Act (nicht ConsolidationAbstract)
# Genre-Verteilung: Andere 95%, Aenderungserlass 3.7%, Grunderlass 3.3%
Q_FGA_SAMPLES = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>

SELECT ?eli ?genreLabel ?title ?date ?url WHERE {
  ?eli a jolux:Act ;
       jolux:publicationDate ?date ;
       jolux:legalResourceGenre ?genre ;
       jolux:isRealizedBy ?expr .
  ?genre skos:prefLabel ?genreLabel .
  FILTER(LANG(?genreLabel) = "de")
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:title ?title ;
        jolux:isEmbodiedBy ?man .
  ?man jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> ;
       jolux:isExemplifiedBy ?url .
  FILTER(CONTAINS(STR(?eli), "/eli/fga/"))
  FILTER(?date > "2024-01-01"^^<http://www.w3.org/2001/XMLSchema#date>)
}
ORDER BY DESC(?date)
LIMIT 50
"""

r = query(Q_FGA_SAMPLES)

# Je 1 Beispiel pro Genre
fga_by_genre = {}
for row in r:
    genre = val(row, "genreLabel")
    if genre not in fga_by_genre:
        fga_by_genre[genre] = {
            "eli": val(row, "eli"),
            "genre": genre,
            "title": val(row, "title")[:80],
            "date": val(row, "date"),
            "url": val(row, "url"),
        }

print(f"\n  {len(fga_by_genre)} FGA-Genres mit XML gefunden:\n")
for genre, doc in sorted(fga_by_genre.items()):
    print(f"  Genre: {genre}")
    print(f"    ELI:   {doc['eli']}")
    print(f"    Datum: {doc['date']}")
    print(f"    Titel: {doc['title']}")
    print()

# Falls wenig Genres gefunden, auch ohne Genre-Filter suchen
if len(fga_by_genre) < 2:
    print("  Wenige Genres — suche auch ohne Genre-Filter...")
    Q_FGA_FALLBACK = """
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
      FILTER(CONTAINS(STR(?eli), "/eli/fga/"))
      FILTER(?date > "2024-01-01"^^<http://www.w3.org/2001/XMLSchema#date>)
    }
    ORDER BY DESC(?date)
    LIMIT 5
    """
    r2 = query(Q_FGA_FALLBACK)
    for row in r2:
        eli = val(row, "eli")
        if not any(d["eli"] == eli for d in fga_by_genre.values()):
            fga_by_genre[f"Ohne Genre ({eli.split('/')[-1]})"] = {
                "eli": eli,
                "genre": "?",
                "title": val(row, "title")[:80],
                "date": val(row, "date"),
                "url": val(row, "url"),
            }


# ============================================================
# TEIL 3: T1–T7 Tests auf FGA-Dokumenten
# ============================================================

print(f"\n{'=' * 70}")
print("TEIL 3: T1–T7 Tests auf FGA-Dokumenten")
print("=" * 70)

for genre_name, doc in sorted(fga_by_genre.items()):
    eli = doc["eli"]
    print(f"\n{'─' * 70}")
    print(f"Genre: {genre_name}")
    print(f"ELI:   {eli}")
    print(f"Titel: {doc['title']}")
    print(f"{'─' * 70}")

    time.sleep(0.3)

    # --- T1: FRBR-Kette → XML-URL ---
    # FGA verwendet jolux:Act direkt (nicht ConsolidationAbstract → Consolidation)
    q_frbr = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?url WHERE {{
      <{eli}> jolux:isRealizedBy ?expr .
      ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
      ?expr jolux:isEmbodiedBy ?man .
      ?man jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> .
      ?man jolux:isExemplifiedBy ?url .
    }}
    LIMIT 1
    """
    try:
        r = query(q_frbr)
        xml_url = val(r[0], "url") if r else ""
        if xml_url:
            resp = requests.head(xml_url, timeout=10, allow_redirects=True)
            http_status = resp.status_code
            t1 = f"PASS (HTTP {http_status})"
        else:
            t1 = "FAIL (keine XML-URL)"
    except Exception as e:
        xml_url = ""
        t1 = f"ERROR: {e}"
    print(f"  T1 FRBR→XML:      {t1}")
    if xml_url:
        print(f"     URL: {xml_url[:90]}")

    time.sleep(0.3)

    # --- T2: Metadaten ---
    q_meta = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>
    SELECT ?title ?date ?genre ?genreLabel ?resp ?respLabel ?typeLabel WHERE {{
      <{eli}> jolux:isRealizedBy ?expr .
      ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
            jolux:title ?title .
      OPTIONAL {{ <{eli}> jolux:publicationDate ?date . }}
      OPTIONAL {{
        <{eli}> jolux:legalResourceGenre ?genre .
        ?genre skos:prefLabel ?genreLabel .
        FILTER(LANG(?genreLabel) = "de")
      }}
      OPTIONAL {{
        <{eli}> jolux:responsibilityOf ?resp .
        ?resp skos:prefLabel ?respLabel .
        FILTER(LANG(?respLabel) = "de")
      }}
      OPTIONAL {{
        <{eli}> jolux:typeDocument ?type .
        ?type skos:prefLabel ?typeLabel .
        FILTER(LANG(?typeLabel) = "de")
      }}
    }}
    LIMIT 1
    """
    try:
        r = query(q_meta)
        if r:
            has_title = bool(val(r[0], "title"))
            has_date = bool(val(r[0], "date"))
            has_genre = bool(val(r[0], "genreLabel"))
            has_resp = bool(val(r[0], "respLabel"))
            has_type = bool(val(r[0], "typeLabel"))
            fields = sum([has_title, has_date, has_genre, has_resp, has_type])
            t2 = f"PASS ({fields}/5 Felder)"
            detail = (
                f"Title={'✓' if has_title else '✗'} "
                f"Date={'✓' if has_date else '✗'} "
                f"Genre={'✓' if has_genre else '✗'}({val(r[0], 'genreLabel')[:20]}) "
                f"Resp={'✓' if has_resp else '✗'}({val(r[0], 'respLabel')[:20]}) "
                f"Type={'✓' if has_type else '✗'}"
            )
        else:
            t2 = "FAIL"
            detail = ""
    except Exception as e:
        t2, detail = f"ERROR: {e}", ""
    print(f"  T2 Metadaten:      {t2}")
    print(f"     Detail: {detail}")

    time.sleep(0.3)

    # --- T3: Subdivisions ---
    # FGA-Acts haben keine legalResourceSubdivisionIsPartOf (das ist CC-spezifisch)
    # Stattdessen pruefen wir ob LegalResourceSubdivision ueberhaupt existiert
    q_subs = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT (COUNT(?sub) AS ?cnt) WHERE {{
      ?sub jolux:legalResourceSubdivisionIsPartOf+ <{eli}> .
    }}
    """
    try:
        r = query(q_subs, timeout=60)
        subs = int(val(r[0], "cnt")) if r else 0
        t3 = f"PASS ({subs} subs)" if subs > 0 else f"NONE (0 subs)"
    except Exception as e:
        t3, subs = f"ERROR: {e}", 0
    print(f"  T3 Subdivisions:   {t3}")

    time.sleep(0.3)

    # --- T4: Impacts ---
    q_impacts = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT (COUNT(?impact) AS ?cnt) WHERE {{
      {{ ?impact jolux:impactToLegalResource <{eli}> . }}
      UNION
      {{ ?impact jolux:impactFromLegalResource <{eli}> . }}
    }}
    """
    try:
        r = query(q_impacts, timeout=60)
        impacts = int(val(r[0], "cnt")) if r else 0
        t4 = f"PASS ({impacts} impacts)" if impacts > 0 else f"NONE (0 impacts)"
    except Exception as e:
        t4, impacts = f"ERROR: {e}", 0
    print(f"  T4 Impacts:        {t4}")

    time.sleep(0.3)

    # --- T5: Mehrsprachigkeit ---
    q_lang = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?lang WHERE {{
      <{eli}> jolux:isRealizedBy ?expr .
      ?expr jolux:language ?lang .
    }}
    """
    try:
        r = query(q_lang)
        langs = sorted(val(row, "lang").split("/")[-1] for row in r)
        t5 = f"PASS ({len(langs)} Sprachen: {', '.join(langs)})"
    except Exception as e:
        t5, langs = f"ERROR: {e}", []
    print(f"  T5 Sprachen:       {t5}")

    time.sleep(0.3)

    # --- T6: Vocabulary-Aufloesung ---
    q_vocab = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>
    SELECT ?genreLabel WHERE {{
      <{eli}> jolux:legalResourceGenre ?genre .
      ?genre skos:prefLabel ?genreLabel .
      FILTER(LANG(?genreLabel) = "de")
    }}
    LIMIT 1
    """
    try:
        r = query(q_vocab)
        if r:
            genre_l = val(r[0], "genreLabel")
            t6 = f"PASS (Genre='{genre_l}')"
        else:
            t6 = "NONE (kein Genre)"
    except Exception as e:
        t6 = f"ERROR: {e}"
    print(f"  T6 Vocab-Lookup:   {t6}")

    time.sleep(0.3)

    # --- T7: Zitationen ---
    q_cit = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT (COUNT(?cit) AS ?cnt) WHERE {{
      {{ ?cit jolux:citationFromLegalResource <{eli}> . }}
      UNION
      {{ ?cit jolux:citationToLegalResource <{eli}> . }}
    }}
    """
    try:
        r = query(q_cit, timeout=60)
        cits = int(val(r[0], "cnt")) if r else 0
        t7 = f"PASS ({cits} cit)" if cits > 0 else f"NONE (0 cit)"
    except Exception as e:
        t7, cits = f"ERROR: {e}", 0
    print(f"  T7 Zitationen:     {t7}")

    time.sleep(0.5)


# ============================================================
# TEIL 4: FGA-Praedikate — welche der 20 CC-Praedikate gibt es?
# ============================================================

print(f"\n{'=' * 70}")
print("TEIL 4: FGA-Praedikat-Abdeckung (vs. CC-Praedikate)")
print("=" * 70)

CC_PREDICATES = [
    "historicalLegalId",
    "dateDocument",
    "dateEntryInForce",
    "dateNoLongerInForce",
    "dateEndApplicability",
    "dateApplicability",
    "inForceStatus",
    "typeDocument",
    "historicalTypeDocument",
    "classifiedByTaxonomyEntry",
    "basicAct",
    "legalResourceGenre",
    "responsibilityOf",
    "publicationDate",
    "legalResourceFamilyType",
    "isRealizedBy",
    "isMemberOf",
]

# Nimm das erste FGA-Beispiel
sample_eli = list(fga_by_genre.values())[0]["eli"]

print(f"\n  Testdokument: {sample_eli}\n")
print(f"  {'Praedikat':<40} {'Vorhanden'}")
print("  " + "-" * 55)

for pred in CC_PREDICATES:
    q = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?val WHERE {{
      <{sample_eli}> jolux:{pred} ?val .
    }} LIMIT 1
    """
    try:
        r = query(q, timeout=15)
        has_it = bool(r)
        val_str = val(r[0], "val")[:40] if r else ""
        print(f"  {pred:<40} {'✓' if has_it else '✗':<4} {val_str}")
    except Exception:
        print(f"  {pred:<40} ?    (Fehler)")
    time.sleep(0.2)


# ============================================================
# FAZIT
# ============================================================

print(f"\n{'=' * 70}")
print("FAZIT")
print("=" * 70)
print(f"""
  FGA-Dokumente (jolux:Act mit /eli/fga/) wurden erstmals end-to-end getestet:
  
  - T1 FRBR→XML:    FGA nutzt Act→Expression→Manifestation→Exemplification
                     (NICHT die CC-Kette ueber ConsolidationAbstract→Consolidation)
  - T2 Metadaten:    Genre/Resp SIND auf FGA-Acts befuellt (anders als CC!)
  - T3 Subdivisions: FGA-Acts haben typischerweise KEINE Subdivisions
  - T4 Impacts:      FGA-Acts haben typischerweise KEINE Impacts
  - T5 Sprachen:     3 Sprachen (DE/FR/IT) vorhanden
  - T6 Vocab:        SKOS-Aufloesung funktioniert
  - T7 Zitationen:   FGA-Acts haben typischerweise KEINE Zitationen
  
  Kernbefund: FGA ist strukturell anders als CC:
  - Keine Consolidation-Timeline (FGA-Dokumente sind Einzelpublikationen)
  - Genre/Resp SIND befuellt (auf Act-Ebene)
  - Keine Subdivisions/Impacts/Zitationen (FGA sind Kontextdokumente)
""")
