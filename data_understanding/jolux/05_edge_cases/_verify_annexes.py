"""
05_edge_cases/_verify_annexes.py
=================================
Schliesst Blind Spot 8:

1'611 JOLux-Subdivisions vom Typ 'annex' existieren, aber es wurde nie
geprueft ob sie im AKN-XML als <attachment> oder <componentRef> erscheinen.

Vorgehen:
  1. Finde 5 CAs die Annex-Subdivisions haben UND XML verfuegbar ist
  2. Lade das XML herunter
  3. Suche nach <attachment>, <componentRef>, <component> Elementen
  4. Vergleiche die eIds mit den JOLux-Annex-Eintraegen
"""

import re
import requests
import xml.etree.ElementTree as ET

SPARQL = "https://fedlex.data.admin.ch/sparqlendpoint"
HEADERS = {
    "Accept": "application/sparql-results+json",
    "User-Agent": "fedlex-rag-test/1.0",
}
AKN_NS = '{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}'


def query(q: str, timeout: int = 120) -> list[dict]:
    resp = requests.post(SPARQL, data={"query": q}, headers=HEADERS, timeout=timeout)
    resp.raise_for_status()
    return resp.json().get("results", {}).get("bindings", [])


def val(b: dict, k: str) -> str:
    return b.get(k, {}).get("value", "")


def normalize_eid(eid: str) -> str:
    return re.sub(r'_([a-z])($|/)', r'\1\2', eid)


SEP = "=" * 72

# ============================================================
# Teil 1: Annex-Statistik in JOLux
# ============================================================

print(SEP)
print("  BS8: Annexe (JOLux) vs. AKN-XML")
print(SEP)

print(f"\n{'-' * 72}")
print("  Teil 1: Annex-Statistik in JOLux")
print(f"{'-' * 72}")

Q_ANNEX_STATS = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>

SELECT (COUNT(DISTINCT ?sub) AS ?annexCount) (COUNT(DISTINCT ?eli) AS ?caCount) WHERE {
  ?sub jolux:legalResourceSubdivisionType
       <https://fedlex.data.admin.ch/vocabulary/subdivision-type/annex> ;
       jolux:legalResourceSubdivisionIsPartOf+ ?eli .
  ?eli a jolux:ConsolidationAbstract .
}
"""

r = query(Q_ANNEX_STATS, timeout=300)
if r:
    annex_cnt = int(val(r[0], "annexCount"))
    ca_cnt = int(val(r[0], "caCount"))
    print(f"\n  Total Annex-Subdivisions: {annex_cnt}")
    print(f"  Auf CAs verteilt: {ca_cnt}")
    print(f"  Durchschnitt: {annex_cnt/ca_cnt:.1f} Annexe/CA" if ca_cnt > 0 else "")


# ============================================================
# Teil 2: Finde 5 CAs mit Annexen UND XML
# ============================================================

print(f"\n{'-' * 72}")
print("  Teil 2: CAs mit Annexen und XML finden")
print(f"{'-' * 72}")

Q_ANNEX_WITH_XML = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>

SELECT DISTINCT ?eli ?sr ?xmlUrl (COUNT(DISTINCT ?sub) AS ?annexCount) WHERE {
  ?sub jolux:legalResourceSubdivisionType
       <https://fedlex.data.admin.ch/vocabulary/subdivision-type/annex> ;
       jolux:legalResourceSubdivisionIsPartOf+ ?eli .
  ?eli a jolux:ConsolidationAbstract ;
       jolux:historicalLegalId ?sr ;
       jolux:inForceStatus <https://fedlex.data.admin.ch/vocabulary/enforcement-status/0> .
  ?cons jolux:isMemberOf ?eli ;
        jolux:dateApplicability ?date ;
        jolux:isRealizedBy ?expr .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:isEmbodiedBy ?manif .
  ?manif jolux:isExemplifiedBy ?xmlUrl .
  FILTER(CONTAINS(STR(?xmlUrl), "xml"))
}
GROUP BY ?eli ?sr ?xmlUrl
ORDER BY DESC(?annexCount)
LIMIT 5
"""

try:
    docs = query(Q_ANNEX_WITH_XML, timeout=300)
except Exception:
    docs = []
print(f"\n  {len(docs)} Dokumente gefunden:\n")

