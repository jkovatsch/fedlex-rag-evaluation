"""
CRISP-DM: Data Understanding & Data Preparation
PHASE 2 (XML-Ebene): AKOMA NTOSO HOLLOWING (AUSHÖHLEN)

Dieses Skript liest das rohe Akoma Ntoso XML und zerlegt es in 
redundanzfreie, "ausgehöhlte" Snippets.
Wenn ein Knoten (z.B. article) Kinder-Knoten mit eigenen eIds (z.B. paragraph) hat,
werden die Kinder im Snippet des Elternteils durch Platzhalter ersetzt.

Ziel: Perfekt isolierte XML-Blöcke, die 1:1 in Neo4j gespeichert werden können.
"""

import os
import xml.etree.ElementTree as ET
from copy import deepcopy

LOCAL_XML = "data/raw/cc/2017/762/de.xml"

# Namespace-Setup
NS = {'akn': 'http://docs.oasis-open.org/legaldocml/ns/akn/3.0'}
NS_PREFIX = '{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}'

def extract_hollow_snippets():
    if not os.path.exists(LOCAL_XML):
        print(f"❌ Lokale Datei {LOCAL_XML} nicht gefunden!")
        return

    print(f"\n🚀 Lese XML für Hollowing: {LOCAL_XML}")
    
    # 1. Parsen
    tree = ET.parse(LOCAL_XML)
    root = tree.getroot()
    ET.register_namespace('', NS['akn'])

    hollow_nodes = []

    # 2. Iteriere durch alle Knoten im Baum
    for element in root.iter():
        eid = element.get("eId")
        
        # Nur Elemente mit eId interessieren uns (die logischen Bausteine)
        if eid:
            tag_name = element.tag.replace(NS_PREFIX, "")
            
            # WICHTIG: Wir arbeiten auf einer Kopie des Elements!
            # Wenn wir das Original-Element aushöhlen, zerstören wir den Baum
            # für die nachfolgenden Iterationen.
            elem_copy = deepcopy(element)
            
            # 3. Das "Aushöhlen" (Hollowing)
            # Wir suchen in der Kopie nach direkten Kindern, die eine eigene eId haben.
            # Um das sicher zu tun, iterieren wir durch die Kinder der Kopie.
            
            # Wir verwenden eine Liste der Kinder, um sie während der Iteration sicher verändern zu können
            for child in list(elem_copy):
                child_eid = child.get("eId")
                
                # Wenn das Kind auch eine eId hat, gehört es nicht in das Snippet des Elternteils!
                if child_eid:
                    # Wir merken uns, wo das Kind war (Index)
                    index = list(elem_copy).index(child)
                    
                    # Wir erstellen einen XML-Kommentar als Platzhalter
                    placeholder = ET.Comment(f" CHILD: {child_eid} ")
                    
                    # Wenn das Kind Text davor/danach hatte (tail), müssen wir das übernehmen,
                    # damit die Leerzeichen/Einrückungen im Parent nicht kaputt gehen.
                    placeholder.tail = child.tail
                    
                    # Ersetze das Kind durch den Kommentar
                    elem_copy.insert(index, placeholder)
                    elem_copy.remove(child)

            # 4. Generiere das Snippet aus der (jetzt ausgehöhlten) Kopie
            raw_xml_snippet = ET.tostring(elem_copy, encoding='unicode', method='xml').strip()

            hollow_nodes.append({
                "eId": eid,
                "tag": tag_name,
                "snippet": raw_xml_snippet
            })

    # 5. Auswertung
    print(f"✅ Erfolgreich {len(hollow_nodes)} Knoten ausgehöhlt!\n")
    print("=== VERGLEICH DER AUSGEHÖHLTEN PUZZLE-TEILE ===\n")

    # Wir suchen uns gezielt den Artikel 1 und seinen ersten Absatz heraus, 
    # um den Erfolg zu beweisen.
    for node in hollow_nodes:
        if node['eId'] == "art_1":
            print(f"🏷️ eId: {node['eId']} (ELTERN-KNOTEN)")
            print(f"📄 Snippet (Beachte die Platzhalter!):")
            print(node['snippet'])
            print("-" * 80)
            
        elif node['eId'] == "art_1/para_1":
            print(f"🏷️ eId: {node['eId']} (KIND-KNOTEN)")
            print(f"📄 Snippet (Das ist der echte Inhalt):")
            print(node['snippet'])
            print("-" * 80)
            
    print("\n💡 Perfekt! Der Artikel-Knoten enthält nun keine Volltexte der Absätze mehr.")
    print("   Stattdessen enthält er saubere <!-- CHILD: ... --> Verweise.")

if __name__ == "__main__":
    extract_hollow_snippets()