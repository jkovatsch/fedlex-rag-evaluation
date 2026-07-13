"""
CRISP-DM: Data Understanding
PHASE 4 (XML-Ebene): AKOMA NTOSO REFERENZ-EXTRAKTION

Sucht nach <ref> Tags im XML. Diese sind das Gold für unsere Dep-Map,
da sie die :CITES Kanten zwischen den Gesetzen bilden.
"""

import os
import xml.etree.ElementTree as ET

LOCAL_XML = "data/raw/cc/2017/762/de.xml"
NS = {'akn': 'http://docs.oasis-open.org/legaldocml/ns/akn/3.0'}

def explore_references():
    if not os.path.exists(LOCAL_XML):
        print(f"❌ Datei {LOCAL_XML} nicht gefunden!")
        return

    print("\n🚀 Scanne XML nach Querverweisen (<ref> Tags)...")
    tree = ET.parse(LOCAL_XML)
    root = tree.getroot()
    
    references = root.findall('.//akn:ref', NS)
    print(f"✅ {len(references)} <ref> Tags im Dokument gefunden!\n")
    
    print("=== BEISPIELE FÜR QUERVERWEISE ===")
    
    external_refs = []
    internal_refs = []
    
    for ref in references:
        href = ref.get("href", "KEIN_HREF")
        text = "".join(ref.itertext()).strip()
        
        # Geht der Link nach aussen (anderes Gesetz) oder nach innen (anderer Artikel im selben Gesetz)?
        if href.startswith("#"):
            internal_refs.append({"href": href, "text": text})
        else:
            external_refs.append({"href": href, "text": text})
            
    print(f"=== INTERNE VERWEISE (Anzahl: {len(internal_refs)}) ===")
    for r in internal_refs[:5]:
        print(f" - Text: '{r['text']:<30}' -> Link: {r['href']}")
    print(" ...\n")
    
    print(f"=== EXTERNE VERWEISE [Unsere Stub-Nodes!] (Anzahl: {len(external_refs)}) ===")
    for r in external_refs[:10]:
        print(f" - Text: '{r['text']:<30}' -> Link: {r['href']}")
    print(" ...\n")

    print("========================================================")
    print("💡 Wenn diese Links saubere ELI-URIs sind, haben wir")
    print("alles, was wir brauchen, um unsere :CITES Kanten zu ziehen!")
    print("========================================================\n")

if __name__ == "__main__":
    explore_references()