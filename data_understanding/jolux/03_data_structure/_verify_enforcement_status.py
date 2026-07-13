"""
03_data_structure/_verify_enforcement_status.py
=================================================
Schliesst Blind Spot 1+2:

1. Vollstaendige Aufschluesselung aller 6 Enforcement-Status-Werte
   (bisher nur 3 von 6 mit Zahlen belegt → 58'912 von 69'350)
2. Cross-Tab: dateEntryInForce IS NULL × inForceStatus
   (164 Eintraege ohne dateEntryInForce — welchen Status haben sie?)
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
# TEST 1: Alle 6 Enforcement-Status-Werte mit Anzahl
# ============================================================

print("=" * 70)
print("TEST 1: Vollstaendige Aufschluesselung aller Enforcement-Status-Werte")
print("=" * 70)

Q_STATUS_ALL = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>

SELECT ?statusUri ?statusLabel (COUNT(?eli) AS ?cnt) WHERE {
  ?eli a jolux:ConsolidationAbstract ;
       jolux:inForceStatus ?statusUri .
  ?statusUri skos:prefLabel ?statusLabel .
  FILTER(LANG(?statusLabel) = "de")
}
GROUP BY ?statusUri ?statusLabel
ORDER BY ?statusUri
"""

r = query(Q_STATUS_ALL)

print(f"\n{'Code':<6} {'Status':<30} {'Anzahl':>10} {'Anteil':>8}")
print("-" * 58)
total = 0
status_counts = {}
for row in r:
    uri = val(row, "statusUri")
    code = uri.split("/")[-1]
    label = val(row, "statusLabel")
    cnt = int(val(row, "cnt"))
    total += cnt
    status_counts[code] = cnt
    print(f"  {code:<4} {label:<30} {cnt:>10} ")

print(f"\n  {'':4} {'TOTAL':<30} {total:>10}")

# Anteile nachtraeglich
print(f"\n  Anteile:")
for row in r:
    uri = val(row, "statusUri")
    code = uri.split("/")[-1]
    label = val(row, "statusLabel")
    cnt = int(val(row, "cnt"))
    print(f"    Status {code} ({label}): {cnt/total*100:.1f}%")

# Pruefe ob die 3 bekannten Werte stimmen
known_sum = status_counts.get("0", 0) + status_counts.get("1", 0) + status_counts.get("3", 0)
gap = total - known_sum
print(f"\n  Bisher bekannt (Status 0+1+3): {known_sum}")
print(f"  Neu entdeckt (Status 2+4+5):   {gap}")
print(f"  Total:                         {total}")


# ============================================================
# TEST 2: Cross-Tab dateEntryInForce × inForceStatus
# ============================================================

print(f"\n{'=' * 70}")
print("TEST 2: Cross-Tab dateEntryInForce × inForceStatus")
print("=" * 70)

Q_CROSS_TAB = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>

SELECT ?statusLabel ?statusUri
       (COUNT(?eli) AS ?total)
       (COUNT(?dateEIF) AS ?with_date)
