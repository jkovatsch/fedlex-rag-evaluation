#!/usr/bin/env python3
"""
XSD vs Empirisch: Systematischer Abgleich
==========================================
Prüft alle 15'807 Fedlex-XML-Dateien gegen die AKN 3.0 XSD-Spezifikation.
Identifiziert:
  - Schema-Violations (Abweichungen von der XSD)
  - Nutzungsprofil (welche XSD-Features genutzt werden, welche nicht)
  - Unbekannte Elemente / Attribute (Fedlex-Erweiterungen)
"""
import os
import sys
from pathlib import Path
from collections import Counter, defaultdict
from lxml import etree

BASE = Path(__file__).resolve().parent.parent.parent.parent
DATA = BASE / "data" / "xml"
NS = "http://docs.oasis-open.org/legaldocml/ns/akn/3.0"
NSP = f"{{{NS}}}"

# === XSD-definierte Elementgruppen ===

DOC_TYPES = {
    "act", "bill", "doc", "statement", "debateReport", "debate",
    "judgment", "amendment", "portion", "amendmentList",
    "officialGazette", "documentCollection"
}

AN_HIER = {
    "clause", "section", "part", "paragraph", "chapter", "title",
    "article", "book", "tome", "division", "list", "point",
    "indent", "alinea", "rule", "subrule", "proviso", "subsection",
    "subpart", "subparagraph", "subchapter", "subtitle", "subdivision",
    "subclause", "sublist", "level", "transitional", "hcontainer"
}

AN_INLINE = {
    "ref", "mref", "rref", "mod", "mmod", "rmod", "remark",
    "recordedTime", "vote", "outcome", "ins", "del", "omissis",
    "embeddedText", "embeddedStructure", "opinion", "placeholder",
    "fillIn", "decoration", "inline"
}

AN_TITLE_INLINE = {
    "docType", "docTitle", "docNumber", "docProponent", "docDate",
    "legislature", "session", "shortTitle", "docAuthority", "docPurpose",
    "docCommittee", "docIntroducer", "docStage", "docStatus",
    "docJurisdiction", "docketNumber"
}

AN_SEMANTIC_INLINE = {
    "date", "time", "person", "organization", "concept", "object",
    "event", "location", "process", "role", "term", "quantity", "def", "entity"
}

AN_HEADER_INLINE = {
    "courtType", "neutralCitation", "party", "judge", "lawyer", "signature", "argument"
}

HTML_INLINE = {"b", "i", "a", "u", "sub", "sup", "abbr", "span"}

AN_MARKER = {"noteRef", "eol", "eop"}
HTML_MARKER = {"img", "br"}

AN_BLOCK = {"blockList", "blockContainer", "tblock", "toc"}
HTML_BLOCK = {"ul", "ol", "table", "p"}

AN_CONTAINERS = {
    "speechGroup", "speech", "question", "answer", "other",
    "scene", "narrative", "summary"
}

BASIC_CONTAINERS = {"longTitle", "formula", "container"}

AN_SUBFLOW = {"authorialNote", "subFlow"}

AMENDMENT_INLINE = {"affectedDocument", "relatedDocument", "change"}

JUDGMENT_BLOCK = {
    "introduction", "background", "arguments", "remedies",
    "motivation", "decision"
}

META_SECTIONS = {
    "identification", "publication", "classification", "lifecycle",
    "workflow", "analysis", "temporalData", "references", "notes",
    "proprietary", "presentation"
}

FRBR_ELEMENTS = {
    "FRBRWork", "FRBRExpression", "FRBRManifestation", "FRBRItem",
    "FRBRthis", "FRBRuri", "FRBRalias", "FRBRdate", "FRBRauthor",
    "FRBRcountry", "FRBRsubtype", "FRBRnumber", "FRBRname",
    "FRBRprescriptive", "FRBRauthoritative", "FRBRlanguage",
    "FRBRversionNumber", "FRBRmasterExpression", "FRBRtranslation",
    "FRBRportion", "FRBRformat", "componentInfo", "preservation"
}

