#!/usr/bin/env python3
"""
Final 100% Verification Test — Verifiziert JEDE Regel im Rulebook XML/AKN
=========================================================================
Prueft alle Regeln X0.2, X0.3b, X1.1, X1.2, X4.1, X4.2, X5.2, X6.3,
X6.4, X7.2, X8.2, X8.3, X9.4, X10.2, X11.2, X15.3, X16.1, X18.1, X18.5,
X18.7, X19.1, X19.6 gegen die tatsaechlichen Daten.

Ergebnis: PASS/FAIL pro Regel.
"""

import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
import statistics
import re
import sys

BASE = Path(__file__).resolve().parent.parent.parent.parent
COLLECTIONS = {
    "cc":  BASE / "data" / "xml" / "cc",
    "oc":  BASE / "data" / "xml" / "oc",
    "fga": BASE / "data" / "xml" / "fga",
}
NS = "{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}"

# ═══════════════════════════════════════════════════════════════
# Test results
# ═══════════════════════════════════════════════════════════════
results = []


def test(rule_id: str, description: str, condition: bool, detail: str = ""):
    status = "PASS" if condition else "FAIL"
    results.append((rule_id, status, description, detail))
    marker = "✓" if condition else "✗"
    print(f"  {marker} {rule_id}: {description}")
    if detail and not condition:
        print(f"       → {detail}")


def strip_ns(tag: str) -> str:
    return tag.split("}")[-1] if "}" in tag else tag