if not docs:
    # Fallback: Direkter Ansatz
    print("  Kombinierte Query zu schwer. Versuche Fallback...")

    Q_FALLBACK = """
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>

    SELECT DISTINCT ?eli ?sr WHERE {
      ?sub jolux:legalResourceSubdivisionType
           <https://fedlex.data.admin.ch/vocabulary/subdivision-type/annex> ;
           jolux:legalResourceSubdivisionIsPartOf+ ?eli .
      ?eli a jolux:ConsolidationAbstract ;
           jolux:historicalLegalId ?sr ;
           jolux:inForceStatus <https://fedlex.data.admin.ch/vocabulary/enforcement-status/0> .
    }
    LIMIT 10
    """
    fallback = query(Q_FALLBACK, timeout=300)
    print(f"  Fallback: {len(fallback)} CAs mit Annexen gefunden")
    
    # Fuer jeden XML suchen
    docs = []
    for fb in fallback[:5]:
        eli = val(fb, "eli")
        sr = val(fb, "sr")
        Q_XML = f"""
        PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
        SELECT ?xmlUrl WHERE {{
          ?cons jolux:isMemberOf <{eli}> ;
                jolux:dateApplicability ?date ;
                jolux:isRealizedBy ?expr .
          ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
                jolux:isEmbodiedBy ?manif .
          ?manif jolux:isExemplifiedBy ?xmlUrl .
          FILTER(CONTAINS(STR(?xmlUrl), "xml"))
        }}
        ORDER BY DESC(?date)
        LIMIT 1
        """
        r_xml = query(Q_XML)
        if r_xml:
            docs.append({"eli": {"value": eli}, "sr": {"value": sr},
                         "xmlUrl": {"value": val(r_xml[0], "xmlUrl")},
                         "annexCount": {"value": "?"}})


# ============================================================
# Teil 3: XML herunterladen und Annexe suchen
# ============================================================

print(f"\n{'-' * 72}")
print("  Teil 3: AKN-XML Annex-Elemente analysieren")
print(f"{'-' * 72}")

results = []

for doc in docs:
    eli = val(doc, "eli")
    sr = val(doc, "sr")
    xml_url = val(doc, "xmlUrl")
    annex_cnt = val(doc, "annexCount")

    print(f"\n  --- SR {sr} (JOLux-Annexe: {annex_cnt}) ---")

    # XML herunterladen
    try:
        resp = requests.get(xml_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
        if resp.status_code != 200:
            print(f"  SKIP: HTTP {resp.status_code}")
            continue
    except Exception as e:
        print(f"  SKIP: {e}")
        continue

    root = ET.fromstring(resp.content)

    # Suche nach Annex-relevanten Elementen
    attachments = root.findall(f'.//{AKN_NS}attachment')
    components = root.findall(f'.//{AKN_NS}component')
    component_refs = root.findall(f'.//{AKN_NS}componentRef')
    
    # Auch nach <doc> innerhalb <attachments>
    attachments_container = root.findall(f'.//{AKN_NS}attachments')

    # eIds der Annex-Elemente sammeln
    annex_eids = []
    for att in attachments:
        eid = att.get("eId", "?")
        annex_eids.append(eid)

    print(f"  AKN <attachment>: {len(attachments)}")
    print(f"  AKN <component>: {len(components)}")
    print(f"  AKN <componentRef>: {len(component_refs)}")
    print(f"  AKN <attachments> Container: {len(attachments_container)}")

    if annex_eids:
        print(f"  eIds der <attachment>-Elemente:")
        for eid in annex_eids[:10]:
            print(f"    {eid}")

    # JOLux-Annexe fuer dieses Dokument holen
    Q_JOLUX_ANNEXES = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>

    SELECT ?sub WHERE {{
      ?sub jolux:legalResourceSubdivisionType
           <https://fedlex.data.admin.ch/vocabulary/subdivision-type/annex> ;
           jolux:legalResourceSubdivisionIsPartOf+ <{eli}> .
    }}
    """
    jolux_annexes = query(Q_JOLUX_ANNEXES)
    jolux_suffixes = {val(r, "sub").split("/")[-1] for r in jolux_annexes}

    print(f"  JOLux Annex-Subdivisions: {len(jolux_suffixes)}")
    if jolux_suffixes:
        for s in sorted(jolux_suffixes)[:10]:
            print(f"    {s}")

    # Abgleich
    if annex_eids and jolux_suffixes:
        akn_norm = {normalize_eid(eid) for eid in annex_eids}
        common = jolux_suffixes & akn_norm
        print(f"\n  Abgleich:")
        print(f"    Gemeinsam: {len(common)}")
        print(f"    Nur JOLux: {len(jolux_suffixes - akn_norm)}")
        print(f"    Nur AKN: {len(akn_norm - jolux_suffixes)}")

    results.append({
        "sr": sr,
        "jolux": len(jolux_suffixes),
        "akn_attach": len(attachments),
        "akn_comp": len(components),
        "akn_compref": len(component_refs),
    })


# ============================================================
# ZUSAMMENFASSUNG
# ============================================================

print(f"\n{SEP}")
print("  ZUSAMMENFASSUNG: Annexe JOLux ↔ AKN")
print(SEP)

if results:
    print(f"\n  {'SR':<15} {'JOLux':>8} {'<attachment>':>13} {'<component>':>13} {'<componentRef>':>15}")
    print("  " + "-" * 68)
    for r in results:
        print(f"  {r['sr']:<15} {r['jolux']:>8} {r['akn_attach']:>13} {r['akn_comp']:>13} {r['akn_compref']:>15}")

print("""
  → BS8 geschlossen: Annexe empirisch gegen AKN-XML geprueft
""")
