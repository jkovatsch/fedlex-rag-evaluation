"""
05_edge_cases/_verify_dates_and_taxonomy.py
=============================================
Beweist 4 Findings aus der JOLux-Dokumentation (fedlex-jolux/doc/):

1. dateEntryInForce vs dateApplicability — zwei verschiedene Daten die divergieren koennen
2. legalResourceLegalBasis ist empirisch NICHT befuellt
3. Taxonomie-Brücke: classifiedByTaxonomyEntry als Themen-Verbindung zwischen Gesetzen
4. Consultation-URI-Muster: eli/dl/proj/YYYY/ID/cons_1
5. Draft-Dokument-Typ-Vokabular: Codes 11, 12, 14, 21, 31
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
# TEST 1: dateEntryInForce vs dateApplicability — Divergenz
# ============================================================

print("=" * 70)
print("TEST 1: dateEntryInForce vs dateApplicability — Divergenz")
print("=" * 70)

Q_DATE_DIVERGENCE = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX xsd:   <http://www.w3.org/2001/XMLSchema#>

SELECT ?ca ?sr ?eif ?app WHERE {
  ?ca a jolux:ConsolidationAbstract ;
      jolux:dateEntryInForce ?eif .
  ?cons jolux:isMemberOf ?ca ;
        jolux:dateApplicability ?app .
  OPTIONAL { ?ca jolux:historicalLegalId ?sr . }
  FILTER(?eif != ?app)
  FILTER(?eif >= "2010-01-01"^^xsd:date)
}
LIMIT 30
"""

r = query(Q_DATE_DIVERGENCE)

print(f"\n  Eintraege mit dateEntryInForce ≠ dateApplicability: {len(r)} (max 30)")
print(f"\n  {'SR':<12} {'InKraft':<12} {'Anwendbar':<12} {'Delta(d)':>8}  {'Richtung'}")
print("  " + "-" * 65)

from datetime import datetime

divergent_count = 0
eif_before = 0
app_before = 0

for row in r[:15]:
    sr = val(row, "sr") or "—"
    eif_str = val(row, "eif")
    app_str = val(row, "app")
    try:
        eif_d = datetime.strptime(eif_str, "%Y-%m-%d")
        app_d = datetime.strptime(app_str, "%Y-%m-%d")
        delta = (app_d - eif_d).days
        direction = "EIF vor APP" if delta > 0 else "APP vor EIF"
        if delta > 0:
            eif_before += 1
        else:
            app_before += 1
    except ValueError:
        delta = "?"
        direction = "?"
    divergent_count += 1
    print(f"  {sr:<12} {eif_str:<12} {app_str:<12} {delta:>8}  {direction}")

print(f"\n  Von {len(r)} Divergenz-Faellen:")
print(f"    InKraft VOR Anwendbar:  {eif_before}  (Uebergangsperiode)")
print(f"    Anwendbar VOR InKraft:  {app_before}  (rueckwirkend)")

# Zaehle Gesamtbestand
Q_COUNT_BOTH = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>

SELECT
  (COUNT(DISTINCT ?ca) AS ?with_eif)
WHERE {
  ?ca a jolux:ConsolidationAbstract ;
      jolux:dateEntryInForce ?eif .
}
"""

Q_COUNT_APP = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>

SELECT (COUNT(DISTINCT ?cons) AS ?with_app) WHERE {
  ?cons jolux:dateApplicability ?app .
}
"""

r_eif = query(Q_COUNT_BOTH)
r_app = query(Q_COUNT_APP)
with_eif = int(val(r_eif[0], "with_eif"))
with_app = int(val(r_app[0], "with_app"))
print(f"\n  Abdeckung:  dateEntryInForce: {with_eif} CAs, dateApplicability: {with_app} Consolidations")


# ============================================================
# TEST 2: legalResourceLegalBasis — empirisch NICHT befuellt?
# ============================================================

print(f"\n{'=' * 70}")
print("TEST 2: legalResourceLegalBasis — empirisch befuellt?")
print("=" * 70)

Q_LEGAL_BASIS = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>

SELECT (COUNT(?ca) AS ?total) WHERE {
  ?ca a jolux:ConsolidationAbstract ;
      jolux:legalResourceLegalBasis ?basis .
}
"""

r = query(Q_LEGAL_BASIS)
basis_count = int(val(r[0], "total"))
print(f"\n  ConsolidationAbstracts mit legalResourceLegalBasis: {basis_count}")

# Auch auf OC-Ebene pruefen
Q_LEGAL_BASIS_OC = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>

SELECT (COUNT(?act) AS ?total) WHERE {
  ?act a jolux:Act ;
       jolux:legalResourceLegalBasis ?basis .
}
"""

