import requests
import json
from collections import defaultdict

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

# Wir zielen exakt auf den Artikel 19 des Energiegesetzes (Basis-URI + art_19)
ART_URI = "https://fedlex.data.admin.ch/eli/cc/2017/762/art_19"

def clean_uri(uri):
    """Macht URIs lesbarer durch Entfernen von langen Prefixen."""
    if "data.legilux.public.lu/resource/ontology/jolux#" in uri:
        return "jolux:" + uri.split("#")[-1]
    if "fedlex.data.admin.ch/vocabulary/" in uri:
        return "vocab:" + uri.split("vocabulary/")[-1]
    if "fedlex.data.admin.ch/eli/" in uri:
        return "eli:" + uri.split("eli/")[-1]
    return uri

def explore_article_history():
    print(f"\n🔬 MIKROSKOP AUF ARTIKEL 19: {ART_URI}\n")
    print("Suche nach juristischen 'Operationen' (Impacts) an diesem Artikel...\n")
    
    # Diese Query sucht nach LegalResourceImpacts.
    # Ein Impact verbindet die "Quelle" der Änderung (z.B. ein neues Gesetz) 
    # mit dem "Ziel" der Änderung (unserem art_19).
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    
    SELECT DISTINCT ?impact ?sourceAct ?date ?impactTypeLabel ?sourceTitle WHERE {{
      # Finde den Impact, der auf unseren Artikel zeigt
      ?impact a jolux:LegalResourceImpact ;
              jolux:impactToLegalResource <{ART_URI}> ;
              jolux:impactFromLegalResource/jolux:legalResourceSubdivisionIsPartOf ?sourceAct .
              
      # Wann trat diese Änderung in Kraft?
      OPTIONAL {{ ?impact jolux:legalResourceImpactHasDateEntryInForce ?date . }}
      
      # Welche Art von Änderung war das? (z.B. "Einfügung", "Änderung", "Aufhebung")
      OPTIONAL {{ 
        ?impact jolux:legalResourceImpactHasType ?impactTypeUri . 
        ?impactTypeUri skos:prefLabel ?impactTypeLabel . 
        FILTER(LANG(?impactTypeLabel) = "de")
      }}
      
      # Wie heisst das Gesetz/Der Erlass, der die Änderung verursacht hat?
      OPTIONAL {{
        ?sourceAct jolux:isRealizedBy ?expr .
        ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
              jolux:title ?sourceTitle .
      }}
    }}
    ORDER BY DESC(?date)
    """
    
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    
    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])
        
        if not bindings:
            print("❌ Keine Impacts für diesen Artikel gefunden.")
        else:
            print(f"✅ BINGO! JOLux kennt {len(bindings)} historische Änderungs-Ereignisse für Artikel 19:")
            
            for i, b in enumerate(bindings):
                date = b.get("date", {}).get("value", "[Kein Datum]")
                impact_type = b.get("impactTypeLabel", {}).get("value", "[Unbekannte Operation]")
                source_act = clean_uri(b.get("sourceAct", {}).get("value"))
                source_title = b.get("sourceTitle", {}).get("value", "[Kein Titel gefunden]")
                
                print(f"\n--- Änderung {i+1} ---")
                print(f"Datum der Änderung : {date}")
                print(f"Art der Änderung   : {impact_type}")
                print(f"Verursacht durch   : {source_act}")
                print(f"Titel des Erlasses : {source_title}")
                
    else:
        print(f"❌ Fehler bei SPARQL: {response.status_code}")

if __name__ == "__main__":
    explore_article_history()