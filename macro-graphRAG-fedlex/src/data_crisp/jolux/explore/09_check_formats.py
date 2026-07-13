import requests

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
IMPACT_ACT_URI = "https://fedlex.data.admin.ch/eli/oc/2022/729"

def check_available_formats():
    print(f"\n🔬 PRÜFE FORMATE FÜR ÄNDERUNGSERLASS: {IMPACT_ACT_URI}\n")
    
    # Diese Query geht vom Erlass zur deutschen Expression und dann zu JEDER Manifestation.
    # Wir holen uns das Format (z.B. PDF, XML, HTML) und den Download-Link (ExemplifiedBy).
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    
    SELECT DISTINCT ?formatLabel ?downloadUrl WHERE {{
      # 1. Gehe vom Erlass zur deutschen Sprachfassung
      <{IMPACT_ACT_URI}> jolux:isRealizedBy ?expression .
      ?expression jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
      
      # 2. Gehe zu den physischen Dateien (Manifestations)
      ?expression jolux:isEmbodiedBy ?manifestation .
      
      # 3. Hole das Format und den Download-Link
      ?manifestation jolux:format ?formatUri ;
                     jolux:isExemplifiedBy ?downloadUrl .
                     
      # Hole den menschenlesbaren Namen des Formats (falls vorhanden)
      OPTIONAL {{ ?formatUri skos:prefLabel ?formatLabel . FILTER(LANG(?formatLabel) = "de" || LANG(?formatLabel) = "en") }}
    }}
    """
    
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    
    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])
        
        if not bindings:
            print("❌ Keine Manifestations (Dateien) in Deutsch für diesen Erlass gefunden!")
        else:
            print(f"✅ JOLux hat {len(bindings)} verschiedene Dateiformate für diesen Erlass:")
            for b in bindings:
                fmt = b.get("formatLabel", {}).get("value", "[Unbekanntes Format]")
                url = b.get("downloadUrl", {}).get("value", "[Keine URL]")
                print(f" - FORMAT: {fmt:<20} | URL: {url}")
                
    else:
        print(f"❌ Fehler bei SPARQL: {response.status_code}")

if __name__ == "__main__":
    check_available_formats()