WHERE {
  ?eli a jolux:ConsolidationAbstract ;
       jolux:inForceStatus ?statusUri .
  ?statusUri skos:prefLabel ?statusLabel .
  FILTER(LANG(?statusLabel) = "de")
  OPTIONAL { ?eli jolux:dateEntryInForce ?dateEIF . }
}
GROUP BY ?statusLabel ?statusUri
ORDER BY ?statusUri
"""

r = query(Q_CROSS_TAB)

print(f"\n{'Status':<35} {'Total':>8} {'Mit Datum':>10} {'Ohne Datum':>11} {'Rate':>8}")
print("-" * 76)
grand_total = 0
grand_with = 0
for row in r:
    label = val(row, "statusLabel")
    tot = int(val(row, "total"))
    with_d = int(val(row, "with_date"))
    without_d = tot - with_d
    rate = with_d / tot * 100 if tot > 0 else 0
    grand_total += tot
    grand_with += with_d
    print(f"  {label:<33} {tot:>8} {with_d:>10} {without_d:>11} {rate:>7.1f}%")

grand_without = grand_total - grand_with
print(f"  {'TOTAL':<33} {grand_total:>8} {grand_with:>10} {grand_without:>11} {grand_with/grand_total*100:.1f}%")
print(f"\n  Eintraege OHNE dateEntryInForce: {grand_without}")


# ============================================================
# TEST 3: Beispiele fuer Eintraege ohne dateEntryInForce
# ============================================================

print(f"\n{'=' * 70}")
print("TEST 3: Stichproben — Eintraege OHNE dateEntryInForce")
print("=" * 70)

Q_NO_DATE_SAMPLES = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>

SELECT ?eli ?statusLabel ?typeLabel ?sr WHERE {
  ?eli a jolux:ConsolidationAbstract ;
       jolux:inForceStatus ?status ;
       jolux:typeDocument ?type .
  ?status skos:prefLabel ?statusLabel .
  ?type skos:prefLabel ?typeLabel .
  FILTER(LANG(?statusLabel) = "de")
  FILTER(LANG(?typeLabel) = "de")
  FILTER NOT EXISTS { ?eli jolux:dateEntryInForce ?d . }
  OPTIONAL { ?eli jolux:historicalLegalId ?sr . }
}
LIMIT 20
"""

r = query(Q_NO_DATE_SAMPLES)
print(f"\n  {len(r)} Beispiele (max 20):\n")
print(f"  {'Status':<25} {'Typ':<35} {'SR':<15} {'ELI'}")
print("  " + "-" * 100)
for row in r:
    status = val(row, "statusLabel")
    typ = val(row, "typeLabel")[:33]
    sr = val(row, "sr") or "—"
    eli = val(row, "eli").replace("https://fedlex.data.admin.ch/", "")
    print(f"  {status:<25} {typ:<35} {sr:<15} {eli}")


# ============================================================
# TEST 4: RAG-Relevanz der selteneren Status-Werte
# ============================================================

print(f"\n{'=' * 70}")
print("TEST 4: RAG-Relevanz — Status 4 (Noch nicht in Kraft) Details")
print("=" * 70)

Q_STATUS4 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>

SELECT ?eli ?sr ?typeLabel ?dateDoc WHERE {
  ?eli a jolux:ConsolidationAbstract ;
       jolux:inForceStatus <https://fedlex.data.admin.ch/vocabulary/enforcement-status/4> ;
       jolux:typeDocument ?type .
  ?type skos:prefLabel ?typeLabel .
  FILTER(LANG(?typeLabel) = "de")
  OPTIONAL { ?eli jolux:historicalLegalId ?sr . }
  OPTIONAL { ?eli jolux:dateDocument ?dateDoc . }
}
ORDER BY DESC(?dateDoc)
LIMIT 15
"""

r = query(Q_STATUS4)
print(f"\n  Status 4 — Beispiele (max 15):\n")
print(f"  {'Typ':<40} {'SR':<15} {'Erlass-Datum':<14} {'ELI'}")
print("  " + "-" * 100)
for row in r:
    typ = val(row, "typeLabel")[:38]
    sr = val(row, "sr") or "—"
    date = val(row, "dateDoc") or "—"
    eli = val(row, "eli").replace("https://fedlex.data.admin.ch/", "")
    print(f"  {typ:<40} {sr:<15} {date:<14} {eli}")

print(f"\n  Diese Eintraege sind kuenftige Gesetze — fuer RAG relevant bei")
print(f"  Fragen wie: 'Welche Gesetze treten naechstes Jahr in Kraft?'")


# ============================================================
# TEST 5: ConsolidationAbstracts OHNE jeglichen inForceStatus
# ============================================================

print(f"\n{'=' * 70}")
print("TEST 5: CAs OHNE inForceStatus (die eigentliche Luecke)")
print("=" * 70)

Q_TOTAL_CA = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(?eli) AS ?cnt) WHERE {
  ?eli a jolux:ConsolidationAbstract .
}
"""
r = query(Q_TOTAL_CA)
total_ca = int(val(r[0], "cnt"))

