#!/usr/bin/env python3
"""
Comprehensive AKN 3.0 Analysis — Single-pass über ALLE 15'807 XML-Dateien
========================================================================
Erzeugt das vollständige empirische Bild für den Rulebook.
Korrekte Pfade: data/xml/{cc,oc,fga} + micro-vRAG-fedlex/data/xml
"""

import xml.etree.ElementTree as ET
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path
import statistics
import json

# Navigate up from xml_akn/06_complete_analysis/ to project root
BASE = Path(__file__).resolve().parent.parent.parent.parent
COLLECTIONS = {
    "cc":    BASE / "data" / "xml" / "cc",
    "oc":    BASE / "data" / "xml" / "oc",
    "fga":   BASE / "data" / "xml" / "fga",
    "micro": BASE / "micro-vRAG-fedlex" / "data" / "xml",
}

AKN_NS = "http://docs.oasis-open.org/legaldocml/ns/akn/3.0"

DOC_TYPES = {"act", "bill", "doc", "amendment", "judgment", "debateReport"}
HIERARCHY = {
    "body", "mainBody", "part", "book", "title", "chapter", "section",
    "subsection", "article", "paragraph", "clause", "subclause",
    "point", "indent", "alinea", "level", "hcontainer", "container",
    "tblock", "subdivision",
}
TEXT_ELEMS = {"p", "content", "blockList", "item", "listIntroduction", "wrapUp", "intro", "list"}
HEADING_ELEMS = {"num", "heading", "subheading", "crossHeading"}
INLINE_ELEMS = {"ref", "b", "i", "sub", "sup", "inline", "def", "date", "foreign", "span"}
NOTE_ELEMS = {"authorialNote", "noteRef", "mod", "quotedStructure", "quotedText"}
TABLE_ELEMS = {"table", "tr", "td", "th"}
ATTACH_ELEMS = {"attachments", "attachment", "componentRef", "components", "component"}
PREAMBLE_ELEMS = {"preface", "preamble", "recitals", "recital", "conclusions", "formula"}
META_ELEMS = {
    "meta", "identification", "FRBRWork", "FRBRExpression", "FRBRManifestation",
    "FRBRthis", "FRBRuri", "FRBRdate", "FRBRauthor", "FRBRcountry",
    "FRBRnumber", "FRBRname", "FRBRauthoritative", "FRBRlanguage", "FRBRformat",
    "references", "TLCOrganization", "TLCRole", "TLCReference", "TLCTerm",
}
PREFACE_D = {"docNumber", "docTitle", "docDate", "docType"}
ALL_KNOWN = (
    DOC_TYPES | HIERARCHY | TEXT_ELEMS | HEADING_ELEMS | INLINE_ELEMS |
    NOTE_ELEMS | TABLE_ELEMS | ATTACH_ELEMS | PREAMBLE_ELEMS | META_ELEMS |
    PREFACE_D | {"akomaNtoso", "br", "eol", "img", "embeddedStructure",
                  "subFlow", "toc", "coverPage", "longTitle", "shortTitle",
                  "componentData", "temporalData", "temporalGroup",
                  "timeInterval", "lifecycle", "eventRef",
                  "classification", "keyword",
                  "analysis", "activeModifications", "textualMod",
                  "destination", "source", "old", "new", "force",
                  "mappings", "mapping",
                  "publication",
                  "FRBRalias", "FRBRprescriptive", "FRBRsubtype",
                  "FRBRversionNumber",
                  "proprietary",
                  }
)


def strip_ns(tag: str) -> str:
    return tag.split("}")[-1] if "}" in tag else tag


