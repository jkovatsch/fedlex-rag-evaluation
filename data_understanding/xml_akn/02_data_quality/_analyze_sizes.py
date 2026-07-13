"""Quick analysis of paragraph and article text lengths in EnG XML.

HINWEIS: Dieses Skript analysiert eine einzelne Beispieldatei (EnG).
Die vollstaendige Textlaengen-Analyse ueber alle 15'807 Dateien
liegt in 06_complete_analysis/_comprehensive_akn_analysis.py.

Benoetigte Datei: data/xml/cc/sr730_0_energiegesetz_eng.xml
(oder beliebige CC-Datei als Stichprobe).
"""
import xml.etree.ElementTree as ET
import re
import sys
from pathlib import Path

NS = "{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}"
_project_root = Path(__file__).resolve().parent.parent.parent.parent

# Versuche EnG-Datei zu finden (CC-Sammlung)
_cc_dir = _project_root / "data" / "xml" / "cc"
_eng_candidates = [_project_root / "data" / "xml" / "cc" / "sr730_0_energiegesetz_eng.xml"]
if _cc_dir.exists():
    _eng_candidates.extend(sorted(_cc_dir.glob("*730*")))
_xml_path = None
for _c in _eng_candidates:
    if _c.exists():
        _xml_path = _c
        break

if _xml_path is None:
    # Fallback: erste CC-Datei als Stichprobe
    _cc_dir = _project_root / "data" / "xml" / "cc"
    if _cc_dir.exists():
        _xmls = sorted(_cc_dir.glob("*.xml"))
        if _xmls:
            _xml_path = _xmls[0]

if _xml_path is None:
    print("FEHLER: Keine XML-Datei gefunden in data/xml/cc/", file=sys.stderr)
    sys.exit(1)

print(f"Analysiere: {_xml_path.name}")
tree = ET.parse(str(_xml_path))
root = tree.getroot()

def plain(el):
    parts = []
    if el.text:
        parts.append(el.text)
    for c in el:
        if not isinstance(c.tag, str):
            if c.tail:
                parts.append(c.tail)
            continue
        if c.tag.replace(NS, "") == "authorialNote":
            if c.tail:
                parts.append(c.tail)
            continue
        parts.append(plain(c))
        if c.tail:
            parts.append(c.tail)
    return "".join(parts)

lens = []
for p in root.iter(f"{NS}paragraph"):
    t = re.sub(r"\s+", " ", plain(p)).strip()
    if t and len(t) > 10:
        lens.append(len(t))
print(f"Paragraphs mit Text: {len(lens)}")
print(f"  min: {min(lens)} chars")
print(f"  max: {max(lens)} chars")
print(f"  mean: {sum(lens)//len(lens)} chars")
print(f"  median: {sorted(lens)[len(lens)//2]} chars")
print(f"  < 50 chars: {sum(1 for l in lens if l < 50)}")
print(f"  > 500 chars: {sum(1 for l in lens if l > 500)}")

art_lens = []
for a in root.iter(f"{NS}article"):
    t = re.sub(r"\s+", " ", plain(a)).strip()
    if t and len(t) > 10:
        art_lens.append(len(t))
print(f"\nArticles mit Text: {len(art_lens)}")
print(f"  min: {min(art_lens)} chars")
print(f"  max: {max(art_lens)} chars")
print(f"  mean: {sum(art_lens)//len(art_lens)} chars")
print(f"  median: {sorted(art_lens)[len(art_lens)//2]} chars")
print(f"  > 2000 chars: {sum(1 for l in art_lens if l > 2000)}")