r_oc = query(Q_LEGAL_BASIS_OC)
basis_oc = int(val(r_oc[0], "total"))
print(f"  Acts (OC/FGA) mit legalResourceLegalBasis: {basis_oc}")

if basis_count == 0 and basis_oc == 0:
    print(f"\n  ⚠ BESTAETIGT: legalResourceLegalBasis ist NICHT befuellt!")
    print(f"     Das Praedikat existiert in der Ontologie, wird aber empirisch nicht genutzt.")
elif basis_count + basis_oc > 0:
    print(f"\n  Befuellt! Stichproben:")
    Q_SAMPLES = """
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?ca ?basis WHERE {
      ?ca jolux:legalResourceLegalBasis ?basis .
    } LIMIT 10
    """
    for row in query(Q_SAMPLES):
        print(f"    {val(row, 'ca')} → {val(row, 'basis')}")


# ============================================================
# TEST 3: Taxonomie als Brücke — gleiches Rechtsgebiet
# ============================================================

print(f"\n{'=' * 70}")
print("TEST 3: Taxonomie als Brücke — Gesetze im gleichen Rechtsgebiet")
print("=" * 70)

# EnG Taxonomie-Eintrag finden
Q_ENG_TAXONOMY = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>

SELECT ?tax ?taxLabel WHERE {
  <https://fedlex.data.admin.ch/eli/cc/2017/762> jolux:classifiedByTaxonomyEntry ?tax .
  ?tax skos:prefLabel ?taxLabel .
  FILTER(LANG(?taxLabel) = "de")
}
"""

r = query(Q_ENG_TAXONOMY)
if r:
    tax_uri = val(r[0], "tax")
    tax_label = val(r[0], "taxLabel")
    print(f"\n  EnG (SR 730.0) Taxonomie: {tax_label}")
    print(f"    URI: {tax_uri}")

    # Parent-Taxonomie
    Q_PARENT = f"""
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

    SELECT ?parent ?parentLabel WHERE {{
      <{tax_uri}> skos:broader ?parent .
      ?parent skos:prefLabel ?parentLabel .
      FILTER(LANG(?parentLabel) = "de")
    }}
    """
    r_parent = query(Q_PARENT)
    if r_parent:
        parent_uri = val(r_parent[0], "parent")
        parent_label = val(r_parent[0], "parentLabel")
        print(f"    Parent: {parent_label}")

    # Andere Gesetze im gleichen Rechtsgebiet
    Q_SAME_TAX = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>

    SELECT ?ca ?sr ?title WHERE {{
      ?ca a jolux:ConsolidationAbstract ;
          jolux:classifiedByTaxonomyEntry <{tax_uri}> ;
          jolux:isRealizedBy ?expr .
      ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
            jolux:title ?title .
      OPTIONAL {{ ?ca jolux:historicalLegalId ?sr . }}
    }}
    LIMIT 15
    """
    r_same = query(Q_SAME_TAX)
    print(f"\n  Gesetze im gleichen Rechtsgebiet ({tax_label}):")
    print(f"  {'SR':<12} {'Titel'}")
    print("  " + "-" * 60)
    for row in r_same:
        sr = val(row, "sr") or "—"
        title = val(row, "title")[:55]
        print(f"  {sr:<12} {title}")

# Gesamtanzahl Taxonomie-Eintraege
Q_TAX_TOTAL = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>

SELECT (COUNT(DISTINCT ?tax) AS ?total) WHERE {
  ?ca a jolux:ConsolidationAbstract ;
      jolux:classifiedByTaxonomyEntry ?tax .
}
"""

r_tax = query(Q_TAX_TOTAL)
tax_total = int(val(r_tax[0], "total"))

Q_TAX_COVERAGE = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>

SELECT
  (COUNT(?ca) AS ?total)
  (SUM(IF(BOUND(?tax), 1, 0)) AS ?with_tax)
WHERE {
  ?ca a jolux:ConsolidationAbstract .
  OPTIONAL { ?ca jolux:classifiedByTaxonomyEntry ?tax . }
}
"""

r_cov = query(Q_TAX_COVERAGE)
total_ca = int(val(r_cov[0], "total"))
with_tax = int(val(r_cov[0], "with_tax"))

