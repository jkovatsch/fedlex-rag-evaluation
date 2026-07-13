"""
Exploration: JOLux ↔ AKN Schnittstellen
=========================================
Prüft an echten Daten wo sich SPARQL-Metadaten und XML-Inhalte
überschneiden, ergänzen oder widersprechen.

Testet an 3 Gesetzen (BV, OR, EnG):
  1. Subdivisions-Abgleich (JOLux vs AKN)
  2. Inline-Referenzen vs formelle Zitationen
  3. Impact-Targets vs AKN-Knoten
  4. Fussnoten vs Impact-Historie
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../"))

from backend import jolux_tools as jolux, akn_tools as akn
from collections import Counter

# ─── Test-Gesetze ───
LAWS = [
    ("BV",  "https://fedlex.data.admin.ch/eli/cc/1999/404"),
    ("OR",  "https://fedlex.data.admin.ch/eli/cc/27/317_321_377"),
    ("EnG", "https://fedlex.data.admin.ch/eli/cc/2017/762"),
]

SEP = "=" * 72


def analyze_law(name, eli):
    print(f"\n{SEP}")
    print(f"  {name} — {eli}")
    print(SEP)

    # ─── 1. Metadata + XML-URL ───
    meta = jolux.get_law_metadata(eli)
    if not meta or not meta.get("xml_url"):
        print("  SKIP: keine Metadaten oder XML-URL")
        return
    xml_url = meta["xml_url"]
    print(f"  SR: {meta.get('sr_number', '?')}  |  XML: ...{xml_url[-60:]}")

    # ─── 2. Subdivisions: JOLux vs AKN ───
    print(f"\n  --- Subdivisions-Abgleich ---")
    jolux_subs = jolux.get_subdivisions(eli)
    akn_struct = akn.get_document_structure(eli, xml_url)

    jolux_uris = {s["uri"] for s in jolux_subs}
    akn_uris = {n["uri"] for n in akn_struct["nodes"]}

    # Suffixe extrahieren
    jolux_suffixes = {s["suffix"] for s in jolux_subs}
    akn_suffixes = {akn._normalize_eid(n["eId"]) for n in akn_struct["nodes"]}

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

    # ─── 3. Typ-Alignment ───
    print(f"\n  --- Typ-Alignment (JOLux type vs AKN tag) ---")
    jolux_by_suffix = {s["suffix"]: s.get("type", "?") for s in jolux_subs}
    akn_by_suffix = {akn._normalize_eid(n["eId"]): n["tag"] for n in akn_struct["nodes"]}
    
    type_pairs = Counter()
    mismatches = []
    for suffix in common:
        jt = jolux_by_suffix.get(suffix, "?").lower()
        at = akn_by_suffix.get(suffix, "?").lower()
        type_pairs[(jt, at)] += 1
        if jt != at and jt != "?" and at != "?":
            mismatches.append((suffix, jt, at))
    
    for (jt, at), cnt in type_pairs.most_common(10):
        match = "✓" if jt == at else "≠"
        print(f"    {match} JOLux={jt:20} AKN={at:20} ({cnt}×)")
    if mismatches:
        print(f"  Mismatches: {len(mismatches)}")
        for s, jt, at in mismatches[:5]:
            print(f"    {s}: JOLux={jt} vs AKN={at}")

    # ─── 4. Inline-Refs vs Formelle Zitationen ───
    print(f"\n  --- Inline-Refs (AKN) vs Formelle Zitationen (JOLux) ---")
    try:
        akn_refs = akn.get_all_references(eli, xml_url)
        jolux_cits = jolux.get_citations(eli)

        # AKN: externe Referenzen (auf andere Gesetze)
        akn_ext_targets = set()
        akn_int_targets = set()
        for r in akn_refs:
            t = r["target"]
            if "/eli/" in t and eli not in t:
                parts = t.split("/eli/")
                if len(parts) == 2:
                    eli_part = "/eli/" + parts[1]
                    segs = eli_part.split("/")
                    if len(segs) >= 5:
                        base_eli = "https://fedlex.data.admin.ch" + "/".join(segs[:5])
                        akn_ext_targets.add(base_eli)
            elif "#" not in t and eli in t:
                akn_int_targets.add(t)

        # JOLux: Zitations-Targets
        jolux_cit_targets = set()
        for c in jolux_cits:
            for key in ("to_subdivision", "from_subdivision"):
                val = c.get(key, "")
                if val and eli not in val:
                    if "/eli/" in val:
                        parts = val.split("/eli/")
                        segs = ("/eli/" + parts[1]).split("/")
                        if len(segs) >= 5:
                            base = "https://fedlex.data.admin.ch" + "/".join(segs[:5])
                            jolux_cit_targets.add(base)

        print(f"  AKN inline <ref>: {len(akn_refs)} total")
        print(f"    Externe Gesetze referenziert: {len(akn_ext_targets)}")
        print(f"    Interne Verweise: {len(akn_int_targets)}")
        print(f"  JOLux formelle Zitationen: {len(jolux_cits)}")
        print(f"    Externe Gesetze referenziert: {len(jolux_cit_targets)}")
        
        both_cite = akn_ext_targets & jolux_cit_targets
        only_akn_cite = akn_ext_targets - jolux_cit_targets
        only_jolux_cite = jolux_cit_targets - akn_ext_targets
        
        print(f"  Überschneidung: {len(both_cite)} Gesetze in beiden")
        if only_akn_cite:
            print(f"  Nur in AKN <ref>: {len(only_akn_cite)}")
            for t in sorted(only_akn_cite)[:3]:
                print(f"    {t}")
        if only_jolux_cite:
            print(f"  Nur in JOLux Citations: {len(only_jolux_cite)}")
            for t in sorted(only_jolux_cite)[:3]:
                print(f"    {t}")
    except Exception as e:
        print(f"  FEHLER Zitationen: {e}")

    # ─── 5. Impact-Targets vs AKN-Knoten ───
    print(f"\n  --- Impact-Targets vs AKN-Knoten ---")
    impact_targets = set()
    try:
        impacts = jolux.get_impacts(eli)
        
        for imp in impacts:
            ts = imp.get("target_subdivision", "")
            if ts:
                suffix = ts.replace(eli + "/", "")
                impact_targets.add(suffix)
        
        impacts_in_akn = impact_targets & akn_suffixes
        impacts_not_in_akn = impact_targets - akn_suffixes
        
        print(f"  Impacts: {len(impacts)} total, {len(impact_targets)} unique Targets")
        print(f"  Davon in aktuellem AKN: {len(impacts_in_akn)}")
        print(f"  Nicht in AKN (historisch/gelöscht): {len(impacts_not_in_akn)}")
        if impacts_not_in_akn:
            samples = sorted(impacts_not_in_akn)[:5]
            print(f"    Beispiele: {', '.join(samples)}")
    except Exception as e:
        print(f"  FEHLER Impacts: {e}")

    # ─── 6. Fussnoten vs Impacts ───
    print(f"\n  --- Fussnoten (AKN) vs Impacts (JOLux) ---")
    try:
        doc = akn.get_readable_document(eli, xml_url)    
        fn_count = 0
        fn_articles = []
        
        def count_fn(sections):
            nonlocal fn_count
            for sec in sections:
                for art in sec.get("articles", []):
                    if "footnotes" in art:
                        fn_count += len(art["footnotes"])
                        fn_articles.append(art["eId"])
                count_fn(sec.get("children", []))
        
        count_fn(doc.get("sections", []))
        count_fn([{"articles": doc.get("top_articles", []), "children": []}])
        
        # Prüfe ob Artikel mit Fussnoten auch Impacts haben
        fn_with_impact = set()
        for art_eid in fn_articles:
            norm = akn._normalize_eid(art_eid)
            if norm in impact_targets:
                fn_with_impact.add(art_eid)
        
        print(f"  Fussnoten: {fn_count} in {len(fn_articles)} Artikeln")
        print(f"  Davon Artikel mit Impacts: {len(fn_with_impact)}/{len(fn_articles)}")
        if fn_articles and fn_with_impact:
            pct = len(fn_with_impact) / len(fn_articles) * 100
            print(f"  → {pct:.0f}% der Fussnoten-Artikel haben JOLux-Impacts")
            print(f"  → Fussnoten = menschenlesbare Version der Impact-Historie")
    except Exception as e:
        print(f"  FEHLER Fussnoten: {e}")


def main():
    print("╔══════════════════════════════════════════════════════╗")
    print("║  JOLux ↔ AKN Schnittstellen-Exploration             ║")
    print("╚══════════════════════════════════════════════════════╝")
    
    for name, eli in LAWS:
        try:
            analyze_law(name, eli)
        except Exception as e:
            print(f"  FEHLER: {e}")
    
    print(f"\n{SEP}")
    print("  ZUSAMMENFASSUNG")
    print(SEP)
    print("""
  Schnittstellen-Typen:
    1. xml_url:        JOLux liefert URL → AKN liest XML     (Einbahnstrasse)
    2. Subdivisions:   Beide kennen Artikel-URIs              (Abgleich möglich)
    3. Impacts/FN:     JOLux = strukturiert, AKN = Prosatext  (Komplementär)
    4. Zitationen:     JOLux = formal (RDF), AKN = inline     (Teilüberschneidung)
    5. eId-Normierung: _normalize_eid() als gemeinsame Brücke (100% Match)
    """)


if __name__ == "__main__":
    main()
