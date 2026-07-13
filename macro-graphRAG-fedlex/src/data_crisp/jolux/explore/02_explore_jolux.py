import requests
import json

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

def explore_legal_work(eli_uri):
    print(f"\n🚀 Frage Fedlex SPARQL Endpoint fuer: {eli_uri} ...\n")
    
    # Wir holen gezielt die historische ID (SR Nummer) und den deutschen Titel der Expression
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    
    SELECT ?sr_number ?title ?abbreviation WHERE {{
      # SR-Nummer ist laut deinem Output unter historicalLegalId gespeichert!
      OPTIONAL {{ <{eli_uri}> jolux:historicalLegalId ?sr_number . }}
      
      # Die deutsche Fassung (Expression) ist direkt mit dem Gesetz verknüpft
      <{eli_uri}> jolux:isRealizedBy ?expression .
      ?expression jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
      
      # Hole den Titel und (falls vorhanden) die Abkürzung
      OPTIONAL {{ ?expression jolux:title ?title . }}
      OPTIONAL {{ ?expression jolux:abbreviation ?abbreviation . }}
    }}
    LIMIT 1
    """
    
    headers = {
        "Accept": "application/sparql-results+json",
        "Content-Type": "application/x-www-form-urlencoded",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    }
    
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        bindings = data.get("results", {}).get("bindings", [])
        
        if bindings:
            result = bindings[0]
            sr_num = result.get("sr_number", {}).get("value", "Nicht gefunden")
            title = result.get("title", {}).get("value", "Nicht gefunden")
            abbr = result.get("abbreviation", {}).get("value", "Keine Abkürzung")
            
            print("✅ ERGEBNIS: JOLUX METADATEN GEFUNDEN!")
            print(f"Gesetz URI  : {eli_uri}")
            print(f"SR-Nummer   : {sr_num}")
            print(f"Titel (DE)  : {title}")
            print(f"Abkürzung   : {abbr}")
            print("==========================================\n")
        else:
            print("❌ Query war erfolgreich, aber das Ergebnis ist leer.")
    else:
        print(f"❌ Fehler: {response.status_code} - {response.text}")

if __name__ == "__main__":
    ENG_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
    explore_legal_work(ENG_ELI)