def analyze_file(filepath: Path) -> dict:
    """Analyse einer einzelnen XML-Datei."""
    result = {
        "file": filepath.name,
        "size": filepath.stat().st_size,
        "error": None,
        "doc_type": None,
        "name_attr": None,
        "body_type": None,
        "has_preface": False,
        "has_preamble": False,
        "has_conclusions": False,
        "has_attachments": False,
        "has_tables": False,
        "has_mod": False,
        "has_quotedStructure": False,
        "n_articles": 0,
        "n_paragraphs": 0,
        "n_levels": 0,
        "n_chapters": 0,
        "n_sections": 0,
        "n_refs": 0,
        "n_authorialNotes": 0,
        "n_components": 0,
        "n_attachments_count": 0,
        "n_eids": 0,
        "max_depth": 0,
        "total_elements": 0,
        "total_text_chars": 0,
        "hierarchy": Counter(),
        "text": Counter(),
        "inline": Counter(),
        "all_tags": Counter(),
        "unknown_tags": set(),
        "eid_prefixes": Counter(),
        "eli_uri": None,
        "sr_number": None,
        "doc_title": None,
        "language": None,
        "date_doc": None,
    }

    try:
        tree = ET.parse(str(filepath))
    except ET.ParseError as e:
        result["error"] = str(e)
        return result

    root = tree.getroot()

    # Doc type
    for child in root:
        tag = strip_ns(child.tag)
        if tag in DOC_TYPES:
            result["doc_type"] = tag
            result["name_attr"] = child.get("name", "")
            break

    # Walk all elements
    def walk(elem, depth=0):
        tag = strip_ns(elem.tag)
        result["all_tags"][tag] += 1
        result["total_elements"] += 1
        if depth > result["max_depth"]:
            result["max_depth"] = depth

        if tag in HIERARCHY:
            result["hierarchy"][tag] += 1
        if tag in TEXT_ELEMS:
            result["text"][tag] += 1
        if tag in INLINE_ELEMS:
            result["inline"][tag] += 1

        if tag not in ALL_KNOWN:
            result["unknown_tags"].add(tag)

        # Specific flags/counts
        if tag == "preface": result["has_preface"] = True
        elif tag == "preamble": result["has_preamble"] = True
        elif tag == "conclusions": result["has_conclusions"] = True
        elif tag in ("attachments", "attachment"): result["has_attachments"] = True
        elif tag == "table": result["has_tables"] = True
        elif tag == "mod": result["has_mod"] = True
        elif tag == "quotedStructure": result["has_quotedStructure"] = True
        elif tag == "body": result["body_type"] = "body"
        elif tag == "mainBody": result["body_type"] = "mainBody"
        elif tag == "article": result["n_articles"] += 1
        elif tag == "paragraph": result["n_paragraphs"] += 1
        elif tag == "level": result["n_levels"] += 1
        elif tag == "chapter": result["n_chapters"] += 1
        elif tag == "section": result["n_sections"] += 1
        elif tag == "ref": result["n_refs"] += 1
        elif tag == "authorialNote": result["n_authorialNotes"] += 1
        elif tag == "component": result["n_components"] += 1
        elif tag == "attachment": result["n_attachments_count"] += 1

        # eId
        eid = elem.get("eId") or elem.get("eId", "")
        if eid:
            result["n_eids"] += 1
            prefix = eid.split("_")[0] if "_" in eid else eid.split("/")[0] if "/" in eid else eid
            result["eid_prefixes"][prefix] += 1

        # Metadata extraction
        if tag == "FRBRuri":
            val = elem.get("value", "")
            if "/eli/" in val:
                result["eli_uri"] = val
        elif tag == "FRBRnumber":
            val = elem.get("value", "")
            if val:
                result["sr_number"] = val
        elif tag == "FRBRname":
            val = elem.get("value", "")
            lang = elem.get("{http://www.w3.org/XML/1998/namespace}lang", "")
            if val and lang == "de":
                result["doc_title"] = val[:100]
        elif tag == "FRBRlanguage":
            result["language"] = elem.get("language", "")
        elif tag == "FRBRdate":
            val = elem.get("date", "")
            name = elem.get("name", "")
            if name in ("Erlass", "Generation", "") and val:
                result["date_doc"] = val

        # Text content
        if elem.text:
            result["total_text_chars"] += len(elem.text.strip())
        if elem.tail:
            result["total_text_chars"] += len(elem.tail.strip())

        for child in elem:
            walk(child, depth + 1)

    walk(root)
    return result


