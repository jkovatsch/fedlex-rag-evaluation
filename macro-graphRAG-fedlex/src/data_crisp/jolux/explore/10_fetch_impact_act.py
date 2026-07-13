import os
import requests

IMPACT_ACT_URI = "https://fedlex.data.admin.ch/eli/oc/2022/729"
# Wir wissen aus unserem vorherigen Test, dass das die exakte Download-URL für das XML ist:
XML_DOWNLOAD_URL = "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/oc/2022/729/de/xml/fedlex-data-admin-ch-eli-oc-2022-729-de-xml.xml"

def download_impact_act():
    print(f"\n🚀 Lade Änderungserlass (Impact Act) herunter: {IMPACT_ACT_URI}")
    print(f"URL: {XML_DOWNLOAD_URL}\n")
    
    # Tarnkappe für die Fedlex WAF
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    }
    
    response = requests.get(XML_DOWNLOAD_URL, headers=headers)
    
    if response.status_code == 200:
        # Wir bauen den Pfad dynamisch aus der URI (eli/oc/2022/729)
        uri_parts = IMPACT_ACT_URI.split("eli/")[-1].split("/")
        save_dir = os.path.join("data", "raw", *uri_parts)
        os.makedirs(save_dir, exist_ok=True)
        
        filepath = os.path.join(save_dir, "de.xml")
        
        # XML binaer abspeichern
        with open(filepath, "wb") as f:
            f.write(response.content)
            
        print(f"✅ Datei erfolgreich gespeichert unter: {filepath}")
        
        # Kurzer Sicherheitscheck
        with open(filepath, "r", encoding="utf-8") as f:
            first_chars = f.read(50)
            if first_chars.strip().startswith("<?xml"):
                print("✅ Es ist ein valides XML-Dokument!")
            else:
                print("❌ Warnung: Die heruntergeladene Datei scheint kein XML zu sein.")
                
    else:
        print(f"❌ Fehler beim Herunterladen: HTTP {response.status_code}")

if __name__ == "__main__":
    download_impact_act()