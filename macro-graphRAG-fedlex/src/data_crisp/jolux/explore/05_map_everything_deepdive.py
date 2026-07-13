import requests
import json

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

# Wir untersuchen genau EINEN Knoten, der in unserem letzten Test "fehlte".
MISSING_NODE_URI = "https://fedlex.data.admin.ch/eli/cc/2017/762/art_4"

def investigate_missing_node():
    print(f"\n🕵️ FORENSISCHE SUCHE: Existiert {MISSING_NODE_URI} im JOLux RDF-Graphen?\n")
    
    # Query 1: Kommt diese exakte URI in JOLux vor? (Egal als was!)
    query_exist = f"""
    SELECT DISTINCT ?p ?o WHERE {{
      <{MISSING_NODE_URI}> ?p ?o .
    }}
    LIMIT 10
    """
    
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}
    
    print("-> Sende Anfrage an Fedlex...")
    response = requests.post(SPARQL_ENDPOINT, data={"query": query_exist}, headers=headers)
    
    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])
        
        if not bindings:
            print("❌ ERGEBNIS: NULL!")
            print("   Der Knoten existiert nicht. Er hat keine Eigenschaften. Er ist kein Subjekt in JOLux.")
            
            # Gegenprobe: Kommt er vielleicht als Objekt vor?
            query_obj = f"""
            SELECT DISTINCT ?s ?p WHERE {{
              ?s ?p <{MISSING_NODE_URI}> .
            }}
            LIMIT 5
            """
            resp_obj = requests.post(SPARQL_ENDPOINT, data={"query": query_obj}, headers=headers)
            bind_obj = resp_obj.json().get("results", {}).get("bindings", [])
            
            if not bind_obj:
                print("❌ ERGEBNIS GEGENPROBE: NULL!")
                print("   Der Knoten wird auch von keinem anderen Knoten referenziert.")
                print("\n   FAZIT: Deine Intuition, JOLux infrage zu stellen, war richtig geprüft zu werden, ABER das Resultat ist eindeutig: FEDLEX HAT DIESEN ARTIKEL NICHT IN DER RDF DATENBANK! Das XML ist der einzige Ort, wo er existiert.")
            else:
                print("✅ GEGENPROBE ERFOLGREICH: Er wird referenziert von:")
                for b in bind_obj:
                    print(f" - {b['s']['value']} (via {b['p']['value']})")
        else:
            print("✅ GEFUNDEN! Der Knoten existiert als Subjekt! Hier sind seine Eigenschaften:")
            for b in bindings:
                pred = b['p']['value'].split('#')[-1]
                obj = b['o']['value']
                print(f" - {pred}: {obj}")
                
            print("\n   FAZIT: Wir haben in den vorherigen Skripten falsch gesucht. Der Knoten ist da!")
    else:
        print(f"❌ Fehler bei SPARQL-Abfrage: HTTP {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    investigate_missing_node()