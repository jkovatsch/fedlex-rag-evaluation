"""Identify edge case documents: no body, level-only, no articles."""
import xml.etree.ElementTree as ET
import os, re
from pathlib import Path

NS = "{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}"
_project_root = Path(__file__).resolve().parent.parent.parent.parent
base = _project_root / "data" / "xml"

no_body = {"cc": [], "oc": [], "fga": []}
level_only = {"cc": [], "oc": [], "fga": []}
components_only = {"cc": [], "oc": [], "fga": []}

for coll in ("cc", "oc", "fga"):
    d = base / coll
    for f in sorted(os.listdir(d)):
        if not f.endswith(".xml"):
            continue
        tree = ET.parse(str(d / f))
        root = tree.getroot()

        has_body = root.find(f".//{NS}body") is not None
        has_main = root.find(f".//{NS}mainBody") is not None
        has_article = root.find(f".//{NS}article") is not None
        has_level = root.find(f".//{NS}level") is not None
        has_comp = root.find(f".//{NS}components") is not None

        if not has_body and not has_main:
            no_body[coll].append(f)
        if has_level and not has_article:
            level_only[coll].append(f)
        if has_comp and not has_article and not has_level:
            components_only[coll].append(f)

print("=== Dokumente OHNE body/mainBody ===")
for coll in ("cc", "oc", "fga"):
    print(f"\n{coll.upper()}: {len(no_body[coll])} Dateien")
    for f in no_body[coll][:5]:
        print(f"  {f}")

print("\n\n=== Dokumente NUR mit level (ohne article) ===")
for coll in ("cc", "oc", "fga"):
    print(f"\n{coll.upper()}: {len(level_only[coll])} Dateien")
    for f in level_only[coll][:5]:
        print(f"  {f}")

print("\n\n=== Dokumente NUR mit components (ohne article/level) ===")
for coll in ("cc", "oc", "fga"):
    print(f"\n{coll.upper()}: {len(components_only[coll])} Dateien")
    for f in components_only[coll][:5]:
        print(f"  {f}")

# Schaue in ein Beispiel ohne body
print("\n\n=== STRUKTUR Beispiel: CC ohne body ===")
if no_body["cc"]:
    fp = base / "cc" / no_body["cc"][0]
    tree = ET.parse(str(fp))
    root = tree.getroot()
    print(f"Datei: {no_body['cc'][0]}")
    def show(el, depth=0, maxdepth=4):
        if depth > maxdepth: return
        tag = el.tag.replace(NS, "")
        eid = el.get("eId", "")
        text_preview = ""
        if el.text and el.text.strip():
            text_preview = el.text.strip()[:60]
        extra = f' eId="{eid}"' if eid else ""
        extra += f' → "{text_preview}"' if text_preview else ""
        print(f"{'  ' * depth}<{tag}{extra}>")
        for child in el:
            show(child, depth + 1, maxdepth)
    show(root)

print("\n\n=== STRUKTUR Beispiel: FGA mit level (ohne article) ===")
if level_only["fga"]:
    fp = base / "fga" / level_only["fga"][0]
    tree = ET.parse(str(fp))
    root = tree.getroot()
    print(f"Datei: {level_only['fga'][0]}")
    def show2(el, depth=0, maxdepth=5):
        if depth > maxdepth: return
        tag = el.tag.replace(NS, "")
        eid = el.get("eId", "")
        text_preview = ""
        if el.text and el.text.strip():
            text_preview = el.text.strip()[:60]
        extra = f' eId="{eid}"' if eid else ""
        extra += f' → "{text_preview}"' if text_preview else ""
        print(f"{'  ' * depth}<{tag}{extra}>")
        for child in el:
            show2(child, depth + 1, maxdepth)
    show2(root)

print("\n\n=== STRUKTUR Beispiel: OC mit level (ohne article) ===")
if level_only["oc"]:
    fp = base / "oc" / level_only["oc"][0]
    tree = ET.parse(str(fp))
    root = tree.getroot()
    print(f"Datei: {level_only['oc'][0]}")
    def show3(el, depth=0, maxdepth=5):
        if depth > maxdepth: return
        tag = el.tag.replace(NS, "")
        eid = el.get("eId", "")
        text_preview = ""
        if el.text and el.text.strip():
            text_preview = el.text.strip()[:60]
        extra = f' eId="{eid}"' if eid else ""
        extra += f' → "{text_preview}"' if text_preview else ""
        print(f"{'  ' * depth}<{tag}{extra}>")
        for child in el:
            show3(child, depth + 1, maxdepth)
    show3(root)
