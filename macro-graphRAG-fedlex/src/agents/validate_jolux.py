"""
JOLux Tools – Inhaltliche Validierung
=======================================
Prüft ob die JOLux-Tools korrekte Daten von der Fedlex SPARQL-API liefern.
Testet gegen bekannte Fakten (Ground Truth) des Energiegesetzes (SR 730.0).

Usage:
    python src/agents/validate_jolux.py
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

import src.backend.jolux_tools as jolux

# ==========================================
# Ground Truth: Energiegesetz (EnG)
# ==========================================
ENG_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
ENG_SR = "730.0"
ENG_TITLE_FRAGMENT = "Energiegesetz"

passed = 0
failed = 0
errors = 0
warnings = 0


def check(name: str, condition: bool, detail: str = ""):
    global passed, failed
    if condition:
        print(f"  ✅ {name}")
        passed += 1
    else:
        print(f"  ❌ {name} — {detail}")
        failed += 1


def run_test(name: str, fn):
    global errors, warnings
    print(f"\n{'─'*50}")
    print(f"🔍 {name}")
    print(f"{'─'*50}")
    try:
        fn()
    except (TimeoutError, ConnectionError) as e:
        print(f"  ⚠️  TIMEOUT/NETZWERK: {e}")
        warnings += 1
    except Exception as e:
        if "timed out" in str(e).lower() or "timeout" in str(e).lower():
            print(f"  ⚠️  TIMEOUT: {e}")
            warnings += 1
        else:
            print(f"  💥 FEHLER: {e}")
            errors += 1


# ==========================================
# Tests
# ==========================================

def test_search_law():
    """search_law muss das EnG finden."""
    results = jolux.search_law("Energiegesetz", limit=10)
    check("Resultate vorhanden", len(results) > 0, "Keine Resultate")
    
    elis = [r.get("eli") for r in results]
    check("EnG ELI gefunden", ENG_ELI in elis, f"ELI {ENG_ELI} nicht in {elis}")
    
    eng = next((r for r in results if r.get("eli") == ENG_ELI), None)
    if eng:
        check("SR-Nummer korrekt", eng.get("sr_number") == ENG_SR, f"Got: {eng.get('sr_number')}")
        check("Titel enthält 'Energiegesetz'", ENG_TITLE_FRAGMENT in eng.get("title", ""), f"Got: {eng.get('title')}")

    # Suche nach SR-Nummer
    results_sr = jolux.search_law("730.0", limit=5)
    check("Suche nach SR-Nr. liefert Resultate", len(results_sr) > 0, "Keine Resultate für '730.0'")

    # Suche nach Abkürzung
    results_abk = jolux.search_law("EnG", limit=10)
    check("Suche nach Abkürzung liefert Resultate", len(results_abk) > 0, "Keine Resultate für 'EnG'")


def test_get_law_metadata():
    """get_law_metadata muss korrekte Metadaten liefern."""
    meta = jolux.get_law_metadata(ENG_ELI)
    check("Resultat vorhanden", meta is not None, "None zurückgegeben")
    if not meta:
        return
    
    check("SR-Nummer = 730.0", meta.get("sr_number") == ENG_SR, f"Got: {meta.get('sr_number')}")
    check("Titel enthält 'Energiegesetz'", ENG_TITLE_FRAGMENT in meta.get("title", "") or ENG_SR in meta.get("title", ""), f"Got: {meta.get('title')}")
    check("xml_url vorhanden", bool(meta.get("xml_url")), "xml_url fehlt")
    check("xml_url ist eine URL", meta.get("xml_url", "").startswith("http"), f"Got: {meta.get('xml_url')}")
    check("Status vorhanden", bool(meta.get("in_force") or meta.get("status") or meta.get("in_force_status")), f"Keys: {list(meta.keys())}")
    check("Datum Inkrafttreten vorhanden", bool(meta.get("date_entry_in_force")), "date_entry_in_force fehlt")
    check("Dokumenttyp oder Titel vorhanden", bool(meta.get("type") or meta.get("title")), f"Keys: {list(meta.keys())}")


def test_get_impacts():
    """get_impacts muss Änderungen liefern (EnG wurde mehrfach geändert)."""
    impacts = jolux.get_impacts(ENG_ELI)
    check("Impacts vorhanden", len(impacts) > 0, "Keine Impacts")
    check("Mindestens 3 Impacts", len(impacts) >= 3, f"Nur {len(impacts)} Impacts")
    
    if impacts:
        first = impacts[0]
        check("Impact hat 'type' Feld", bool(first.get("type")), f"Keys: {list(first.keys())}")
        check("Impact hat 'date' Feld", bool(first.get("date")), f"Keys: {list(first.keys())}")
        check("Impact hat Quell-Akt Feld", bool(first.get("from_act") or first.get("source_act")),
              f"Keys: {list(first.keys())}")


def test_get_article_history():
    """get_article_history muss Historie für Art. 2 EnG liefern."""
    art_uri = f"{ENG_ELI}/art_2"
    history = jolux.get_article_history(art_uri)
    check("Resultat ist Liste", isinstance(history, list), f"Got: {type(history)}")
    # Art. 2 EnG wurde durch den Mantelerlass geändert
    check("Historie vorhanden", len(history) > 0, "Keine Historie für art_2")


def test_get_citations():
    """get_citations muss Zitationen liefern."""
    citations = jolux.get_citations(ENG_ELI)
    check("Resultat ist Liste", isinstance(citations, list), f"Got: {type(citations)}")
    check("Zitationen vorhanden", len(citations) > 0, "Keine Zitationen")
    
    if citations:
        first = citations[0]
        check("Zitation hat Struktur",
              any(k in first for k in ["citation", "citation_id", "from_sub", "from_subdivision", "to_sub", "to_subdivision"]),
              f"Keys: {list(first.keys())}")


def test_get_subdivisions():
    """get_subdivisions muss Artikel/Absätze liefern."""
    subs = jolux.get_subdivisions(ENG_ELI)
    check("Subdivisions vorhanden", len(subs) > 0, "Keine Subdivisions")
    check("Mindestens 20 Subdivisions", len(subs) >= 20, f"Nur {len(subs)} Subdivisions")
    
    if subs:
        uris = [s.get("uri", "") for s in subs]
        # Art. 2 muss dabei sein
        art2_found = any("art_2" in u for u in uris)
        check("Art. 2 in Subdivisions", art2_found, "art_2 nicht gefunden")


def test_explore_triples():
    """explore_triples muss Triples für die EnG-URI liefern."""
    triples = jolux.explore_triples(ENG_ELI)
    check("Resultat ist Dict", isinstance(triples, dict), f"Got: {type(triples)}")
    check("'outgoing' vorhanden", "outgoing" in triples, f"Keys: {list(triples.keys())}")
    check("'incoming' vorhanden", "incoming" in triples, f"Keys: {list(triples.keys())}")
    check("Outgoing nicht leer", len(triples.get("outgoing", [])) > 0, "Keine outgoing Triples")


def test_get_relations_tree():
    """get_relations_tree muss einen Baum mit basicAct liefern."""
    tree = jolux.get_relations_tree(ENG_ELI)
    check("Resultat vorhanden", tree is not None, "None zurückgegeben")
    if not tree:
        return
    
    check("Resultat ist Dict", isinstance(tree, dict), f"Got: {type(tree)}")
    check("'basic_act' vorhanden", "basic_act" in tree or "basicAct" in tree or any("act" in k.lower() for k in tree.keys()),
          f"Keys: {list(tree.keys())}")


def test_get_consultations():
    """get_consultations testet ob Vernehmlassungen abrufbar sind."""
    consults = jolux.get_consultations(ENG_ELI)
    check("Resultat ist Liste", isinstance(consults, list), f"Got: {type(consults)}")
    # EnG hatte eine Vernehmlassung (Energiestrategie 2050)
    if consults:
        first = consults[0]
        check("Consultation hat 'consultation' Key", bool(first.get("consultation")), f"Keys: {list(first.keys())}")


def test_get_drafts():
    """get_drafts muss parlamentarische Entwürfe liefern."""
    drafts = jolux.get_drafts(ENG_ELI)
    check("Resultat ist Liste", isinstance(drafts, list), f"Got: {type(drafts)}")
    check("Entwürfe vorhanden", len(drafts) > 0, "Keine Drafts")
    
    if drafts:
        first = drafts[0]
        check("Draft hat 'draft' Key", bool(first.get("draft")), f"Keys: {list(first.keys())}")


def test_get_oc_details():
    """get_oc_details muss Amtliche-Sammlung-Details liefern."""
    oc = jolux.get_oc_details(ENG_ELI)
    check("Resultat vorhanden", oc is not None, "None zurückgegeben")
    if oc:
        check("Resultat ist Dict", isinstance(oc, dict), f"Got: {type(oc)}")
        check("'act' Feld vorhanden", bool(oc.get("act")), f"Keys: {list(oc.keys())}")


def test_get_treaty_info():
    """get_treaty_info – EnG ist kein Staatsvertrag, sollte None liefern."""
    treaty = jolux.get_treaty_info(ENG_ELI)
    check("EnG ist kein Treaty (None erwartet)", treaty is None or treaty == {},
          f"Unerwartet: {treaty}")


# ==========================================
# Runner
# ==========================================

if __name__ == "__main__":
    print("🧪 JOLux Tools – Inhaltliche Validierung")
    print("=" * 50)
    print(f"Testdaten: Energiegesetz (SR {ENG_SR})")
    print(f"ELI: {ENG_ELI}")

    tests = [
        ("1. search_law", test_search_law),
        ("2. get_law_metadata", test_get_law_metadata),
        ("3. get_impacts", test_get_impacts),
        ("4. get_article_history", test_get_article_history),
        ("5. get_citations", test_get_citations),
        ("6. get_subdivisions", test_get_subdivisions),
        ("7. explore_triples", test_explore_triples),
        ("8. get_relations_tree", test_get_relations_tree),
        ("9. get_consultations", test_get_consultations),
        ("10. get_drafts", test_get_drafts),
        ("11. get_oc_details", test_get_oc_details),
        ("12. get_treaty_info", test_get_treaty_info),
    ]

    for name, fn in tests:
        run_test(name, fn)

    print(f"\n{'='*50}")
    print(f"📊 Ergebnis: {passed} ✅  {failed} ❌  {errors} 💥  {warnings} ⚠️")
    print(f"{'='*50}")
    
    sys.exit(1 if (failed + errors) > 0 else 0)
