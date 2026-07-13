"""
CRISP-DM Phase 2: Data Understanding
05 Edge Cases – JOLux ↔ AKN Schnittstellen-Analyse
=====================================================
Umfassende Analyse wo sich JOLux (SPARQL/RDF) und AKN (XML) ueberschneiden,
ergaenzen oder widersprechen.

Testet an 3 Gesetzen (BV, OR, EnG):
  1. Subdivisions-Abgleich (JOLux vs AKN eIds)
  2. Typ-Alignment (JOLux type vs AKN tag)
  3. Inline-Referenzen (<ref>) vs formelle Zitationen (JOLux Citations)
  4. Impact-Targets vs AKN-Knoten
  5. Fussnoten vs Impact-Historie

Ergebnis: 5 Schnittstellen-Typen identifiziert:
  1. xml_url:        JOLux liefert URL → AKN liest XML     (Einbahnstrasse)
  2. Subdivisions:   Beide kennen Artikel-URIs              (Abgleich moeglich)
  3. Impacts/FN:     JOLux = strukturiert, AKN = Prosatext  (Komplementaer)
  4. Zitationen:     JOLux = formal (RDF), AKN = inline     (Teilueberschneidung)
  5. eId-Normierung: _normalize_eid() als gemeinsame Bruecke

HINWEIS: Dieses Skript benoetigt die backend-Module jolux_tools und akn_tools
         aus macro-graphRAG-fedlex/src/backend/. Falls nicht verfuegbar,
         siehe die vereinfachten Skripte in 04_data_patterns/.

Aufruf:
    cd macro-graphRAG-fedlex
    python ../data_understanding/jolux/05_edge_cases/_jolux_akn_interfaces.py
"""

import sys
import os
import re
import xml.etree.ElementTree as ET
import requests
from collections import Counter, defaultdict

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

# Test-Gesetze (verschiedene Epochen und Komplexitaeten)
LAWS = [
    ("BV",  "https://fedlex.data.admin.ch/eli/cc/1999/404"),
    ("OR",  "https://fedlex.data.admin.ch/eli/cc/27/317_321_377"),
    ("EnG", "https://fedlex.data.admin.ch/eli/cc/2017/762"),
]

SEP = "=" * 72


def sparql_query(query):
    """Fuehrt eine SPARQL-Query aus."""
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    if response.status_code == 200:
        return response.json().get("results", {}).get("bindings", [])
    return []


def normalize_eid(eid):
    """XML: 'art_14_a' → JOLux: 'art_14a'"""
    return re.sub(r'_([a-z])($|/)', r'\1\2', eid)


def get_xml_url(eli_uri):
    """Holt die XML-Download-URL via FRBR-Kette."""
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?url WHERE {{
        ?consolidation jolux:isMemberOf <{eli_uri}> ;
                       jolux:dateApplicability ?date ;
                       jolux:isRealizedBy ?expression .
        ?expression jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
                    jolux:isEmbodiedBy ?manifestation .
        ?manifestation jolux:isExemplifiedBy ?url .
        FILTER(CONTAINS(STR(?url), "xml"))
    }} ORDER BY DESC(?date) LIMIT 1
    """
    bindings = sparql_query(query)
    if bindings:
        return bindings[0].get("url", {}).get("value")
    return None


def get_jolux_subdivisions(eli_uri):
    """Holt alle JOLux-Subdivisions mit Typ."""
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    SELECT DISTINCT ?subdivision ?typeLabel WHERE {{
      {{ ?subdivision jolux:legalResourceSubdivisionIsPartOf+ <{eli_uri}> . }}
      UNION
      {{ ?consolidation jolux:isMemberOf <{eli_uri}> .
         ?subdivision jolux:legalResourceSubdivisionIsPartOf+ ?consolidation . }}
      OPTIONAL {{
        ?subdivision jolux:legalResourceSubdivisionType ?type .
        ?type skos:prefLabel ?typeLabel .
        FILTER(LANG(?typeLabel) = "de")
      }}
    }}
    """
    bindings = sparql_query(query)
    result = []
    for b in bindings:
        uri = b.get("subdivision", {}).get("value", "")
        suffix = uri.split("/")[-1].split("#")[-1]
        stype = b.get("typeLabel", {}).get("value", "?")
        result.append({"uri": uri, "suffix": suffix, "type": stype})
    return result


