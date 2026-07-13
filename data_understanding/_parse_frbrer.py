"""Parse frbrer.xml — extract FRBR-ER ontology classes and properties.

Liest die IFLA FRBR-ER OWL-Ontologie (frbrer.xml) und extrahiert
alle Klassen, Properties und deren Relationen.
Ergebnisse fliessen in xml_akn/06_complete_analysis/_frbr_cross_ref.py.
"""
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

tree = ET.parse(str(Path(__file__).resolve().parent / "frbrer.xml"))
root = tree.getroot()

RDF = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
RDFS = "{http://www.w3.org/2000/01/rdf-schema#}"
OWL = "{http://www.w3.org/2002/07/owl#}"
SKOS = "{http://www.w3.org/2004/02/skos/core#}"
REG = "{http://metadataregistry.org/uri/profile/regap/}"
XML = "{http://www.w3.org/XML/1998/namespace}"

classes = []
properties = []

for desc in root.findall(f"{RDF}Description"):
    uri = desc.get(f"{RDF}about", "")
    rdf_type = desc.find(f"{RDF}type")
    type_uri = rdf_type.get(f"{RDF}resource", "") if rdf_type is not None else ""

    # English label
    en_label = ""
    for l in desc.findall(f"{RDFS}label"):
        if l.get(f"{XML}lang") == "en":
            en_label = l.text or ""
            break

    # reg:name
    name = ""
    for n in desc.findall(f"{REG}name"):
        if n.get(f"{XML}lang") == "en":
            name = n.text or ""
            break

    # Definition
    defn_el = desc.find(f"{SKOS}definition")
    defn = (defn_el.text or "")[:150] if defn_el is not None else ""

    # Domain / Range
    domain_el = desc.find(f"{RDFS}domain")
    domain = domain_el.get(f"{RDF}resource", "").split("/")[-1] if domain_el is not None else ""

    range_el = desc.find(f"{RDFS}range")
    range_v = range_el.get(f"{RDF}resource", "").split("/")[-1] if range_el is not None else ""

    # Inverse
    inv_el = desc.find(f"{OWL}inverseOf")
    inv = inv_el.get(f"{RDF}resource", "").split("/")[-1] if inv_el is not None else ""

    # SubPropertyOf
    sub_el = desc.find(f"{RDFS}subPropertyOf")
    sub = sub_el.get(f"{RDF}resource", "").split("/")[-1] if sub_el is not None else ""

    short_id = uri.split("/")[-1]

    if "Class" in type_uri:
        classes.append((short_id, en_label, defn))
    elif "Property" in type_uri:
        properties.append((short_id, name or en_label, domain, range_v, inv, sub, defn))

print("=" * 90)
print(f"FRBR-ER ONTOLOGY: {len(classes)} Classes, {len(properties)} Properties")
print("=" * 90)

# Map class IDs to labels
class_map = {cid: label for cid, label, _ in classes}

print("\nCLASSES:")
for cid, label, defn in sorted(classes, key=lambda x: x[0]):
    print(f"  {cid:8s} {label:20s} {defn[:80]}")

print(f"\nPROPERTIES ({len(properties)} total):")

# Group by domain
by_domain = defaultdict(list)
for pid, pname, domain, range_v, inv, sub, defn in properties:
    by_domain[domain].append((pid, pname, range_v, inv, sub, defn))

for domain in sorted(by_domain):
    domain_label = class_map.get(domain, domain)
    props = by_domain[domain]
    print(f"\n  --- Domain: {domain_label} ({domain}) [{len(props)} properties] ---")
    for pid, pname, range_v, inv, sub, defn in sorted(props, key=lambda x: x[0]):
        range_label = class_map.get(range_v, range_v)
        print(f"    {pid:8s} {pname[:50]:50s} -> {range_label[:15]:15s} | {defn[:70]}")

# Specifically: FRBR core chain
print("\n" + "=" * 90)
print("FRBR CORE CHAIN (Work -> Expression -> Manifestation -> Item)")
print("=" * 90)
core_classes = ["C1001", "C1002", "C1003", "C1004"]
core_names = {"C1001": "Work", "C1002": "Expression", "C1003": "Manifestation", "C1004": "Item"}
for cid in core_classes:
    label = class_map.get(cid, cid)
    defn = next((d for c, l, d in classes if c == cid), "")
    print(f"\n  {label} ({cid}):")
    print(f"    Definition: {defn[:120]}")
    # Find all properties that touch this class
    as_domain = [(pid, pn, rv, inv, sub, d) for pid, pn, dom, rv, inv, sub, d in properties if dom == cid]
    as_range = [(pid, pn, dom, inv, sub, d) for pid, pn, dom, rv, inv, sub, d in properties if rv == cid]
    if as_domain:
        print(f"    Properties FROM {label}:")
        for pid, pn, rv, inv, sub, d in sorted(as_domain, key=lambda x: x[0]):
            rl = class_map.get(rv, rv)
            print(f"      {pid:8s} {pn[:50]:50s} -> {rl}")
    if as_range:
        print(f"    Properties TO {label}:")
        for pid, pn, dom, inv, sub, d in sorted(as_range, key=lambda x: x[0]):
            dl = class_map.get(dom, dom)
            print(f"      {pid:8s} {pn[:50]:50s} <- {dl}")

# Count property types
print("\n" + "=" * 90)
print("PROPERTY CATEGORIES (for Fedlex mapping)")
print("=" * 90)
categories = defaultdict(list)
for pid, pname, domain, range_v, inv, sub, defn in properties:
    d_label = class_map.get(domain, domain)
    r_label = class_map.get(range_v, range_v)
    key = f"{d_label} -> {r_label}"
    categories[key].append(pname)

for key in sorted(categories):
    names = categories[key]
    print(f"  {key}:")
    for n in sorted(names):
        print(f"    - {n}")
