"""
Phase 05 – Mehrsprachigkeit: FR/IT-Verfuegbarkeit und eId-Konsistenz.

Fragen:
  1. Haben alle CC-Gesetze XML in allen 3 Sprachen (DE/FR/IT)?
  2. Sind die eIds identisch ueber die Sprachversionen?
  3. Unterscheiden sich Textlaengen zwischen Sprachen?
  4. Gibt es Sprachversionen mit Qualitaetsproblemen?
"""

import urllib.request
import urllib.parse
import json
from xml.etree import ElementTree as ET

ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
HEADERS = {"Accept": "application/sparql-results+json", "User-Agent": "Fedlex-CRISP/1.0"}
AKN_NS = "http://docs.oasis-open.org/legaldocml/ns/akn/3.0"

LANGUAGES = {
    "DEU": "http://publications.europa.eu/resource/authority/language/DEU",
    "FRA": "http://publications.europa.eu/resource/authority/language/FRA",
    "ITA": "http://publications.europa.eu/resource/authority/language/ITA",
}

def sparql(query: str) -> list[dict]:
    url = f"{ENDPOINT}?query={urllib.parse.quote(query)}"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read())
    return [
        {k: v["value"] for k, v in b.items()}
        for b in data["results"]["bindings"]
    ]

# ── 1. Sprachverfuegbarkeit ueber alle CC-Gesetze ──
print("=" * 70)
print("1. SPRACHVERFUEGBARKEIT: XML pro Sprache (Stichprobe CC)")
print("=" * 70)

q1 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?lang (COUNT(DISTINCT ?law) AS ?cnt) WHERE {
    ?law a jolux:ConsolidationAbstract .
    ?cons jolux:isMemberOf ?law ;
          jolux:dateApplicability ?d ;
          jolux:isRealizedBy ?expr .
    ?expr jolux:language ?lang ;
          jolux:isEmbodiedBy ?manif .
    ?manif jolux:isExemplifiedBy ?exemplified .
    FILTER(CONTAINS(STR(?exemplified), "xml"))
}
GROUP BY ?lang
ORDER BY DESC(?cnt)
"""
rows = sparql(q1)
print(f"\n  CC-Gesetze mit XML pro Sprache (neueste Consolidation):")
for r in rows:
    lang = r["lang"].split("/")[-1]
    print(f"    {lang}: {int(r['cnt']):,} Gesetze")

# ── 2. Gesetze MIT DE aber OHNE FR oder IT ──
print("\n" + "=" * 70)
print("2. GESETZE MIT DEU-XML ABER OHNE FRA ODER ITA")
print("=" * 70)

q2 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?law ?sr (GROUP_CONCAT(DISTINCT ?langLabel; separator=",") AS ?langs) WHERE {
    ?law a jolux:ConsolidationAbstract ;
         jolux:historicalLegalId ?sr .
    ?cons jolux:isMemberOf ?law ;
          jolux:isRealizedBy ?expr .
    ?expr jolux:language ?lang ;
          jolux:isEmbodiedBy ?manif .
    ?manif jolux:isExemplifiedBy ?exemplified .
    FILTER(CONTAINS(STR(?exemplified), "xml"))
    BIND(STRAFTER(STR(?lang), "language/") AS ?langLabel)
}
GROUP BY ?law ?sr
HAVING (
    CONTAINS(GROUP_CONCAT(DISTINCT ?langLabel; separator=","), "DEU") &&
    (!CONTAINS(GROUP_CONCAT(DISTINCT ?langLabel; separator=","), "FRA") ||
     !CONTAINS(GROUP_CONCAT(DISTINCT ?langLabel; separator=","), "ITA"))
)
LIMIT 20
"""
rows = sparql(q2)
print(f"\n  Gesetze mit DE aber nicht alle 3 Sprachen: {len(rows)} (max 20)")
for r in rows[:10]:
    print(f"    {r['sr']:<18} Sprachen: {r['langs']}")

# ── 3. eId-Vergleich DE vs. FR vs. IT fuer EnG ──
print("\n" + "=" * 70)
print("3. eId-VERGLEICH: EnG in DE vs. FR vs. IT")
print("=" * 70)

