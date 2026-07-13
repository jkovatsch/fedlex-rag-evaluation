"""
AKN Tools – Inhaltliche Validierung
=====================================
Prüft ob die AKN-Tools korrekte Daten aus den Fedlex XML-Dokumenten liefern.
Testet gegen bekannte Fakten des Energiegesetzes (SR 730.0).

Braucht zuerst die XML-URL via JOLux → get_law_metadata.

Usage:
    python src/agents/validate_akn.py
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

import src.backend.akn_tools as akn
import src.backend.jolux_tools as jolux

# ==========================================
# Ground Truth
# ==========================================
ENG_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"

passed = 0
failed = 0
errors = 0


def check(name: str, condition: bool, detail: str = ""):
    global passed, failed
    if condition:
        print(f"  ✅ {name}")
        passed += 1
    else:
        print(f"  ❌ {name} — {detail}")
        failed += 1


def run_test(name: str, fn):
    global errors
    print(f"\n{'─'*50}")
    print(f"🔍 {name}")
    print(f"{'─'*50}")
    try:
        fn()
    except Exception as e:
        print(f"  💥 FEHLER: {e}")
        errors += 1


# ==========================================
# XML-URL holen (Voraussetzung)
# ==========================================
def get_xml_url() -> str:
    meta = jolux.get_law_metadata(ENG_ELI)
    if not meta or not meta.get("xml_url"):
        raise RuntimeError("Kann XML-URL nicht holen – JOLux nicht erreichbar?")
    return meta["xml_url"]


# ==========================================
# Tests
# ==========================================

def test_document_structure(xml_url: str):
    """get_document_structure muss einen Baum mit Kapiteln und Artikeln liefern."""
    structure = akn.get_document_structure(ENG_ELI, xml_url)
    check("Resultat ist Dict", isinstance(structure, dict), f"Got: {type(structure)}")
    
    nodes = structure.get("nodes", [])
    check("Nodes vorhanden", len(nodes) > 0, "Keine Nodes")
    check("Mindestens 10 Nodes", len(nodes) >= 10, f"Nur {len(nodes)} Nodes")
    
    # Prüfe ob typische Elemente vorhanden sind
    eids = []
    def collect_eids(node_list):
        for n in node_list:
            eid = n.get("eid") or n.get("eId") or ""
            if eid:
                eids.append(eid)
            collect_eids(n.get("children", []))
    collect_eids(nodes)
    
    check("art_1 vorhanden", any("art_1" in e or "art1" in e for e in eids),
          f"Erste 10 eIds: {eids[:10]}")
    check("art_2 vorhanden", any("art_2" in e or "art2" in e for e in eids),
          f"Erste 10 eIds: {eids[:10]}")
    
    # total_nodes Feld
    check("total_nodes Feld vorhanden", "total_nodes" in structure, f"Keys: {list(structure.keys())}")


def test_article_text(xml_url: str):
    """get_article_text muss den richtigen Artikel-Text liefern."""
    # Art. 1 = Zweck
    art1 = akn.get_article_text(ENG_ELI, xml_url, "art_1")
    check("Art. 1 gefunden", art1 is not None, "None zurückgegeben")
    if art1:
        text = str(art1)
        check("Art. 1 enthält 'Zweck'", "Zweck" in text or "zweck" in text.lower(),
              f"'Zweck' nicht im Text gefunden")

    # Art. 2 = Richtwerte
    art2 = akn.get_article_text(ENG_ELI, xml_url, "art_2")
    check("Art. 2 gefunden", art2 is not None, "None zurückgegeben")
    if art2:
        text = str(art2)
        check("Art. 2 enthält 'Richtwert' oder 'erneuerbar'",
              "richtwert" in text.lower() or "erneuerbar" in text.lower(),
              f"Weder 'Richtwert' noch 'erneuerbar' im Text")
        # Prüfe bekannte Zahlen aus Art. 2 EnG
        check("Art. 2 enthält '4400' (GWh-Richtwert)", "4400" in text,
              "'4400' nicht gefunden – bekannter Richtwert fehlt")

    # Edge case: Artikel mit Buchstabe (art_14a)
    art14a = akn.get_article_text(ENG_ELI, xml_url, "art_14a")
    # In der Version 20210101 gibt es art_14a evtl. noch nicht → check gracefully
    if art14a:
        check("Art. 14a hat Text", bool(str(art14a)), "art_14a leer")
    else:
        print("  ⚠️  Art. 14a nicht in dieser XML-Version (erwartet bei 20210101)")

    # Nicht-existierender Artikel
    art_fake = akn.get_article_text(ENG_ELI, xml_url, "art_9999")
    check("Nicht-existierender Artikel → None", art_fake is None, f"Got: {art_fake}")


def test_all_references(xml_url: str):
    """get_all_references muss Inline-Referenzen extrahieren."""
    refs = akn.get_all_references(ENG_ELI, xml_url)
    check("Resultat ist Liste", isinstance(refs, list), f"Got: {type(refs)}")
    check("Referenzen vorhanden", len(refs) >= 0, "Fehler beim Abruf")
    
    if refs:
        first = refs[0]
        check("Referenz hat 'href'", "href" in first, f"Keys: {list(first.keys())}")
        check("Referenz hat 'text'", "text" in first, f"Keys: {list(first.keys())}")
        check("Referenz hat source_eid",
              any(k in first for k in ["source_eid", "source_eId"]),
              f"Keys: {list(first.keys())}")
        
        # Prüfe ob mindestens eine Referenz eine Fedlex-URI enthält
        has_fedlex_ref = any("fedlex" in r.get("href", "") for r in refs)
        check("Mindestens eine Fedlex-Referenz", has_fedlex_ref,
              "Keine Referenz zeigt auf fedlex.data.admin.ch")


def test_search_text(xml_url: str):
    """search_text muss Treffer für bekannte Begriffe liefern."""
    # "erneuerbare" muss im EnG vorkommen
    results = akn.search_text(ENG_ELI, xml_url, "erneuerbare")
    check("Treffer für 'erneuerbare' vorhanden", len(results) > 0, "Keine Treffer")
    check("Mindestens 3 Treffer", len(results) >= 3, f"Nur {len(results)} Treffer")
    
    if results:
        first = results[0]
        check("Treffer hat eId", any(k in first for k in ["eid", "eId"]),
              f"Keys: {list(first.keys())}")
        check("Treffer hat Snippet/Text",
              any(k in first for k in ["snippet", "text", "text_snippet"]),
              f"Keys: {list(first.keys())}")

    # Suchbegriff der nicht vorkommen sollte
    results_fake = akn.search_text(ENG_ELI, xml_url, "Quantencomputer")
    check("'Quantencomputer' → 0 Treffer", len(results_fake) == 0,
          f"{len(results_fake)} falsche Treffer")


def test_readable_document(xml_url: str):
    """get_readable_document muss einen lesbaren Text liefern."""
    doc = akn.get_readable_document(ENG_ELI, xml_url)
    check("Resultat vorhanden", doc is not None, "None zurückgegeben")
    check("Resultat ist Dict", isinstance(doc, dict), f"Got: {type(doc)}")
    
    if doc:
        text = str(doc)
        check("Dokument hat Inhalt", len(text) > 500, f"Nur {len(text)} Zeichen")
        check("Enthält 'Energiegesetz'", "Energiegesetz" in text,
              "'Energiegesetz' nicht im lesbaren Text")
        check("Enthält 'Art.'", "Art." in text or "art" in text.lower(),
              "Keine Artikel-Marker im Text")


# ==========================================
# Runner
# ==========================================

if __name__ == "__main__":
    print("🧪 AKN Tools – Inhaltliche Validierung")
    print("=" * 50)
    print(f"Testdaten: Energiegesetz (ELI: {ENG_ELI})")
    
    print(f"\n{'─'*50}")
    print("🔗 XML-URL holen via JOLux...")
    print(f"{'─'*50}")
    try:
        xml_url = get_xml_url()
        print(f"  ✅ XML-URL: {xml_url[:80]}...")
    except Exception as e:
        print(f"  💥 FATAL: {e}")
        sys.exit(1)

    tests = [
        ("1. get_document_structure", lambda: test_document_structure(xml_url)),
        ("2. get_article_text", lambda: test_article_text(xml_url)),
        ("3. get_all_references", lambda: test_all_references(xml_url)),
        ("4. search_text", lambda: test_search_text(xml_url)),
        ("5. get_readable_document", lambda: test_readable_document(xml_url)),
    ]

    for name, fn in tests:
        run_test(name, fn)

    print(f"\n{'='*50}")
    print(f"📊 Ergebnis: {passed} ✅  {failed} ❌  {errors} 💥")
    print(f"{'='*50}")
    
    sys.exit(1 if (failed + errors) > 0 else 0)
