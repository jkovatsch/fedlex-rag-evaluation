"""Cross-reference FRBR-ER ontology (frbrer.xml) against Fedlex AKN empirical data.

Questions to answer:
  Q1: How does Fedlex map FRBR Work/Expression/Manifestation/Item?
  Q2: Why do 17.1% of files have multiple FRBRExpressions?
  Q3: What is the relationship between FRBRuri patterns and FRBR levels?
  Q4: How do the FRBR relationships (revision, translation, part) appear?
  Q5: Why are 79.9% of ref ELI targets not resolvable in our dataset?
"""
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
import re

BASE = Path(__file__).resolve().parent.parent.parent.parent
COLLECTIONS = {
    "cc": BASE / "data" / "xml" / "cc",
    "oc": BASE / "data" / "xml" / "oc",
    "fga": BASE / "data" / "xml" / "fga",
}
NS = "{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}"


def strip_ns(tag):
    return tag.split("}")[-1] if "}" in tag else tag


def main():
    print("=" * 90)
    print("  FRBR-ER × FEDLEX AKN — Cross-Reference")
    print("=" * 90)

    # Counters
    n_files = 0
    n_frbr_work = 0
    n_frbr_expr = 0
    n_frbr_manif = 0
    n_frbr_item = 0

    work_uris = set()
    expr_uris = set()
    manif_uris = set()

    # FRBRuri on Work/Expression/Manifestation
    work_uri_patterns = Counter()
    expr_uri_patterns = Counter()
    manif_uri_patterns = Counter()

    # FRBRdate names at each level
    work_date_names = Counter()
    expr_date_names = Counter()
    manif_date_names = Counter()

    # FRBRauthor at each level
    work_authors = Counter()
    expr_authors = Counter()

    # FRBRlanguage
    expr_languages = Counter()

    # Multiple FRBRExpression analysis
    multi_expr_files = 0
    multi_expr_counts = Counter()
    multi_expr_uri_examples = []

    # Components and their FRBR
    comp_has_frbr = 0
    comp_no_frbr = 0

    # Ref target FRBR level analysis
    ref_targets_work = 0
    ref_targets_expr = 0
    ref_targets_manif = 0
    ref_targets_other = 0

    # FRBRdate values at Expression level
    expr_date_values = []

    # FRBRcountry
    work_countries = Counter()

    # All FRBR sub-elements
    all_frbr_elements = Counter()

    for coll, path in COLLECTIONS.items():
        for fpath in sorted(path.glob("*.xml")):
            n_files += 1
            if n_files % 3000 == 0:
                print(f"  {n_files}...")

            tree = ET.parse(str(fpath))
            root = tree.getroot()

            # Find all identification blocks
            for ident in root.iter(NS + "identification"):
                # Count FRBR blocks
                works = list(ident.findall(NS + "FRBRWork"))
                exprs = list(ident.findall(NS + "FRBRExpression"))
                manifs = list(ident.findall(NS + "FRBRManifestation"))
                items = list(ident.findall(NS + "FRBRItem"))

                n_frbr_work += len(works)
                n_frbr_expr += len(exprs)
                n_frbr_manif += len(manifs)
                n_frbr_item += len(items)

                # Check parent: is this in act/meta or in component/doc/meta?
                # (We check via parent traversal if needed)

                # Collect all sub-elements
                for elem in ident.iter():
                    tag = strip_ns(elem.tag)
                    all_frbr_elements[tag] += 1

                # Work-level analysis
                for w in works:
                    uri_el = w.find(NS + "FRBRuri")
                    if uri_el is not None:
                        uri = uri_el.get("value", "")
                        work_uris.add(uri)
                        # Pattern: /eli/{coll}/{year}/{number}
                        m = re.match(r"https?://fedlex\.data\.admin\.ch(/eli/\w+/)", uri)
                        if m:
                            work_uri_patterns[m.group(1)] += 1
                        else:
                            work_uri_patterns["(other)"] += 1

                    for d in w.findall(NS + "FRBRdate"):
                        work_date_names[d.get("name", "")] += 1

                    for a in w.findall(NS + "FRBRauthor"):
                        href = a.get("href", "")
                        work_authors[href.split("/")[-1] if "/" in href else href] += 1

                    for c in w.findall(NS + "FRBRcountry"):
                        work_countries[c.get("value", "")] += 1

                # Expression-level analysis
                for e in exprs:
                    uri_el = e.find(NS + "FRBRuri")
                    if uri_el is not None:
                        uri = uri_el.get("value", "")
                        expr_uris.add(uri)

                    lang_el = e.find(NS + "FRBRlanguage")
                    if lang_el is not None:
                        expr_languages[lang_el.get("language", "")] += 1

                    for d in e.findall(NS + "FRBRdate"):
                        expr_date_names[d.get("name", "")] += 1
                        expr_date_values.append(d.get("date", ""))

                    for a in e.findall(NS + "FRBRauthor"):
                        href = a.get("href", "")
                        expr_authors[href.split("/")[-1] if "/" in href else href] += 1

                # Manifestation-level analysis
                for m in manifs:
                    uri_el = m.find(NS + "FRBRuri")
                    if uri_el is not None:
                        uri = uri_el.get("value", "")
                        manif_uris.add(uri)

                # Multi-expression analysis (only for act-level identification)
                if len(exprs) > 1:
                    multi_expr_files += 1
                    multi_expr_counts[len(exprs)] += 1
                    if len(multi_expr_uri_examples) < 5:
                        uris = []
                        for e in exprs[:4]:
                            u = e.find(NS + "FRBRuri")
                            if u is not None:
                                uris.append(u.get("value", ""))
                        multi_expr_uri_examples.append((str(fpath.name)[:60], len(exprs), uris))

            # Component FRBR check
            for comp in root.iter(NS + "component"):
                for doc in comp:
                    if strip_ns(doc.tag) == "doc":
                        has_ident = doc.find(f".//{NS}identification") is not None
                        if has_ident:
                            comp_has_frbr += 1
                        else:
                            comp_no_frbr += 1

            # Ref target FRBR level analysis
            for ref in root.iter(NS + "ref"):
                href = ref.get("href", "")
                if not href or not "fedlex.data.admin.ch/eli/" in href:
                    continue
                # Work-level: /eli/{coll}/{year}/{number} (no language, no date)
                # Expression-level: .../de/... or .../20210101/...
                parts = href.split("/eli/")[-1].rstrip("/").split("/")
                if len(parts) <= 3:
                    ref_targets_work += 1
                elif len(parts) == 4 and len(parts[-1]) >= 8 and parts[-1][:4].isdigit():
                    ref_targets_work += 1  # year/number with date
                elif any(p in ("de", "fr", "it", "rm", "en") for p in parts):
                    ref_targets_expr += 1
                elif any(p in ("xml", "pdf", "html", "doc") for p in parts):
                    ref_targets_manif += 1
                else:
                    ref_targets_work += 1

    # ──────────── RESULTS ────────────
    print(f"\n  Total files: {n_files}")
    print(f"\n{'=' * 90}")
    print("  Q1: FRBR IMPLEMENTATION IN FEDLEX AKN")
    print(f"{'=' * 90}")

    print(f"\n  FRBR Block Counts:")
    print(f"    FRBRWork:          {n_frbr_work}")
    print(f"    FRBRExpression:    {n_frbr_expr}")
    print(f"    FRBRManifestation: {n_frbr_manif}")
    print(f"    FRBRItem:          {n_frbr_item}")

    print(f"\n  Unique URIs:")
    print(f"    Work URIs:         {len(work_uris)}")
    print(f"    Expression URIs:   {len(expr_uris)}")
    print(f"    Manifestation URIs:{len(manif_uris)}")

    print(f"\n  Work URI patterns (prefix):")
    for p, c in work_uri_patterns.most_common():
        print(f"    {p}: {c}")

    print(f"\n  Work FRBRdate names:")
    for n, c in work_date_names.most_common():
        print(f"    {n}: {c}")

    print(f"\n  Work FRBRcountry:")
    for v, c in work_countries.most_common():
        print(f"    {v}: {c}")

    print(f"\n  Work FRBRauthor (top 10):")
    for a, c in work_authors.most_common(10):
        print(f"    {a}: {c}")

    print(f"\n  Expression FRBRdate names:")
    for n, c in expr_date_names.most_common():
        print(f"    {n}: {c}")

    print(f"\n  Expression FRBRlanguage:")
    for l, c in expr_languages.most_common():
        print(f"    {l}: {c}")

    print(f"\n  Expression FRBRauthor (top 10):")
    for a, c in expr_authors.most_common(10):
        print(f"    {a}: {c}")

    # ──── Q2 ────
    print(f"\n{'=' * 90}")
    print("  Q2: MULTIPLE FRBRExpressions PER identification BLOCK")
    print(f"{'=' * 90}")

    print(f"\n  Files with > 1 FRBRExpression: {multi_expr_files}")
    print(f"  Distribution:")
    for n, c in sorted(multi_expr_counts.items()):
        print(f"    {n} expressions: {c} files")

    print(f"\n  Examples (first 5):")
    for fname, count, uris in multi_expr_uri_examples:
        print(f"\n    {fname} ({count} expressions):")
        for u in uris:
            print(f"      {u}")

    # ──── Q3 ────
    print(f"\n{'=' * 90}")
    print("  Q3: FRBR URI STRUCTURE — Work vs Expression vs Manifestation")
    print(f"{'=' * 90}")

    # Show example URIs for each level
    print(f"\n  Work URI examples (first 5):")
    for u in sorted(work_uris)[:5]:
        print(f"    {u}")
    print(f"\n  Expression URI examples (first 5):")
    for u in sorted(expr_uris)[:5]:
        print(f"    {u}")
    print(f"\n  Manifestation URI examples (first 5):")
    for u in sorted(manif_uris)[:5]:
        print(f"    {u}")

    # ──── Q4 ────
    print(f"\n{'=' * 90}")
    print("  Q4: FRBR RELATIONSHIPS IN AKN (via FRBR elements)")
    print(f"{'=' * 90}")
    print(f"\n  All FRBR sub-elements used:")
    for tag, c in all_frbr_elements.most_common():
        print(f"    {tag:30s} {c:>10,}")

    # ──── Q5 ────
    print(f"\n{'=' * 90}")
    print("  Q5: REF TARGET FRBR LEVELS")
    print(f"{'=' * 90}")
    total_eli = ref_targets_work + ref_targets_expr + ref_targets_manif + ref_targets_other
    print(f"\n  ELI refs total: {total_eli}")
    print(f"    Work-level targets:          {ref_targets_work} ({100*ref_targets_work/max(total_eli,1):.1f}%)")
    print(f"    Expression-level targets:    {ref_targets_expr} ({100*ref_targets_expr/max(total_eli,1):.1f}%)")
    print(f"    Manifestation-level targets: {ref_targets_manif} ({100*ref_targets_manif/max(total_eli,1):.1f}%)")
    print(f"    Other:                       {ref_targets_other}")

    # ──── Component FRBR ────
    print(f"\n{'=' * 90}")
    print("  COMPONENT <doc> FRBR PRESENCE")
    print(f"{'=' * 90}")
    print(f"    With identification: {comp_has_frbr}")
    print(f"    Without:             {comp_no_frbr}")

    # ──── Expression date analysis ────
    print(f"\n{'=' * 90}")
    print("  EXPRESSION DATE RANGE")
    print(f"{'=' * 90}")
    valid_dates = [d for d in expr_date_values if d and len(d) >= 4]
    if valid_dates:
        years = [d[:4] for d in valid_dates]
        year_counts = Counter(years)
        print(f"    Total dates: {len(valid_dates)}")
        print(f"    Min: {min(valid_dates)}")
        print(f"    Max: {max(valid_dates)}")
        print(f"    Year distribution (top 15):")
        for y, c in year_counts.most_common(15):
            print(f"      {y}: {c}")


if __name__ == "__main__":
    main()