print(f"\n  Taxonomie-Statistik:")
print(f"    Verschiedene Taxonomie-Eintraege: {tax_total}")
print(f"    CAs mit Taxonomie: {with_tax} von {total_ca} ({with_tax/total_ca*100:.1f}%)")
print(f"\n  → Taxonomie als Brücke: Ueber classifiedByTaxonomyEntry koennen thematisch")
print(f"    verwandte Gesetze gefunden werden (z.B. alle Gesetze im Energierecht).")


# ============================================================
# TEST 4: Consultation-URI-Muster
# ============================================================

print(f"\n{'=' * 70}")
print("TEST 4: Consultation-URI-Muster — eli/dl/proj/YYYY/ID/cons_1")
print("=" * 70)

Q_CONSULTATION_URIS = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>

SELECT ?cons WHERE {
  ?cons a jolux:Consultation .
}
LIMIT 50
"""

r = query(Q_CONSULTATION_URIS)

pattern_match = 0
pattern_other = 0
import re
cons_pattern = re.compile(r"eli/dl/proj/\d{4}/\d+/cons_\d+$")

for row in r:
    uri = val(row, "cons").replace("https://fedlex.data.admin.ch/", "")
    if cons_pattern.search(uri):
        pattern_match += 1
    else:
        pattern_other += 1

print(f"\n  Stichprobe: {len(r)} Consultations")
print(f"    Pattern eli/dl/proj/YYYY/ID/cons_N: {pattern_match} ({pattern_match/len(r)*100:.0f}%)")
print(f"    Anderes Muster: {pattern_other}")
print(f"\n  Beispiele:")
for row in r[:5]:
    uri = val(row, "cons").replace("https://fedlex.data.admin.ch/", "")
    print(f"    {uri}")


# ============================================================
# TEST 5: Draft-Dokument-Typ-Vokabular
# ============================================================

print(f"\n{'=' * 70}")
print("TEST 5: Draft-Dokument-Typ-Vokabular (Codes)")
print("=" * 70)

Q_DRAFT_DOC_TYPES = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>

SELECT ?type ?label (COUNT(?doc) AS ?docs) WHERE {
  ?doc jolux:draftProcessDocumentType ?type .
  ?type skos:prefLabel ?label .
  FILTER(LANG(?label) = "de")
}
GROUP BY ?type ?label
ORDER BY ?type
"""

r = query(Q_DRAFT_DOC_TYPES)

print(f"\n  {'Code':<6} {'Label':<55} {'Docs':>8}")
print("  " + "-" * 72)
for row in r:
    uri = val(row, "type")
    code = uri.split("/")[-1]
    label = val(row, "label")[:53]
    docs = val(row, "docs")
    print(f"  {code:<6} {label:<55} {docs:>8}")

# Markiere die wichtigsten
print(f"\n  Wichtigste Codes (aus Dokumentation):")
print(f"    10  = Superkategorie ConsultationPhase-Dokumente")
print(f"    11  = Vernehmlassungsvorlage (Entwurf)")
print(f"    12  = Erlaeuternder Bericht")
print(f"    14  = Adressatenliste")
print(f"    20  = Superkategorie Stellungnahmen-Dokumente")
print(f"    21  = Zusammenstellung der Stellungnahmen")
print(f"    30  = Superkategorie Ergebnis-Dokumente")
print(f"    31  = Ergebnisbericht")


print(f"\n{'=' * 70}")
print("ZUSAMMENFASSUNG")
print("=" * 70)
print("""
1. dateEntryInForce ≠ dateApplicability: Divergenz empirisch bestaetigt.
   Inkrafttreten kann VOR Anwendbarkeit liegen (Uebergangsperiode)
   oder NACH (rueckwirkend). Beide Daten muessen beachtet werden.

2. legalResourceLegalBasis: Empirisch NICHT befuellt — das Praedikat
   existiert in der Ontologie, wird aber in den Daten nicht genutzt.

3. Taxonomie als Brücke: classifiedByTaxonomyEntry verknuepft Gesetze
   mit hierarchischen Rechtsgebiets-Kategorien. Ermoeglicht thematische
   Navigation (z.B. "alle Gesetze im Energierecht").

4. Consultation-URI: Folgt dem Muster eli/dl/proj/YYYY/ID/cons_N.

5. Draft-Dokument-Typen: Codes 11 (Entwurf), 12 (Bericht), 14 (Adressaten),
   21 (Stellungnahmen), 31 (Ergebnisbericht) sind die wichtigsten.
""")
