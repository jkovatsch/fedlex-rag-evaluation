"""
CRISP-DM Phase 2: Data Understanding
04 Data Patterns – Subdivisions-Mapping (JOLux vs AKN)
========================================================
Vergleicht die JOLux-Subdivisions (via SPARQL, transitive Closure)
mit den tatsaechlichen eId-Attributen im AKN-XML.

Identifiziert:
  - Welche XML-Knoten fehlen in JOLux? (= ungeaenderte Artikel)
  - Welche JOLux-Knoten fehlen im XML? (= historisch/geloescht)
  - eId-Normierung: art_14_a → art_14a

Zweck: Quantifiziert die Luecke zwischen JOLux-Metadaten und AKN-Inhalten.

Aufruf:
    python data_understanding/jolux/04_data_patterns/_map_subdivisions.py
"""

import xml.etree.ElementTree as ET
import requests
import re
from collections import defaultdict

BASE_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"


def get_all_jolux_subdivisions(eli_uri):
    """Holt alle Subdivisions transitiv via SPARQL."""
    print(f"\nFrage JOLux: Alle Knoten transitiv fuer {eli_uri}...\n")
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT DISTINCT ?subdivision WHERE {{
      {{ ?subdivision jolux:legalResourceSubdivisionIsPartOf+ <{eli_uri}> . }}
      UNION
      {{ ?consolidation jolux:isMemberOf <{eli_uri}> .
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


def fetch_xml_url(eli_uri):
    """Holt die XML-Download-URL via FRBR-Kette."""
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?url WHERE {{
        ?consolidation jolux:isMemberOf <{eli_uri}> ;
                       jolux:dateApplicability ?date ;
                       jolux:isRealizedBy ?expression .
        ?expression jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
                    jolux:isEmbodiedBy ?manifestation .
        ?manifestation jolux:isExemplifiedBy ?url .
        FILTER(CONTAINS(STR(?url), "xml"))
    }} ORDER BY DESC(?date) LIMIT 1
    """
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])
        if bindings:
            return bindings[0].get("url", {}).get("value")
    return None


def normalize_eid(eid):
    """XML: 'art_14_a' → JOLux: 'art_14a'"""
    return re.sub(r'_([a-z])($|/)', r'\1\2', eid)


def map_xml_vs_jolux(jolux_suffixes, xml_content):
    """Vergleicht alle eId-Attribute im XML mit JOLux-Suffixes."""
    print("Durchsuche das komplette AKN-XML nach eId-Attributen...\n")

    root = ET.fromstring(xml_content)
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

    print(f"=== VOLLSTAENDIGER TIEFEN-REPORT (NACH HARMONISIERUNG) ===")
    print(f"XML eIds Gesamt : {total_xml_ids}")
    print(f"In JOLux gemappt: {matched_total}")
    print(f"Fehlen in JOLux : {total_xml_ids - matched_total}")
    print("=========================================================\n")

    print("DIESE KNOTEN FEHLEN IN JOLUX (Gruppiert nach XML-Tag):")

    for tag_name, missing_eids in sorted(missing_by_tag.items()):
        total_of_tag = len(all_elements_with_eid[tag_name])
        missing_count = len(missing_eids)
        mapped_count = total_of_tag - missing_count

        print(f"\nTag: <{tag_name}> (Gesamt: {total_of_tag} | Gemappt: {mapped_count} | Fehlend: {missing_count})")

        if missing_count > 0:
            for m in sorted(missing_eids)[:10]:
                print(f"    - {m}")
            if missing_count > 10:
                print(f"    ... und {missing_count - 10} weitere")


if __name__ == "__main__":
    suffixes = get_all_jolux_subdivisions(BASE_ELI)
    if suffixes:
        print(f"JOLux liefert {len(suffixes)} Subdivisions.")
        xml_url = fetch_xml_url(BASE_ELI)
        if xml_url:
            headers = {"User-Agent": "Mozilla/5.0"}
            resp = requests.get(xml_url, headers=headers)
            if resp.status_code == 200:
                map_xml_vs_jolux(suffixes, resp.content)
            else:
                print(f"Fehler beim XML-Download: {resp.status_code}")
        else:
            print("Keine XML-URL gefunden.")
    else:
        print("Keine JOLux-Subdivisions gefunden.")
