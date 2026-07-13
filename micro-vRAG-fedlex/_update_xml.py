"""Download latest EnG XML via JOLux SPARQL (same as macro-vRAG uses)."""
import requests
from pathlib import Path

SPARQL = "https://fedlex.data.admin.ch/sparqlendpoint"
H = {"Accept": "application/sparql-results+json"}
OUT = Path(__file__).parent / "data" / "xml" / "sr730_0_energiegesetz.xml"

r = requests.post(SPARQL, data={"query": """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?url ?date WHERE {
  ?cons jolux:isMemberOf <https://fedlex.data.admin.ch/eli/cc/2017/762> ;
        jolux:dateApplicability ?date ;
        jolux:isRealizedBy ?expr .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:isEmbodiedBy ?man .
  ?man jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> ;
       jolux:isExemplifiedBy ?url .
  FILTER NOT EXISTS {
    ?newer jolux:isMemberOf <https://fedlex.data.admin.ch/eli/cc/2017/762> ;
           jolux:dateApplicability ?nd ;
           jolux:isRealizedBy ?ne .
    ?ne jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:isEmbodiedBy ?nm .
    ?nm jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> .
    FILTER(?nd > ?date)
  }
} LIMIT 1
"""}, headers=H, timeout=60).json()

b = r["results"]["bindings"][0]
url = b["url"]["value"]
date = b["date"]["value"]
print(f"URL:  {url}")
print(f"Date: {date}")

old_size = OUT.stat().st_size if OUT.exists() else 0
xml = requests.get(url, timeout=30)
xml.raise_for_status()
OUT.write_bytes(xml.content)
print(f"Old:  {old_size:,} bytes")
print(f"New:  {len(xml.content):,} bytes -> {OUT.name}")