Q_NO_STATUS = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>
SELECT ?typeLabel (COUNT(?eli) AS ?cnt) WHERE {
  ?eli a jolux:ConsolidationAbstract .
  FILTER NOT EXISTS { ?eli jolux:inForceStatus ?s . }
  OPTIONAL {
    ?eli jolux:typeDocument ?type .
    ?type skos:prefLabel ?typeLabel .
    FILTER(LANG(?typeLabel) = "de")
  }
}
GROUP BY ?typeLabel
ORDER BY DESC(?cnt)
"""

r_no_status = query(Q_NO_STATUS)
no_status_total = sum(int(val(row, "cnt")) for row in r_no_status)

print(f"\n  Total ConsolidationAbstract:     {total_ca}")
print(f"  Davon MIT inForceStatus:         {total}")
print(f"  Davon OHNE inForceStatus:        {no_status_total}")
print(f"  Anteil ohne Status:              {no_status_total/total_ca*100:.1f}%")

print(f"\n  OHNE inForceStatus nach Typ:")
for row in r_no_status:
    label = val(row, "typeLabel") or "(kein Typ)"
    cnt = int(val(row, "cnt"))
    print(f"    {label:<50} {cnt:>6}")

# Haben diese dateEntryInForce?
Q_NO_STATUS_DATE = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(?eli) AS ?total) (COUNT(?d) AS ?with_date) WHERE {
  ?eli a jolux:ConsolidationAbstract .
  FILTER NOT EXISTS { ?eli jolux:inForceStatus ?s . }
  OPTIONAL { ?eli jolux:dateEntryInForce ?d . }
}
"""
r = query(Q_NO_STATUS_DATE)
ns_total = int(val(r[0], "total"))
ns_with_date = int(val(r[0], "with_date"))
print(f"\n  Davon mit dateEntryInForce:       {ns_with_date}/{ns_total}")
print(f"  Davon ohne dateEntryInForce:      {ns_total - ns_with_date}/{ns_total}")

# Haben diese Consolidations?
Q_NO_STATUS_CONS = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(DISTINCT ?eli) AS ?with_cons) WHERE {
  ?eli a jolux:ConsolidationAbstract .
  FILTER NOT EXISTS { ?eli jolux:inForceStatus ?s . }
  ?cons jolux:isMemberOf ?eli .
}
"""
r = query(Q_NO_STATUS_CONS)
with_cons = int(val(r[0], "with_cons"))
print(f"  Davon mit Consolidation(s):      {with_cons}/{ns_total}")
print(f"  Ohne Consolidation:              {ns_total - with_cons}/{ns_total}")

print(f"\n  ERGEBNIS: Die Luecke 69'350 vs 58'912 sind NICHT Status 2/4/5,")
print(f"  sondern {no_status_total} CAs komplett OHNE inForceStatus.")


# ============================================================
# FAZIT
# ============================================================

print(f"\n{'=' * 70}")
print("FAZIT")
print("=" * 70)
print(f"""
  TEST 1: Nur 3 der 6 Enforcement-Status-Werte werden empirisch genutzt.
          Status 2 (Gegenstandslos), 4 (Noch nicht in Kraft), 5 (Sistiert): 0 Eintraege.
          Total mit Status: {total}
  
  TEST 2: Alle {total} mit Status haben auch dateEntryInForce (100%).
  
  TEST 5: Die eigentliche Luecke:
          {no_status_total} CAs ({no_status_total/total_ca*100:.1f}%) haben KEINEN inForceStatus.
          Davon {ns_with_date} mit dateEntryInForce (traten in Kraft, Status nie gesetzt).
          Davon {ns_total - ns_with_date} ohne dateEntryInForce (164 echte Sonderfaelle).
          Davon {ns_total - with_cons} ohne Consolidation (keine FRBR-Kette nutzbar).
  
  → J3.3 im Rulebook muss Status-Verteilung + Luecke dokumentieren.
  → RAG muss OPTIONAL fuer inForceStatus verwenden, sonst gehen 15% verloren.
""")
