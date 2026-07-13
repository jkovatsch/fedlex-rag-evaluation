#!/usr/bin/env python3
"""
Blinde Flecken schliessen — Restanalyse
========================================
Deckt alle verbleibenden ungeprüften Aspekte ab:
  B1: Component-interne Tiefenstruktur (5'195 component/docs)
  B2: Ref-Zielauflösung (verweisen ELI-URIs auf Dokumente im Dataset?)
  B3: Text-Qualität / Encoding (Unicode-Anomalien, gemischte Sprachen)
  B4: SVG/MathML/SKOS-Inhalt in <foreign> (semantisch relevant?)
  B5: <inline name="..."> Profil (14'142 generische Inlines)
  B6: Subdivision-Kindanalyse (659 subdivisions)
  B7: Signature-Kontext (1'289 signatures in body)
"""
import os
import re
import sys
from pathlib import Path
from collections import Counter, defaultdict
from lxml import etree

BASE = Path(__file__).resolve().parent.parent.parent.parent
DATA = BASE / "data" / "xml"
NS = "http://docs.oasis-open.org/legaldocml/ns/akn/3.0"
NSP = f"{{{NS}}}"


def strip_ns(tag):
    return tag.split("}")[1] if "}" in tag else tag


def plain_text(elem):
    """Extract plain text from element, skipping authorialNote."""
    parts = []
    if elem.text:
        parts.append(elem.text)
    for child in elem:
        tag = strip_ns(child.tag) if isinstance(child.tag, str) else ""
        if tag == "authorialNote":
            if child.tail:
                parts.append(child.tail)
            continue
        parts.append(plain_text(child))
        if child.tail:
            parts.append(child.tail)
    return "".join(parts)


