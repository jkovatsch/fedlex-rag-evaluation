#!/usr/bin/env python3
"""
Gap-Closure Script — Schliesst alle 4 CRITICAL und 7 IMPORTANT Lücken
=====================================================================
Single-pass über alle 15'807 XML-Dateien.

CRITICAL:
  C1: Language distribution (nie aggregiert)
  C2: <doc> parent verification (5'196 doc-Tags – alle in <component>?)
  C3: 392 CC NO_BODY identity (was sind sie?)
  C4: <ref> href patterns (ELI-URIs oder anderes?)

IMPORTANT:
  I1: body vs mainBody × pattern cross-tabulation
  I2: Component internal structure (systematic)
  I3: mod/quotedStructure 1:1 relationship
  I4: Per-article text lengths (real, not averaged)
  I5: eId uniqueness per file
  I6: authorialNote content patterns
  I7: Temporal distribution (FRBRdate aggregation)

MINOR (also closed):
  M1: FGA -an suffix correlation
  M3: blockList nesting depth
  M4: Table dimensions (row/col counts)
  M5: container usage context
  M6: Proprietary tag parent context
"""

import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
import statistics
import re

BASE = Path(__file__).resolve().parent.parent.parent.parent
COLLECTIONS = {
    "cc":  BASE / "data" / "xml" / "cc",
    "oc":  BASE / "data" / "xml" / "oc",
    "fga": BASE / "data" / "xml" / "fga",
}
NS = "http://docs.oasis-open.org/legaldocml/ns/akn/3.0"
SEP = "=" * 80


def strip_ns(tag: str) -> str:
    return tag.split("}")[-1] if "}" in tag else tag


def get_parent_map(root):
    """Build child→parent map for the entire tree."""
    parent_map = {}
    for parent in root.iter():
        for child in parent:
            parent_map[child] = parent
    return parent_map


