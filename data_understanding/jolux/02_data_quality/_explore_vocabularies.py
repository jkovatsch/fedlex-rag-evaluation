"""
CRISP-DM Phase 02: Vocabularies (SKOS-Kataloge)
================================================
Exploriert die kontrollierten Vokabulare die JOLux verwendet.
Diese Kataloge loesen Vocabulary-Links (z.B. resource-type/21) in
menschenlesbare Labels auf.

Quelle: fedlex-jolux/doc/vocabularies.md (615 Zeilen)
"""

import requests

ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
HEADERS = {"Accept": "application/sparql-results+json", "User-Agent": "CRISP-DM/JOLux-Exploration"}

def sparql(query: str) -> list[dict]:
    r = requests.get(ENDPOINT, params={"query": query}, headers=HEADERS, timeout=30)
    r.raise_for_status()
    data = r.json()
    return data["results"]["bindings"]

# ── 1. Alle ConceptSchemes (Vokabular-Kataloge) auflisten ──
print("=" * 70)
print("  JOLUX VOCABULARIES – SKOS ConceptSchemes")
print("=" * 70)

q_schemes = """
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?scheme (COUNT(?concept) AS ?count)
WHERE {
    ?concept skos:inScheme ?scheme .
}
GROUP BY ?scheme
ORDER BY DESC(?count)
"""

schemes = sparql(q_schemes)
print(f"\n  Gefunden: {len(schemes)} Vokabular-Kataloge\n")
print(f"  {'Katalog':<65} {'Eintraege':>10}")
print("  " + "-" * 77)

total = 0
for s in schemes:
    uri = s["scheme"]["value"].replace("https://fedlex.data.admin.ch/vocabulary/", "")
    count = int(s["count"]["value"])
    total += count
    print(f"  {uri:<65} {count:>10}")

print("  " + "-" * 77)
print(f"  {'TOTAL':<65} {total:>10}")

# ── 2. Die wichtigsten Kataloge detailliert anzeigen ──
KEY_VOCABS = [
    ("legal-taxonomy", "Rechtsgebiete (SR-Systematik)"),
    ("resource-type", "Dokumenttypen"),
    ("enforcement-status", "In-Kraft-Status"),
    ("impact-of-a-legal-resource-type", "Impact-Typen (Aenderungsarten)"),
    ("subdivision-type", "Subdivision-Typen (Artikel, Kapitel, ...)"),
    ("language", "Sprachen"),
    ("legal-institution", "Institutionen (Departemente, Aemter)"),
]

for vocab_id, desc in KEY_VOCABS:
    print(f"\n{'=' * 70}")
    print(f"  {desc} ({vocab_id})")
    print(f"{'=' * 70}")

    q_detail = f"""
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT ?concept ?label
    WHERE {{
        ?concept skos:inScheme <https://fedlex.data.admin.ch/vocabulary/{vocab_id}> .
        OPTIONAL {{ ?concept skos:prefLabel ?label . FILTER(LANG(?label) = "de") }}
    }}
    ORDER BY ?concept
    LIMIT 30
    """
    entries = sparql(q_detail)
    for e in entries:
        uri = e["concept"]["value"].split("/")[-1]
        label = e.get("label", {}).get("value", "[kein DE-Label]")
        print(f"    {uri:<30} {label}")
    if len(entries) == 30:
        print(f"    ... (abgeschnitten bei 30, weitere vorhanden)")
