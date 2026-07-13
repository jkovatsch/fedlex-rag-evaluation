"""
Phase 04 – Dual-Method Changes: Alt vs. Neu-Methode fuer Aenderungserfassung.

Fragen:
  1. Wie viele Impacts nutzen impactToLegalResourceComment (alt) vs. LegalResourceSubdivision (neu)?
  2. Welche informationSource-Werte gibt es, und wie verteilen sie sich?
  3. Gibt es Qualitaetsunterschiede zwischen den Quellsystemen?
  4. Ab welchem Jahr wechselt das System?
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

# ── 1. Verteilung informationSource ──
print("=" * 70)
print("1. VERTEILUNG jolux:informationSource")
print("=" * 70)

q1 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?source (COUNT(?impact) AS ?cnt) WHERE {
    ?impact a jolux:LegalResourceImpact ;
            jolux:informationSource ?source .
}
GROUP BY ?source
ORDER BY DESC(?cnt)
"""
rows = sparql(q1)
total = sum(int(r["cnt"]) for r in rows)
print(f"\n  Total Impacts mit informationSource: {total}")
for r in rows:
    src = r["source"].split("/")[-1]
    cnt = int(r["cnt"])
    print(f"    {src:<40} {cnt:>8}  ({100*cnt/total:.1f}%)")

# ── 2. Alt-Methode: impactToLegalResourceComment ──
print("\n" + "=" * 70)
print("2. ALT-METHODE: impactToLegalResourceComment (Freitext)")
print("=" * 70)

q2 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(?impact) AS ?withComment) WHERE {
    ?impact a jolux:LegalResourceImpact ;
            jolux:impactToLegalResourceComment ?comment .
}
"""
q2b = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?comment ?source WHERE {
    ?impact a jolux:LegalResourceImpact ;
            jolux:impactToLegalResourceComment ?comment .
    OPTIONAL { ?impact jolux:informationSource ?source . }
    FILTER(lang(?comment) = "de")
}
LIMIT 15
"""
cnt_comment = int(sparql(q2)[0]["withComment"])
print(f"  Impacts mit impactToLegalResourceComment: {cnt_comment}")

examples = sparql(q2b)
print(f"\n  Beispiele (max 15):")
for e in examples:
    src = e.get("source", "N/A").split("/")[-1]
    comment = e["comment"][:80]
    print(f"    [{src:<30}] {comment}")

# ── 3. Neu-Methode: strukturierte LegalResourceSubdivision ──
print("\n" + "=" * 70)
print("3. NEU-METHODE: impactToLegalResource → LegalResourceSubdivision")
print("=" * 70)

q3 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(DISTINCT ?impact) AS ?withSubdiv) WHERE {
    ?impact a jolux:LegalResourceImpact ;
            jolux:impactToLegalResource ?subdiv .
    ?subdiv a jolux:LegalResourceSubdivision .
}
"""
cnt_subdiv = int(sparql(q3)[0]["withSubdiv"])
print(f"  Impacts mit strukturierter Subdivision: {cnt_subdiv}")

# ── 4. Ueberschneidung: Impacts mit BEIDEN Methoden ──
print("\n" + "=" * 70)
print("4. UEBERSCHNEIDUNG: Impacts mit Comment UND Subdivision")
print("=" * 70)

q4 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(DISTINCT ?impact) AS ?both) WHERE {
    ?impact a jolux:LegalResourceImpact ;
            jolux:impactToLegalResourceComment ?comment ;
            jolux:impactToLegalResource ?subdiv .
    ?subdiv a jolux:LegalResourceSubdivision .
}
"""
cnt_both = int(sparql(q4)[0]["both"])
only_comment = cnt_comment - cnt_both
only_subdiv = cnt_subdiv - cnt_both
print(f"  Nur Comment (alt):        {only_comment}")
print(f"  Nur Subdivision (neu):    {only_subdiv}")
print(f"  Beide:                    {cnt_both}")

# ── 5. Zeitlicher Uebergang: Wann wechselt das System? ──
print("\n" + "=" * 70)
print("5. ZEITLICHER UEBERGANG: Ab wann dominiert Neu-Methode?")
print("=" * 70)

q5 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?year (COUNT(?impact) AS ?cnt) WHERE {
    ?impact a jolux:LegalResourceImpact ;
            jolux:impactToLegalResourceComment ?comment ;
            jolux:legalResourceImpactHasDateEntryInForce ?d .
    BIND(SUBSTR(STR(?d), 1, 4) AS ?year)
}
GROUP BY ?year
ORDER BY ?year
"""
rows_old = sparql(q5)

q5b = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?year (COUNT(DISTINCT ?impact) AS ?cnt) WHERE {
    ?impact a jolux:LegalResourceImpact ;
            jolux:impactToLegalResource/a jolux:LegalResourceSubdivision ;
            jolux:legalResourceImpactHasDateEntryInForce ?d .
    FILTER NOT EXISTS { ?impact jolux:impactToLegalResourceComment ?c . }
    BIND(SUBSTR(STR(?d), 1, 4) AS ?year)
}
GROUP BY ?year
ORDER BY ?year
"""
rows_new = sparql(q5b)

old_by_year = {r["year"]: int(r["cnt"]) for r in rows_old}
new_by_year = {r["year"]: int(r["cnt"]) for r in rows_new}
all_years = sorted(set(list(old_by_year.keys()) + list(new_by_year.keys())))

print(f"  {'Jahr':<6} {'Alt (Comment)':<16} {'Neu (Subdivision)':<20} {'Dominant'}")
for y in all_years[-30:]:  # letzte 30 Jahre
    o = old_by_year.get(y, 0)
    n = new_by_year.get(y, 0)
    dom = "ALT" if o > n else ("NEU" if n > o else "GLEICH")
    print(f"  {y:<6} {o:<16} {n:<20} {dom}")

# ── 6. EnG-spezifisch: Welche Methode? ──
print("\n" + "=" * 70)
print("6. EnG: WELCHE METHODE PRO IMPACT?")
print("=" * 70)

q6 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?impact ?impDate ?source ?comment ?subdiv WHERE {
    ?impact jolux:impactToLegalResource ?target .
    {
        ?target jolux:legalResourceSubdivisionIsPartOf <https://fedlex.data.admin.ch/eli/cc/2017/762> .
    } UNION {
        ?target a jolux:ConsolidationAbstract .
        FILTER(?target = <https://fedlex.data.admin.ch/eli/cc/2017/762>)
    }
    OPTIONAL { ?impact jolux:legalResourceImpactHasDateEntryInForce ?impDate . }
    OPTIONAL { ?impact jolux:informationSource ?source . }
    OPTIONAL { ?impact jolux:impactToLegalResourceComment ?comment . FILTER(lang(?comment) = "de") }
    OPTIONAL { ?target jolux:legalResourceSubdivisionType ?subdiv . }
}
ORDER BY ?impDate
LIMIT 30
"""
rows = sparql(q6)
print(f"  EnG-Impacts: {len(rows)}")
for r in rows[:20]:
    d = r.get("impDate", "???")[:10]
    src = r.get("source", "N/A").split("/")[-1][:25]
    com = r.get("comment", "–")[:40]
    sub = r.get("subdiv", "–").split("/")[-1]
    print(f"    {d}  src={src:<25} subdiv={sub:<10} comment={com}")

print("\n✅ Dual-Method Changes Analyse abgeschlossen.")
