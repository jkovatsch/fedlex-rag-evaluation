#!/usr/bin/env python3
"""
AKN 3.0 Structural Analysis for Fedlex XML Collections
=======================================================
Iterates ALL XML files across CC, OC, FGA, and micro collections.
Records structural metadata: document types, hierarchy elements,
text-bearing elements, eId patterns, nesting depths, and more.

RESEARCH ONLY — does not modify any existing files.
"""

import xml.etree.ElementTree as ET
import os
import sys
import json
from collections import Counter, defaultdict
from pathlib import Path

# ——— Paths ———————————————————————————————————————————————
BASE = Path(__file__).resolve().parent.parent.parent.parent
DATA_XML = BASE / "data" / "xml"
MICRO_XML = BASE / "micro"

COLLECTIONS = {
    "cc":    DATA_XML / "cc",
    "oc":    DATA_XML / "oc",
    "fga":   DATA_XML / "fga",
    "micro": MICRO_XML,
}

AKN_NS = "http://docs.oasis-open.org/legaldocml/ns/akn/3.0"
FEDLEX_NS = "http://fedlex.admin.ch/"

# ——— Structural element categories ———————————————————————
DOC_TYPES = {"act", "bill", "doc", "amendment", "judgment", "debateReport"}
HIERARCHY_ELEMENTS = {
    "body", "mainBody",
    "part", "book", "title", "chapter", "section", "subsection",
    "article", "paragraph", "clause", "subclause",
    "point", "indent", "alinea", "level",
    "hcontainer", "container", "tblock",
}
TEXT_ELEMENTS = {
    "p", "content", "blockList", "item", "listIntroduction",
    "wrapUp", "intro", "list",
}
HEADING_ELEMENTS = {"num", "heading", "subheading", "crossHeading"}
PREAMBLE_ELEMENTS = {"preface", "preamble", "recitals", "recital", "conclusions", "formula"}
INLINE_ELEMENTS = {"ref", "b", "i", "sub", "sup", "inline", "def", "date", "foreign", "span"}
NOTE_ELEMENTS = {"authorialNote", "noteRef", "mod", "quotedStructure"}
TABLE_ELEMENTS = {"table", "tr", "td", "th"}
ATTACHMENT_ELEMENTS = {"attachments", "attachment", "componentRef", "components", "component"}
META_ELEMENTS = {
    "meta", "identification", "FRBRWork", "FRBRExpression", "FRBRManifestation",
    "FRBRthis", "FRBRuri", "FRBRdate", "FRBRauthor", "FRBRcountry",
    "FRBRnumber", "FRBRname", "FRBRauthoritative", "FRBRlanguage", "FRBRformat",
    "references", "TLCOrganization", "TLCRole", "TLCReference",
}
PREFACE_ELEMENTS = {"docNumber", "docTitle", "docDate", "docType"}

ALL_KNOWN = (
    DOC_TYPES | HIERARCHY_ELEMENTS | TEXT_ELEMENTS | HEADING_ELEMENTS |
    PREAMBLE_ELEMENTS | INLINE_ELEMENTS | NOTE_ELEMENTS | TABLE_ELEMENTS |
    ATTACHMENT_ELEMENTS | META_ELEMENTS | PREFACE_ELEMENTS | {"akomaNtoso"}
)

def strip_ns(tag: str) -> str:
    """Remove namespace prefix from tag."""
    return tag.split("}")[-1] if "}" in tag else tag