def main():
    print("=" * 80)
    print("  BLINDE FLECKEN — Restanalyse")
    print("=" * 80)

    # Collect files
    files = []
    file_basenames = {}  # basename -> full path (for ref resolution)
    for col in ["cc", "oc", "fga"]:
        d = DATA / col
        if not d.exists():
            continue
        for root_dir, _, fnames in os.walk(d):
            for fn in fnames:
                if fn.endswith(".xml"):
                    fp = Path(root_dir) / fn
                    files.append((col, fp))
                    file_basenames[fn] = fp

    total = len(files)
    print(f"\n  {total} Dateien\n")

    # === B1: Component-interne Tiefenstruktur ===
    comp_doc_count = 0
    comp_doc_has_body = 0
    comp_doc_has_mainbody = 0
    comp_doc_text_lengths = []
    comp_doc_element_counts = []
    comp_doc_patterns = Counter()  # structural pattern
    comp_doc_hierarchy = Counter()  # hierarchy elements in component docs
    comp_per_file = Counter()  # how many components per file

    # === B2: Ref-Zielauflösung ===
    ref_eli_urls = Counter()  # ELI URI -> count
    ref_eli_cc = set()
    ref_eli_oc = set()
    ref_eli_fga = set()

    # Build index of ELI URIs in dataset from FRBRuri
    file_eli_uris = set()

    # === B3: Text-Qualität ===
    encoding_issues = 0
    non_ascii_chars = Counter()
    french_italian_in_body = 0  # files with FR/IT text in body
    fr_it_patterns = Counter()

    # === B4: SVG/MathML/SKOS ===
    foreign_content = defaultdict(list)  # ns -> [(file, elem_count, text_preview)]
    foreign_files = set()

    # === B5: <inline name="..."> Profil ===
    inline_names = Counter()
    inline_contexts = Counter()  # parent tag

    # === B6: Subdivision children ===
    subdiv_children = Counter()
    subdiv_depths = Counter()
    subdiv_text_lens = []

    # === B7: Signature context ===
    sig_parents = Counter()
    sig_text_lens = []

    print("  Analysiere...", end="", flush=True)

    for fi, (col, fpath) in enumerate(files):
        if fi % 2000 == 0 and fi > 0:
            print(f" {fi}...", end="", flush=True)

        try:
            tree = etree.parse(str(fpath))
        except Exception:
            continue

        root = tree.getroot()

        # B2: Collect FRBRuri values for resolution check
        for uri_elem in root.iter(NSP + "FRBRuri"):
            val = uri_elem.get("value", "")
            if val:
                file_eli_uris.add(val)

        # B1: Components
        for component in root.iter(NSP + "component"):
            for doc_elem in component:
                if strip_ns(doc_elem.tag) == "doc":
                    comp_doc_count += 1
                    has_body = doc_elem.find(f".//{NSP}body") is not None
                    has_mainbody = doc_elem.find(f".//{NSP}mainBody") is not None
                    comp_doc_has_body += int(has_body)
                    comp_doc_has_mainbody += int(has_mainbody)

                    # Text length
                    text = plain_text(doc_elem)
                    comp_doc_text_lengths.append(len(text))

                    # Element count
                    n_elem = sum(1 for _ in doc_elem.iter())
                    comp_doc_element_counts.append(n_elem)

                    # Hierarchy in component docs
                    for child in doc_elem.iter():
                        ct = strip_ns(child.tag)
                        if ct in ("article", "paragraph", "level", "section",
                                  "chapter", "title", "part", "subdivision"):
                            comp_doc_hierarchy[ct] += 1

                    # Pattern
                    if has_mainbody:
                        mb = doc_elem.find(f".//{NSP}mainBody")
                        first_children = [strip_ns(c.tag) for c in mb][:3]
                        comp_doc_patterns[",".join(first_children)] += 1
                    elif has_body:
                        comp_doc_patterns["body"] += 1
                    else:
                        comp_doc_patterns["no-body"] += 1

            # Count per file
        n_comps = len(list(root.iter(NSP + "component")))
        if n_comps > 0:
            comp_per_file[n_comps] += 1

        # B2: Ref ELI URIs
        for ref in root.iter(NSP + "ref"):
            href = ref.get("href", "")
            if "fedlex.data.admin.ch/eli/" in href:
                ref_eli_urls[href] += 1
                # Determine target collection
                if "/eli/cc/" in href:
                    ref_eli_cc.add(href)
                elif "/eli/oc/" in href:
                    ref_eli_oc.add(href)
                elif "/eli/fga/" in href:
                    ref_eli_fga.add(href)

        # B3: Encoding / text quality
        for elem in root.iter():
            if elem.text:
                for ch in elem.text:
                    cp = ord(ch)
                    if cp > 127 and cp < 256:
                        non_ascii_chars[ch] += 1
                    # Replacement character
                    if ch == '\ufffd':
                        encoding_issues += 1

        # B3: Check for FR/IT patterns in body text
        body = root.find(f".//{NSP}body")
        if body is None:
            body = root.find(f".//{NSP}mainBody")
        if body is not None:
            body_text = plain_text(body)[:2000]  # sample first 2000 chars
            # French patterns
            if re.search(r'\b(les?|des?|une?|dans|pour|avec|est|sont|cette|cette)\b', body_text.lower()):
                fr_hits = len(re.findall(r'\b(les?|des?|une?|dans|pour|avec|est|sont|cette)\b', body_text.lower()))
                de_hits = len(re.findall(r'\b(der|die|das|und|oder|ist|sind|wird|dem|den|ein|eine)\b', body_text.lower()))
                if fr_hits > 5 and fr_hits > de_hits * 0.3:
                    french_italian_in_body += 1
                    fr_it_patterns[col] += 1

        # B4: Foreign content
        for foreign in root.iter(NSP + "foreign"):
            for child in foreign:
                if "}" in child.tag:
                    child_ns = child.tag.split("}")[0].lstrip("{")
                    child_tag = child.tag.split("}")[1]
                    text_preview = plain_text(child)[:100]
                    foreign_content[child_ns].append(
                        (str(fpath.name)[:50], child_tag, text_preview)
                    )
                    foreign_files.add(str(fpath))

        # B5: Generic <inline>
        for inline in root.iter(NSP + "inline"):
            name = inline.get("name", "(missing)")
            inline_names[name] += 1
            parent = inline.getparent()
            if parent is not None:
                inline_contexts[strip_ns(parent.tag)] += 1

        # B6: Subdivision
        for subdiv in root.iter(NSP + "subdivision"):
            for child in subdiv:
                subdiv_children[strip_ns(child.tag)] += 1
            # Nesting depth
            depth = 0
            p = subdiv.getparent()
            while p is not None:
                if strip_ns(p.tag) == "subdivision":
                    depth += 1
                p = p.getparent()
            subdiv_depths[depth] += 1
            subdiv_text_lens.append(len(plain_text(subdiv)))

        # B7: Signature
        for sig in root.iter(NSP + "signature"):
            parent = sig.getparent()
            if parent is not None:
                sig_parents[strip_ns(parent.tag)] += 1
            sig_text_lens.append(len(plain_text(sig)))

    print(" fertig.\n")

    # === RESULTS ===

    print("=" * 80)
    print("  B1: COMPONENT-INTERNE TIEFENSTRUKTUR")
    print("=" * 80)

    print(f"\n  Component-Docs total: {comp_doc_count}")
    print(f"  Mit body: {comp_doc_has_body}")
    print(f"  Mit mainBody: {comp_doc_has_mainbody}")
    print(f"  Ohne body/mainBody: {comp_doc_count - comp_doc_has_body - comp_doc_has_mainbody}")

    if comp_doc_text_lengths:
        sorted_lens = sorted(comp_doc_text_lengths)
        median = sorted_lens[len(sorted_lens) // 2]
        print(f"\n  Textlaenge:")
        print(f"    Min: {min(sorted_lens)}")
        print(f"    Median: {median}")
        print(f"    Mean: {sum(sorted_lens) // len(sorted_lens)}")
        print(f"    Max: {max(sorted_lens)}")
        print(f"    < 100 chars: {sum(1 for l in sorted_lens if l < 100)}")
        print(f"    > 10'000 chars: {sum(1 for l in sorted_lens if l > 10000)}")

    if comp_doc_element_counts:
        sorted_ec = sorted(comp_doc_element_counts)
        print(f"\n  Elemente pro Component-Doc:")
        print(f"    Min: {min(sorted_ec)}")
        print(f"    Median: {sorted_ec[len(sorted_ec) // 2]}")
        print(f"    Max: {max(sorted_ec)}")

    print(f"\n  Hierarchie in Component-Docs:")
    for elem, cnt in comp_doc_hierarchy.most_common():
        print(f"    <{elem}>: {cnt}")

    print(f"\n  mainBody-Patterns in Component-Docs:")
    for pat, cnt in comp_doc_patterns.most_common(10):
        print(f"    [{pat}]: {cnt}")

    print(f"\n  Components pro Datei:")
    for n, cnt in sorted(comp_per_file.items()):
        print(f"    {n}: {cnt} Dateien")

    print("\n" + "=" * 80)
    print("  B2: REF-ZIELAUFLOESUNG")
    print("=" * 80)

    unique_eli = len(ref_eli_urls)
    print(f"\n  Unique ELI-URIs in <ref>: {unique_eli}")
    print(f"    -> CC-Ziele: {len(ref_eli_cc)}")
    print(f"    -> OC-Ziele: {len(ref_eli_oc)}")
    print(f"    -> FGA-Ziele: {len(ref_eli_fga)}")

    # Check resolution
    resolved = 0
    unresolved = 0
    unresolved_samples = []
    for uri in ref_eli_urls:
        # Normalize: remove trailing slash, language suffix
        if uri in file_eli_uris:
            resolved += 1
        else:
            # Try partial match
            found = False
            for file_uri in file_eli_uris:
                if uri.startswith(file_uri) or file_uri.startswith(uri):
                    found = True
                    break
            if found:
                resolved += 1
            else:
                unresolved += 1
                if len(unresolved_samples) < 10:
                    unresolved_samples.append(uri)

    print(f"\n  Aufloesbar im Dataset: {resolved} ({100*resolved/max(unique_eli,1):.1f}%)")
    print(f"  Nicht aufloesbar: {unresolved} ({100*unresolved/max(unique_eli,1):.1f}%)")
    if unresolved_samples:
        print(f"  Beispiele nicht aufloesbar:")
        for s in unresolved_samples[:5]:
            print(f"    {s}")

    print(f"\n  FRBRuri-Werte im Dataset: {len(file_eli_uris)}")

    print("\n" + "=" * 80)
    print("  B3: TEXT-QUALITAET / ENCODING")
    print("=" * 80)

    print(f"\n  Unicode-Replacement-Zeichen (U+FFFD): {encoding_issues}")

    if non_ascii_chars:
        print(f"\n  Haeufigste Non-ASCII Latin1 Zeichen (top 20):")
        for ch, cnt in non_ascii_chars.most_common(20):
            print(f"    U+{ord(ch):04X} ({ch!r}): {cnt:,}")

    print(f"\n  Dateien mit signifikantem FR/IT-Text im Body: {french_italian_in_body}")
    if fr_it_patterns:
        for col, cnt in fr_it_patterns.most_common():
            print(f"    {col}: {cnt}")

    print("\n" + "=" * 80)
    print("  B4: FOREIGN-INHALTE (SVG/MathML/SKOS)")
    print("=" * 80)

    print(f"\n  Dateien mit <foreign>: {len(foreign_files)}")
    for ns, entries in sorted(foreign_content.items(), key=lambda x: -len(x[1])):
        print(f"\n  Namespace: {ns}")
        print(f"    Elemente: {len(entries)}")
        # Show 3 samples
        for fname, tag, preview in entries[:3]:
            preview_clean = preview.strip().replace("\n", " ")[:80]
            print(f"    Beispiel: <{tag}> in {fname}")
            if preview_clean:
                print(f"              \"{preview_clean}\"")

    print("\n" + "=" * 80)
    print("  B5: GENERIC <inline name='...'> PROFIL")
    print("=" * 80)

    print(f"\n  Total: {sum(inline_names.values()):,}")
    print(f"  name-Werte:")
    for name, cnt in inline_names.most_common():
        print(f"    {name!r}: {cnt:,}")
    print(f"\n  Parent-Kontext:")
    for parent, cnt in inline_contexts.most_common(10):
        print(f"    <{parent}>: {cnt:,}")

    print("\n" + "=" * 80)
    print("  B6: SUBDIVISION-ANALYSE")
    print("=" * 80)

    print(f"\n  Total: {sum(subdiv_depths.values())}")
    print(f"  Verschachtelungstiefe:")
    for depth, cnt in sorted(subdiv_depths.items()):
        print(f"    Tiefe {depth}: {cnt}")
    print(f"  Kinder:")
    for child, cnt in subdiv_children.most_common():
        print(f"    <{child}>: {cnt}")
    if subdiv_text_lens:
        sorted_stl = sorted(subdiv_text_lens)
        print(f"  Textlaenge: Median={sorted_stl[len(sorted_stl)//2]}, Max={max(sorted_stl)}")

    print("\n" + "=" * 80)
    print("  B7: SIGNATURE-KONTEXT")
    print("=" * 80)

    print(f"\n  Total: {sum(sig_parents.values())}")
    print(f"  Parent-Element:")
    for parent, cnt in sig_parents.most_common():
        print(f"    <{parent}>: {cnt}")
    if sig_text_lens:
        sorted_stl = sorted(sig_text_lens)
        print(f"  Textlaenge: Median={sorted_stl[len(sorted_stl)//2]}, Max={max(sorted_stl)}")

    print()


if __name__ == "__main__":
    main()