def main():
    SEP = "=" * 80

    # Per-collection stats
    coll_results = {}
    global_all_tags = Counter()
    global_unknown = set()
    all_results = []

    for coll_name, coll_path in COLLECTIONS.items():
        if not coll_path.exists():
            print(f"⚠ {coll_name} nicht gefunden: {coll_path}")
            continue

        xml_files = sorted(coll_path.glob("*.xml"))
        if not xml_files:
            print(f"⚠ {coll_name}: keine XML-Dateien")
            continue

        print(f"\n{SEP}")
        print(f"  {coll_name.upper()} — {len(xml_files)} Dateien")
        print(SEP)

        results = []
        parse_errors = 0
        doc_types = Counter()
        name_attrs = Counter()
        body_types = Counter()
        hierarchy_total = Counter()
        text_total = Counter()
        inline_total = Counter()
        eid_prefix_total = Counter()

        n_preface = n_preamble = n_conclusions = n_attachments = n_tables = 0
        n_mod = n_quoted = 0
        total_articles = total_paragraphs = total_levels = 0
        total_chapters = total_sections = total_refs = total_notes = 0
        total_elements = total_text_chars = total_size = 0
        total_eids = 0
        sizes = []
        depths = []
        article_counts = []
        text_char_counts = []

        for f in xml_files:
            r = analyze_file(f)
            results.append(r)
            all_results.append((coll_name, r))

            if r["error"]:
                parse_errors += 1
                continue

            doc_types[r["doc_type"]] += 1
            if r["name_attr"]:
                name_attrs[r["name_attr"]] += 1
            if r["body_type"]:
                body_types[r["body_type"]] += 1

            hierarchy_total += r["hierarchy"]
            text_total += r["text"]
            inline_total += r["inline"]
            eid_prefix_total += r["eid_prefixes"]
            global_all_tags += r["all_tags"]
            global_unknown |= r["unknown_tags"]

            if r["has_preface"]: n_preface += 1
            if r["has_preamble"]: n_preamble += 1
            if r["has_conclusions"]: n_conclusions += 1
            if r["has_attachments"]: n_attachments += 1
            if r["has_tables"]: n_tables += 1
            if r["has_mod"]: n_mod += 1
            if r["has_quotedStructure"]: n_quoted += 1

            total_articles += r["n_articles"]
            total_paragraphs += r["n_paragraphs"]
            total_levels += r["n_levels"]
            total_chapters += r["n_chapters"]
            total_sections += r["n_sections"]
            total_refs += r["n_refs"]
            total_notes += r["n_authorialNotes"]
            total_elements += r["total_elements"]
            total_text_chars += r["total_text_chars"]
            total_size += r["size"]
            total_eids += r["n_eids"]

            sizes.append(r["size"])
            depths.append(r["max_depth"])
            article_counts.append(r["n_articles"])
            text_char_counts.append(r["total_text_chars"])

        n = len(xml_files) - parse_errors
        coll_results[coll_name] = {
            "n_files": len(xml_files),
            "parse_errors": parse_errors,
            "doc_types": doc_types,
            "name_attrs": name_attrs,
            "body_types": body_types,
            "n_preface": n_preface,
            "n_preamble": n_preamble,
            "n_conclusions": n_conclusions,
            "n_attachments": n_attachments,
            "n_tables": n_tables,
            "n_mod": n_mod,
            "n_quoted": n_quoted,
            "total_articles": total_articles,
            "total_paragraphs": total_paragraphs,
            "total_levels": total_levels,
            "total_chapters": total_chapters,
            "total_sections": total_sections,
            "total_refs": total_refs,
            "total_notes": total_notes,
            "total_elements": total_elements,
            "total_text_chars": total_text_chars,
            "total_size": total_size,
            "total_eids": total_eids,
            "hierarchy": hierarchy_total,
            "text": text_total,
            "inline": inline_total,
            "eid_prefixes": eid_prefix_total,
            "sizes": sizes,
            "depths": depths,
            "article_counts": article_counts,
            "text_char_counts": text_char_counts,
        }

        # Print collection summary
        print(f"\n  Dateien: {len(xml_files)}  |  Parse-Fehler: {parse_errors}")
        print(f"  Gesamtgrösse: {total_size / 1024 / 1024:.1f} MB")
        print(f"  Total Elemente: {total_elements:,}  |  Total Textzeichen: {total_text_chars:,}")
        print(f"  Total eIds: {total_eids:,}")

        print(f"\n  Dokumenttypen:")
        for dt, cnt in doc_types.most_common():
            print(f"    {dt:<15} {cnt:>6} ({100 * cnt / n:.1f}%)")

        if name_attrs:
            print(f"\n  name-Attribut:")
            for na, cnt in name_attrs.most_common(10):
                print(f"    {na:<25} {cnt:>6}")

        print(f"\n  Body-Typ:")
        for bt, cnt in body_types.most_common():
            print(f"    {bt:<15} {cnt:>6} ({100 * cnt / n:.1f}%)")

        print(f"\n  Struktursektionen (Dateien mit...):")
        print(f"    preface:      {n_preface:>6} ({100 * n_preface / n:.1f}%)")
        print(f"    preamble:     {n_preamble:>6} ({100 * n_preamble / n:.1f}%)")
        print(f"    conclusions:  {n_conclusions:>6} ({100 * n_conclusions / n:.1f}%)")
        print(f"    attachments:  {n_attachments:>6} ({100 * n_attachments / n:.1f}%)")
        print(f"    tables:       {n_tables:>6} ({100 * n_tables / n:.1f}%)")
        print(f"    mod:          {n_mod:>6} ({100 * n_mod / n:.1f}%)")
        print(f"    quotedStruct: {n_quoted:>6} ({100 * n_quoted / n:.1f}%)")

        print(f"\n  Inhalts-Elemente (total):")
        print(f"    article:        {total_articles:>8,}")
        print(f"    paragraph:      {total_paragraphs:>8,}")
        print(f"    chapter:        {total_chapters:>8,}")
        print(f"    section:        {total_sections:>8,}")
        print(f"    level:          {total_levels:>8,}")
        print(f"    ref:            {total_refs:>8,}")
        print(f"    authorialNote:  {total_notes:>8,}")

        print(f"\n  Hierarchie-Elemente:")
        for tag, cnt in hierarchy_total.most_common(15):
            print(f"    {tag:<20} {cnt:>8,}")

        if sizes:
            print(f"\n  Dateigrössenverteilung:")
            print(f"    Min: {min(sizes):,} B  |  Max: {max(sizes):,} B  |  Median: {statistics.median(sizes):,.0f} B")
            print(f"    Mean: {statistics.mean(sizes):,.0f} B  |  Std: {statistics.stdev(sizes) if len(sizes) > 1 else 0:,.0f} B")

        if depths:
            print(f"\n  Verschachtelungstiefe:")
            dc = Counter(depths)
            for d in sorted(dc.keys()):
                print(f"    Tiefe {d:>2}: {dc[d]:>6} Dateien")

        if article_counts:
            print(f"\n  Artikel pro Datei:")
            print(f"    Min: {min(article_counts)}  |  Max: {max(article_counts)}")
            print(f"    Median: {statistics.median(article_counts):.0f}  |  Mean: {statistics.mean(article_counts):.1f}")
            n_no_art = sum(1 for a in article_counts if a == 0)
            print(f"    Dateien OHNE Artikel: {n_no_art} ({100 * n_no_art / len(article_counts):.1f}%)")

        # eId-Prefixes
        if eid_prefix_total:
            print(f"\n  eId-Prefixe (Top 15):")
            for prefix, cnt in eid_prefix_total.most_common(15):
                print(f"    {prefix:<20} {cnt:>8,}")

    # ═══════════════════════════════════════════════════════════════════
    # GLOBAL SUMMARY
    # ═══════════════════════════════════════════════════════════════════
    print(f"\n\n{SEP}")
    print(f"  GLOBALE ZUSAMMENFASSUNG")
    print(SEP)

    total_files = sum(c["n_files"] for c in coll_results.values())
    total_errors = sum(c["parse_errors"] for c in coll_results.values())
    total_size_all = sum(c["total_size"] for c in coll_results.values())
    total_elem_all = sum(c["total_elements"] for c in coll_results.values())
    total_text_all = sum(c["total_text_chars"] for c in coll_results.values())
    total_eids_all = sum(c["total_eids"] for c in coll_results.values())

    print(f"\n  Dateien total: {total_files}")
    print(f"  Parse-Fehler: {total_errors}")
    print(f"  Gesamtgrösse: {total_size_all / 1024 / 1024:.1f} MB")
    print(f"  Total Elemente: {total_elem_all:,}")
    print(f"  Total Textzeichen: {total_text_all:,}")
    print(f"  Total eIds: {total_eids_all:,}")

    # Cross-collection comparison
    print(f"\n  CROSS-COLLECTION COMPARISON:")
    print(f"  {'Feature':<30}", end="")
    for c in coll_results:
        print(f" {c:>10}", end="")
    print()
    print("  " + "-" * (30 + 11 * len(coll_results)))

    features = [
        ("Dateien", "n_files"),
        ("Parse-Fehler", "parse_errors"),
        ("Preface", "n_preface"),
        ("Preamble", "n_preamble"),
        ("Conclusions", "n_conclusions"),
        ("Attachments", "n_attachments"),
        ("Tables", "n_tables"),
        ("Mod", "n_mod"),
        ("QuotedStructure", "n_quoted"),
        ("Total Artikel", "total_articles"),
        ("Total Absätze", "total_paragraphs"),
        ("Total Level", "total_levels"),
        ("Total Kapitel", "total_chapters"),
        ("Total Abschnitte", "total_sections"),
        ("Total Refs", "total_refs"),
        ("Total AuthNotes", "total_notes"),
        ("Total eIds", "total_eids"),
        ("Größe (MB)", None),
    ]

    for fname, fkey in features:
        print(f"  {fname:<30}", end="")
        for c in coll_results:
            if fkey:
                v = coll_results[c][fkey]
                print(f" {v:>10,}", end="")
            else:
                v = coll_results[c]["total_size"] / 1024 / 1024
                print(f" {v:>9.1f}M", end="")
        print()

    # Unknown tags
    if global_unknown:
        print(f"\n  UNBEKANNTE TAGS ({len(global_unknown)}):")
        for tag in sorted(global_unknown):
            cnt = global_all_tags.get(tag, 0)
            print(f"    {tag:<30} {cnt:>8,}")

    # Complete tag inventory
    print(f"\n  COMPLETE TAG INVENTORY ({len(global_all_tags)} unique tags):")
    for tag, cnt in global_all_tags.most_common():
        print(f"    {tag:<30} {cnt:>10,}")

    # ═══════════════════════════════════════════════════════════════════
    # EDGE-CASE ANALYSIS
    # ═══════════════════════════════════════════════════════════════════
    print(f"\n\n{SEP}")
    print(f"  EDGE-CASE ANALYSE")
    print(SEP)

    # Files without body or mainBody
    no_body = [(c, r) for c, r in all_results if not r["error"] and r["body_type"] is None]
    print(f"\n  Dateien OHNE body/mainBody: {len(no_body)}")
    for c, r in no_body[:10]:
        print(f"    [{c}] {r['file'][:60]} (type={r['doc_type']}, elements={r['total_elements']})")

    # Files without articles but with levels
    level_only = [(c, r) for c, r in all_results if not r["error"] and r["n_articles"] == 0 and r["n_levels"] > 0]
    print(f"\n  Dateien OHNE Artikel, MIT Level: {len(level_only)}")
    for c, r in level_only[:5]:
        print(f"    [{c}] {r['file'][:60]} (levels={r['n_levels']})")

    # Files without articles, without levels (truly unstructured)
    no_structure = [(c, r) for c, r in all_results if not r["error"] and r["n_articles"] == 0 and r["n_levels"] == 0 and r["body_type"] is not None]
    print(f"\n  Dateien OHNE Artikel UND Level (nur Body): {len(no_structure)}")
    for c, r in no_structure[:5]:
        hier = dict(r["hierarchy"].most_common(5))
        print(f"    [{c}] {r['file'][:50]} (hierarchy: {hier})")

    # Largest files
    all_valid = [(c, r) for c, r in all_results if not r["error"]]
    all_valid.sort(key=lambda x: x[1]["size"], reverse=True)
    print(f"\n  Top 10 grösste Dateien:")
    for c, r in all_valid[:10]:
        print(f"    [{c}] {r['file'][:50]} {r['size']:>10,} B  ({r['n_articles']} art, {r['total_text_chars']:,} chars)")

    # Smallest files
    all_valid.sort(key=lambda x: x[1]["size"])
    print(f"\n  Top 10 kleinste Dateien:")
    for c, r in all_valid[:10]:
        print(f"    [{c}] {r['file'][:50]} {r['size']:>8,} B  ({r['n_articles']} art)")

    # Files with mod/quotedStructure (amendment docs)
    mod_files = [(c, r) for c, r in all_results if not r["error"] and r["has_mod"]]
    print(f"\n  Dateien mit <mod> (Änderungserlasse): {len(mod_files)}")
    for c in coll_results:
        n = coll_results[c]["n_mod"]
        t = coll_results[c]["n_files"]
        print(f"    {c}: {n}/{t} ({100 * n / t:.1f}%)" if t > 0 else f"    {c}: 0")

    # Attachment analysis
    attach_files = [(c, r) for c, r in all_results if not r["error"] and r["has_attachments"]]
    print(f"\n  Dateien mit Attachments/Components: {len(attach_files)}")
    att_counts = [r["n_attachments_count"] + r["n_components"] for _, r in attach_files]
    if att_counts:
        print(f"    Total Attachments+Components: {sum(att_counts):,}")
        print(f"    Mean pro Datei: {statistics.mean(att_counts):.1f}  |  Max: {max(att_counts)}")

    # ═══════════════════════════════════════════════════════════════════
    # DOCUMENT PATTERN CLASSIFICATION
    # ═══════════════════════════════════════════════════════════════════
    print(f"\n\n{SEP}")
    print(f"  DOKUMENT-MUSTER-KLASSIFIKATION")
    print(SEP)

    patterns = Counter()
    for c, r in all_results:
        if r["error"]:
            patterns["PARSE_ERROR"] += 1
            continue
        if r["body_type"] is None:
            patterns["NO_BODY"] += 1
        elif r["n_articles"] > 0 and r["n_chapters"] > 0:
            patterns["STRUCTURED (chap+art)"] += 1
        elif r["n_articles"] > 0:
            patterns["FLAT_ARTICLES (art only)"] += 1
        elif r["n_levels"] > 0:
            patterns["LEVEL_BASED"] += 1
        elif r["has_mod"]:
            patterns["AMENDMENT_ONLY"] += 1
        else:
            patterns["OTHER"] += 1

    print(f"\n  Muster-Verteilung:")
    total = sum(patterns.values())
    for pattern, cnt in patterns.most_common():
        print(f"    {pattern:<30} {cnt:>6} ({100 * cnt / total:.1f}%)")

    # Per-collection pattern breakdown
    print(f"\n  Muster pro Sammlung:")
    for coll_name in coll_results:
        print(f"\n    {coll_name.upper()}:")
        cp = Counter()
        for c, r in all_results:
            if c != coll_name:
                continue
            if r["error"]:
                cp["PARSE_ERROR"] += 1
            elif r["body_type"] is None:
                cp["NO_BODY"] += 1
            elif r["n_articles"] > 0 and r["n_chapters"] > 0:
                cp["STRUCTURED"] += 1
            elif r["n_articles"] > 0:
                cp["FLAT_ARTICLES"] += 1
            elif r["n_levels"] > 0:
                cp["LEVEL_BASED"] += 1
            elif r["has_mod"]:
                cp["AMENDMENT"] += 1
            else:
                cp["OTHER"] += 1
        n = coll_results[coll_name]["n_files"]
        for p, cnt in cp.most_common():
            print(f"      {p:<25} {cnt:>6} ({100 * cnt / n:.1f}%)")


    # ═══════════════════════════════════════════════════════════════════
    # TEXT-LENGTH ANALYSIS (für Chunking)
    # ═══════════════════════════════════════════════════════════════════
    print(f"\n\n{SEP}")
    print(f"  TEXT-LÄNGEN-ANALYSE (Chunking-Relevanz)")
    print(SEP)

    for coll_name in coll_results:
        chars = coll_results[coll_name]["text_char_counts"]
        arts = coll_results[coll_name]["article_counts"]
        if not chars:
            continue
        print(f"\n  {coll_name.upper()}:")
        print(f"    Textzeichen pro Datei: Min={min(chars):,}  Max={max(chars):,}  Median={statistics.median(chars):,.0f}  Mean={statistics.mean(chars):,.0f}")
        if arts and max(arts) > 0:
            chars_per_art = [c / a for c, a in zip(chars, arts) if a > 0]
            if chars_per_art:
                print(f"    Zeichen pro Artikel: Min={min(chars_per_art):,.0f}  Max={max(chars_per_art):,.0f}  Median={statistics.median(chars_per_art):,.0f}  Mean={statistics.mean(chars_per_art):,.0f}")


if __name__ == "__main__":
    main()