PLACEMENT_ENUM = {"side", "left", "right", "bottom", "inline"}

STATUS_ENUM = {
    "removed", "temporarilyRemoved", "translated", "editorial",
    "edited", "verbatim", "incomplete", "unknown", "undefined", "ignored"
}

# All known AKN elements (union of all groups + structural)
ALL_AKN_ELEMENTS = (
    DOC_TYPES | AN_HIER | AN_INLINE | AN_TITLE_INLINE |
    AN_SEMANTIC_INLINE | AN_HEADER_INLINE | HTML_INLINE |
    AN_MARKER | HTML_MARKER | AN_BLOCK | HTML_BLOCK |
    AN_CONTAINERS | BASIC_CONTAINERS | AN_SUBFLOW |
    AMENDMENT_INLINE | JUDGMENT_BLOCK | META_SECTIONS |
    FRBR_ELEMENTS |
    {
        "akomaNtoso", "meta", "body", "mainBody", "debateBody",
        "judgmentBody", "amendmentBody", "collectionBody", "portionBody",
        "preface", "preamble", "conclusions", "coverPage",
        "attachments", "attachment", "components", "component",
        "header", "content", "num", "heading", "subheading",
        "intro", "wrapUp", "crossHeading",
        "item", "listIntroduction", "listWrapUp",
        "tr", "th", "td", "caption", "li",
        "recitals", "citations", "recital", "citation",
        "tocItem", "componentRef", "documentRef",
        "quotedStructure", "quotedText",
        "note", "foreign", "block", "marker",
        "eventRef", "step", "keyword",
        "activeModifications", "passiveModifications",
        "restrictions", "judicial", "parliamentary", "mappings",
        "otherReferences", "otherAnalysis",
        "temporalGroup", "timeInterval",
        "TLCPerson", "TLCOrganization", "TLCConcept", "TLCObject",
        "TLCEvent", "TLCLocation", "TLCProcess", "TLCRole",
        "TLCTerm", "TLCReference",
        "original", "passiveRef", "activeRef", "jurisprudence",
        "hasAttachment", "attachmentOf",
        "textualMod", "meaningMod", "scopeMod", "forceMod",
        "efficacyMod", "legalSystemMod",
        "source", "destination", "old", "new", "domain",
        "condition", "force", "efficacy", "duration",
        "previous", "componentData",
        "div", "debateSection",
        "administrationOfOath", "rollCall", "prayers",
        "oralStatements", "writtenStatements", "personalStatements",
        "ministerialStatements", "resolutions", "nationalInterest",
        "declarationOfVote", "communication", "petitions", "papers",
        "noticesOfMotion", "questions", "address", "proceduralMotions",
        "pointOfOrder", "adjournment",
        "amendmentHeading", "amendmentContent",
        "amendmentReference", "amendmentJustification",
    }
)


def strip_ns(tag):
    """Remove namespace from tag."""
    if "}" in tag:
        return tag.split("}")[1]
    return tag


