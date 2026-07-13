"""
Phase 03 – Temporale Versionierung: Historische Versionen end-to-end testen.

Fragen:
  1. Liefert die FRBR-Kette XML fuer JEDE Consolidation (nicht nur die neueste)?
  2. Wie sieht die Timeline aller EnG-Versionen aus?
  3. Kann man den Textstand 1.1.2020 vs. 1.1.2025 tatsaechlich abrufen?
  4. Unterscheiden sich die XMLs inhaltlich?
"""

import urllib.request
import urllib.parse
import json
from xml.etree import ElementTree as ET

ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
HEADERS = {"Accept": "application/sparql-results+json", "User-Agent": "Fedlex-CRISP/1.0"}
AKN_NS = "http://docs.oasis-open.org/legaldocml/ns/akn/3.0"

def sparql(query: str) -> list[dict]:
    url = f"{ENDPOINT}?query={urllib.parse.quote(query)}"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read())
    return [
        {k: v["value"] for k, v in b.items()}
        for b in data["results"]["bindings"]
    ]

ENG_URI = "https://fedlex.data.admin.ch/eli/cc/2017/762"

# ── 1. Alle Consolidations des EnG ──
print("=" * 70)
print("1. ALLE CONSOLIDATIONS DES EnG (Zeitliche Versionen)")
print("=" * 70)

q1 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?cons ?dateApp WHERE {
    ?cons jolux:isMemberOf <https://fedlex.data.admin.ch/eli/cc/2017/762> ;
          jolux:dateApplicability ?dateApp .
}
ORDER BY ?dateApp
"""
consolidations = sparql(q1)
print(f"\n  Anzahl Consolidations: {len(consolidations)}")
for c in consolidations:
    cons_id = c["cons"].split("/")[-1]
    print(f"    {c['dateApp']}  →  {cons_id}")

# ── 2. FRBR-Kette fuer JEDE Consolidation → XML-URL ──
print("\n" + "=" * 70)
print("2. FRBR-KETTE: XML-URL FUER JEDE CONSOLIDATION")
print("=" * 70)

q2 = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?cons ?dateApp ?url WHERE {
    ?cons jolux:isMemberOf <https://fedlex.data.admin.ch/eli/cc/2017/762> ;
          jolux:dateApplicability ?dateApp ;
          jolux:isRealizedBy ?expr .
    ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
          jolux:isEmbodiedBy ?manif .
    ?manif jolux:isExemplifiedBy ?exemplified .
    FILTER(CONTAINS(STR(?exemplified), "xml"))
    BIND(STR(?exemplified) AS ?url)
}
ORDER BY ?dateApp
"""
versions = sparql(q2)
print(f"\n  Consolidations mit XML-URL: {len(versions)} von {len(consolidations)}")

xml_urls = {}
for v in versions:
    cons_id = v["cons"].split("/")[-1]
    has_url = "url" in v and v["url"]
    url_short = v.get("url", "KEINE")[-60:]
    print(f"    {v['dateApp']}  {cons_id:<12}  XML: {'✅' if has_url else '❌'}  {url_short}")
    if has_url:
        xml_urls[v["dateApp"]] = v["url"]

missing = len(consolidations) - len(versions)
if missing > 0:
    print(f"\n  ⚠️ {missing} Consolidations OHNE XML-URL!")

# ── 3. Stichprobe: 3 Versionen herunterladen und vergleichen ──
print("\n" + "=" * 70)
print("3. STICHPROBE: XML-Vergleich verschiedener Versionen")
print("=" * 70)