# Get XML URL for each language (newest consolidation)
def get_xml_url(lang_uri: str) -> str | None:
    q = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?url WHERE {{
        ?cons jolux:isMemberOf <https://fedlex.data.admin.ch/eli/cc/2017/762> ;
              jolux:dateApplicability ?d ;
              jolux:isRealizedBy ?expr .
        ?expr jolux:language <{lang_uri}> ;
              jolux:isEmbodiedBy ?manif .
        ?manif jolux:isExemplifiedBy ?exemplified .
        FILTER(CONTAINS(STR(?exemplified), "xml"))
        BIND(STR(?exemplified) AS ?url)
    }}
    ORDER BY DESC(?d) LIMIT 1
    """
    rows = sparql(q)
    return rows[0]["url"] if rows else None

def extract_eids(xml_url: str) -> tuple[set, int, int]:
    """Download XML, return (set of eIds, article count, text length)."""
    req = urllib.request.Request(xml_url, headers={"User-Agent": "Fedlex-CRISP/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        xml_bytes = resp.read()
    root = ET.fromstring(xml_bytes)
    ns = {"akn": AKN_NS}
    eids = set()
    for elem in root.iter():
        eid = elem.get("eId")
        if eid:
            eids.add(eid)
    articles = len(root.findall(".//akn:article", ns))
    text = " ".join(root.itertext())
    return eids, articles, len(text)

lang_data = {}
for lang_code, lang_uri in LANGUAGES.items():
    url = get_xml_url(lang_uri)
    if url:
        print(f"\n  Lade {lang_code}...")
        eids, articles, text_len = extract_eids(url)
        lang_data[lang_code] = {"eids": eids, "articles": articles, "text_len": text_len, "url": url}
        print(f"    Artikel: {articles}, eIds: {len(eids)}, Textlaenge: {text_len:,} Zeichen")
    else:
        print(f"\n  ❌ {lang_code}: Kein XML verfuegbar!")

# ── 4. eId-Konsistenz ──
if len(lang_data) >= 2:
    print("\n" + "=" * 70)
    print("4. eId-KONSISTENZ ZWISCHEN SPRACHEN")
    print("=" * 70)

    langs = list(lang_data.keys())
    for i in range(len(langs)):
        for j in range(i + 1, len(langs)):
            l1, l2 = langs[i], langs[j]
            e1, e2 = lang_data[l1]["eids"], lang_data[l2]["eids"]
            common = e1 & e2
            only1 = e1 - e2
            only2 = e2 - e1
            print(f"\n  {l1} vs. {l2}:")
            print(f"    Gemeinsam:    {len(common)}")
            print(f"    Nur {l1}:     {len(only1)}")
            print(f"    Nur {l2}:     {len(only2)}")
            if only1:
                examples = sorted(only1)[:5]
                print(f"    Beispiele nur {l1}: {examples}")
            if only2:
                examples = sorted(only2)[:5]
                print(f"    Beispiele nur {l2}: {examples}")

# ── 5. Textlaengen-Vergleich ──
if len(lang_data) >= 2:
    print("\n" + "=" * 70)
    print("5. TEXTLAENGEN-VERGLEICH")
    print("=" * 70)
    
    print(f"\n  {'Sprache':<8} {'Artikel':>8} {'eIds':>8} {'Textlaenge':>14} {'Ratio zu DE':>12}")
    de_len = lang_data.get("DEU", {}).get("text_len", 1)
    for lang, data in sorted(lang_data.items()):
        ratio = data["text_len"] / de_len
        print(f"  {lang:<8} {data['articles']:>8} {len(data['eids']):>8} {data['text_len']:>14,} {ratio:>12.2f}")

# ── 6. Romanisch (RM) und Englisch (ENG)? ──
print("\n" + "=" * 70)
print("6. WEITERE SPRACHEN: RM, ENG?")
print("=" * 70)

for extra_lang, extra_code in [("RMR", "Rätoromanisch"), ("ENG", "Englisch")]:
    q6 = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT (COUNT(DISTINCT ?law) AS ?cnt) WHERE {{
        ?law a jolux:ConsolidationAbstract .
        ?cons jolux:isMemberOf ?law ;
              jolux:isRealizedBy ?expr .
        ?expr jolux:language <http://publications.europa.eu/resource/authority/language/{extra_lang}> .
    }}
    """
    rows = sparql(q6)
    cnt = int(rows[0]["cnt"]) if rows else 0
    print(f"  {extra_code} ({extra_lang}): {cnt} Gesetze mit Expression")

print("\n✅ Mehrsprachigkeits-Analyse abgeschlossen.")
