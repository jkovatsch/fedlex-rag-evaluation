import os
import xml.etree.ElementTree as ET
import requests
import re
from collections import defaultdict

BASE_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
LOCAL_XML = "data/raw/cc/2017/762/de.xml"

def get_all_jolux_subdivisions_deep():
    print(f"\n🕵️ Frage JOLux (SPARQL): Suche ALLE Knoten transitiv für {BASE_ELI}...\n")
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT DISTINCT ?subdivision WHERE {{
      {{ ?subdivision jolux:legalResourceSubdivisionIsPartOf+ <{BASE_ELI}> . }}
      UNION
      {{ ?consolidation jolux:isMemberOf <{BASE_ELI}> .
         ?subdivision jolux:legalResourceSubdivisionIsPartOf+ ?consolidation . }}
    }}
    """
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    
    jolux_nodes = set()
    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])
        for b in bindings:
            uri = b.get("subdivision", {}).get("value")
            suffix = uri.split("/")[-1].split("#")[-1]
            jolux_nodes.add(suffix)
        return jolux_nodes
    return set()

def normalize_eid(eid):
    # XML: "art_14_a" -> JOLux: "art_14a"
    # XML: "chap_5_a" -> JOLux: "chap_5a"
    normalized = re.sub(r'_([a-z])($|/)', r'\1\2', eid)
    return normalized

def map_all_xml_elements_to_jolux(jolux_suffixes):
    print("🔍 Durchsuche das KOMPLETTE Akoma Ntoso XML nach JEDER eId...\n")
    
    if not os.path.exists(LOCAL_XML):
        print(f"❌ Lokale Datei {LOCAL_XML} nicht gefunden!")
        return

    tree = ET.parse(LOCAL_XML)
    root = tree.getroot()
    # Der korrekte Namespace ohne Klammern fuer String-Replacement
    ns_string = '{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}'
    
    all_elements_with_eid = defaultdict(list)
    
    for element in root.iter():
        eid = element.get("eId")
        if eid:
            tag_name = element.tag.replace(ns_string, "")
            all_elements_with_eid[tag_name].append(eid)
    
    total_xml_ids = sum(len(eids) for eids in all_elements_with_eid.values())
    
    matched_total = 0
    missing_by_tag = defaultdict(list)
    
    for tag_name, eids in all_elements_with_eid.items():
        for raw_eid in eids:
            norm_eid = normalize_eid(raw_eid)
            
            if norm_eid in jolux_suffixes:
                matched_total += 1
            else:
                missing_by_tag[tag_name].append(norm_eid)
                
    print(f"=== VOLLSTÄNDIGER TIEFEN-REPORT (NACH HARMONISIERUNG) ===")
    print(f"XML eIds Gesamt : {total_xml_ids}")
    print(f"In JOLux gemappt: {matched_total}")
    print(f"Fehlen in JOLux : {total_xml_ids - matched_total}")
    print("=========================================================\n")
    
    print("⚠️ DIESE KNOTEN FEHLEN IN JOLUX (Gruppiert nach XML-Tag):")
    
    for tag_name, missing_eids in sorted(missing_by_tag.items()):
        total_of_tag = len(all_elements_with_eid[tag_name])
        missing_count = len(missing_eids)
        mapped_count = total_of_tag - missing_count
        
        print(f"\n➤ Tag: <{tag_name}> (Gesamt: {total_of_tag} | Gemappt: {mapped_count} | Fehlend: {missing_count})")
        
        if missing_count > 0:
            for m in sorted(missing_eids):
                print(f"    - {m}")

if __name__ == "__main__":
    suffixes = get_all_jolux_subdivisions_deep()
    if suffixes:
        map_all_xml_elements_to_jolux(suffixes)