# Pick earliest, middle, latest
dates_sorted = sorted(xml_urls.keys())
if len(dates_sorted) >= 3:
    picks = [dates_sorted[0], dates_sorted[len(dates_sorted)//2], dates_sorted[-1]]
elif len(dates_sorted) >= 1:
    picks = [dates_sorted[0], dates_sorted[-1]]
else:
    picks = []
    print("  Keine XML-URLs verfuegbar!")

def count_articles(xml_url: str) -> dict:
    """Download XML and count structural elements."""
    try:
        req = urllib.request.Request(xml_url, headers={"User-Agent": "Fedlex-CRISP/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)
        ns = {"akn": AKN_NS}
        articles = root.findall(".//akn:article", ns)
        paragraphs = root.findall(".//akn:paragraph", ns)
        chapters = root.findall(".//akn:chapter", ns)
        refs = root.findall(".//akn:ref", ns)
        # Get total text length
        text = " ".join(root.itertext())
        return {
            "articles": len(articles),
            "paragraphs": len(paragraphs),
            "chapters": len(chapters),
            "refs": len(refs),
            "text_chars": len(text),
            "xml_bytes": len(xml_bytes),
            "ok": True,
        }
    except Exception as e:
        return {"ok": False, "error": str(e)[:100]}

results = {}
for d in picks:
    url = xml_urls[d]
    print(f"\n  Lade Version {d}...")
    stats = count_articles(url)
    results[d] = stats
    if stats["ok"]:
        print(f"    Artikel:    {stats['articles']}")
        print(f"    Absaetze:   {stats['paragraphs']}")
        print(f"    Kapitel:    {stats['chapters']}")
        print(f"    Refs:       {stats['refs']}")
        print(f"    Textlaenge: {stats['text_chars']:,} Zeichen")
        print(f"    XML-Groesse: {stats['xml_bytes']:,} Bytes")
    else:
        print(f"    ❌ Fehler: {stats['error']}")

# ── 4. Vergleichstabelle ──
if len(results) > 1:
    print("\n" + "=" * 70)
    print("4. VERGLEICHSTABELLE")
    print("=" * 70)
    ok_results = {d: s for d, s in results.items() if s["ok"]}
    if ok_results:
        dates = sorted(ok_results.keys())
        print(f"\n  {'Datum':<14} {'Artikel':>8} {'Absaetze':>10} {'Refs':>6} {'Text (Zeichen)':>16} {'XML (Bytes)':>14}")
        for d in dates:
            s = ok_results[d]
            print(f"  {d:<14} {s['articles']:>8} {s['paragraphs']:>10} {s['refs']:>6} {s['text_chars']:>16,} {s['xml_bytes']:>14,}")

        # Deltas
        first = ok_results[dates[0]]
        last = ok_results[dates[-1]]
        if first["ok"] and last["ok"]:
            print(f"\n  Delta (aelteste → neueste):")
            print(f"    Artikel:    {last['articles'] - first['articles']:+d}")
            print(f"    Absaetze:   {last['paragraphs'] - first['paragraphs']:+d}")
            print(f"    Textlaenge: {last['text_chars'] - first['text_chars']:+,} Zeichen")

# ── 5. Consolidations OHNE XML ──
print("\n" + "=" * 70)
print("5. CONSOLIDATIONS OHNE XML-MANIFESTATION")
print("=" * 70)

cons_with_xml = {v["cons"] for v in versions}
cons_all = {c["cons"] for c in consolidations}
missing_cons = cons_all - cons_with_xml

if missing_cons:
    print(f"\n  {len(missing_cons)} Consolidations ohne XML:")
    # Check what formats they have
    for mc in sorted(missing_cons):
        q5 = f"""
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?format WHERE {{
    <{mc}> jolux:isRealizedBy ?expr .
    ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
          jolux:isEmbodiedBy ?manif .
    ?manif jolux:userFormat ?format .
}}
"""
        formats = sparql(q5)
        fmt_list = [f["format"].split("/")[-1] for f in formats]
        cons_id = mc.split("/")[-1]
        print(f"    {cons_id}: {', '.join(fmt_list) if fmt_list else 'KEINE Formate'}")
else:
    print(f"\n  ✅ Alle {len(cons_all)} Consolidations haben eine XML-Manifestation!")

print("\n✅ Temporale Versionierung Analyse abgeschlossen.")
