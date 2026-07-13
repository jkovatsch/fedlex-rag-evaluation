import requests
import json

BASE_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

def explore_citations():
    print(f"\n🕵️ Suchen nach Verweisen (Citations) für das Energiegesetz ({BASE_ELI})...\n")
    
    # Diese komplexe Query sucht nach Zitaten, die ENTWEDER vom Energiegesetz ausgehen
    # ODER auf das Energiegesetz zeigen. Und zwar auf allen Ebenen (Gesetz, Fassung, Artikel)!
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    
    SELECT DISTINCT ?citation ?fromNode ?toNode ?fromDesc ?toDesc WHERE {{
      # Wir suchen alle Citation-Objekte
      ?citation a jolux:Citation ;
                jolux:citationFromLegalResource ?fromNode ;
                jolux:citationToLegalResource ?toNode .
                
      # Optional holen wir uns die Beschreibung (den deutschen Verweistext, falls vorhanden)
      OPTIONAL {{ ?citation jolux:descriptionFrom ?fromDesc . FILTER(LANG(?fromDesc) = "de") }}
      OPTIONAL {{ ?citation jolux:descriptionTo ?toDesc . FILTER(LANG(?toDesc) = "de") }}
      
      # Filter: Der Verweis muss mit dem Energiegesetz (oder seinen Artikeln/Fassungen) zu tun haben
      FILTER (
        CONTAINS(STR(?fromNode), "{BASE_ELI}") ||
        CONTAINS(STR(?toNode), "{BASE_ELI}")
      )
    }}
    LIMIT 20
    """
    
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    
    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])
        
        if not bindings:
            print("❌ Keine Citations in JOLux gefunden, die das Energiegesetz berühren.")
            print("Das würde bedeuten, JOLux modelliert Querverweise entweder gar nicht systematisch oder auf einer anderen Ebene.")
        else:
            print(f"✅ JOLux hat {len(bindings)} (oder mehr) Citations gefunden! Hier sind Beispiele:")
            
            for i, b in enumerate(bindings):
                from_node = b.get("fromNode", {}).get("value")
                to_node = b.get("toNode", {}).get("value")
                from_desc = b.get("fromDesc", {}).get("value", "[Keine Beschreibung]")
                
                print(f"\n--- Zitat {i+1} ---")
                print(f"VON : {from_node}")
                print(f"ZU  : {to_node}")
                print(f"Text: \"{from_desc}\"")
                
                # Checken, ob die Artikel als Knoten referenziert werden
                if "art_" in from_node or "art_" in to_node:
                    print("⚠️ BINGO! Hier wird tatsächlich auf Artikel-Ebene zitiert!")
    else:
        print(f"❌ Fehler bei SPARQL: {response.status_code}")

if __name__ == "__main__":
    explore_citations()