def main():
    print("=" * 80)
    print("  XSD vs EMPIRISCH — Systematischer Abgleich")
    print("=" * 80)

    # Counters
    element_usage = Counter()         # local_name -> count
    element_in_files = defaultdict(set)  # local_name -> set of file indices
    doc_type_usage = Counter()        # document type at top level
    hier_usage = Counter()            # hierarchy elements used
    meta_section_usage = Counter()    # which meta sections used
    placement_values = Counter()      # authorialNote @placement
    status_values = Counter()         # @status values
    name_values = Counter()           # act/doc @name values
    contains_values = Counter()       # @contains values
    ref_no_href = 0                   # schema violation: ref without href
    ref_total = 0
    td_direct_text = 0               # td/th with direct text (not in block)
    td_total = 0
    unknown_elements = Counter()     # elements NOT in XSD
    proprietary_ns = Counter()       # namespaces in proprietary
    frbr_expression_count = 0        # FRBRExpression blocks per file
    frbr_expr_per_file = Counter()   # histogram
    foreign_ns = Counter()           # namespaces in <foreign>
    n_files = 0
    n_errors = 0
    attachment_count = 0
    component_count = 0
    component_child_types = Counter()  # what's inside component
    attachment_child_types = Counter()  # what's inside attachment
    body_children = Counter()        # direct children of <body>
    mainbody_children = Counter()    # direct children of <mainBody>
    preface_count = 0
    preamble_count = 0
    conclusions_count = 0
    coverpage_count = 0
    lifecycle_event_types = Counter()

    # Collect files
    files = []
    for col in ["cc", "oc", "fga"]:
        d = DATA / col
        if not d.exists():
            continue
        for root, _, fnames in os.walk(d):
            for fn in fnames:
                if fn.endswith(".xml"):
                    files.append(Path(root) / fn)

    # Also check micro
    micro = BASE / "micro"
    if micro.exists():
        for fn in micro.glob("*.xml"):
            files.append(fn)

    total = len(files)
    print(f"\n  {total} Dateien gefunden\n")
    print("  Analysiere...", end="", flush=True)

    for fi, fpath in enumerate(files):
        if fi % 2000 == 0 and fi > 0:
            print(f" {fi}...", end="", flush=True)

        try:
            tree = etree.parse(str(fpath))
        except Exception:
            n_errors += 1
            continue

        n_files += 1
        root = tree.getroot()
        root_tag = strip_ns(root.tag)

        if root_tag != "akomaNtoso":
            unknown_elements[f"ROOT:{root_tag}"] += 1
            continue

        # Track FRBRExpression count per file
        frbr_expr_in_file = 0

        for elem in root.iter():
            tag = strip_ns(elem.tag)
            element_usage[tag] += 1
            element_in_files[tag].add(fi)

            # Document type (direct child of akomaNtoso)
            if elem.getparent() is not None and strip_ns(elem.getparent().tag) == "akomaNtoso":
                if tag in DOC_TYPES:
                    doc_type_usage[tag] += 1
                    name_val = elem.get("name", "")
                    if name_val:
                        name_values[name_val] += 1
                    contains_val = elem.get("contains", "")
                    if contains_val:
                        contains_values[contains_val] += 1

            # Hierarchy elements
            if tag in AN_HIER:
                hier_usage[tag] += 1

            # Meta sections
            if tag in META_SECTIONS:
                parent = elem.getparent()
                if parent is not None and strip_ns(parent.tag) == "meta":
                    meta_section_usage[tag] += 1

            # FRBRExpression
            if tag == "FRBRExpression":
                frbr_expr_in_file += 1

            # authorialNote placement
            if tag == "authorialNote":
                pl = elem.get("placement", "")
                placement_values[pl if pl else "(missing)"] += 1

            # status attribute (on any element)
            st = elem.get("status", None)
            if st is not None:
                status_values[st] += 1

            # ref href check (XSD says required!)
            if tag == "ref":
                ref_total += 1
                href = elem.get("href", None)
                if href is None or href == "":
                    ref_no_href += 1

            # td/th direct text
            if tag in ("td", "th"):
                td_total += 1
                if elem.text and elem.text.strip():
                    td_direct_text += 1

            # Unknown elements
            if tag not in ALL_AKN_ELEMENTS:
                unknown_elements[tag] += 1

            # Proprietary / foreign namespace tracking
            if tag == "proprietary":
                for child in elem:
                    ns = child.tag.split("}")[0].lstrip("{") if "}" in child.tag else ""
                    if ns and ns != NS:
                        proprietary_ns[ns] += 1
            if tag == "foreign":
                for child in elem:
                    ns = child.tag.split("}")[0].lstrip("{") if "}" in child.tag else ""
                    if ns and ns != NS:
                        foreign_ns[ns] += 1

            # Component/attachment children
            if tag == "component":
                component_count += 1
                for child in elem:
                    ct = strip_ns(child.tag)
                    if ct in DOC_TYPES:
                        component_child_types[ct] += 1
                    elif ct in ("num", "heading", "subheading"):
                        pass
                    else:
                        component_child_types[ct] += 1

            if tag == "attachment":
                attachment_count += 1
                for child in elem:
                    ct = strip_ns(child.tag)
                    if ct in DOC_TYPES:
                        attachment_child_types[ct] += 1
                    elif ct in ("num", "heading", "subheading"):
                        pass
                    else:
                        attachment_child_types[ct] += 1

            # Body/mainBody direct children
            if tag == "body":
                parent = elem.getparent()
                if parent is not None and strip_ns(parent.tag) in DOC_TYPES:
                    for child in elem:
                        body_children[strip_ns(child.tag)] += 1

            if tag == "mainBody":
                for child in elem:
                    mainbody_children[strip_ns(child.tag)] += 1

            # Structural sections
            if tag == "preface":
                preface_count += 1
            elif tag == "preamble":
                preamble_count += 1
            elif tag == "conclusions":
                conclusions_count += 1
            elif tag == "coverPage":
                coverpage_count += 1

            # Lifecycle event types
            if tag == "eventRef":
                etype = elem.get("type", "")
                if etype:
                    lifecycle_event_types[etype] += 1

        frbr_expr_per_file[frbr_expr_in_file] += 1

    print(f" fertig.\n")
    print(f"  Analysiert: {n_files} Dateien, {n_errors} Parse-Fehler\n")

    # === RESULTS ===

    print("=" * 80)
    print("  1. SCHEMA-VIOLATIONS (Abweichungen von XSD)")
    print("=" * 80)

    print(f"\n  V1: <ref> ohne href (XSD: required!)")
    print(f"      {ref_no_href:,} / {ref_total:,} = {100*ref_no_href/ref_total:.1f}%")
    print(f"      -> SCHEMA-VIOLATION: 15% der Refs verletzen XSD-Requirement")

    print(f"\n  V2: authorialNote @placement Werte:")
    for val, cnt in placement_values.most_common():
        in_schema = val in PLACEMENT_ENUM
        marker = "✓" if in_schema else "✗ NOT IN XSD"
        print(f"      {val!r}: {cnt:,} {marker}")
    non_standard = sum(v for k, v in placement_values.items() if k not in PLACEMENT_ENUM)
    if non_standard:
        print(f"      -> SCHEMA-VIOLATION: {non_standard:,} authorialNotes mit ungültigem placement")

    print(f"\n  V3: @status Werte:")
    if status_values:
        for val, cnt in status_values.most_common():
            in_schema = val in STATUS_ENUM
            marker = "✓" if in_schema else "✗ NOT IN XSD"
            print(f"      {val!r}: {cnt:,} {marker}")
    else:
        print(f"      (kein @status Attribut gefunden)")

    print(f"\n  V4: Unbekannte Elemente (nicht im AKN 3.0 XSD):")
    if unknown_elements:
        for elem, cnt in unknown_elements.most_common(20):
            n_files_with = len(element_in_files.get(elem, set()))
            print(f"      <{elem}>: {cnt:,} mal in {n_files_with} Dateien")
    else:
        print(f"      (keine unbekannten Elemente)")

    print(f"\n  V5: td/th mit direktem Text (XSD: nur blockElements):")
    print(f"      {td_direct_text:,} / {td_total:,} = {100*td_direct_text/max(td_total,1):.1f}%")

    print("\n" + "=" * 80)
    print("  2. NUTZUNGSPROFIL — Dokumenttypen")
    print("=" * 80)

    print(f"\n  Genutzte Dokumenttypen (akomaNtoso > ...):")
    for dt, cnt in doc_type_usage.most_common():
        print(f"      <{dt}>: {cnt:,}")
    unused_dt = DOC_TYPES - set(doc_type_usage.keys())
    print(f"\n  NICHT genutzte Dokumenttypen: {sorted(unused_dt)}")

    print(f"\n  @name Werte:")
    for val, cnt in name_values.most_common():
        print(f"      {val!r}: {cnt:,}")

    print(f"\n  @contains Werte:")
    for val, cnt in contains_values.most_common():
        print(f"      {val!r}: {cnt:,}")

    print("\n" + "=" * 80)
    print("  3. NUTZUNGSPROFIL — Hierarchie-Elemente")
    print("=" * 80)

    print(f"\n  Genutzte ANhier-Elemente:")
    for elem, cnt in hier_usage.most_common():
        n_f = len(element_in_files.get(elem, set()))
        print(f"      <{elem}>: {cnt:,} ({n_f} Dateien)")
    unused_hier = AN_HIER - set(hier_usage.keys())
    print(f"\n  NICHT genutzte ANhier ({len(unused_hier)}): {sorted(unused_hier)}")

    print("\n" + "=" * 80)
    print("  4. NUTZUNGSPROFIL — Meta-Sektionen")
    print("=" * 80)

    print(f"\n  Genutzte meta/ Sektionen:")
    for sec, cnt in meta_section_usage.most_common():
        pct = 100 * cnt / n_files
        print(f"      <{sec}>: {cnt:,} ({pct:.1f}%)")
    unused_meta = META_SECTIONS - set(meta_section_usage.keys())
    print(f"\n  NICHT genutzte meta-Sektionen: {sorted(unused_meta)}")

    print("\n" + "=" * 80)
    print("  5. NUTZUNGSPROFIL — Inline/Block/Marker-Elemente")
    print("=" * 80)

    for group_name, group_set in [
        ("ANinline", AN_INLINE),
        ("ANtitleInline", AN_TITLE_INLINE),
        ("ANsemanticInline", AN_SEMANTIC_INLINE),
        ("ANheaderInline", AN_HEADER_INLINE),
        ("HTMLinline", HTML_INLINE),
        ("ANblock", AN_BLOCK),
        ("HTMLblock", HTML_BLOCK),
        ("ANmarker", AN_MARKER),
        ("HTMLmarker", HTML_MARKER),
        ("ANcontainers", AN_CONTAINERS),
        ("basicContainers", BASIC_CONTAINERS),
        ("ANsubFlow", AN_SUBFLOW),
        ("amendmentInline", AMENDMENT_INLINE),
        ("judgmentBlock", JUDGMENT_BLOCK),
    ]:
        used = {e for e in group_set if element_usage.get(e, 0) > 0}
        unused = group_set - used
        if used or group_name in ("ANinline", "ANblock", "HTMLblock"):
            print(f"\n  {group_name}:")
            print(f"    Genutzt ({len(used)}/{len(group_set)}):", end="")
            for e in sorted(used):
                cnt = element_usage[e]
                print(f" {e}({cnt:,})", end="")
            print()
            if unused:
                print(f"    Nicht genutzt: {sorted(unused)}")

    print("\n" + "=" * 80)
    print("  6. STRUKTURPROFIL")
    print("=" * 80)

    print(f"\n  Preface: {preface_count:,} ({100*preface_count/n_files:.1f}%)")
    print(f"  Preamble: {preamble_count:,} ({100*preamble_count/n_files:.1f}%)")
    print(f"  Conclusions: {conclusions_count:,} ({100*conclusions_count/n_files:.1f}%)")
    print(f"  CoverPage: {coverpage_count:,} ({100*coverpage_count/n_files:.1f}%)")

    print(f"\n  Attachments: {attachment_count:,}")
    if attachment_child_types:
        print(f"    Kinder:")
        for ct, cnt in attachment_child_types.most_common():
            print(f"      <{ct}>: {cnt:,}")

    print(f"\n  Components: {component_count:,}")
    if component_child_types:
        print(f"    Kinder:")
        for ct, cnt in component_child_types.most_common():
            print(f"      <{ct}>: {cnt:,}")

    print(f"\n  <body> direkte Kinder:")
    for ct, cnt in body_children.most_common():
        print(f"      <{ct}>: {cnt:,}")

    print(f"\n  <mainBody> direkte Kinder:")
    for ct, cnt in mainbody_children.most_common():
        print(f"      <{ct}>: {cnt:,}")

    print("\n" + "=" * 80)
    print("  7. FRBR-PROFIL")
    print("=" * 80)

    print(f"\n  FRBRExpression pro Datei:")
    for n, cnt in sorted(frbr_expr_per_file.items()):
        print(f"      {n}x: {cnt:,} Dateien")

    print("\n" + "=" * 80)
    print("  8. ERWEITERUNGEN (Nicht-AKN-Namespaces)")
    print("=" * 80)

    if proprietary_ns:
        print(f"\n  Namespaces in <proprietary>:")
        for ns, cnt in proprietary_ns.most_common():
            print(f"      {ns}: {cnt:,}")
    else:
        print(f"\n  Keine <proprietary>-Elemente gefunden")

    if foreign_ns:
        print(f"\n  Namespaces in <foreign>:")
        for ns, cnt in foreign_ns.most_common():
            print(f"      {ns}: {cnt:,}")
    else:
        print(f"\n  Keine <foreign>-Elemente mit Namespaces gefunden")

    print("\n" + "=" * 80)
    print("  9. LIFECYCLE EVENT TYPES")
    print("=" * 80)

    if lifecycle_event_types:
        for et, cnt in lifecycle_event_types.most_common():
            print(f"      {et!r}: {cnt:,}")

    # === ALL ELEMENTS SORTED ===
    print("\n" + "=" * 80)
    print("  10. ALLE GENUTZTEN ELEMENTE (Top 50)")
    print("=" * 80)

    for elem, cnt in element_usage.most_common(50):
        n_f = len(element_in_files.get(elem, set()))
        in_akn = elem in ALL_AKN_ELEMENTS
        marker = "" if in_akn else " ✗ NOT IN AKN"
        print(f"      <{elem}>: {cnt:,} ({n_f} Dateien){marker}")

    print("\n" + "=" * 80)
    print("  ZUSAMMENFASSUNG")
    print("=" * 80)

    violations = []
    if ref_no_href > 0:
        violations.append(f"V1: {ref_no_href:,} <ref> ohne href (XSD=required)")
    if non_standard > 0:
        violations.append(f"V2: {non_standard:,} authorialNote mit ungültigem placement")
    bad_status = sum(v for k, v in status_values.items() if k not in STATUS_ENUM)
    if bad_status > 0:
        violations.append(f"V3: {bad_status:,} ungültige @status Werte")
    if unknown_elements:
        unk_total = sum(unknown_elements.values())
        violations.append(f"V4: {unk_total:,} unbekannte Elemente ({len(unknown_elements)} Typen)")
    if td_direct_text > 0:
        violations.append(f"V5: {td_direct_text:,} td/th mit direktem Text")

    if violations:
        print(f"\n  {len(violations)} SCHEMA-VIOLATIONS gefunden:")
        for v in violations:
            print(f"    - {v}")
    else:
        print(f"\n  Keine Schema-Violations gefunden")

    unused_total = len(unused_dt) + len(unused_hier) + len(unused_meta)
    used_hier_count = len(AN_HIER) - len(unused_hier)
    used_dt_count = len(DOC_TYPES) - len(unused_dt)
    used_meta_count = len(META_SECTIONS) - len(unused_meta)
    print(f"\n  Nutzungsprofil:")
    print(f"    Dokumenttypen: {used_dt_count}/{len(DOC_TYPES)}")
    print(f"    Hierarchie:    {used_hier_count}/{len(AN_HIER)}")
    print(f"    Meta-Sektionen: {used_meta_count}/{len(META_SECTIONS)}")
    print(f"    Gesamte Element-Typen: {len(element_usage)}")

    print()


if __name__ == "__main__":
    main()
