"""
CRISP-DM Phase 2: Data Understanding
03 Data Structure – FRBR-Kette & XML-Download
===============================================
Traversiert die vollstaendige FRBR-Kette eines Gesetzes:
  ConsolidationAbstract → Consolidation → Expression → Manifestation → URL

Laedt das AKN-XML herunter und parsed die ersten 2 Artikel als Beweis
der Meso/Mikro-Ebene (Artikel → Absatz → Text).

Zweck: Versteht den Weg von JOLux-Metadaten zum Gesetzestext.

Aufruf:
    python data_understanding/jolux/03_data_structure/_fetch_xml_via_frbr.py
"""

import os
import requests
import xml.etree.ElementTree as ET

BASE_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"


def fetch_true_xml_url(eli_uri):
    """Traversiert die FRBR-Kette via SPARQL um die Download-URL zu finden."""
    print(f"\nFrage JOLux nach dem XML-Link fuer {eli_uri}...")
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


def extract_full_text(element):
    """Holt den ganzen Text eines XML-Knotens inkl. inline-Markup."""
    if element is None:
        return "Kein Text"
    return "".join(element.itertext()).strip()


def download_and_parse(xml_url, eli_uri):
    """Laedt XML herunter und parsed die Artikel-Hierarchie."""
    print(f"Lade XML herunter von: {xml_url}\n")
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(xml_url, headers=headers)

    if response.status_code != 200:
        print(f"Fehler beim Download: {response.status_code}")
        return

    print("=== AKOMA NTOSO STRUKTUR (Meso- & Mikro-Ebene) ===")
    print("Exakte Extraktion nach offizieller XML-Hierarchie\n")

    root = ET.fromstring(response.content)
    ns = {'akn': 'http://docs.oasis-open.org/legaldocml/ns/akn/3.0'}

    articles = root.findall('.//akn:article', ns)

    for article in articles[:2]:
        art_eid = article.get("eId", "")
        art_num = extract_full_text(article.find('akn:num', ns))
        art_heading = extract_full_text(article.find('akn:heading', ns))

        art_uri = f"{eli_uri}#{art_eid}"
        print(f"[{art_num}] {art_heading}")
        print(f"Node-ID: {art_uri}")

        paragraphs = article.findall('.//akn:paragraph', ns)
        for para in paragraphs:
            para_eid = para.get("eId", "")
            para_num = extract_full_text(para.find('akn:num', ns))

            content_elem = para.find('.//akn:content/akn:p', ns)
            para_text = extract_full_text(content_elem)

            para_uri = f"{eli_uri}#{para_eid}"
            print(f"  -> Absatz {para_num} (ID: {para_uri})")

            short_text = (para_text[:60] + '...') if len(para_text) > 60 else para_text
            print(f"     Text: \"{short_text}\"")

        print("-" * 80)


if __name__ == "__main__":
    true_url = fetch_true_xml_url(BASE_ELI)
    if true_url:
        download_and_parse(true_url, BASE_ELI)
    else:
        print("Keine XML-URL gefunden.")