def get_jolux_citations(eli_uri):
    """Holt formale Zitationen."""
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT DISTINCT ?fromNode ?toNode WHERE {{
      ?citation a jolux:Citation ;
                jolux:citationFromLegalResource ?fromNode ;
                jolux:citationToLegalResource ?toNode .
      FILTER (
        CONTAINS(STR(?fromNode), "{eli_uri}") ||
        CONTAINS(STR(?toNode), "{eli_uri}")
      )
    }}
    LIMIT 100
    """
    return sparql_query(query)


def get_jolux_impacts(eli_uri):
    """Holt Impact-Targets."""
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT DISTINCT ?target WHERE {{
      ?impact a jolux:LegalResourceImpact ;
              jolux:impactToLegalResource ?target .
      FILTER(CONTAINS(STR(?target), "{eli_uri}"))
    }}
    """
    return sparql_query(query)


def get_akn_eids(xml_content):
    """Extrahiert alle eId-Attribute aus AKN-XML."""
    root = ET.fromstring(xml_content)
    ns_string = '{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}'
    eids = {}
    for element in root.iter():
        eid = element.get("eId")
        if eid:
            tag = element.tag.replace(ns_string, "")
            eids[normalize_eid(eid)] = tag
    return eids


def get_akn_refs(xml_content):
    """Extrahiert alle <ref>-Elemente aus AKN-XML."""
    root = ET.fromstring(xml_content)
    ns = {'akn': 'http://docs.oasis-open.org/legaldocml/ns/akn/3.0'}
    refs = []
    for ref in root.findall('.//akn:ref', ns):
        href = ref.get("href", "")
        if href:
            refs.append(href)
    return refs


