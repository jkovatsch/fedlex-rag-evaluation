"""
Phase 02 – Datensemantik: Empirische Pruefung der 4+2 Datumspraedikate.

Fragen:
  1. Wie oft weichen dateEntryInForce und dateApplicability voneinander ab?
  2. Gibt es Gesetze mit dateEndApplicability != dateNoLongerInForce?
  3. Welche Zeitspannen liegen zwischen In-Kraft und Anwendbarkeit?
  4. Gibt es Gesetze, die in Kraft, aber noch nicht anwendbar sind (heute)?
"""

import urllib.request
import urllib.parse
import json
from datetime import date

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

# ── 1. Gesetze mit sowohl dateEntryInForce als auch dateApplicability ──
print("=" * 70)
print("1. VERGLEICH dateEntryInForce vs. dateApplicability")
print("=" * 70)

q1 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?law ?sr ?eif ?app WHERE {
    ?law a jolux:ConsolidationAbstract ;
         jolux:dateEntryInForce ?eif ;
         jolux:dateApplicability ?app ;
         jolux:historicalLegalId ?sr .
    FILTER(?eif != ?app)
}
ORDER BY ?eif
LIMIT 50
"""
rows = sparql(q1)
print(f"\nGesetze mit abweichendem EIF vs. Applicability: {len(rows)} (max 50)")
if rows:
    print(f"{'SR':<18} {'EntryInForce':<14} {'Applicability':<14} {'Delta (Tage)'}")
    for r in rows[:20]:
        eif = date.fromisoformat(r["eif"])
        app = date.fromisoformat(r["app"])
        delta = (app - eif).days
        print(f"{r['sr']:<18} {r['eif']:<14} {r['app']:<14} {delta:>+6}")

# ── 2. Gesamtstatistik: Wie oft ist EIF == Applicability? ──
print("\n" + "=" * 70)
print("2. GESAMTSTATISTIK: dateEntryInForce vs. dateApplicability")
print("=" * 70)

q2_total = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(?law) AS ?total) WHERE {
    ?law a jolux:ConsolidationAbstract ;
         jolux:dateEntryInForce ?eif .
}
"""
q2_both = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(?law) AS ?both) WHERE {
    ?law a jolux:ConsolidationAbstract ;
         jolux:dateEntryInForce ?eif ;
         jolux:dateApplicability ?app .
}
"""
q2_diff = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT (COUNT(?law) AS ?diff) WHERE {
    ?law a jolux:ConsolidationAbstract ;
         jolux:dateEntryInForce ?eif ;
         jolux:dateApplicability ?app .
    FILTER(?eif != ?app)
}
"""
total = int(sparql(q2_total)[0]["total"])
both = int(sparql(q2_both)[0]["both"])
diff = int(sparql(q2_diff)[0]["diff"])
print(f"  Gesetze mit dateEntryInForce:   {total}")
print(f"  Davon auch dateApplicability:   {both} ({100*both/total:.1f}%)")
print(f"  Davon EIF != Applicability:     {diff} ({100*diff/max(both,1):.1f}%)")
print(f"  Davon EIF == Applicability:     {both - diff}")

# ── 3. Ausserkraftsetzung: dateEndApplicability vs. dateNoLongerInForce ──
print("\n" + "=" * 70)
print("3. AUSSERKRAFTSETZUNG: dateEndApplicability vs. dateNoLongerInForce")
print("=" * 70)

q3 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?law ?sr ?endApp ?noForce WHERE {
    ?law a jolux:ConsolidationAbstract ;
         jolux:historicalLegalId ?sr .
    OPTIONAL { ?law jolux:dateEndApplicability ?endApp . }
    OPTIONAL { ?law jolux:dateNoLongerInForce ?noForce . }
    FILTER(BOUND(?endApp) || BOUND(?noForce))
}
LIMIT 100
"""
rows = sparql(q3)
has_both = [r for r in rows if "endApp" in r and "noForce" in r]
only_end = [r for r in rows if "endApp" in r and "noForce" not in r]
only_force = [r for r in rows if "endApp" not in r and "noForce" in r]
diff3 = [r for r in has_both if r.get("endApp") != r.get("noForce")]

print(f"  Total mit mind. einem Ende-Datum (max 100): {len(rows)}")
print(f"  Nur dateEndApplicability:        {len(only_end)}")
print(f"  Nur dateNoLongerInForce:         {len(only_force)}")
print(f"  Beide vorhanden:                 {len(has_both)}")
print(f"  Beide vorhanden UND verschieden: {len(diff3)}")

if diff3:
    print(f"\n  Beispiele mit abweichenden Ende-Daten:")
    for r in diff3[:10]:
        print(f"    {r['sr']:<18}  EndApp={r['endApp']}  NoForce={r['noForce']}")

# ── 4. Aktuell in Kraft aber nicht anwendbar? ──
print("\n" + "=" * 70)
print("4. HEUTE IN KRAFT ABER NOCH NICHT ANWENDBAR?")
print("=" * 70)

today = date.today().isoformat()
q4 = f"""
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?law ?sr ?eif ?app WHERE {{
    ?law a jolux:ConsolidationAbstract ;
         jolux:dateEntryInForce ?eif ;
         jolux:dateApplicability ?app ;
         jolux:historicalLegalId ?sr .
    FILTER(?eif <= "{today}"^^xsd:date && ?app > "{today}"^^xsd:date)
}}
LIMIT 20
"""
rows = sparql(q4)
print(f"  Gesetze in Kraft aber nicht anwendbar (heute {today}): {len(rows)}")
for r in rows[:10]:
    print(f"    {r['sr']:<18} EIF={r['eif']}  App={r['app']}")

# ── 5. Impact-Daten vs. Consolidation-Daten ──
print("\n" + "=" * 70)
print("5. IMPACT-DATUM: legalResourceImpactHasDateEntryInForce")
print("=" * 70)

q5 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?impact ?impDate ?impType WHERE {
    ?impact jolux:impactToLegalResource/jolux:legalResourceSubdivisionIsPartOf
            <https://fedlex.data.admin.ch/eli/cc/2017/762> ;
            jolux:legalResourceImpactHasDateEntryInForce ?impDate ;
            jolux:legalResourceImpactHasType ?impType .
}
ORDER BY ?impDate
LIMIT 30
"""
rows = sparql(q5)
print(f"  Impact-Daten fuer EnG: {len(rows)}")
for r in rows[:15]:
    typ = r["impType"].split("/")[-1]
    print(f"    {r['impDate']}  {typ}")

# ── 6. publicationDate-Varianz ──
print("\n" + "=" * 70)
print("6. publicationDate auf Consolidation-Ebene")
print("=" * 70)

q6 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?cons ?pubDate WHERE {
    <https://fedlex.data.admin.ch/eli/cc/2017/762> jolux:isRealizedBy ?cons .
    ?cons jolux:publicationDate ?pubDate .
}
ORDER BY ?pubDate
"""
rows = sparql(q6)
print(f"  Consolidation-Publikationsdaten fuer EnG: {len(rows)}")
for r in rows:
    cons_id = r["cons"].split("/")[-1]
    print(f"    {cons_id:<12} pubDate={r['pubDate']}")

print("\n✅ Datensemantik-Analyse abgeschlossen.")
