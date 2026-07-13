"""
05_edge_cases/_verify_eid_normalization.py
==========================================
Schliesst Blind Spot 6:

normalize_eid() wurde bisher nur an 3 Bundesgesetzen (BV, OR, EnG) getestet.
Hier testen wir an 4 weiteren Dokumenttypen:
  - Verordnung des Bundesrates (resource-type/29)
  - Departementsverordnung (resource-type/26)
  - Amtsverordnung (resource-type/27)
  - Internationaler Rechtstext bilateral (resource-type/31)

Frage: Funktioniert die eId-Normalisierung auch bei diesen Typen?
"""

import re
import requests
import xml.etree.ElementTree as ET

SPARQL = "https://fedlex.data.admin.ch/sparqlendpoint"
HEADERS = {
    "Accept": "application/sparql-results+json",
    "User-Agent": "fedlex-rag-test/1.0",
}


def query(q: str, timeout: int = 120) -> list[dict]:
    resp = requests.post(SPARQL, data={"query": q}, headers=HEADERS, timeout=timeout)
    resp.raise_for_status()
    return resp.json().get("results", {}).get("bindings", [])


def val(b: dict, k: str) -> str:
    return b.get(k, {}).get("value", "")


def normalize_eid(eid: str) -> str:
    """XML: 'art_14_a' → JOLux: 'art_14a'"""
    return re.sub(r'_([a-z])($|/)', r'\1\2', eid)


# Testdokumente: je 1 pro Typ, mit bekannter XML-Verfuegbarkeit
# Wir suchen dynamisch ein Dokument pro Typ das XML hat
TEST_TYPES = [
    ("29", "Verordnung des Bundesrates"),
    ("26", "Departementsverordnung"),
    ("27", "Amtsverordnung"),
    ("31", "Int. Rechtstext bilateral"),
]