def analyze_file(filepath: str) -> dict:
    """Analyze a single XML file and return structural metadata."""
    result = {
        "filepath": filepath,
        "parse_error": None,
        "doc_type": None,
        "doc_name_attr": None,
        "sr_number": None,
        "doc_title": None,
        "eli_uri": None,
        "date_document": None,
        "date_applicability": None,
        "date_entry_in_force": None,
        "date_publication": None,
        "language": None,
        "has_preface": False,
        "has_preamble": False,
        "has_conclusions": False,
        "has_recitals": False,
        "has_attachments": False,
        "has_tables": False,
        "has_formulas": False,
        "body_type": None,  # "body" or "mainBody"
        "hierarchy_elements": Counter(),
        "text_elements": Counter(),
        "heading_elements": Counter(),
        "inline_elements": Counter(),
        "note_elements": Counter(),
        "table_elements": Counter(),
        "attachment_elements": Counter(),
        "all_tags": Counter(),
        "unknown_tags": set(),
        "eids": [],
        "max_depth": 0,
        "total_elements": 0,
        "total_text_chars": 0,
        "file_size": os.path.getsize(filepath),
    }

    try:
        tree = ET.parse(filepath)
    except ET.ParseError as e:
        result["parse_error"] = str(e)
        return result

    root = tree.getroot()

    # Find the document type element (child of akomaNtoso)
    for child in root:
        tag = strip_ns(child.tag)
        if tag in DOC_TYPES:
            result["doc_type"] = tag
            result["doc_name_attr"] = child.get("name", "")
            break

    # Iterate all elements
    def walk(elem, depth=0):
        tag = strip_ns(elem.tag)
        result["all_tags"][tag] += 1
        result["total_elements"] += 1

        if depth > result["max_depth"]:
            result["max_depth"] = depth

        # Categorize
        if tag in HIERARCHY_ELEMENTS:
            result["hierarchy_elements"][tag] += 1
        elif tag in TEXT_ELEMENTS:
            result["text_elements"][tag] += 1
        elif tag in HEADING_ELEMENTS:
            result["heading_elements"][tag] += 1
        elif tag in INLINE_ELEMENTS:
            result["inline_elements"][tag] += 1
        elif tag in NOTE_ELEMENTS:
            result["note_elements"][tag] += 1
        elif tag in TABLE_ELEMENTS:
            result["table_elements"][tag] += 1
        elif tag in ATTACHMENT_ELEMENTS:
            result["attachment_elements"][tag] += 1
        elif tag not in ALL_KNOWN:
            result["unknown_tags"].add(tag)

        # Special structural flags
        if tag == "preface":
            result["has_preface"] = True
        elif tag == "preamble":
            result["has_preamble"] = True
        elif tag == "conclusions":
            result["has_conclusions"] = True
        elif tag == "recitals":
            result["has_recitals"] = True
        elif tag == "attachments":
            result["has_attachments"] = True
        elif tag == "table":
            result["has_tables"] = True
        elif tag == "formula":
            result["has_formulas"] = True
        elif tag in ("body", "mainBody"):
            result["body_type"] = tag

        # Collect eId
        eid = elem.get("eId")
        if eid:
            result["eids"].append(eid)

        # Text content
        if elem.text:
            result["total_text_chars"] += len(elem.text.strip())
        if elem.tail:
            result["total_text_chars"] += len(elem.tail.strip())

        for child in elem:
            walk(child, depth + 1)

    walk(root)

    # Extract metadata from FRBR
    for elem in root.iter():
        tag = strip_ns(elem.tag)
        if tag == "FRBRnumber":
            val = elem.get("value", "")
            if not elem.get("{http://www.w3.org/XML/1998/namespace}lang"):
                result["sr_number"] = val
            elif elem.get("{http://www.w3.org/XML/1998/namespace}lang") == "de":
                result["sr_number"] = val
        elif tag == "FRBRname":
            lang = elem.get("{http://www.w3.org/XML/1998/namespace}lang")
            if lang == "de":
                result["doc_title"] = elem.get("value", "")
        elif tag == "FRBRuri" and not result["eli_uri"]:
            result["eli_uri"] = elem.get("value", "")
        elif tag == "FRBRdate":
            name = elem.get("name", "")
            val = elem.get("date", "")
            if "dateDocument" in name:
                result["date_document"] = val
            elif "dateApplicability" in name:
                result["date_applicability"] = val
            elif "dateEntryInForce" in name:
                result["date_entry_in_force"] = val
            elif "publicationDate" in name:
                result["date_publication"] = val
        elif tag == "FRBRlanguage":
            result["language"] = elem.get("language", "")

    return result


