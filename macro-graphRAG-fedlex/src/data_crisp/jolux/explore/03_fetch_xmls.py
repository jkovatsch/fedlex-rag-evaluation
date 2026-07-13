import os
import requests
import xml.etree.ElementTree as ET

BASE_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

def fetch_true_xml_url():
    print(f"\n🕵️ Frage JOLux nach dem wahren Dateiserver-Link für {BASE_ELI}...")
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?url WHERE {{
        ?consolidation jolux:isMemberOf <{BASE_ELI}> ;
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

# Hilfsfunktion: Holt den ganzen Text eines XML-Knotens, egal wie viele <b> oder <i> Tags drinstecken.
def extract_full_text(element):
    if element is None:
        return "Kein Text"
    # itertext() liest alle Text-Fragmente innerhalb des Elements und seiner Kinder
    return "".join(element.itertext()).strip()

def download_and_parse(xml_url):
    print(f"🚀 Lade rohes XML herunter von: {xml_url}\n")
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(xml_url, headers=headers)
    
    if response.status_code == 200:
        filepath = "data/raw/cc/2017/762/de.xml"
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "wb") as f:
            f.write(response.content)
            
        print("=== AKOMA NTOSO STRUKTUR (Meso- & Mikro-Ebene) ===")
        print("Exakte Extraktion nach offizieller XML-Hierarchie\n")
        
        tree = ET.parse(filepath)
        root = tree.getroot()
        ns = {'akn': 'http://docs.oasis-open.org/legaldocml/ns/akn/3.0'}
        
        # Wir holen uns die ersten 2 Artikel, um die Hierarchie (Artikel -> Absatz) zu beweisen
        articles = root.findall('.//akn:article', ns)
        
        for article in articles[:2]:
            art_eid = article.get("eId", "")
            art_num = extract_full_text(article.find('akn:num', ns))
            art_heading = extract_full_text(article.find('akn:heading', ns))
            
            art_uri = f"{BASE_ELI}#{art_eid}"
            print(f"[{art_num}] {art_heading}")
            print(f"Node-ID: {art_uri}")
            
            # Jetzt schauen wir in den Artikel rein: Welche Absätze (Paragraphs) hat er?
            paragraphs = article.findall('.//akn:paragraph', ns)
            for para in paragraphs:
                para_eid = para.get("eId", "")
                para_num = extract_full_text(para.find('akn:num', ns))
                
                # Der Fliesstext liegt im <content><p>
                content_elem = para.find('.//akn:content/akn:p', ns)
                para_text = extract_full_text(content_elem)
                
                para_uri = f"{BASE_ELI}#{para_eid}"
                print(f"  -> Absatz {para_num} (ID: {para_uri})")
                
                # Wir kürzen den Text fürs Terminal auf 60 Zeichen
                short_text = (para_text[:60] + '...') if len(para_text) > 60 else para_text
                print(f"     Text: \"{short_text}\"")
                
            print("-" * 80)
            
if __name__ == "__main__":
    true_url = fetch_true_xml_url()
    if true_url:
        download_and_parse(true_url)