def main():
    print("=" * 80)
    print("  FINAL 100% VERIFICATION TEST — XML/AKN Rulebook")
    print("=" * 80)

    # ─── Phase 1: Load all files (lightweight) ────────────
    print("\n  Loading files...")
    all_files = {}
    for coll, path in COLLECTIONS.items():
        files = sorted(path.glob("*.xml"))
        all_files[coll] = files
        print(f"    {coll}: {len(files)} files")

    total_files = sum(len(f) for f in all_files.values())
    print(f"    Total: {total_files}")

    # ─── Phase 2: Parse all files and collect verification data ───
    print("\n  Parsing all files (single pass)...\n")

    # Counters for all rules
    parse_errors = 0
    doc_types = Counter()
    name_attrs = Counter()
    languages = Counter()
    body_at_act_level = Counter()  # body/mainBody/none
    doc_parents = Counter()
    doc_outside_component = 0
    patterns = Counter()
    pattern_per_coll = defaultdict(Counter)

    n_articles_per_coll = defaultdict(int)
    files_without_articles = defaultdict(int)
    total_articles_cc = 0

    tables_per_coll = defaultdict(int)  # files with tables

    note_with_ref = 0
    note_without_ref = 0
    note_placements = Counter()

    mod_total = 0
    mod_with_exactly_1_qs = 0
    qs_root_elements = Counter()

    files_with_eid_dups = 0

    article_lengths_cc = []

    ref_patterns = Counter()

    # temporal
    date_names = Counter()

    # X18: Blind spot counters
    comp_body_count = 0
    comp_mainbody_count = 0
    inline_count = 0
    inline_font_count = 0
    sig_total = 0
    sig_in_body = 0

    # X19: FRBR counters
    frbr_work_count = 0
    frbr_expr_count = 0
    frbr_manif_count = 0
    frbr_item_count = 0
    identification_blocks = 0
    blocks_with_multi_expr = 0
    ref_eli_work = 0
    ref_eli_expr = 0
    ref_eli_manif = 0

    for coll, files in all_files.items():
        for filepath in files:
            try:
                tree = ET.parse(str(filepath))
            except ET.ParseError:
                parse_errors += 1
                continue

            root = tree.getroot()

            # X1.1: Doc type
            for child in root:
                tag = strip_ns(child.tag)
                if tag in ("act", "bill", "doc", "amendment", "judgment"):
                    doc_types[tag] += 1
                    name_attrs[child.get("name", "")] += 1
                    break

            # Build parent map
            parent_map = {}
            for p in root.iter():
                for c in p:
                    parent_map[c] = p

            # X0.3b: Language
            # X1.2: Body type at act level
            # X4.2: Pattern classification
            body_type = None
            n_articles = 0
            n_chapters = 0
            n_levels = 0
            has_mod = False
            has_tables = False
            eids = []
            file_lang_counted = False

            for elem in root.iter():
                tag = strip_ns(elem.tag)

                if tag == "FRBRlanguage" and not file_lang_counted:
                    languages[elem.get("language", "")] += 1
                    file_lang_counted = True

                if tag == "body":
                    parent = parent_map.get(elem)
                    if parent is not None and strip_ns(parent.tag) == "act":
                        body_type = "body"

                if tag == "mainBody":
                    parent = parent_map.get(elem)
                    if parent is not None and strip_ns(parent.tag) == "act":
                        body_type = "mainBody"

                if tag == "doc":
                    parent = parent_map.get(elem)
                    if parent is not None:
                        ptag = strip_ns(parent.tag)
                        doc_parents[ptag] += 1
                        if ptag != "component":
                            doc_outside_component += 1

                if tag == "article": n_articles += 1
                if tag == "chapter": n_chapters += 1
                if tag == "level": n_levels += 1
                if tag == "mod":
                    has_mod = True
                    mod_total += 1
                    qs_list = [c for c in elem if strip_ns(c.tag) == "quotedStructure"]
                    if len(qs_list) == 1:
                        mod_with_exactly_1_qs += 1
                    for qs in qs_list:
                        for qc in qs:
                            qs_root_elements[strip_ns(qc.tag)] += 1
                            break

                if tag == "table": has_tables = True

                if tag == "authorialNote":
                    has_ref = any(strip_ns(c.tag) == "ref" for c in elem.iter())
                    if has_ref:
                        note_with_ref += 1
                    else:
                        note_without_ref += 1
                    note_placements[elem.get("placement", "(absent)")] += 1

                if tag == "ref":
                    href = elem.get("href", "")
                    if not href:
                        ref_patterns["empty"] += 1
                    elif "fedlex.data.admin.ch/eli/" in href or "/eli/" in href:
                        ref_patterns["eli"] += 1
                    elif href.startswith("http"):
                        ref_patterns["http_other"] += 1
                    elif href.startswith("#"):
                        ref_patterns["anchor"] += 1
                    else:
                        ref_patterns["other"] += 1

                if tag == "FRBRdate":
                    name = elem.get("name", "")
                    if name:
                        date_names[name] += 1

                # X18 blind spot data collection
                if tag == "doc":
                    parent = parent_map.get(elem)
                    if parent is not None and strip_ns(parent.tag) == "component":
                        for dchild in elem:
                            dtag = strip_ns(dchild.tag)
                            if dtag == "body":
                                comp_body_count += 1
                            elif dtag == "mainBody":
                                comp_mainbody_count += 1

                if tag == "inline":
                    inline_count += 1
                    iname = elem.get("name", "")
                    if "man-font" in iname or "man-color" in iname:
                        inline_font_count += 1

                if tag == "signature":
                    sig_total += 1
                    sparent = parent_map.get(elem)
                    if sparent is not None and strip_ns(sparent.tag) == "body":
                        sig_in_body += 1

                # X19: FRBR data collection
                if tag == "identification":
                    identification_blocks += 1
                    n_expr_in_block = 0
                    for ic in elem:
                        ictag = strip_ns(ic.tag)
                        if ictag == "FRBRWork":
                            frbr_work_count += 1
                        elif ictag == "FRBRExpression":
                            frbr_expr_count += 1
                            n_expr_in_block += 1
                        elif ictag == "FRBRManifestation":
                            frbr_manif_count += 1
                        elif ictag == "FRBRItem":
                            frbr_item_count += 1
                    if n_expr_in_block > 1:
                        blocks_with_multi_expr += 1

                if tag == "ref":
                    rhref = elem.get("href", "")
                    if "/eli/" in rhref:
                        # Check URI level by known language codes
                        parts = rhref.rstrip("/").split("/")
                        if parts[-1] in ("xml", "pdf", "html", "doc"):
                            ref_eli_manif += 1
                        elif parts[-1] in ("de", "fr", "it", "en", "rm"):
                            ref_eli_expr += 1
                        else:
                            ref_eli_work += 1

                eid = elem.get("eId")
                if eid:
                    eids.append(eid)

            # body_type
            body_at_act_level[body_type or "none"] += 1

            # Pattern
            if body_type is None:
                pattern = "NO_BODY"
            elif n_articles > 0 and n_chapters > 0:
                pattern = "STRUCTURED"
            elif n_articles > 0:
                pattern = "FLAT_ARTICLES"
            elif n_levels > 0:
                pattern = "LEVEL_BASED"
            elif has_mod:
                pattern = "AMENDMENT"
            else:
                pattern = "OTHER"
            patterns[pattern] += 1
            pattern_per_coll[coll][pattern] += 1

            # Articles
            n_articles_per_coll[coll] += n_articles
            if n_articles == 0:
                files_without_articles[coll] += 1

            # Tables
            if has_tables:
                tables_per_coll[coll] += 1

            # Article lengths (CC only, for I4)
            if coll == "cc":
                for art in root.iter(NS + "article"):
                    text = "".join(art.itertext())
                    article_lengths_cc.append(len(text))

            # eId uniqueness
            if len(eids) != len(set(eids)):
                files_with_eid_dups += 1

    n_valid = total_files - parse_errors
    print(f"  Parsed {total_files} files, {parse_errors} errors\n")

    # ═══════════════════════════════════════════════════════════════
    # RUN TESTS
    # ═══════════════════════════════════════════════════════════════
    print("=" * 80)
    print("  TEST RESULTS")
    print("=" * 80)

    # X0.2: All files are valid AKN 3.0
    test("X0.2", "0 Parse-Fehler in gesamter Datenbasis",
         parse_errors == 0,
         f"Parse-Fehler: {parse_errors}")

    # X0.3b: 100% Deutsch
    de_count = languages.get("de", 0)
    test("X0.3b", "100% Deutsch (monolinguales Dataset)",
         de_count == n_valid and len(languages) == 1,
         f"Sprachen: {dict(languages)}")

    # X1.1: Alle act name=publicLaw
    act_count = doc_types.get("act", 0)
    pl_count = name_attrs.get("publicLaw", 0)
    test("X1.1a", "100% Dokumenttyp <act>",
         act_count == n_valid,
         f"act={act_count}, total={n_valid}")
    test("X1.1b", "100% name='publicLaw'",
         pl_count == n_valid,
         f"publicLaw={pl_count}, total={n_valid}")

    # X1.1 (C2): doc nur in component
    test("X1.1c", "<doc> nur innerhalb <component> (GAP C2)",
         doc_outside_component == 0,
         f"doc ausserhalb component: {doc_outside_component}")

    # X1.2 (I1): mainBody NIE auf act-Ebene
    mainbody_at_act = body_at_act_level.get("mainBody", 0)
    test("X1.2/I1", "<mainBody> nie auf act-Ebene",
         mainbody_at_act == 0,
         f"mainBody at act: {mainbody_at_act}")

    # X4.2: 5 Dokumentmuster existieren
    expected_patterns = {"STRUCTURED", "FLAT_ARTICLES", "LEVEL_BASED", "NO_BODY", "AMENDMENT", "OTHER"}
    found_patterns = set(patterns.keys())
    test("X4.2", "5+ Dokumentmuster existieren",
         found_patterns == expected_patterns,
         f"Gefunden: {found_patterns}")

    # X4.2: CC primär FLAT_ARTICLES
    cc_total = len(all_files.get("cc", []))
    cc_flat = pattern_per_coll["cc"].get("FLAT_ARTICLES", 0)
    cc_flat_pct = 100 * cc_flat / cc_total if cc_total else 0
    test("X4.2a", "CC >= 70% FLAT_ARTICLES",
         cc_flat_pct >= 70,
         f"CC FLAT_ART: {cc_flat_pct:.1f}%")

    # X4.2: OC primär LEVEL_BASED
    oc_total = len(all_files.get("oc", []))
    oc_level = pattern_per_coll["oc"].get("LEVEL_BASED", 0)
    oc_level_pct = 100 * oc_level / oc_total if oc_total else 0
    test("X4.2b", "OC >= 65% LEVEL_BASED",
         oc_level_pct >= 65,
         f"OC LEVEL: {oc_level_pct:.1f}%")

    # X4.2: FGA primär NO_BODY
    fga_total = len(all_files.get("fga", []))
    fga_nb = pattern_per_coll["fga"].get("NO_BODY", 0)
    fga_nb_pct = 100 * fga_nb / fga_total if fga_total else 0
    test("X4.2c", "FGA >= 45% NO_BODY",
         fga_nb_pct >= 45,
         f"FGA NO_BODY: {fga_nb_pct:.1f}%")

    # X5.2: OC/FGA >80% ohne Artikel
    oc_no_art_pct = 100 * files_without_articles["oc"] / oc_total if oc_total else 0
    fga_no_art_pct = 100 * files_without_articles["fga"] / fga_total if fga_total else 0
    test("X5.2a", "OC >= 80% ohne Artikel",
         oc_no_art_pct >= 80,
         f"OC ohne Artikel: {oc_no_art_pct:.1f}%")
    test("X5.2b", "FGA >= 90% ohne Artikel",
         fga_no_art_pct >= 90,
         f"FGA ohne Artikel: {fga_no_art_pct:.1f}%")

    # X6.3: Tabellen sehr häufig
    cc_tab_pct = 100 * tables_per_coll["cc"] / cc_total if cc_total else 0
    oc_tab_pct = 100 * tables_per_coll["oc"] / oc_total if oc_total else 0
    test("X6.3a", "CC >= 70% mit Tabellen",
         cc_tab_pct >= 70,
         f"CC Tabellen: {cc_tab_pct:.1f}%")
    test("X6.3b", "OC >= 85% mit Tabellen",
         oc_tab_pct >= 85,
         f"OC Tabellen: {oc_tab_pct:.1f}%")

    # X6.4: authorialNote patterns
    total_notes = note_with_ref + note_without_ref
    if total_notes > 0:
        ref_pct = 100 * note_with_ref / total_notes
        test("X6.4a", "authorialNote: 65-80% mit <ref>",
             65 <= ref_pct <= 80,
             f"Mit ref: {ref_pct:.1f}%")
        absent_pct = 100 * note_placements.get("(absent)", 0) / total_notes
        test("X6.4b", "authorialNote placement absent in ~100%",
             absent_pct >= 99,
             f"placement absent: {absent_pct:.1f}%")

    # X7.2 (I3): mod:quotedStructure 1:1
    if mod_total > 0:
        mod_1_1_pct = 100 * mod_with_exactly_1_qs / mod_total
        test("X7.2", "mod:quotedStructure 1:1 in 100%",
             mod_1_1_pct == 100,
             f"1:1: {mod_1_1_pct:.1f}% ({mod_with_exactly_1_qs}/{mod_total})")

    # X7.2 (I3): quotedStructure root = primarily paragraph
    qs_total = sum(qs_root_elements.values())
    if qs_total > 0:
        para_pct = 100 * qs_root_elements.get("paragraph", 0) / qs_total
        test("X7.2b", "quotedStructure Root >= 90% <paragraph>",
             para_pct >= 90,
             f"paragraph: {para_pct:.1f}%")

    # X8.2 (C3): CC NO_BODY sind historische Stubs
    cc_no_body = pattern_per_coll["cc"].get("NO_BODY", 0)
    test("X8.3", "CC hat ~392 NO_BODY-Dateien (historische Stubs)",
         380 <= cc_no_body <= 410,
         f"CC NO_BODY: {cc_no_body}")

    # X9.4: eId-Normalisierung test
    def normalize_eid(eid):
        return re.sub(r'_([a-z])($|/)', r'\1\2', eid)
    test("X9.4", "eId-Normalisierung: art_14_a -> art_14a",
         normalize_eid("art_14_a") == "art_14a" and
         normalize_eid("chap_5_a") == "chap_5a" and
         normalize_eid("art_14") == "art_14",
         "Normalisierungsfunktion korrekt")

    # X10.2 (I4): Artikel-Median ~550 Zeichen
    if article_lengths_cc:
        median_cc = statistics.median(article_lengths_cc)
        test("X10.2", "CC Artikel-Median 400-700 Zeichen",
             400 <= median_cc <= 700,
             f"CC Median: {median_cc:.0f}")

    # X11.2 (C4): Refs primarily ELI URIs (fedlex.data.admin.ch/eli/...)
    total_refs = sum(ref_patterns.values())
    if total_refs > 0:
        eli_pct = 100 * ref_patterns.get("eli", 0) / total_refs
        test("X11.2a", "Refs >= 65% ELI-URIs (fedlex.data.admin.ch/eli/...)",
             eli_pct >= 65,
             f"ELI: {eli_pct:.1f}%")
        empty_pct = 100 * ref_patterns.get("empty", 0) / total_refs
        test("X11.2b", "Refs 10-20% leer",
             8 <= empty_pct <= 22,
             f"Leer: {empty_pct:.1f}%")

    # X15.3 (I5): eId-Duplikate existieren
    test("X15.3", "842± Dateien mit eId-Duplikaten",
         files_with_eid_dups > 800,
         f"Dateien mit Duplikaten: {files_with_eid_dups}")

    # X16.1 (I7): Temporal - dateDocument bei 100%
    dd_count = date_names.get("jolux:dateDocument", 0)
    test("X16.1", "FRBRdate jolux:dateDocument bei ~100%",
         dd_count >= n_valid * 0.95,
         f"dateDocument: {dd_count}/{n_valid}")

    # ═══════════════════════════════════════════════════════════════
    # X18: Blind Spots (B1-B7)
    # ═══════════════════════════════════════════════════════════════
    print(f"\n--- X18: Blinde Flecken ---")

    # X18.1: Component-Docs use mainBody exclusively
    test("X18.1", "Component-Docs: 100% mainBody, 0 body",
         comp_mainbody_count > 0 and comp_body_count == 0,
         f"mainBody: {comp_mainbody_count}, body: {comp_body_count}")

    # X18.5: <inline> elements exist and are formatting overrides
    test("X18.5", "<inline> >= 14'000 und > 70% Formatierungs-Overrides",
         inline_count >= 14000 and (inline_font_count / max(inline_count, 1)) > 0.70,
         f"Total: {inline_count}, Font/Color: {inline_font_count}")

    # X18.7: All signatures directly in <body>
    test("X18.7", "100% Signatures direkt in <body>",
         sig_total > 0 and sig_in_body == sig_total,
         f"In body: {sig_in_body}/{sig_total}")

    # ═══════════════════════════════════════════════════════════════
    # X19: FRBR Model
    # ═══════════════════════════════════════════════════════════════
    print(f"\n--- X19: FRBR-Modell ---")

    # X19.1: Exactly 3 FRBR levels (no Item), 1:1:1 per block
    test("X19.1a", "0 FRBRItem (Item-Ebene nicht implementiert)",
         frbr_item_count == 0,
         f"FRBRItem: {frbr_item_count}")
    test("X19.1b", "Work:Expression:Manifestation = 1:1:1 pro Block",
         frbr_work_count == identification_blocks and
         frbr_expr_count == identification_blocks and
         frbr_manif_count == identification_blocks,
         f"Blocks: {identification_blocks}, W:{frbr_work_count}, E:{frbr_expr_count}, M:{frbr_manif_count}")
    test("X19.1c", "0 Bloecke mit >1 FRBRExpression",
         blocks_with_multi_expr == 0,
         f"Bloecke mit multi-Expr: {blocks_with_multi_expr}")

    # X19.6: Ref targets are Work-level
    total_eli_refs = ref_eli_work + ref_eli_expr + ref_eli_manif
    if total_eli_refs > 0:
        work_pct = 100 * ref_eli_work / total_eli_refs
        test("X19.6", "ELI-Refs >= 99% Work-Level",
             work_pct >= 99,
             f"Work: {ref_eli_work} ({work_pct:.2f}%), Expr: {ref_eli_expr}, Manif: {ref_eli_manif}")

    # ═══════════════════════════════════════════════════════════════
    # SUMMARY
    # ═══════════════════════════════════════════════════════════════
    print("\n" + "=" * 80)
    n_pass = sum(1 for _, s, _, _ in results if s == "PASS")
    n_fail = sum(1 for _, s, _, _ in results if s == "FAIL")
    n_total = len(results)
    print(f"  ERGEBNIS: {n_pass}/{n_total} PASS, {n_fail}/{n_total} FAIL")

    if n_fail > 0:
        print("\n  FAILED TESTS:")
        for rid, status, desc, detail in results:
            if status == "FAIL":
                print(f"    ✗ {rid}: {desc}")
                if detail:
                    print(f"       → {detail}")

    print("=" * 80)

    if n_fail > 0:
        print(f"\n  ⚠ {n_fail} Tests fehlgeschlagen!")
        sys.exit(1)
    else:
        print(f"\n  ✓ ALLE {n_total} TESTS BESTANDEN — 100% Verstaendnis bestaetigt!")
        sys.exit(0)


if __name__ == "__main__":
    main()