def analyze_eids(eids: list) -> dict:
    """Analyze eId patterns from a list of eIDs."""
    if not eids:
        return {"patterns": [], "max_depth": 0, "count": 0}

    patterns = Counter()
    max_depth = 0
    for eid in eids:
        parts = eid.split("/")
        depth = len(parts)
        if depth > max_depth:
            max_depth = depth
        # Extract pattern: replace specific numbers with placeholder
        import re
        pattern_parts = []
        for part in parts:
            # e.g., "art_1" -> "art_*", "chap_2" -> "chap_*", "para_1" -> "para_*"
            cleaned = re.sub(r'_\d+[a-z]*$', '_*', part)
            # e.g., "lbl_a" -> "lbl_*"
            cleaned = re.sub(r'_[a-z]$', '_*', cleaned)
            pattern_parts.append(cleaned)
        patterns["/".join(pattern_parts)] += 1

    return {
        "patterns": patterns.most_common(30),
        "max_depth": max_depth,
        "count": len(eids),
    }


def main():
    print("=" * 80)
    print("AKN 3.0 STRUCTURAL ANALYSIS — Fedlex XML Collections")
    print("=" * 80)

    # Global aggregators
    global_doc_types = Counter()
    global_doc_names = Counter()
    global_body_types = Counter()
    global_hierarchy = Counter()
    global_text = Counter()
    global_heading = Counter()
    global_inline = Counter()
    global_note = Counter()
    global_table = Counter()
    global_attachment = Counter()
    global_all_tags = Counter()
    global_unknown_tags = Counter()
    global_eids = []

    global_has_preface = 0
    global_has_preamble = 0
    global_has_conclusions = 0
    global_has_recitals = 0
    global_has_attachments = 0
    global_has_tables = 0
    global_has_formulas = 0

    total_files = 0
    total_parse_errors = 0
    total_elements = 0
    total_text_chars = 0
    max_depth_seen = 0
    total_file_size = 0

    depth_distribution = Counter()
    element_count_distribution = []
    text_char_distribution = []
    file_size_distribution = []

    # Per-collection stats
    collection_stats = {}

    for coll_name, coll_path in COLLECTIONS.items():
        if not coll_path.exists():
            print(f"\n⚠ Collection '{coll_name}' not found at {coll_path}")
            continue

        xml_files = sorted([
            str(coll_path / f) for f in os.listdir(coll_path)
            if f.endswith(".xml")
        ])

        if not xml_files:
            print(f"\n⚠ No XML files in '{coll_name}'")
            continue

        coll_doc_types = Counter()
        coll_doc_names = Counter()
        coll_body_types = Counter()
        coll_hierarchy = Counter()
        coll_text = Counter()
        coll_heading = Counter()
        coll_inline = Counter()
        coll_note = Counter()
        coll_table = Counter()
        coll_attachment = Counter()
        coll_all_tags = Counter()
        coll_unknown_tags = Counter()
        coll_eids = []
        coll_parse_errors = 0
        coll_has_preface = 0
        coll_has_preamble = 0
        coll_has_conclusions = 0
        coll_has_recitals = 0
        coll_has_attachments = 0
        coll_has_tables = 0
        coll_has_formulas = 0
        coll_depths = []
        coll_element_counts = []
        coll_text_chars = []
        coll_file_sizes = []

        print(f"\n{'─' * 80}")
        print(f"COLLECTION: {coll_name.upper()} ({len(xml_files)} files)")
        print(f"Path: {coll_path}")
        print(f"{'─' * 80}")

        for i, fpath in enumerate(xml_files):
            if (i + 1) % 500 == 0:
                print(f"  ... processed {i + 1}/{len(xml_files)} files", file=sys.stderr)

            r = analyze_file(fpath)

            if r["parse_error"]:
                coll_parse_errors += 1
                print(f"  ⚠ Parse error in {os.path.basename(fpath)}: {r['parse_error']}")
                continue

            coll_doc_types[r["doc_type"]] += 1
            coll_doc_names[r["doc_name_attr"]] += 1
            coll_body_types[r["body_type"]] += 1
            coll_hierarchy += r["hierarchy_elements"]
            coll_text += r["text_elements"]
            coll_heading += r["heading_elements"]
            coll_inline += r["inline_elements"]
            coll_note += r["note_elements"]
            coll_table += r["table_elements"]
            coll_attachment += r["attachment_elements"]
            coll_all_tags += r["all_tags"]
            for t in r["unknown_tags"]:
                coll_unknown_tags[t] += 1
            coll_eids.extend(r["eids"])

            if r["has_preface"]:
                coll_has_preface += 1
            if r["has_preamble"]:
                coll_has_preamble += 1
            if r["has_conclusions"]:
                coll_has_conclusions += 1
            if r["has_recitals"]:
                coll_has_recitals += 1
            if r["has_attachments"]:
                coll_has_attachments += 1
            if r["has_tables"]:
                coll_has_tables += 1
            if r["has_formulas"]:
                coll_has_formulas += 1

            coll_depths.append(r["max_depth"])
            coll_element_counts.append(r["total_elements"])
            coll_text_chars.append(r["total_text_chars"])
            coll_file_sizes.append(r["file_size"])

        n_ok = len(xml_files) - coll_parse_errors

        # Print collection summary
        print(f"\n  Files: {len(xml_files)} total, {coll_parse_errors} parse errors")
        print(f"\n  Document types: {dict(coll_doc_types)}")
        print(f"  Document name attrs: {dict(coll_doc_names)}")
        print(f"  Body types: {dict(coll_body_types)}")

        print(f"\n  Structural sections:")
        print(f"    has preface:     {coll_has_preface}/{n_ok}")
        print(f"    has preamble:    {coll_has_preamble}/{n_ok}")
        print(f"    has conclusions: {coll_has_conclusions}/{n_ok}")
        print(f"    has recitals:    {coll_has_recitals}/{n_ok}")
        print(f"    has attachments: {coll_has_attachments}/{n_ok}")
        print(f"    has tables:      {coll_has_tables}/{n_ok}")
        print(f"    has formulas:    {coll_has_formulas}/{n_ok}")

        print(f"\n  Hierarchy elements (top 15):")
        for tag, count in coll_hierarchy.most_common(15):
            print(f"    {tag:25s} {count:>8,}")

        print(f"\n  Text elements:")
        for tag, count in coll_text.most_common():
            print(f"    {tag:25s} {count:>8,}")

        print(f"\n  Heading elements:")
        for tag, count in coll_heading.most_common():
            print(f"    {tag:25s} {count:>8,}")

        print(f"\n  Inline elements:")
        for tag, count in coll_inline.most_common():
            print(f"    {tag:25s} {count:>8,}")

        print(f"\n  Note/mod elements:")
        for tag, count in coll_note.most_common():
            print(f"    {tag:25s} {count:>8,}")

        if coll_table:
            print(f"\n  Table elements:")
            for tag, count in coll_table.most_common():
                print(f"    {tag:25s} {count:>8,}")

        if coll_attachment:
            print(f"\n  Attachment elements:")
            for tag, count in coll_attachment.most_common():
                print(f"    {tag:25s} {count:>8,}")

        if coll_unknown_tags:
            print(f"\n  Unknown/uncategorized tags:")
            for tag, count in coll_unknown_tags.most_common(20):
                print(f"    {tag:25s} {count:>8,}")

        if coll_depths:
            print(f"\n  Nesting depth: min={min(coll_depths)}, max={max(coll_depths)}, "
                  f"avg={sum(coll_depths)/len(coll_depths):.1f}")

        if coll_element_counts:
            print(f"  Element count: min={min(coll_element_counts)}, max={max(coll_element_counts)}, "
                  f"avg={sum(coll_element_counts)/len(coll_element_counts):.0f}")

        if coll_text_chars:
            print(f"  Text chars: min={min(coll_text_chars)}, max={max(coll_text_chars)}, "
                  f"avg={sum(coll_text_chars)/len(coll_text_chars):.0f}")

        if coll_file_sizes:
            print(f"  File size: min={min(coll_file_sizes):,}B, max={max(coll_file_sizes):,}B, "
                  f"avg={sum(coll_file_sizes)/len(coll_file_sizes):,.0f}B, "
                  f"total={sum(coll_file_sizes)/1024/1024:.1f}MB")

        # eId analysis
        eid_analysis = analyze_eids(coll_eids)
        print(f"\n  eId patterns ({eid_analysis['count']} total, max depth {eid_analysis['max_depth']}):")
        for pattern, count in eid_analysis["patterns"][:15]:
            print(f"    {pattern:45s} {count:>8,}")

        # Accumulate globals
        global_doc_types += coll_doc_types
        global_doc_names += coll_doc_names
        global_body_types += coll_body_types
        global_hierarchy += coll_hierarchy
        global_text += coll_text
        global_heading += coll_heading
        global_inline += coll_inline
        global_note += coll_note
        global_table += coll_table
        global_attachment += coll_attachment
        global_all_tags += coll_all_tags
        global_unknown_tags += coll_unknown_tags
        global_eids.extend(coll_eids)
        total_files += len(xml_files)
        total_parse_errors += coll_parse_errors
        total_elements += sum(coll_element_counts)
        total_text_chars += sum(coll_text_chars)
        total_file_size += sum(coll_file_sizes)
        if coll_depths:
            max_depth_seen = max(max_depth_seen, max(coll_depths))
        depth_distribution += Counter(coll_depths)
        element_count_distribution.extend(coll_element_counts)
        text_char_distribution.extend(coll_text_chars)
        file_size_distribution.extend(coll_file_sizes)

        global_has_preface += coll_has_preface
        global_has_preamble += coll_has_preamble
        global_has_conclusions += coll_has_conclusions
        global_has_recitals += coll_has_recitals
        global_has_attachments += coll_has_attachments
        global_has_tables += coll_has_tables
        global_has_formulas += coll_has_formulas

        # Store for cross-collection comparison
        collection_stats[coll_name] = {
            "n_files": len(xml_files),
            "n_parse_errors": coll_parse_errors,
            "doc_types": dict(coll_doc_types),
            "body_types": dict(coll_body_types),
            "hierarchy": dict(coll_hierarchy.most_common(15)),
            "has_preface": coll_has_preface,
            "has_preamble": coll_has_preamble,
            "has_conclusions": coll_has_conclusions,
            "has_attachments": coll_has_attachments,
            "has_tables": coll_has_tables,
        }

    # ——— GLOBAL SUMMARY ————————————————————————————————————————
    print(f"\n{'=' * 80}")
    print(f"GLOBAL SUMMARY ACROSS ALL COLLECTIONS")
    print(f"{'=' * 80}")

    n_ok = total_files - total_parse_errors
    print(f"\n  Total files: {total_files}")
    print(f"  Parse errors: {total_parse_errors}")
    print(f"  Total elements: {total_elements:,}")
    print(f"  Total text chars: {total_text_chars:,}")
    print(f"  Total file size: {total_file_size/1024/1024:.1f} MB")
    print(f"  Max nesting depth: {max_depth_seen}")

    print(f"\n  Document types: {dict(global_doc_types)}")
    print(f"  Document name attrs: {dict(global_doc_names)}")
    print(f"  Body types: {dict(global_body_types)}")

    print(f"\n  Structural sections (files with):")
    print(f"    preface:     {global_has_preface}/{n_ok}")
    print(f"    preamble:    {global_has_preamble}/{n_ok}")
    print(f"    conclusions: {global_has_conclusions}/{n_ok}")
    print(f"    recitals:    {global_has_recitals}/{n_ok}")
    print(f"    attachments: {global_has_attachments}/{n_ok}")
    print(f"    tables:      {global_has_tables}/{n_ok}")
    print(f"    formulas:    {global_has_formulas}/{n_ok}")

    print(f"\n  All hierarchy elements:")
    for tag, count in global_hierarchy.most_common():
        print(f"    {tag:25s} {count:>10,}")

    print(f"\n  All text elements:")
    for tag, count in global_text.most_common():
        print(f"    {tag:25s} {count:>10,}")

    print(f"\n  All heading elements:")
    for tag, count in global_heading.most_common():
        print(f"    {tag:25s} {count:>10,}")

    print(f"\n  All inline elements:")
    for tag, count in global_inline.most_common():
        print(f"    {tag:25s} {count:>10,}")

    print(f"\n  All note/mod elements:")
    for tag, count in global_note.most_common():
        print(f"    {tag:25s} {count:>10,}")

    print(f"\n  All table elements:")
    for tag, count in global_table.most_common():
        print(f"    {tag:25s} {count:>10,}")

    if global_attachment:
        print(f"\n  All attachment elements:")
        for tag, count in global_attachment.most_common():
            print(f"    {tag:25s} {count:>10,}")

    if global_unknown_tags:
        print(f"\n  All unknown/uncategorized tags:")
        for tag, count in global_unknown_tags.most_common(30):
            print(f"    {tag:25s} {count:>10,}")

    # Global eId analysis
    eid_analysis = analyze_eids(global_eids)
    print(f"\n  Global eId patterns ({eid_analysis['count']:,} total, max depth {eid_analysis['max_depth']}):")
    for pattern, count in eid_analysis["patterns"][:20]:
        print(f"    {pattern:50s} {count:>10,}")

    # ——— COMPLETE TAG INVENTORY ————————————————————————————————
    print(f"\n{'─' * 80}")
    print(f"COMPLETE TAG INVENTORY (all {len(global_all_tags)} unique tags)")
    print(f"{'─' * 80}")
    for tag, count in global_all_tags.most_common():
        print(f"  {tag:30s} {count:>10,}")

    # ——— DEPTH DISTRIBUTION ———————————————————————————————————————
    print(f"\n{'─' * 80}")
    print(f"NESTING DEPTH DISTRIBUTION (file max depths)")
    print(f"{'─' * 80}")
    for depth in sorted(depth_distribution.keys()):
        bar = "█" * min(depth_distribution[depth] // 10, 60)
        print(f"  depth {depth:2d}: {depth_distribution[depth]:>6,} files  {bar}")

    # ——— CROSS-COLLECTION COMPARISON ——————————————————————————————
    print(f"\n{'─' * 80}")
    print(f"CROSS-COLLECTION COMPARISON")
    print(f"{'─' * 80}")
    header = f"{'Feature':30s}"
    for coll_name in collection_stats:
        header += f" {coll_name:>10s}"
    print(header)
    print("─" * (30 + 11 * len(collection_stats)))

    features = [
        ("files", lambda s: s["n_files"]),
        ("parse_errors", lambda s: s["n_parse_errors"]),
        ("has_preface", lambda s: s["has_preface"]),
        ("has_preamble", lambda s: s["has_preamble"]),
        ("has_conclusions", lambda s: s["has_conclusions"]),
        ("has_attachments", lambda s: s["has_attachments"]),
        ("has_tables", lambda s: s["has_tables"]),
    ]
    # Add hierarchy element counts
    all_hier_tags = set()
    for s in collection_stats.values():
        all_hier_tags.update(s["hierarchy"].keys())
    for tag in sorted(all_hier_tags):
        features.append((f"h:{tag}", lambda s, t=tag: s["hierarchy"].get(t, 0)))

    for feat_name, feat_fn in features:
        row = f"{feat_name:30s}"
        for coll_name in collection_stats:
            row += f" {feat_fn(collection_stats[coll_name]):>10,}"
        print(row)

    # ——— CHUNKING RECOMMENDATIONS ———————————————————————————————
    print(f"\n{'=' * 80}")
    print(f"STRUCTURAL TAXONOMY & CHUNKING RECOMMENDATIONS")
    print(f"{'=' * 80}")

    print("""
STRUCTURAL TAXONOMY
───────────────────
1. DOCUMENT ENVELOPE
   akomaNtoso > act[@name="publicLaw"]
   All files use <act> exclusively (no <doc> or <bill>).

2. METADATA (skip for chunking)
   act > meta > identification > FRBRWork/FRBRExpression/FRBRManifestation
   Contains: FRBRuri, FRBRdate, FRBRnumber (SR number), FRBRname (title)
   act > meta > references > TLCOrganization, TLCRole, TLCReference

3. PREFACE (short, 2-4 <p> elements)
   act > preface > p > docNumber, docTitle

4. PREAMBLE (variable length)
   act > preamble > p (with authorialNote, ref)

5. BODY HIERARCHY (main content)
   act > body > chapter > section > article > paragraph > content > p
   Variants:
   - chapter/section/article/paragraph (most common in CC)
   - part/chapter/section/article/paragraph
   - book/part/title/chapter/section/article/paragraph
   - article/paragraph only (simple documents)
   - level (generic hierarchy in some OC/FGA docs)
   - Main text elements: p, content, blockList > item

6. CONCLUSIONS
   act > conclusions (rare, end matter)

7. ATTACHMENTS
   act > attachments > attachment (appendices/annexes)

8. INLINE ELEMENTS (within text)
   ref (cross-references), authorialNote (footnotes), b/i (formatting)

eId PATTERNS
────────────
- chapter:    chap_N
- section:    chap_N/sec_N
- article:    art_N  or  art_N_a (bis articles)
- paragraph:  art_N/para_N  or  art_N/para_N_bis
- list items: art_N/para_N/lbl_a
- list intro: art_N/para_N/listintro
""")

    print("""
IDEAL CHUNKING UNITS
────────────────────
RECOMMENDATION: Use ARTICLE as the primary chunking unit.

Rationale:
- Articles are the fundamental addressable unit in Swiss law
- Each article has a unique eId (art_N, art_N_a, etc.)
- Articles are self-contained: num + heading + paragraphs
- Articles have manageable size (typically 200-2000 chars)
- Legal references always cite articles by number
- Cross-references use article-level identifiers

STRATEGY:
1. PRIMARY CHUNK = article element
   - Include: num, heading, all paragraph/content children
   - Include: authorialNotes (contain amendment history)
   - Flatten inline markup (b, i, ref) to plain text

2. CONTEXT METADATA per chunk:
   - SR number (from FRBRnumber)
   - Document title (from FRBRname[@xml:lang='de'])
   - ELI URI (from FRBRuri)
   - Chapter/section path (from ancestor eIds)
   - Article eId
   - Document date / applicability date

3. FOR DOCUMENTS WITHOUT ARTICLES:
   - Use <paragraph> as chunk unit
   - Or use <level> elements if present
   - Fall back to <p> elements with parent context

4. PREFACE + PREAMBLE: chunk as single unit per document
5. ATTACHMENTS: chunk separately, tagged as attachment
6. TABLES: keep as single chunk with parent article context

SPECIAL CASES:
- OC (Änderungserlasse): contain <mod>/<quotedStructure> for amendments
  → Chunk the quoted structure separately, linking to source article
- FGA annexes (-an suffix): often have tables/lists
  → Chunk at table or section level
- Very large articles: split at paragraph level if >2000 chars
""")


if __name__ == "__main__":
    main()
