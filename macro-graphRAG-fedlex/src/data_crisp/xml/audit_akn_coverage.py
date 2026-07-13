"""
AKN Audit – Prüft die Abdeckung von akn_tools.py
==================================================
Vergleicht die AKN 3.0 Tags/Attribute die in echten Fedlex-XMLs vorkommen
mit dem, was akn_tools.py tatsächlich verarbeitet.

Zusätzlich: Sampling von echten Gesetzen um die reale Tag-Verteilung zu sehen
und Lücken in der Abdeckung zu identifizieren.

Aufruf:
    python src/data_crisp/xml/audit_akn_coverage.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import requests
import xml.etree.ElementTree as ET
from collections import Counter
from io import BytesIO
from backend.jolux_tools import get_law_metadata

NS_URI = "http://docs.oasis-open.org/legaldocml/ns/akn/3.0"
NS_PREFIX = f"{{{NS_URI}}}"

# Beispiel-Gesetze zum Samplen (verschiedene Typen/Grössen)
SAMPLE_LAWS = [
    ("EnG (mittelgross, 77 Art.)",     "https://fedlex.data.admin.ch/eli/cc/2017/762"),
    ("ZGB (gross, 977 Art.)",          "https://fedlex.data.admin.ch/eli/cc/24/233_245_233"),
    ("OR (sehr gross, 1186 Art.)",     "https://fedlex.data.admin.ch/eli/cc/27/317_321_377"),
    ("BV (Bundesverfassung)",          "https://fedlex.data.admin.ch/eli/cc/1999/404"),
]


# ──────────────────────────────────────────────
# AKN 3.0 Tags – beobachtet in Fedlex-XMLs
# (kategorisiert nach Funktion)
# ──────────────────────────────────────────────

AKN_TAGS_STRUCTURE = {
    "akomaNtoso",   # Root-Element
    "act",          # Ganzes Gesetz
    "body",         # Haupt-Inhalt
    "preamble",     # Ingress / Einleitung
    "preface",      # Titelseite (docTitle, docNumber)
    "components",   # Zusätzliche Komponenten (Anhänge)
    "component",    # Einzelne Komponente
    "doc",          # Eingebettetes Dokument
    "mainBody",     # Haupt-Inhalt in doc
}

AKN_TAGS_HIERARCHY = {
    "book",         # Buch
    "part",         # Teil
    "title",        # Titel (Gliederungsebene)
    "chapter",      # Kapitel
    "section",      # Abschnitt
    "level",        # Generische Gliederungsebene
    "subdivision",  # Unterabteilung (z.B. BV Art. 196 Übergangsbestimmungen)
    "proviso",      # Schlussbestimmungen / Final provisions
    "transitional", # Übergangsbestimmungen einer Änderung
}

AKN_TAGS_CONTENT = {
    "article",      # Artikel
    "paragraph",    # Absatz
    "item",         # Aufzählungspunkt
    "point",        # Punkt
    "list",         # Liste
    "alinea",       # Alinea
    "blockList",    # Block-Aufzählung
    "listIntroduction",  # Einleitung einer Aufzählung
    "content",      # Inhaltswrapper
    "p",            # Textabsatz
    "container",    # Generischer Container
    "block",        # Generischer Block
}

AKN_TAGS_HEADING = {
    "num",          # Nummerierung (Art. 1, Abs. 1, etc.)
    "heading",      # Überschrift
    "docTitle",     # Dokumenttitel
    "docNumber",    # Dokumentnummer (SR-Nummer)
}

AKN_TAGS_FORMATTING = {
    "b",            # Fett
    "i",            # Kursiv
    "sub",          # Tiefgestellt
    "sup",          # Hochgestellt (Fussnoten-Marker, bis/ter)
    "inline",       # Inline-Element mit Attributen
    "span",         # Generisches HTML-Inline
    "br",           # Zeilenumbruch (HTMLmarker)
    "placeholder",  # Layout-Platzhalter (Fedlex-spezifisch)
}

AKN_TAGS_REFERENCES = {
    "ref",          # Inline-Referenz (href)
    "authorialNote",  # Fussnote
}

AKN_TAGS_TABLE = {
    "table",        # HTML-Tabelle (HTMLblock)
    "tr",           # Tabellenzeile
    "td",           # Tabellenzelle
}

AKN_TAGS_FRBR = {
    "meta",              # Metadaten-Container
    "identification",    # FRBR-Identifikation
    "references",        # TLC-Referenzen-Container
    "FRBRWork",          # Work-Ebene
    "FRBRExpression",    # Expression-Ebene
    "FRBRManifestation", # Manifestation-Ebene
    "FRBRthis",          # Dieses Dokument
    "FRBRuri",           # URI des Dokuments
    "FRBRdate",          # Datum
    "FRBRauthor",        # Autor
    "FRBRname",          # Name
    "FRBRcountry",       # Land
    "FRBRnumber",        # Nummer
    "FRBRauthoritative", # Autoritative Manifestation
    "FRBRlanguage",      # Sprache
    "FRBRformat",        # Format
}

AKN_TAGS_TLC = {
    "TLCRole",           # Top Level Class: Rolle
    "TLCReference",      # Top Level Class: Referenz
    "TLCOrganization",   # Top Level Class: Organisation
}

ALL_KNOWN_TAGS = (
    AKN_TAGS_STRUCTURE | AKN_TAGS_HIERARCHY | AKN_TAGS_CONTENT |
    AKN_TAGS_HEADING | AKN_TAGS_FORMATTING | AKN_TAGS_REFERENCES |
    AKN_TAGS_TABLE | AKN_TAGS_FRBR | AKN_TAGS_TLC
)


# ──────────────────────────────────────────────
# AKN 3.0 Attribute – beobachtet in Fedlex-XMLs
# ──────────────────────────────────────────────

AKN_ATTRIBUTES = {
    "eId",              # Element-ID (Hauptidentifikator)
    "href",             # Link-Ziel (ref, FRBRauthor, TLC*)
    "name",             # Name-Attribut (act, doc, inline, FRBRdate, etc.)
    "value",            # Wert (FRBRthis, FRBRuri, FRBRcountry, etc.)
    "date",             # Datum (FRBRdate)
    "language",         # Sprache (FRBRlanguage)
    "shortForm",        # Kurzform (FRBRname)
    "showAs",           # Anzeigename (TLC*)
    "{http://www.w3.org/XML/1998/namespace}lang",  # xml:lang
    "source",           # Quelle
    "marker",           # Fussnoten-Marker
    "placement",        # Fussnoten-Platzierung
    "class",            # CSS-Klasse
}


# ──────────────────────────────────────────────
# Was akn_tools.py abdeckt
# ──────────────────────────────────────────────

# Tags die akn_tools.py explizit verarbeitet
COVERED_TAGS = {
    # _HEADING_TAGS – in get_readable_document für Gliederung
    "chapter", "section", "part", "book", "title",
    "subdivision", "proviso", "transitional",
    # _CONTENT_TAGS – in get_readable_document für Artikelinhalte
    "article", "paragraph", "item", "point", "list", "alinea",
    # _parse_tree iteriert über ALLE Tags mit eId → implizit verarbeitet
    "act", "body", "preamble", "preface", "level",
    # get_readable_document: heading/num Extraktion
    "num", "heading",
    # _fetch_xml: Root-Element
    "akomaNtoso",
    # get_all_references: ref-Extraktion
    "ref",
    # _collect_notes / _strip_notes: Fussnoten
    "authorialNote",
    # _rich_text: Inline-Formatierung wird als HTML erhalten
    "b", "i", "sub", "sup",
}

# Tags die _parse_tree implizit via eId-Iteration erfasst (aber nicht speziell behandelt)
IMPLICITLY_COVERED_TAGS = {
    "blockList", "listIntroduction", "content", "p", "container",
    "block", "mainBody", "doc", "components", "component",
    "docTitle", "docNumber",
    # HTML-Formatierung – wird via _rich_text() traversiert (Text bleibt, Tag nicht gerendert)
    "br", "span", "placeholder", "inline",
    # Tabellen – _rich_text() / itertext() flacht den Inhalt lesbar ab
    "table", "tr", "td",
}

# Tags die akn_tools.py NICHT verarbeitet (rein dekorativ oder FRBR-Metadaten)
NOT_COVERED_TAGS = {
    # FRBR-Metadaten (werden von JOLux-Tools abgedeckt)
    "meta", "identification", "references",
    "FRBRWork", "FRBRExpression", "FRBRManifestation",
    "FRBRthis", "FRBRuri", "FRBRdate", "FRBRauthor", "FRBRname",
    "FRBRcountry", "FRBRnumber", "FRBRauthoritative", "FRBRlanguage", "FRBRformat",
    # TLC-Elemente
    "TLCRole", "TLCReference", "TLCOrganization",
}

# Attribute die akn_tools.py explizit liest
COVERED_ATTRIBUTES = {
    "eId",    # Hauptidentifikator – in _parse_tree, get_article_text, search_text, etc.
    "href",   # ref-Links – in _parse_tree refs-Extraktion
    "name",   # get_readable_document: act/@name (implizit)
}


# ──────────────────────────────────────────────
# Tool-Zuordnung
# ──────────────────────────────────────────────

TOOL_MAP = {
    # Welcher Tag von welchem Tool verarbeitet wird
    "akomaNtoso":       "Alle Tools (_fetch_xml Root)",
    "act":              "Tool 1 + 5 (Structure, Readable)",
    "body":             "Tool 5 (Readable – Einstiegspunkt)",
    "preamble":         "Tool 1 (_parse_tree)",
    "preface":          "Tool 1 (_parse_tree)",
    "chapter":          "Tool 5 (_HEADING_TAGS → _walk_section)",
    "section":          "Tool 5 (_HEADING_TAGS → _walk_section)",
    "part":             "Tool 5 (_HEADING_TAGS → _walk_section)",
    "book":             "Tool 5 (_HEADING_TAGS → _walk_section)",
    "title":            "Tool 5 (_HEADING_TAGS → _walk_section)",
    "subdivision":      "Tool 5 (_HEADING_TAGS → _walk_section)",
    "proviso":          "Tool 5 (_HEADING_TAGS → _walk_section)",
    "transitional":     "Tool 5 (_HEADING_TAGS → _walk_section)",
    "article":          "Tool 2 + 5 (_CONTENT_TAGS → _article_content)",
    "paragraph":        "Tool 2 + 5 (_CONTENT_TAGS)",
    "item":             "Tool 2 + 5 (_CONTENT_TAGS)",
    "point":            "Tool 2 + 5 (_CONTENT_TAGS)",
    "list":             "Tool 2 + 5 (_CONTENT_TAGS)",
    "alinea":           "Tool 2 + 5 (_CONTENT_TAGS)",
    "num":              "Tool 5 (_heading_text / _article_content)",
    "heading":          "Tool 5 (_heading_text / _article_content)",
    "ref":              "Tool 3 (get_all_references)",
    "authorialNote":    "Tool 2 + 5 (_collect_notes, _strip_notes)",
    "b":                "_rich_text() → HTML erhalten",
    "i":                "_rich_text() → HTML erhalten",
    "sub":              "_rich_text() → HTML erhalten",
    "sup":              "_rich_text() → HTML erhalten",
    "level":            "Tool 1 (_parse_tree via eId)",
    "eId":              "Alle Tools (Hauptidentifikator)",
    "href":             "Tool 2 + 3 (Referenz-Extraktion)",
}


# ──────────────────────────────────────────────
# Thematische Domänen
# ──────────────────────────────────────────────

DOMAINS = {
    "Dokumentstruktur (act/body/preamble)": {
        "tags": AKN_TAGS_STRUCTURE,
        "description": "Grundgerüst: akomaNtoso, act, body, preamble, preface, Anhänge",
    },
    "Gliederung (book/part/title/chapter/section)": {
        "tags": AKN_TAGS_HIERARCHY,
        "description": "Hierarchische Gliederungselemente der Rechtsstruktur",
    },
    "Inhalt (article/paragraph/item/list)": {
        "tags": AKN_TAGS_CONTENT,
        "description": "Artikelinhalte, Absätze, Aufzählungen",
    },
    "Überschriften (num/heading/docTitle)": {
        "tags": AKN_TAGS_HEADING,
        "description": "Nummerierung und Überschriften",
    },
    "Formatierung (b/i/sub/sup/inline/span/br/placeholder)": {
        "tags": AKN_TAGS_FORMATTING,
        "description": "Inline-Formatierung – wird zu Plaintext via itertext()",
    },
    "Referenzen (ref/authorialNote)": {
        "tags": AKN_TAGS_REFERENCES,
        "description": "Inline-Verweise und Fussnoten",
    },
    "Tabellen (table/tr/td)": {
        "tags": AKN_TAGS_TABLE,
        "description": "HTML-Tabellen – itertext() flacht den Inhalt ab",
    },
    "FRBR-Metadaten": {
        "tags": AKN_TAGS_FRBR,
        "description": "FRBR-Identifikation – wird von JOLux-Tools abgedeckt",
    },
    "TLC-Elemente": {
        "tags": AKN_TAGS_TLC,
        "description": "Top Level Classes – Organisation, Rolle, Referenz",
    },
}


# ──────────────────────────────────────────────
# Sampling-Funktion
# ──────────────────────────────────────────────

def fetch_and_count_tags(eli: str) -> tuple[Counter, set[str]] | None:
    """Fetcht ein XML und zählt alle AKN-Tags und Attribute."""
    meta = get_law_metadata(eli)
    if not meta or not meta.get("xml_url"):
        return None

    try:
        res = requests.get(meta["xml_url"], headers={"User-Agent": "ansV-audit/1.0"}, timeout=30)
        res.raise_for_status()
        root = ET.parse(BytesIO(res.content)).getroot()
    except Exception as e:
        print(f"    ⚠ Fetch fehlgeschlagen: {e}")
        return None

    tag_counts = Counter()
    attr_set = set()

    for el in root.iter():
        tag = el.tag.replace(NS_PREFIX, "")
        tag_counts[tag] += 1
        for attr in el.attrib:
            attr_set.add(attr)

    return tag_counts, attr_set


def run_audit():
    print("=" * 72)
    print("  AKN Audit – Abdeckungsanalyse von akn_tools.py")
    print("=" * 72)
    print()

    # ── 1. Spezifikation vs. Abdeckung ──
    all_tags_covered = COVERED_TAGS | IMPLICITLY_COVERED_TAGS
    all_tags_explicit = COVERED_TAGS

    known_total = len(ALL_KNOWN_TAGS)
    explicit_count = len(all_tags_explicit & ALL_KNOWN_TAGS)
    implicit_count = len(IMPLICITLY_COVERED_TAGS & ALL_KNOWN_TAGS)
    total_covered = len(all_tags_covered & ALL_KNOWN_TAGS)
    not_covered = ALL_KNOWN_TAGS - all_tags_covered

    pct = (total_covered / known_total * 100) if known_total else 0
    pct_explicit = (explicit_count / known_total * 100) if known_total else 0

    print(f"  Bekannte AKN-Tags:   {known_total}")
    print(f"  Explizit abgedeckt:  {explicit_count}/{known_total} = {pct_explicit:.1f}%")
    print(f"  Implizit (via eId):  {implicit_count}")
    print(f"  Gesamt abgedeckt:    {total_covered}/{known_total} = {pct:.1f}%")
    print(f"  Nicht abgedeckt:     {len(not_covered)}")
    print()

    print(f"  Attribute:")
    print(f"  Abgedeckt:           {len(COVERED_ATTRIBUTES)}/{len(AKN_ATTRIBUTES)}")
    print()

    # ── 2. Domain-Analyse ──
    print("─" * 72)
    print("  ABDECKUNG PRO DOMÄNE")
    print("─" * 72)
    print()

    for domain, spec in DOMAINS.items():
        tags = spec["tags"]
        d_total = len(tags)
        d_explicit = len(tags & COVERED_TAGS)
        d_implicit = len(tags & IMPLICITLY_COVERED_TAGS)
        d_covered = d_explicit + d_implicit
        d_pct = (d_covered / d_total * 100) if d_total else 0

        bar_len = 20
        filled = round(d_pct / 100 * bar_len)
        bar = "█" * filled + "░" * (bar_len - filled)

        status = "✅" if d_pct >= 80 else ("🔶" if d_pct > 0 else "❌")
        print(f"  {status} {domain:<46s} [{bar}] {d_pct:5.1f}%  ({d_covered}/{d_total})")
        print(f"     {spec['description']}")

        for tag in sorted(tags):
            if tag in COVERED_TAGS:
                marker = "  ✓"
                tool = TOOL_MAP.get(tag, "")
                tool_str = f"  ← {tool}" if tool else ""
            elif tag in IMPLICITLY_COVERED_TAGS:
                marker = "  ~"
                tool_str = "  ← implizit via _parse_tree/itertext()"
            else:
                marker = "  ✗"
                tool_str = ""
            print(f"      {marker} {tag}{tool_str}")
        print()

    # ── 3. Live-Sampling ──
    print("─" * 72)
    print("  LIVE-SAMPLING (Welche Tags tatsächlich in Fedlex-XMLs vorkommen)")
    print("─" * 72)
    print()

    all_found_tags: Counter = Counter()
    all_found_attrs: set = set()
    sampled = 0

    for label, eli in SAMPLE_LAWS:
        print(f"  Sampling {label}...")
        result = fetch_and_count_tags(eli)
        if result is None:
            print(f"    ⚠ Übersprungen (kein XML)")
            continue

        tag_counts, attr_set = result
        sampled += 1
        all_found_tags += tag_counts
        all_found_attrs |= attr_set

        total_elements = sum(tag_counts.values())
        unique_tags = len(tag_counts)
        covered_in_sample = len(set(tag_counts.keys()) & (COVERED_TAGS | IMPLICITLY_COVERED_TAGS))
        unknown_in_sample = set(tag_counts.keys()) - ALL_KNOWN_TAGS

        print(f"    {total_elements} Elemente, {unique_tags} verschiedene Tags, {covered_in_sample} abgedeckt")
        if unknown_in_sample:
            print(f"    ⚡ Unbekannte Tags: {', '.join(sorted(unknown_in_sample))}")
        print()

    if sampled == 0:
        print("  ⚠ Keine Gesetze konnten gesampelt werden.")
        print()
        return

    # ── 4. Sampling-Zusammenfassung ──
    print("─" * 72)
    print("  SAMPLING-ZUSAMMENFASSUNG")
    print("─" * 72)
    print()

    found_tag_names = set(all_found_tags.keys())
    found_covered = found_tag_names & (COVERED_TAGS | IMPLICITLY_COVERED_TAGS)
    found_not_covered = found_tag_names - (COVERED_TAGS | IMPLICITLY_COVERED_TAGS)
    found_unknown = found_tag_names - ALL_KNOWN_TAGS

    live_pct = (len(found_covered) / len(found_tag_names) * 100) if found_tag_names else 0

    print(f"  Einzigartige Tags gefunden:  {len(found_tag_names)}")
    print(f"  Davon abgedeckt:             {len(found_covered)} = {live_pct:.1f}%")
    print(f"  Nicht abgedeckt:             {len(found_not_covered)}")
    if found_unknown:
        print(f"  Noch nicht katalogisiert:    {len(found_unknown)}")
    print()

    # Top-Tags nach Häufigkeit
    print("  Top-20 Tags nach Häufigkeit:")
    for tag, count in all_found_tags.most_common(20):
        status = "✓" if tag in COVERED_TAGS else ("~" if tag in IMPLICITLY_COVERED_TAGS else "✗")
        print(f"    {status}  {count:6d}×  {tag}")
    print()

    # Nicht abgedeckte Tags die real vorkommen, nach Häufigkeit
    if found_not_covered:
        print("  Nicht abgedeckte Tags die real vorkommen:")
        for tag in sorted(found_not_covered, key=lambda t: -all_found_tags[t]):
            count = all_found_tags[tag]
            known = "📖 katalogisiert" if tag in ALL_KNOWN_TAGS else "⚡ nicht katalogisiert"
            print(f"    ✗  {count:6d}×  {tag}  ({known})")
        print()

    # Attribute
    found_attrs_covered = all_found_attrs & COVERED_ATTRIBUTES
    found_attrs_not = all_found_attrs - COVERED_ATTRIBUTES
    print(f"  Attribute gefunden:  {len(all_found_attrs)}")
    print(f"  Davon abgedeckt:     {len(found_attrs_covered)}")
    if found_attrs_not:
        print(f"  Nicht abgedeckt:     {', '.join(sorted(found_attrs_not))}")
    print()

    # ── 5. Empfehlungen ──
    print("─" * 72)
    print("  EMPFEHLUNGEN")
    print("─" * 72)
    print()

    # Empfehlung 1: Formatierung
    fmt_tags = AKN_TAGS_FORMATTING & found_tag_names - (COVERED_TAGS | IMPLICITLY_COVERED_TAGS)
    if fmt_tags:
        print("  💡 Inline-Formatierung – nicht abgedeckte Tags:")
        for tag in sorted(fmt_tags):
            print(f"       {all_found_tags[tag]:5d}× {tag}")
        print()
    else:
        print("  ✅ Inline-Formatierung (b/i/sub/sup): via _rich_text() als HTML erhalten")
        print()

    # Empfehlung 2: Fussnoten
    if "authorialNote" in found_tag_names and "authorialNote" not in COVERED_TAGS:
        count = all_found_tags["authorialNote"]
        print(f"  ✅ Fussnoten (authorialNote): {count}× gefunden")
        print("     Fussnoten werden via _collect_notes() extrahiert und")
        print("     via _strip_notes() aus dem Artikeltext entfernt.")
        print()

    # Empfehlung 3: FRBR-Metadaten
    frbr_found = AKN_TAGS_FRBR & found_tag_names
    if frbr_found:
        print(f"  ℹ️  FRBR-Metadaten ({len(frbr_found)} Tags): bewusst nicht in akn_tools.py")
        print("     Diese Daten werden über JOLux/SPARQL abgefragt (jolux_tools.py).")
        print("     Keine Aktion nötig – korrekte Arbeitsteilung.")
        print()

    # Empfehlung 4: TLC
    tlc_found = AKN_TAGS_TLC & found_tag_names
    if tlc_found:
        print(f"  ℹ️  TLC-Elemente ({len(tlc_found)} Tags): definieren Rollen/Organisationen")
        print("     Könnten für erweiterte Referenz-Auflösung genutzt werden.")
        print()

    # Gesamtbewertung
    print("─" * 72)
    print("  FAZIT")
    print("─" * 72)
    print()

    content_tags = AKN_TAGS_HIERARCHY | AKN_TAGS_CONTENT | AKN_TAGS_HEADING | AKN_TAGS_REFERENCES
    content_covered = content_tags & (COVERED_TAGS | IMPLICITLY_COVERED_TAGS)
    content_pct = (len(content_covered) / len(content_tags) * 100) if content_tags else 0

    print(f"  Gesamt-Abdeckung (alle Tags):    {pct:.1f}%")
    print(f"  Inhalts-Abdeckung (ohne FRBR):   {content_pct:.1f}%")
    print()
    if content_pct >= 80:
        print("  ✅ akn_tools.py deckt den Inhaltsbereich sehr gut ab.")
    elif content_pct >= 50:
        print("  🔶 akn_tools.py deckt den Kern gut ab, einige Lücken bei Details.")
    else:
        print("  ❌ Signifikante Lücken in der Inhaltsabdeckung.")
    print()
    print("  Legende: ✓ explizit  ~ implizit (eId/itertext)  ✗ nicht abgedeckt")
    print()


if __name__ == "__main__":
    run_audit()