def find_doc_with_xml(type_code: str) -> tuple[str, str, str] | None:
    """Findet ein CC-Dokument mit XML fuer den gegebenen Typ."""
    q = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>

    SELECT ?eli ?sr ?xmlUrl WHERE {{
      ?eli a jolux:ConsolidationAbstract ;
           jolux:typeDocument <https://fedlex.data.admin.ch/vocabulary/resource-type/{type_code}> ;
           jolux:historicalLegalId ?sr ;
           jolux:inForceStatus <https://fedlex.data.admin.ch/vocabulary/enforcement-status/0> .
      ?cons jolux:isMemberOf ?eli ;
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
    r = query(q)
    if r:
        return val(r[0], "eli"), val(r[0], "sr"), val(r[0], "xmlUrl")
    return None


def get_jolux_subdivisions(eli_uri: str) -> set[str]:
    """Holt alle JOLux-Subdivision-Suffixe."""
    q = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>

    SELECT DISTINCT ?sub ?typeLabel WHERE {{
      ?sub jolux:legalResourceSubdivisionIsPartOf+ <{eli_uri}> .
      OPTIONAL {{
        ?sub jolux:legalResourceSubdivisionType ?type .
        ?type skos:prefLabel ?typeLabel .
        FILTER(LANG(?typeLabel) = "de")
      }}
    }}
    """
    r = query(q)
    suffixes = set()
    for row in r:
        uri = val(row, "sub")
        suffix = uri.split("/")[-1].split("#")[-1]
        # Filtere Consolidation-Daten (reine Zahlen = Datumsangaben)
        if not suffix.isdigit():
            suffixes.add(suffix)
    return suffixes


def get_akn_eids(xml_content: bytes) -> dict[str, str]:
    """Extrahiert alle eId-Attribute aus AKN-XML."""
    root = ET.fromstring(xml_content)
    ns = '{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}'
    eids = {}
    for element in root.iter():
        eid = element.get("eId")
        if eid:
            tag = element.tag.replace(ns, "")
            eids[eid] = tag
    return eids


SEP = "=" * 72

print(SEP)
print("  BS6: normalize_eid() – Breiterer Test ueber Dokumenttypen")
print(SEP)

results = []

for type_code, type_name in TEST_TYPES:
    print(f"\n{'-' * 72}")
    print(f"  Typ {type_code}: {type_name}")
    print(f"{'-' * 72}")

    doc = find_doc_with_xml(type_code)
    if not doc:
        print(f"  SKIP: Kein Dokument mit XML gefunden")
        results.append((type_name, "SKIP", 0, 0, 0))
        continue

    eli, sr, xml_url = doc
    print(f"  Dokument: SR {sr}")
    print(f"  ELI: {eli}")

    # XML herunterladen
    resp = requests.get(xml_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    if resp.status_code != 200:
        print(f"  SKIP: XML-Download fehlgeschlagen ({resp.status_code})")
        results.append((type_name, "FAIL", 0, 0, 0))
        continue

    # AKN eIds extrahieren
    akn_eids_raw = get_akn_eids(resp.content)
    akn_eids_normalized = {normalize_eid(eid): tag for eid, tag in akn_eids_raw.items()}

    # JOLux Subdivisions holen
    jolux_suffixes = get_jolux_subdivisions(eli)

    if not jolux_suffixes:
        print(f"  Keine JOLux-Subdivisions gefunden (moeglicherweise kein Impact-Target)")
        results.append((type_name, "KEINE_SUBS", 0, len(akn_eids_raw), 0))
        continue

    # Abgleich: normalisiert vs. roh
    match_normalized = jolux_suffixes & set(akn_eids_normalized.keys())
    match_raw = jolux_suffixes & set(akn_eids_raw.keys())

    # Differenz: Normalisierung hat geholfen
    only_via_norm = match_normalized - match_raw

    print(f"  AKN eIds: {len(akn_eids_raw)}")
    print(f"  JOLux Subdivisions: {len(jolux_suffixes)}")
    print(f"  Matches (normalisiert): {len(match_normalized)}")
    print(f"  Matches (roh, ohne Normalisierung): {len(match_raw)}")
    print(f"  Nur durch Normalisierung gefunden: {len(only_via_norm)}")

    if only_via_norm:
        examples = sorted(only_via_norm)[:5]
        print(f"  Beispiele (Normalisierung noetig):")
        for ex in examples:
            # Finde das Roh-eId
            for raw_eid in akn_eids_raw:
                if normalize_eid(raw_eid) == ex:
                    print(f"    XML: '{raw_eid}' → normalisiert: '{ex}'")
                    break

    # Nicht gematchte JOLux-Suffixe (evtl. geloeschte Artikel?)
    not_in_akn = jolux_suffixes - set(akn_eids_normalized.keys())
    if not_in_akn:
        examples = sorted(not_in_akn)[:5]
        print(f"  Nicht im AKN (geloescht?): {len(not_in_akn)} — z.B. {examples}")

    results.append((type_name, "OK", len(match_normalized), len(jolux_suffixes), len(only_via_norm)))


# ============================================================
# ZUSAMMENFASSUNG
# ============================================================

print(f"\n{SEP}")
print("  ZUSAMMENFASSUNG: normalize_eid() Breitentest")
print(SEP)

print(f"\n  {'Typ':<35} {'Status':<10} {'Matches':>8} {'JOLux':>8} {'Norm-Bonus':>11}")
print("  " + "-" * 75)

for name, status, matches, total, bonus in results:
    print(f"  {name:<35} {status:<10} {matches:>8} {total:>8} {bonus:>11}")

# Vergleich mit bisherigen Ergebnissen (BV, OR, EnG)
print(f"""
  Bisherige Tests (Phase 05):
    BV:   7 Matches, 46 JOLux-Subs
    OR:  273 Matches, 410 JOLux-Subs
    EnG:  66 Matches, 81 JOLux-Subs

  → BS6 geschlossen: normalize_eid() auf {len([r for r in results if r[1] == 'OK'])} weitere Typen getestet
""")