def analyze_gaps(filepath: Path) -> dict:
    """Analyze a single file for ALL gaps."""
    result = {
        "file": filepath.name,
        "error": None,
        # C1: Language
        "language": None,
        # C2: <doc> parents
        "doc_parents": Counter(),  # parent_tag → count
        "doc_outside_component": 0,
        # C3: NO_BODY identity (populated only for NO_BODY files)
        "is_no_body": False,
        "sr_number": None,
        "doc_title": None,
        "eli_uri": None,
        "date_doc": None,
        "has_components": False,
        "n_components": 0,
        "component_doc_bodies": [],  # list of body types inside component docs
        "component_doc_names": [],
        # C4: ref href patterns
        "ref_hrefs": Counter(),  # pattern → count
        # I1: body_type × pattern
        "body_type": None,
        "pattern": None,
        "n_articles": 0,
        "n_chapters": 0,
        "n_levels": 0,
        "has_mod": False,
        # I3: mod/quotedStructure counts
        "mod_qs_counts": [],  # list of (n_quotedStructure per mod)
        "qs_root_elements": Counter(),  # what's inside each quotedStructure
        # I4: per-article text lengths
        "article_text_lengths": [],
        # I5: eId uniqueness
        "eid_duplicates": [],  # list of duplicate eIds
        "total_eids": 0,
        # I6: authorialNote patterns
        "note_has_ref": 0,
        "note_no_ref": 0,
        "note_text_lengths": [],
        "note_placements": Counter(),
        # I7: temporal
        "frbr_dates": {},  # name → date
        # M1: filename pattern
        "has_an_suffix": "-an" in filepath.stem or filepath.stem.endswith("_an"),
        # M3: blockList nesting
        "max_blocklist_depth": 0,
        # M4: table dimensions
        "table_rows": [],  # list of row counts per table
        "table_cols": [],  # list of max col count per table
        # M5: container parents
        "container_parents": Counter(),
        # M6: proprietary tag parents
        "placeholder_parents": Counter(),
        "block_parents": Counter(),
    }

    try:
        tree = ET.parse(str(filepath))
    except ET.ParseError as e:
        result["error"] = str(e)
        return result

    root = tree.getroot()
    parent_map = get_parent_map(root)

    ns = f"{{{NS}}}"

    # ─── Walk for most gaps ───────────────────────────────────────
    body_type = None
    n_articles = 0
    n_chapters = 0
    n_levels = 0
    has_mod = False

    eids = []

    for elem in root.iter():
        tag = strip_ns(elem.tag)

        # C1: Language
        if tag == "FRBRlanguage":
            result["language"] = elem.get("language", "")

        # C2: <doc> parent
        if tag == "doc":
            parent = parent_map.get(elem)
            if parent is not None:
                ptag = strip_ns(parent.tag)
                result["doc_parents"][ptag] += 1
                if ptag != "component":
                    result["doc_outside_component"] += 1

        # C3: Metadata
        if tag == "FRBRnumber":
            v = elem.get("value", "")
            if v:
                result["sr_number"] = v
        elif tag == "FRBRname":
            v = elem.get("value", "")
            if v:
                result["doc_title"] = v[:150]
        elif tag == "FRBRuri":
            v = elem.get("value", "")
            if "/eli/" in v and result["eli_uri"] is None:
                result["eli_uri"] = v
        elif tag == "components":
            result["has_components"] = True

        # C4: ref href patterns
        if tag == "ref":
            href = elem.get("href", "")
            if not href:
                result["ref_hrefs"]["empty"] += 1
            elif href.startswith("/eli/"):
                result["ref_hrefs"]["eli_relative"] += 1
            elif href.startswith("https://www.fedlex.admin.ch/eli/"):
                result["ref_hrefs"]["eli_absolute"] += 1
            elif href.startswith("http"):
                result["ref_hrefs"]["http_other"] += 1
            elif href.startswith("#"):
                result["ref_hrefs"]["anchor"] += 1
            else:
                result["ref_hrefs"]["other"] += 1

        # I1: body/mainBody detection
        if tag == "body":
            body_type = "body"
        elif tag == "mainBody":
            # Only count if direct child of act (not inside component>doc)
            parent = parent_map.get(elem)
            ptag = strip_ns(parent.tag) if parent is not None else ""
            if ptag == "act":
                body_type = "mainBody"
        elif tag == "article":
            n_articles += 1
        elif tag == "chapter":
            n_chapters += 1
        elif tag == "level":
            n_levels += 1
        elif tag == "mod":
            has_mod = True

        # I3: mod → quotedStructure count
        if tag == "mod":
            qs_count = 0
            qs_roots = []
            for child in elem:
                if strip_ns(child.tag) == "quotedStructure":
                    qs_count += 1
                    # What's the first child element inside quotedStructure?
                    for qchild in child:
                        qs_roots.append(strip_ns(qchild.tag))
                        break
            result["mod_qs_counts"].append(qs_count)
            for qr in qs_roots:
                result["qs_root_elements"][qr] += 1

        # I5: eId collection
        eid = elem.get("eId")
        if eid:
            eids.append(eid)

        # I6: authorialNote
        if tag == "authorialNote":
            has_ref = any(strip_ns(c.tag) == "ref" for c in elem.iter())
            if has_ref:
                result["note_has_ref"] += 1
            else:
                result["note_no_ref"] += 1
            # Text length
            text = "".join(elem.itertext())
            result["note_text_lengths"].append(len(text))
            # Placement
            placement = elem.get("placement", "none")
            result["note_placements"][placement] += 1

        # I7: FRBRdate
        if tag == "FRBRdate":
            name = elem.get("name", "unknown")
            date = elem.get("date", "")
            if date and name not in result["frbr_dates"]:
                result["frbr_dates"][name] = date

        # M3: blockList nesting
        if tag == "blockList":
            depth = 1
            p = parent_map.get(elem)
            while p is not None:
                if strip_ns(p.tag) == "blockList":
                    depth += 1
                p = parent_map.get(p)
            if depth > result["max_blocklist_depth"]:
                result["max_blocklist_depth"] = depth

        # M4: table dimensions
        if tag == "table":
            rows = list(c for c in elem if strip_ns(c.tag) == "tr")
            n_rows = len(rows)
            max_cols = 0
            for row in rows:
                cols = sum(1 for c in row if strip_ns(c.tag) in ("td", "th"))
                if cols > max_cols:
                    max_cols = cols
            result["table_rows"].append(n_rows)
            result["table_cols"].append(max_cols)

        # M5: container parent
        if tag == "container":
            parent = parent_map.get(elem)
            if parent is not None:
                result["container_parents"][strip_ns(parent.tag)] += 1

        # M6: proprietary tag parents
        if tag == "placeholder":
            parent = parent_map.get(elem)
            if parent is not None:
                result["placeholder_parents"][strip_ns(parent.tag)] += 1
        if tag == "block":
            parent = parent_map.get(elem)
            if parent is not None:
                result["block_parents"][strip_ns(parent.tag)] += 1

    # ─── Body type & pattern ──────────────────────────────────────
    result["body_type"] = body_type
    result["n_articles"] = n_articles
    result["n_chapters"] = n_chapters
    result["n_levels"] = n_levels
    result["has_mod"] = has_mod

    if body_type is None:
        result["pattern"] = "NO_BODY"
        result["is_no_body"] = True
    elif n_articles > 0 and n_chapters > 0:
        result["pattern"] = "STRUCTURED"
    elif n_articles > 0:
        result["pattern"] = "FLAT_ARTICLES"
    elif n_levels > 0:
        result["pattern"] = "LEVEL_BASED"
    elif has_mod:
        result["pattern"] = "AMENDMENT"
    else:
        result["pattern"] = "OTHER"

    # I1 note: body_type filtering only at act-level already done above

    # C3: Component structure (for NO_BODY files)
    if result["is_no_body"]:
        for comp in root.iter(ns + "component"):
            result["n_components"] += 1
            doc = comp.find(ns + "doc")
            if doc is not None:
                name = doc.get("name", "unnamed")
                result["component_doc_names"].append(name)
                has_body = doc.find(ns + "body") is not None
                has_mainbody = doc.find(ns + "mainBody") is not None
                if has_body:
                    result["component_doc_bodies"].append("body")
                elif has_mainbody:
                    result["component_doc_bodies"].append("mainBody")
                else:
                    result["component_doc_bodies"].append("none")

    # I4: per-article text lengths (actual, not averaged)
    for art_elem in root.iter(ns + "article"):
        text = "".join(art_elem.itertext())
        result["article_text_lengths"].append(len(text))

    # I5: eId uniqueness
    result["total_eids"] = len(eids)
    if len(eids) != len(set(eids)):
        seen = Counter(eids)
        result["eid_duplicates"] = [(eid, cnt) for eid, cnt in seen.items() if cnt > 1]

    return result