def analyze_law(name, eli):
    print(f"\n{SEP}")
    print(f"  {name} — {eli}")
    print(SEP)

    # 1. XML-URL holen
    xml_url = get_xml_url(eli)
    if not xml_url:
        print("  SKIP: Keine XML-URL gefunden")
        return
    print(f"  XML: ...{xml_url[-60:]}")

    # XML herunterladen
    resp = requests.get(xml_url, headers={"User-Agent": "Mozilla/5.0"})
    if resp.status_code != 200:
        print(f"  SKIP: XML-Download fehlgeschlagen ({resp.status_code})")
        return
    xml_content = resp.content

    # 2. Subdivisions-Abgleich
    print(f"\n  --- Subdivisions-Abgleich ---")
    jolux_subs = get_jolux_subdivisions(eli)
    akn_eids = get_akn_eids(xml_content)

    jolux_suffixes = {s["suffix"] for s in jolux_subs}
    akn_suffixes = set(akn_eids.keys())

    common = jolux_suffixes & akn_suffixes
    only_jolux = jolux_suffixes - akn_suffixes
    only_akn = akn_suffixes - jolux_suffixes

    print(f"  JOLux: {len(jolux_suffixes)} Subdivisions")
    print(f"  AKN:   {len(akn_suffixes)} Knoten mit eId")
    print(f"  Gemeinsam: {len(common)}")
    print(f"  Nur JOLux: {len(only_jolux)}")
    if only_jolux:
        samples = sorted(only_jolux)[:8]
        print(f"    Beispiele: {', '.join(samples)}")
    print(f"  Nur AKN:   {len(only_akn)}")
    if only_akn:
        samples = sorted(only_akn)[:8]
        print(f"    Beispiele: {', '.join(samples)}")

    # 3. Typ-Alignment
    print(f"\n  --- Typ-Alignment (JOLux type vs AKN tag) ---")
    jolux_by_suffix = {s["suffix"]: s.get("type", "?") for s in jolux_subs}

    type_pairs = Counter()
    mismatches = []
    for suffix in common:
        jt = jolux_by_suffix.get(suffix, "?").lower()
        at = akn_eids.get(suffix, "?").lower()
        type_pairs[(jt, at)] += 1
        if jt != at and jt != "?" and at != "?":
            mismatches.append((suffix, jt, at))

    for (jt, at), cnt in type_pairs.most_common(10):
        match = "+" if jt == at else "~"
        print(f"    {match} JOLux={jt:20} AKN={at:20} ({cnt}x)")
    if mismatches:
        print(f"  Mismatches: {len(mismatches)}")
        for s, jt, at in mismatches[:5]:
            print(f"    {s}: JOLux={jt} vs AKN={at}")

    # 4. Inline-Refs vs formelle Zitationen
    print(f"\n  --- Inline-Refs (AKN) vs Formelle Zitationen (JOLux) ---")
    akn_refs = get_akn_refs(xml_content)
    jolux_cits = get_jolux_citations(eli)

    akn_ext_targets = set()
    for href in akn_refs:
        if "/eli/" in href and eli not in href:
            parts = href.split("/eli/")
            if len(parts) == 2:
                segs = ("/eli/" + parts[1]).split("/")
                if len(segs) >= 5:
                    base = "https://fedlex.data.admin.ch" + "/".join(segs[:5])
                    akn_ext_targets.add(base)

    jolux_cit_targets = set()
    for c in jolux_cits:
        for key in ("fromNode", "toNode"):
            val = c.get(key, {}).get("value", "")
            if val and eli not in val and "/eli/" in val:
                parts = val.split("/eli/")
                segs = ("/eli/" + parts[1]).split("/")
                if len(segs) >= 5:
                    base = "https://fedlex.data.admin.ch" + "/".join(segs[:5])
                    jolux_cit_targets.add(base)

    print(f"  AKN inline <ref>: {len(akn_refs)} total")
    print(f"    Externe Gesetze referenziert: {len(akn_ext_targets)}")
    print(f"  JOLux formelle Zitationen: {len(jolux_cits)}")
    print(f"    Externe Gesetze referenziert: {len(jolux_cit_targets)}")

    both_cite = akn_ext_targets & jolux_cit_targets
    only_akn_cite = akn_ext_targets - jolux_cit_targets
    only_jolux_cite = jolux_cit_targets - akn_ext_targets
    print(f"  Ueberschneidung: {len(both_cite)} Gesetze in beiden")
    if only_akn_cite:
        print(f"  Nur in AKN <ref>: {len(only_akn_cite)}")
    if only_jolux_cite:
        print(f"  Nur in JOLux Citations: {len(only_jolux_cite)}")

    # 5. Impact-Targets vs AKN-Knoten
    print(f"\n  --- Impact-Targets vs AKN-Knoten ---")
    impact_bindings = get_jolux_impacts(eli)
    impact_suffixes = set()
    for b in impact_bindings:
        target = b.get("target", {}).get("value", "")
        suffix = target.replace(eli + "/", "")
        if suffix != target:
            impact_suffixes.add(suffix)

    impacts_in_akn = impact_suffixes & akn_suffixes
    impacts_not_in_akn = impact_suffixes - akn_suffixes

    print(f"  Impact-Targets: {len(impact_suffixes)} unique")
    print(f"  Davon in aktuellem AKN: {len(impacts_in_akn)}")
    print(f"  Nicht in AKN (historisch/geloescht): {len(impacts_not_in_akn)}")
    if impacts_not_in_akn:
        samples = sorted(impacts_not_in_akn)[:5]
        print(f"    Beispiele: {', '.join(samples)}")


def main():
    print("=" * 56)
    print("  JOLux <-> AKN Schnittstellen-Exploration")
    print("=" * 56)

    for name, eli in LAWS:
        try:
            analyze_law(name, eli)
        except Exception as e:
            print(f"  FEHLER bei {name}: {e}")

    print(f"\n{SEP}")
    print("  ZUSAMMENFASSUNG")
    print(SEP)
    print("""
  Schnittstellen-Typen:
    1. xml_url:        JOLux liefert URL -> AKN liest XML     (Einbahnstrasse)
    2. Subdivisions:   Beide kennen Artikel-URIs              (Abgleich moeglich)
    3. Impacts/FN:     JOLux = strukturiert, AKN = Prosatext  (Komplementaer)
    4. Zitationen:     JOLux = formal (RDF), AKN = inline     (Teilueberschneidung)
    5. eId-Normierung: normalize_eid() als gemeinsame Bruecke
    """)


if __name__ == "__main__":
    main()
