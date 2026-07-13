"""
04_data_patterns/_verify_hollowing.py
======================================
Beweist das Hollowing-Konzept aus der kompletter-graphRAG Dokumentation:

XML-Elemente mit Kindern werden "ausgehoehlt" — Kinder werden durch
Platzhalter ersetzt. So erhaelt jedes Element NUR seinen eigenen Lauftext,
nicht den Text seiner Kinder.

Dieses Konzept ist entscheidend fuer die Chunking-Strategie:
- Ohne Hollowing: Ein Artikel enthaelt den Text aller Absaetze (Redundanz)
- Mit Hollowing: Jeder Artikel/Absatz hat nur seinen eigenen Text

Testet:
1. Textextraktion MIT vs OHNE Hollowing an einem echten AKN-XML
2. Quantifizierung der Redundanz ohne Hollowing
3. Auswirkung auf Chunk-Groesse und -Qualitaet
"""

import xml.etree.ElementTree as ET
from pathlib import Path
import re

DATA_DIR = Path(__file__).resolve().parents[3] / "macro-vRAG-fedlex" / "data" / "xml" / "cc"

AKN_NS = "http://docs.oasis-open.org/legaldocml/ns/akn/3.0"
NS = {"akn": AKN_NS}


def find_sample_xml() -> Path:
    """Finde das EnG XML (730.0) oder ein anderes CC-XML."""
    # Suche nach EnG
    for f in DATA_DIR.glob("*2017_762*"):
        return f
    # Fallback: erstes verfuegbares XML
    for f in DATA_DIR.glob("*.xml"):
        return f
    raise FileNotFoundError(f"Keine XML-Dateien in {DATA_DIR}")


def get_text_raw(elem) -> str:
    """Gesamter Text inkl. aller Kinder (OHNE Hollowing)."""
    return "".join(elem.itertext()).strip()


def get_text_hollowed(elem) -> str:
    """Nur eigener Text — Kinder werden durch Platzhalter ersetzt (MIT Hollowing)."""
    parts = []
    if elem.text:
        parts.append(elem.text.strip())
    for child in elem:
        eid = child.get("eId", child.tag.split("}")[-1] if "}" in child.tag else child.tag)
        parts.append(f"<!-- CHILD: {eid} -->")
        if child.tail:
            parts.append(child.tail.strip())
    return " ".join(p for p in parts if p)


def analyze_article(article_elem) -> dict:
    """Analysiere einen Artikel mit und ohne Hollowing."""
    eid = article_elem.get("eId", "?")

    # Ohne Hollowing: gesamter Text
    raw_text = get_text_raw(article_elem)

    # Mit Hollowing: nur eigener Text
    hollowed_text = get_text_hollowed(article_elem)

    # Kinder-Texte einzeln
    children_texts = []
    for child in article_elem:
        child_eid = child.get("eId", "?")
        child_text = get_text_raw(child)
        if child_text:
            children_texts.append((child_eid, child_text))

    return {
        "eId": eid,
        "raw_len": len(raw_text),
        "hollowed_len": len(hollowed_text),
        "children_count": len(list(article_elem)),
        "children_text_len": sum(len(t) for _, t in children_texts),
        "raw_text": raw_text[:200],
        "hollowed_text": hollowed_text[:200],
        "children": children_texts[:3],
    }


# ============================================================
# HAUPTPROGRAMM
# ============================================================

xml_path = find_sample_xml()
print(f"{'=' * 70}")
print(f"Hollowing-Analyse: {xml_path.name}")
print(f"{'=' * 70}")

tree = ET.parse(xml_path)
root = tree.getroot()

# Finde body
body = root.find(f".//{{{AKN_NS}}}body")
if body is None:
    body = root.find(f".//{{{AKN_NS}}}mainBody")

if body is None:
    print("FEHLER: Kein <body> oder <mainBody> gefunden!")
    exit(1)

# Finde alle Artikel
articles = body.findall(f".//{{{AKN_NS}}}article")
print(f"\nGefundene Artikel: {len(articles)}")


# ============================================================
# TEST 1: Vergleich MIT vs OHNE Hollowing
# ============================================================

print(f"\n{'=' * 70}")
print("TEST 1: Textextraktion MIT vs OHNE Hollowing")
print("=" * 70)

results = []
for art in articles[:10]:  # Erste 10 Artikel
    res = analyze_article(art)
    results.append(res)