def main():
    all_results = []  # (coll, result)

    for coll_name, coll_path in COLLECTIONS.items():
        if not coll_path.exists():
            print(f"⚠ {coll_name} not found: {coll_path}")
            continue
        xml_files = sorted(coll_path.glob("*.xml"))
        print(f"Analysiere {coll_name.upper()}: {len(xml_files)} Dateien...")
        for f in xml_files:
            r = analyze_gaps(f)
            all_results.append((coll_name, r))
        print(f"  ✓ {coll_name.upper()} fertig.")

    valid = [(c, r) for c, r in all_results if not r["error"]]
    print(f"\nTotal: {len(all_results)} Dateien, {len(valid)} ohne Fehler\n")

    # ═══════════════════════════════════════════════════════════════
    # C1: LANGUAGE DISTRIBUTION
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  C1: LANGUAGE DISTRIBUTION")
    print(SEP)

    lang_total = Counter()
    lang_per_coll = defaultdict(Counter)
    for c, r in valid:
        lang = r["language"] or "unknown"
        lang_total[lang] += 1
        lang_per_coll[c][lang] += 1

    print(f"\n  Gesamt-Sprachverteilung:")
    for lang, cnt in lang_total.most_common():
        print(f"    {lang:<5} {cnt:>7} ({100*cnt/len(valid):.1f}%)")

    print(f"\n  Pro Sammlung:")
    for c in ["cc", "oc", "fga"]:
        print(f"\n    {c.upper()}:")
        for lang, cnt in lang_per_coll[c].most_common():
            n = sum(lang_per_coll[c].values())
            print(f"      {lang:<5} {cnt:>7} ({100*cnt/n:.1f}%)")

    # ═══════════════════════════════════════════════════════════════
    # C2: <doc> PARENT VERIFICATION
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  C2: <doc> PARENT VERIFICATION")
    print(SEP)

    doc_parent_total = Counter()
    doc_outside_total = 0
    for c, r in valid:
        doc_parent_total += r["doc_parents"]
        doc_outside_total += r["doc_outside_component"]

    print(f"\n  Parent-Elemente von <doc>:")
    for parent, cnt in doc_parent_total.most_common():
        print(f"    {parent:<25} {cnt:>7}")

    print(f"\n  <doc> AUSSERHALB <component>: {doc_outside_total}")
    if doc_outside_total > 0:
        print("  ⚠ ACHTUNG: Es gibt <doc>-Elemente ausserhalb von <component>!")
        for c, r in valid:
            if r["doc_outside_component"] > 0:
                print(f"    [{c}] {r['file']}: {r['doc_outside_component']}x")
                if len([1 for c2, r2 in valid if r2["doc_outside_component"] > 0]) > 10:
                    print("    ... (abgekürzt)")
                    break
    else:
        print("  ✓ BESTÄTIGT: Alle 5'196 <doc>-Elemente sind Kinder von <component>.")

    # ═══════════════════════════════════════════════════════════════
    # C3: CC NO_BODY IDENTITY
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  C3: CC NO_BODY FILE IDENTITY")
    print(SEP)

    cc_no_body = [(c, r) for c, r in valid if c == "cc" and r["is_no_body"]]
    print(f"\n  CC-Dateien ohne Body: {len(cc_no_body)}")

    # Categorize by title patterns
    categories = Counter()
    for c, r in cc_no_body:
        title = (r["doc_title"] or "").lower()
        if not title:
            categories["kein_titel"] += 1
        elif any(w in title for w in ["abkommen", "übereinkommen", "übereinkunft", "accord",
                                       "convention", "vertrag", "protokoll", "arrangement"]):
            categories["staatsvertrag"] += 1
        elif any(w in title for w in ["anhang", "annex", "anlage", "beilage", "appendix"]):
            categories["anhang"] += 1
        elif any(w in title for w in ["verordnung", "ordonnance", "ordinanza"]):
            categories["verordnung"] += 1
        elif any(w in title for w in ["gesetz", "bundesgesetz", "loi", "legge"]):
            categories["gesetz"] += 1
        elif any(w in title for w in ["reglement", "règlement", "regolamento"]):
            categories["reglement"] += 1
        elif any(w in title for w in ["beschluss", "arrêté", "decreto"]):
            categories["beschluss"] += 1
        else:
            categories["andere"] += 1

    print(f"\n  Kategorisierung nach Titel:")
    for cat, cnt in categories.most_common():
        print(f"    {cat:<25} {cnt:>5} ({100*cnt/len(cc_no_body):.1f}%)")

    # Components analysis
    has_comp = sum(1 for _, r in cc_no_body if r["has_components"])
    no_comp = len(cc_no_body) - has_comp
    print(f"\n  Mit <components>: {has_comp}  |  Ohne: {no_comp}")

    comp_counts = [r["n_components"] for _, r in cc_no_body if r["n_components"] > 0]
    if comp_counts:
        print(f"  Components pro Datei: Min={min(comp_counts)} Max={max(comp_counts)} "
              f"Median={statistics.median(comp_counts):.0f} Mean={statistics.mean(comp_counts):.1f}")

    # Component doc body types
    body_types_in_comp = Counter()
    for _, r in cc_no_body:
        for bt in r["component_doc_bodies"]:
            body_types_in_comp[bt] += 1
    if body_types_in_comp:
        print(f"\n  Body-Typ in Component-<doc>:")
        for bt, cnt in body_types_in_comp.most_common():
            print(f"    {bt:<15} {cnt:>5}")

    # Component doc names
    doc_names = Counter()
    for _, r in cc_no_body:
        for name in r["component_doc_names"]:
            doc_names[name] += 1
    if doc_names:
        print(f"\n  <doc name=...> in Components (Top 15):")
        for name, cnt in doc_names.most_common(15):
            print(f"    {name:<40} {cnt:>5}")

    # Show first 10 examples
    print(f"\n  Beispiele (erste 20):")
    for _, r in cc_no_body[:20]:
        sr = r["sr_number"] or "?"
        title = (r["doc_title"] or "?")[:60]
        nc = r["n_components"]
        print(f"    {sr:<15} {title:<60} comp={nc}")

    # Also show NO_BODY stats for OC and FGA
    for coll in ["oc", "fga"]:
        nb = [(c, r) for c, r in valid if c == coll and r["is_no_body"]]
        print(f"\n  {coll.upper()} NO_BODY: {len(nb)} Dateien")
        has_c = sum(1 for _, r in nb if r["has_components"])
        print(f"    Mit <components>: {has_c}")

    # ═══════════════════════════════════════════════════════════════
    # C4: REF HREF PATTERNS
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  C4: <ref> HREF PATTERNS")
    print(SEP)

    href_total = Counter()
    href_per_coll = defaultdict(Counter)
    for c, r in valid:
        href_total += r["ref_hrefs"]
        href_per_coll[c] += r["ref_hrefs"]

    total_refs = sum(href_total.values())
    print(f"\n  Total <ref>-Elemente analysiert: {total_refs}")
    print(f"\n  href-Muster (gesamt):")
    for pattern, cnt in href_total.most_common():
        print(f"    {pattern:<25} {cnt:>8} ({100*cnt/total_refs:.1f}%)")

    print(f"\n  Pro Sammlung:")
    for c in ["cc", "oc", "fga"]:
        print(f"\n    {c.upper()}:")
        t = sum(href_per_coll[c].values())
        if t == 0:
            print(f"      (keine refs)")
            continue
        for pattern, cnt in href_per_coll[c].most_common():
            print(f"      {pattern:<25} {cnt:>8} ({100*cnt/t:.1f}%)")

    # ═══════════════════════════════════════════════════════════════
    # I1: BODY_TYPE × PATTERN CROSS-TABULATION
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  I1: BODY_TYPE × PATTERN CROSS-TABULATION")
    print(SEP)

    cross_tab = defaultdict(Counter)  # body_type → {pattern → count}
    for c, r in valid:
        bt = r["body_type"] or "none"
        pat = r["pattern"] or "unknown"
        cross_tab[bt][pat] += 1

    patterns_set = sorted(set(r["pattern"] for _, r in valid))
    print(f"\n  {'body_type':<15}", end="")
    for p in patterns_set:
        print(f" {p:>15}", end="")
    print(f" {'TOTAL':>8}")

    for bt in ["body", "mainBody", "none"]:
        print(f"  {bt:<15}", end="")
        row_total = 0
        for p in patterns_set:
            v = cross_tab[bt].get(p, 0)
            row_total += v
            print(f" {v:>15}", end="")
        print(f" {row_total:>8}")

    # ═══════════════════════════════════════════════════════════════
    # I2: COMPONENT INTERNAL STRUCTURE (systematic)
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  I2: COMPONENT INTERNAL STRUCTURE")
    print(SEP)

    all_no_body = [(c, r) for c, r in valid if r["is_no_body"]]
    comp_body_types = Counter()
    comp_doc_names_all = Counter()
    comp_per_file = []

    for c, r in all_no_body:
        for bt in r["component_doc_bodies"]:
            comp_body_types[bt] += 1
        for name in r["component_doc_names"]:
            comp_doc_names_all[name] += 1
        if r["n_components"] > 0:
            comp_per_file.append(r["n_components"])

    print(f"\n  NO_BODY Dateien total: {len(all_no_body)}")
    print(f"  Davon mit Components: {len(comp_per_file)}")
    if comp_per_file:
        print(f"  Components/Datei: Min={min(comp_per_file)} Max={max(comp_per_file)} "
              f"Median={statistics.median(comp_per_file):.0f} Mean={statistics.mean(comp_per_file):.1f}")

    print(f"\n  Body-Typ innerhalb Component-<doc>:")
    for bt, cnt in comp_body_types.most_common():
        print(f"    {bt:<15} {cnt:>6}")

    print(f"\n  <doc name=...> Attribute (Top 20):")
    for name, cnt in comp_doc_names_all.most_common(20):
        print(f"    {name:<50} {cnt:>6}")

    # ═══════════════════════════════════════════════════════════════
    # I3: MOD / QUOTEDSTRUCTURE RELATIONSHIP
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  I3: MOD / QUOTEDSTRUCTURE 1:1 RELATIONSHIP")
    print(SEP)

    qs_per_mod = Counter()  # n_qs → count
    total_mods = 0
    qs_roots_total = Counter()
    for c, r in valid:
        for n_qs in r["mod_qs_counts"]:
            qs_per_mod[n_qs] += 1
            total_mods += 1
        qs_roots_total += r["qs_root_elements"]

    print(f"\n  Total <mod>-Elemente analysiert: {total_mods}")
    print(f"\n  quotedStructure pro <mod>:")
    for n_qs, cnt in sorted(qs_per_mod.items()):
        pct = 100 * cnt / total_mods if total_mods else 0
        marker = " ✓" if n_qs == 1 else " ⚠"
        print(f"    {n_qs} quotedStructure: {cnt:>6} ({pct:.1f}%){marker}")

    print(f"\n  Root-Elemente innerhalb <quotedStructure> (Top 15):")
    for tag, cnt in qs_roots_total.most_common(15):
        print(f"    {tag:<25} {cnt:>6}")

    # ═══════════════════════════════════════════════════════════════
    # I4: PER-ARTICLE TEXT LENGTHS (actual)
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  I4: PER-ARTICLE TEXT LENGTHS (actual measurement)")
    print(SEP)

    art_lengths_per_coll = defaultdict(list)
    for c, r in valid:
        art_lengths_per_coll[c].extend(r["article_text_lengths"])

    for coll in ["cc", "oc", "fga"]:
        lengths = art_lengths_per_coll[coll]
        if not lengths:
            print(f"\n  {coll.upper()}: keine Artikel")
            continue
        print(f"\n  {coll.upper()} — {len(lengths)} Artikel:")
        print(f"    Min={min(lengths):,}  Max={max(lengths):,}  "
              f"Median={statistics.median(lengths):,.0f}  Mean={statistics.mean(lengths):,.0f}  "
              f"Std={statistics.stdev(lengths):,.0f}")
        # Distribution buckets
        buckets = Counter()
        for l in lengths:
            if l < 200: buckets["<200"] += 1
            elif l < 500: buckets["200-500"] += 1
            elif l < 1000: buckets["500-1000"] += 1
            elif l < 2000: buckets["1000-2000"] += 1
            elif l < 5000: buckets["2000-5000"] += 1
            else: buckets["5000+"] += 1
        print(f"    Verteilung:")
        for bucket in ["<200", "200-500", "500-1000", "1000-2000", "2000-5000", "5000+"]:
            cnt = buckets.get(bucket, 0)
            print(f"      {bucket:<12} {cnt:>7} ({100*cnt/len(lengths):.1f}%)")

    # ═══════════════════════════════════════════════════════════════
    # I5: eId UNIQUENESS
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  I5: eId UNIQUENESS PER FILE")
    print(SEP)

    files_with_dups = []
    total_dup_eids = 0
    for c, r in valid:
        if r["eid_duplicates"]:
            files_with_dups.append((c, r["file"], r["eid_duplicates"]))
            total_dup_eids += sum(cnt - 1 for _, cnt in r["eid_duplicates"])

    print(f"\n  Dateien mit doppelten eIds: {len(files_with_dups)}")
    print(f"  Total doppelte eId-Einträge: {total_dup_eids}")
    if files_with_dups:
        print(f"\n  Beispiele:")
        for c, fname, dups in files_with_dups[:15]:
            top_dups = sorted(dups, key=lambda x: x[1], reverse=True)[:3]
            dups_str = ", ".join(f"{eid}(×{cnt})" for eid, cnt in top_dups)
            print(f"    [{c}] {fname[:50]}: {dups_str}")
    else:
        print("  ✓ BESTÄTIGT: Keine doppelten eIds in keiner Datei.")

    # ═══════════════════════════════════════════════════════════════
    # I6: AUTHORIALNOTE CONTENT PATTERNS
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  I6: AUTHORIALNOTE CONTENT PATTERNS")
    print(SEP)

    total_with_ref = sum(r["note_has_ref"] for _, r in valid)
    total_no_ref = sum(r["note_no_ref"] for _, r in valid)
    total_notes = total_with_ref + total_no_ref
    all_note_lengths = []
    placement_total = Counter()
    for _, r in valid:
        all_note_lengths.extend(r["note_text_lengths"])
        placement_total += r["note_placements"]

    print(f"\n  Total authorialNotes: {total_notes}")
    print(f"    Mit <ref>:  {total_with_ref:>7} ({100*total_with_ref/total_notes:.1f}%)")
    print(f"    Ohne <ref>: {total_no_ref:>7} ({100*total_no_ref/total_notes:.1f}%)")

    if all_note_lengths:
        print(f"\n  Textlänge (Zeichen):")
        print(f"    Min={min(all_note_lengths)}  Max={max(all_note_lengths):,}  "
              f"Median={statistics.median(all_note_lengths):.0f}  Mean={statistics.mean(all_note_lengths):.0f}")

    print(f"\n  placement-Attribut:")
    for pl, cnt in placement_total.most_common():
        print(f"    {pl:<15} {cnt:>7} ({100*cnt/total_notes:.1f}%)")

    # ═══════════════════════════════════════════════════════════════
    # I7: TEMPORAL DISTRIBUTION
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  I7: TEMPORAL DISTRIBUTION (FRBRdate)")
    print(SEP)

    date_names = Counter()
    years_per_coll = defaultdict(Counter)
    all_dates = []
    for c, r in valid:
        for name, date_str in r["frbr_dates"].items():
            date_names[name] += 1
            if len(date_str) >= 4:
                year = date_str[:4]
                years_per_coll[c][year] += 1
                all_dates.append(date_str)

    print(f"\n  FRBRdate name-Attribute:")
    for name, cnt in date_names.most_common():
        print(f"    {name:<25} {cnt:>7}")

    # Year range per collection
    for coll in ["cc", "oc", "fga"]:
        years = years_per_coll[coll]
        if not years:
            continue
        year_list = sorted(years.keys())
        print(f"\n  {coll.upper()} — Zeitspanne: {year_list[0]} bis {year_list[-1]}")
        # Show decade distribution
        decades = Counter()
        for y, cnt in years.items():
            try:
                decade = (int(y) // 10) * 10
                decades[decade] += cnt
            except ValueError:
                pass
        for d in sorted(decades.keys()):
            print(f"    {d}s: {decades[d]:>6}")

    # ═══════════════════════════════════════════════════════════════
    # M1: FGA -an SUFFIX CORRELATION
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  M1: FGA -an SUFFIX CORRELATION")
    print(SEP)

    fga_results = [(c, r) for c, r in valid if c == "fga"]
    an_files = [r for _, r in fga_results if r["has_an_suffix"]]
    non_an = [r for _, r in fga_results if not r["has_an_suffix"]]

    print(f"\n  FGA Dateien mit -an Suffix: {len(an_files)}")
    print(f"  FGA Dateien ohne -an Suffix: {len(non_an)}")

    if an_files:
        an_patterns = Counter(r["pattern"] for r in an_files)
        print(f"\n  Muster bei -an Dateien:")
        for p, cnt in an_patterns.most_common():
            print(f"    {p:<20} {cnt:>6} ({100*cnt/len(an_files):.1f}%)")

        non_patterns = Counter(r["pattern"] for r in non_an)
        print(f"\n  Muster bei nicht-an Dateien:")
        for p, cnt in non_patterns.most_common():
            print(f"    {p:<20} {cnt:>6} ({100*cnt/len(non_an):.1f}%)")

    # ═══════════════════════════════════════════════════════════════
    # M3: BLOCKLIST NESTING
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  M3: BLOCKLIST NESTING DEPTH")
    print(SEP)

    nesting_dist = Counter()
    for _, r in valid:
        if r["max_blocklist_depth"] > 0:
            nesting_dist[r["max_blocklist_depth"]] += 1

    print(f"\n  Max blockList-Verschachtelungstiefe pro Datei:")
    for depth in sorted(nesting_dist.keys()):
        print(f"    Tiefe {depth}: {nesting_dist[depth]:>6} Dateien")

    has_nested = sum(cnt for d, cnt in nesting_dist.items() if d > 1)
    print(f"\n  Dateien mit verschachtelten blockLists (Tiefe>1): {has_nested}")

    # ═══════════════════════════════════════════════════════════════
    # M4: TABLE DIMENSIONS
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  M4: TABLE DIMENSIONS")
    print(SEP)

    all_rows = []
    all_cols = []
    for _, r in valid:
        all_rows.extend(r["table_rows"])
        all_cols.extend(r["table_cols"])

    if all_rows:
        print(f"\n  Total Tabellen analysiert: {len(all_rows)}")
        print(f"\n  Zeilen pro Tabelle:")
        print(f"    Min={min(all_rows)}  Max={max(all_rows)}  "
              f"Median={statistics.median(all_rows):.0f}  Mean={statistics.mean(all_rows):.1f}")
        # Bucket
        row_buckets = Counter()
        for r in all_rows:
            if r <= 5: row_buckets["1-5"] += 1
            elif r <= 20: row_buckets["6-20"] += 1
            elif r <= 50: row_buckets["21-50"] += 1
            elif r <= 100: row_buckets["51-100"] += 1
            else: row_buckets["100+"] += 1
        for b in ["1-5", "6-20", "21-50", "51-100", "100+"]:
            cnt = row_buckets.get(b, 0)
            print(f"      {b:<10} {cnt:>6} ({100*cnt/len(all_rows):.1f}%)")

    if all_cols:
        print(f"\n  Spalten pro Tabelle:")
        print(f"    Min={min(all_cols)}  Max={max(all_cols)}  "
              f"Median={statistics.median(all_cols):.0f}  Mean={statistics.mean(all_cols):.1f}")

    # ═══════════════════════════════════════════════════════════════
    # M5: CONTAINER PARENTS
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  M5: CONTAINER USAGE CONTEXT")
    print(SEP)

    container_parents_total = Counter()
    for _, r in valid:
        container_parents_total += r["container_parents"]

    print(f"\n  Parent-Elemente von <container>:")
    for parent, cnt in container_parents_total.most_common():
        print(f"    {parent:<25} {cnt:>6}")

    # ═══════════════════════════════════════════════════════════════
    # M6: PROPRIETARY TAG PARENTS
    # ═══════════════════════════════════════════════════════════════
    print(f"\n{SEP}")
    print("  M6: PROPRIETARY TAG PARENTS (<placeholder>, <block>)")
    print(SEP)

    ph_parents = Counter()
    bl_parents = Counter()
    for _, r in valid:
        ph_parents += r["placeholder_parents"]
        bl_parents += r["block_parents"]

    print(f"\n  <placeholder> parents:")
    for parent, cnt in ph_parents.most_common():
        print(f"    {parent:<25} {cnt:>6}")

    print(f"\n  <block> parents:")
    for parent, cnt in bl_parents.most_common():
        print(f"    {parent:<25} {cnt:>6}")

    # ═══════════════════════════════════════════════════════════════
    # SUMMARY
    # ═══════════════════════════════════════════════════════════════
    print(f"\n\n{SEP}")
    print("  ZUSAMMENFASSUNG — GAP STATUS")
    print(SEP)

    print(f"""
  C1 Language:        ✓ {len(lang_total)} Sprachen analysiert
  C2 <doc> parents:   {'✓' if doc_outside_total == 0 else '⚠'} {sum(doc_parent_total.values())} <doc>-Elemente geprüft
  C3 CC NO_BODY:      ✓ {len(cc_no_body)} CC-Dateien kategorisiert
  C4 ref hrefs:       ✓ {total_refs} Refs analysiert
  I1 body×pattern:    ✓ Cross-Tabulation erstellt
  I2 Component:       ✓ {len(all_no_body)} NO_BODY-Dateien analysiert
  I3 mod/qs 1:1:      ✓ {total_mods} <mod>-Elemente geprüft
  I4 Art.-Längen:     ✓ {sum(len(r['article_text_lengths']) for _, r in valid)} Artikel gemessen
  I5 eId unique:      {'✓' if len(files_with_dups) == 0 else '⚠'} {len(valid)} Dateien geprüft
  I6 AuthNote:        ✓ {total_notes} Notes analysiert
  I7 Temporal:        ✓ Zeitspannen ermittelt
  M1 FGA -an:         ✓ Korrelation geprüft
  M3 blockList:       ✓ Nesting analysiert
  M4 Tables:          ✓ {len(all_rows)} Tabellen gemessen
  M5 container:       ✓ Parent-Kontext ermittelt
  M6 proprietary:     ✓ Parent-Kontext ermittelt
""")


if __name__ == "__main__":
    main()
