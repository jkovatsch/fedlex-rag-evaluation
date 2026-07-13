"""
CRISP-DM: Data Understanding & Data Preparation
PHASE 1 (XML-Ebene): AKOMA NTOSO STRUKTUR- & SNIPPET-EXTRAKTION

Dieses Skript liest das rohe Akoma Ntoso XML (z.B. das Energiegesetz).
Es iteriert durch den XML-Baum und sucht nach Elementen mit einer 'eId'
(wie chapter, article, paragraph). 

Für jedes Element speichert es den exakten rohen XML-String ("Snippet").
Das ist die Vorbereitung, um später die Volltexte als Properties 
in Neo4j zu speichern, ohne dass Formatierungen verloren gehen.
"""

import os
import xml.etree.ElementTree as ET

# Pfad zu dem XML, das du zuvor heruntergeladen hast
LOCAL_XML = "data/raw/cc/2017/762/de.xml"

# Der Namespace von Akoma Ntoso, der in fast jedem Element vorkommt
NS = {'akn': 'http://docs.oasis-open.org/legaldocml/ns/akn/3.0'}
NS_PREFIX = '{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}'

def explore_and_extract_snippets():
    if not os.path.exists(LOCAL_XML):
        print(f"❌ Lokale Datei {LOCAL_XML} nicht gefunden! Bitte lade sie zuerst herunter.")
        return

    print(f"\n🚀 Lese XML: {LOCAL_XML}")
    
    # 1. Wir parsen das XML
    tree = ET.parse(LOCAL_XML)
    root = tree.getroot()

    # Wir registrieren den Namespace, damit beim Wieder-Export (tostring)
    # nicht überall "ns0:" steht, sondern sauberes XML herauskommt.
    ET.register_namespace('', NS['akn'])

    # Eine Liste für unsere "Puzzle-Teile"
    extracted_nodes = []

    # 2. Wir iterieren über ALLE Elemente im Dokument
    for element in root.iter():
        eid = element.get("eId")
        
        # Uns interessieren nur logische Blöcke, die eine eId haben (z.B. chap_1, art_1, art_1/para_1)
        if eid:
            # Den Tag-Namen bereinigen (z.B. von '{http://docs...}article' zu 'article')
            tag_name = element.tag.replace(NS_PREFIX, "")
            
            # MAGIE: Wir extrahieren genau DIESEN Knoten als rohen XML-String (Byte-getreu)
            # encoding='unicode' gibt uns einen String anstelle von Bytes.
            raw_xml_snippet = ET.tostring(element, encoding='unicode', method='xml')
            
            # Whitespaces/Zeilenumbrüche am Anfang/Ende trimmen für saubere Ausgabe
            raw_xml_snippet = raw_xml_snippet.strip()

            extracted_nodes.append({
                "eId": eid,
                "tag": tag_name,
                "snippet": raw_xml_snippet
            })

    # 3. Auswertung anzeigen
    print(f"✅ Erfolgreich {len(extracted_nodes)} Knoten mit einer eId extrahiert!\n")
    print("=== BEISPIELE FÜR DIE EXTRAHIERTEN PUZZLE-TEILE ===\n")

    # Wir zeigen zur Demonstration die ersten 5 Artikel/Absätze
    count = 0
    for node in extracted_nodes:
        # Wir filtern zum Zeigen mal nur auf 'article' oder 'paragraph'
        if node['tag'] in ['article', 'paragraph']:
            print(f"🏷️ eId: {node['eId']}")
            print(f"📦 Typ: <{node['tag']}>")
            
            # Wir kürzen den Snippet für die Console auf 200 Zeichen, damit es nicht explodiert
            snippet_preview = node['snippet']
            if len(snippet_preview) > 200:
                snippet_preview = snippet_preview[:200] + "\n  [... XML GEKÜRZT ...]"
                
            print(f"📄 Snippet:\n  {snippet_preview}")
            print("-" * 80)
            
            count += 1
            if count >= 5:
                break

    print("\n💡 Dieses Snippet-Feld ist es, das wir später in Neo4j im Eigenschaftsfeld `xml_content` speichern!")
    print("So können wir das Dokument später wieder zu 100% zusammenkleben.")

if __name__ == "__main__":
    explore_and_extract_snippets()