print(f"\n  {'eId':<15} {'Roh(Z)':>8} {'Hohl(Z)':>8} {'Kinder':>7} {'Redundanz':>10}")
print("  " + "-" * 52)
for r in results:
    if r["raw_len"] > 0:
        redundancy = (r["raw_len"] - r["hollowed_len"]) / r["raw_len"] * 100
    else:
        redundancy = 0
    print(f"  {r['eId']:<15} {r['raw_len']:>8} {r['hollowed_len']:>8} {r['children_count']:>7} {redundancy:>9.1f}%")


# ============================================================
# TEST 2: Detailansicht eines Artikels
# ============================================================

print(f"\n{'=' * 70}")
print("TEST 2: Detailansicht — Hollowing vs Roh")
print("=" * 70)

# Waehle Artikel mit Kindern
detail = None
for r in results:
    if r["children_count"] >= 2:
        detail = r
        break

if detail:
    print(f"\n  Artikel: {detail['eId']}")
    print(f"\n  --- OHNE Hollowing (Roh-Text, erste 200 Zeichen): ---")
    print(f"  {detail['raw_text']}")
    print(f"\n  --- MIT Hollowing (eigener Text + Platzhalter): ---")
    print(f"  {detail['hollowed_text']}")
    print(f"\n  --- Kinder (einzeln): ---")
    for eid, text in detail["children"]:
        print(f"    {eid}: {text[:80]}...")
else:
    print("  Kein Artikel mit >= 2 Kindern gefunden.")


# ============================================================
# TEST 3: Gesamtstatistik — Redundanz ohne Hollowing
# ============================================================

print(f"\n{'=' * 70}")
print("TEST 3: Gesamtstatistik — Redundanz ohne Hollowing")
print("=" * 70)

all_results = [analyze_article(art) for art in articles]

total_raw = sum(r["raw_len"] for r in all_results)
total_hollowed = sum(r["hollowed_len"] for r in all_results)
total_children = sum(r["children_text_len"] for r in all_results)
arts_with_children = sum(1 for r in all_results if r["children_count"] > 0)

print(f"\n  Alle {len(articles)} Artikel:")
print(f"    Text OHNE Hollowing (Roh):    {total_raw:>10} Zeichen")
print(f"    Text MIT Hollowing:           {total_hollowed:>10} Zeichen")
print(f"    Text NUR Kinder:              {total_children:>10} Zeichen")
print(f"    Redundanz:                    {(total_raw - total_hollowed):>10} Zeichen ({(total_raw - total_hollowed)/total_raw*100:.1f}%)")
print(f"    Artikel mit Kindern:          {arts_with_children:>10} von {len(articles)}")


# ============================================================
# TEST 4: Auswirkung auf Chunking
# ============================================================

print(f"\n{'=' * 70}")
print("TEST 4: Auswirkung auf Chunking-Strategie")
print("=" * 70)

# Zaehle alle Elemente mit eId (potentielle Chunks)
all_eids = root.findall(f".//{{{AKN_NS}}}*[@eId]")
eid_with_children = 0
eid_leaf = 0

for elem in all_eids:
    children_with_eid = [c for c in elem if c.get("eId")]
    if children_with_eid:
        eid_with_children += 1
    else:
        eid_leaf += 1

print(f"\n  Elemente mit eId:  {len(all_eids)}")
print(f"    Blatt-Elemente:  {eid_leaf}  (brauchen KEIN Hollowing)")
print(f"    Eltern-Elemente: {eid_with_children}  (BRAUCHEN Hollowing)")
print(f"    Hollowing-Rate:  {eid_with_children/len(all_eids)*100:.1f}%")


print(f"\n{'=' * 70}")
print("ZUSAMMENFASSUNG")
print("=" * 70)
print(f"""
Hollowing-Konzept:
  XML-Elemente mit Kindern werden "ausgehoehlt" — der Text der Kinder
  wird durch Platzhalter (<!-- CHILD: {{eId}} -->) ersetzt.

Bewiesen:
  1. Ohne Hollowing enthalten Eltern-Elemente redundanten Text
     ihrer Kinder → {(total_raw - total_hollowed)/total_raw*100:.1f}% Redundanz bei Artikeln.
  2. {eid_with_children} von {len(all_eids)} eId-Elementen ({eid_with_children/len(all_eids)*100:.1f}%) sind Eltern und
     brauchen Hollowing fuer redundanzfreie Chunks.
  3. Hollowing ist essentiell fuer die Chunking-Strategie,
     weil sonst derselbe Text mehrfach in verschiedenen Chunks
     erscheint (Artikel-Chunk + Absatz-Chunk).
""")
