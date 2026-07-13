#!/usr/bin/env python3
"""
Health Check – Überprüft ob alle 4 RAG-Systeme bereit für die Evaluation sind.

Prüft:
  1. Environment (.env, GOOGLE_API_KEY)
  2. Daten (ChromaDB-Collections, XML-Dateien, Frage-JSONs)
  3. Modelle (Gemini Flash, Flash Lite, Embedding erreichbar)
  4. Systeme (jedes System kann eine Testfrage beantworten)

Usage:
  python evaluation/experiment/health_check.py          # Alle Checks
  python evaluation/experiment/health_check.py --quick   # Nur 1-3 (ohne API-Calls)
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

# ── Projekt-Root ──────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from config import ALL_MODELS, EMBEDDING_MODEL

# ── Farb-Helpers ──────────────────────────────────────────────────
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BOLD = "\033[1m"
RESET = "\033[0m"


def ok(msg: str):
    print(f"  {GREEN}✓{RESET} {msg}")


def fail(msg: str):
    print(f"  {RED}✗{RESET} {msg}")


def warn(msg: str):
    print(f"  {YELLOW}⚠{RESET} {msg}")


def header(title: str):
    print(f"\n{BOLD}{'─' * 60}{RESET}")
    print(f"{BOLD}  {title}{RESET}")
    print(f"{BOLD}{'─' * 60}{RESET}")


# ── 1. Environment ───────────────────────────────────────────────
def check_environment() -> list[str]:
    header("1. Environment")
    errors = []

    # .env file
    env_path = ROOT / ".env"
    if env_path.exists():
        ok(f".env gefunden: {env_path.relative_to(ROOT)}")
        # Load it
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, val = line.partition("=")
                os.environ.setdefault(key.strip(), val.strip())
    else:
        fail(f".env nicht gefunden: {env_path.relative_to(ROOT)}")
        errors.append("Fehlende .env")

    # macro-graphRAG .env
    macro_env = ROOT / "macro-graphRAG-fedlex" / ".env"
    if macro_env.exists():
        ok(f"macro-graphRAG .env gefunden")
        for line in macro_env.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, val = line.partition("=")
                os.environ.setdefault(key.strip(), val.strip())
    else:
        warn("macro-graphRAG/.env nicht gefunden (fällt auf Root-.env zurück)")

    # GOOGLE_API_KEY
    api_key = os.environ.get("GOOGLE_API_KEY", "")
    if api_key:
        ok(f"GOOGLE_API_KEY gesetzt ({api_key[:8]}...{api_key[-4:]})")
    else:
        fail("GOOGLE_API_KEY nicht gesetzt")
        errors.append("GOOGLE_API_KEY fehlt")

    return errors


# ── 2. Daten ─────────────────────────────────────────────────────
def check_data() -> list[str]:
    header("2. Daten")
    errors = []

    # ChromaDB: micro-vRAG
    micro_db = ROOT / "micro-vRAG-fedlex" / "data" / "chroma_db"
    if micro_db.exists():
        try:
            import chromadb
            client = chromadb.PersistentClient(path=str(micro_db))
            col = client.get_collection("eng_micro")
            count = col.count()
            ok(f"micro-vRAG ChromaDB: Collection 'eng_micro' ({count:,} Chunks)")
        except Exception as e:
            fail(f"micro-vRAG ChromaDB: {e}")
            errors.append("micro-vRAG ChromaDB nicht lesbar")
    else:
        fail(f"micro-vRAG ChromaDB nicht gefunden: {micro_db.relative_to(ROOT)}")
        errors.append("micro-vRAG ChromaDB fehlt")

    # ChromaDB: macro-vRAG
    macro_db = ROOT / "macro-vRAG-fedlex" / "data" / "vector_db"
    if macro_db.exists():
        try:
            import chromadb
            client = chromadb.PersistentClient(path=str(macro_db))
            col = client.get_collection("fedlex")
            count = col.count()
            ok(f"macro-vRAG ChromaDB: Collection 'fedlex' ({count:,} Chunks)")
        except Exception as e:
            fail(f"macro-vRAG ChromaDB: {e}")
            errors.append("macro-vRAG ChromaDB nicht lesbar")
    else:
        fail(f"macro-vRAG ChromaDB nicht gefunden: {macro_db.relative_to(ROOT)}")
        errors.append("macro-vRAG ChromaDB fehlt")

    # XML: micro-graphRAG
    micro_xml = ROOT / "micro-graphRAG-fedlex" / "data" / "xml" / "sr730_0_energiegesetz.xml"
    if micro_xml.exists():
        size_kb = micro_xml.stat().st_size / 1024
        ok(f"micro-graphRAG XML: {micro_xml.name} ({size_kb:.0f} KB)")
    else:
        fail(f"micro-graphRAG XML nicht gefunden: {micro_xml.relative_to(ROOT)}")
        errors.append("micro-graphRAG XML fehlt")

    # Frage-Dateien
    eng_dir = ROOT / "evaluation" / "question" / "enG"
    cross_dir = ROOT / "evaluation" / "question" / "cross_law"

    for i in range(1, 5):
        f = eng_dir / f"questions_{i}.json"
        if f.exists():
            questions = json.loads(f.read_text())
            ok(f"DS 1: questions_{i}.json ({len(questions)} Fragen)")
        else:
            fail(f"DS 1: questions_{i}.json fehlt")
            errors.append(f"questions_{i}.json fehlt")

    if cross_dir.exists():
        cl_files = sorted(cross_dir.glob("questions*.json"))
        if cl_files:
            total_q = 0
            all_questions = []
            for f in cl_files:
                raw = json.loads(f.read_text())
                # Format: {"fragen": [...]} (Dict) oder direkt [...]  (Liste)
                fragen = raw.get("fragen", raw) if isinstance(raw, dict) else raw
                if isinstance(fragen, list):
                    total_q += len(fragen)
                    all_questions.extend(fragen)
                else:
                    total_q += len(raw)
            ok(f"DS 2: {len(cl_files)} Cross-Law-Dateien ({total_q} Fragen)")

            # Prüfe ob eids ausgefüllt sind
            empty_eids = 0
            for q in all_questions:
                if not isinstance(q, dict):
                    continue
                norms = q.get("ground_truth_normen", q.get("expected_norms", []))
                for norm in norms:
                    if not norm.get("eId") and not norm.get("eid"):
                        empty_eids += 1
            if empty_eids > 0:
                warn(f"DS 2: {empty_eids} ground_truth_normen ohne eId (Cross-Law noch nicht vollständig angereichert)")
        else:
            fail("DS 2: Keine Cross-Law-Dateien gefunden")
            errors.append("Cross-Law-Fragen fehlen")
    else:
        fail(f"DS 2: Ordner {cross_dir.relative_to(ROOT)} fehlt")
        errors.append("Cross-Law-Ordner fehlt")

    return errors


# ── 3. Modelle ───────────────────────────────────────────────────
def check_models() -> list[str]:
    header("3. Modelle (API-Erreichbarkeit)")
    errors = []

    try:
        from google import genai
        client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))
    except Exception as e:
        fail(f"google.genai Client konnte nicht initialisiert werden: {e}")
        errors.append("genai Client-Fehler")
        return errors

    # Embedding-Modell
    try:
        t0 = time.time()
        result = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents="Energiegesetz Artikel 1",
        )
        dim = len(result.embeddings[0].values)
        dt = time.time() - t0
        ok(f"{EMBEDDING_MODEL}: OK (dim={dim}, {dt:.1f}s)")
    except Exception as e:
        fail(f"{EMBEDDING_MODEL}: {e}")
        errors.append("Embedding-Modell nicht erreichbar")

    # LLM-Modelle
    for model_name in ALL_MODELS:
        try:
            t0 = time.time()
            response = client.models.generate_content(
                model=model_name,
                contents="Antworte mit genau einem Wort: Hauptstadt der Schweiz?",
            )
            dt = time.time() - t0
            text = response.text.strip()[:50]
            ok(f"{model_name}: OK (\"{text}\", {dt:.1f}s)")
        except Exception as e:
            fail(f"{model_name}: {e}")
            errors.append(f"{model_name} nicht erreichbar")

    return errors


# ── 4. Systeme (Smoke-Test) ──────────────────────────────────────
TEST_QUESTION = "Was ist der Zweck des Energiegesetzes?"


def check_micro_vrag() -> list[str]:
    errors = []
    try:
        sys.path.insert(0, str(ROOT / "micro-vRAG-fedlex"))
        from importlib import import_module

        # Dynamisch laden um Konflikte zu vermeiden
        query_mod = import_module("2_query")
        result = query_mod.query_rag(TEST_QUESTION)

        sources = result.get("quellen", result.get("sources", []))
        ok(f"micro-vRAG: Antwort erhalten, {len(sources)} Quellen, "
           f"{result['timing']['total_s']:.1f}s")

        # Plausibilität: mindestens eine Quelle mit SR 730.0
        has_eng = any(s.get("sr_number", "").startswith("730.0") for s in sources)
        if has_eng:
            ok("  → SR 730.0 (EnG) in Quellen gefunden")
        else:
            warn("  → SR 730.0 (EnG) NICHT in Quellen")
    except Exception as e:
        fail(f"micro-vRAG: {e}")
        errors.append("micro-vRAG Smoke-Test fehlgeschlagen")
    finally:
        if str(ROOT / "micro-vRAG-fedlex") in sys.path:
            sys.path.remove(str(ROOT / "micro-vRAG-fedlex"))
    return errors


def check_micro_graphrag() -> list[str]:
    errors = []
    try:
        sys.path.insert(0, str(ROOT / "micro-graphRAG-fedlex"))
        from google import genai
        from agent import retrieve

        client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))
        t0 = time.time()
        result = retrieve(TEST_QUESTION, client)
        dt = time.time() - t0

        ok(f"micro-graphRAG: Antwort erhalten, {dt:.1f}s")
        if result.get("eid"):
            ok(f"  → eId: {result['eid']}")
        if result.get("tool_calls"):
            ok(f"  → {result['tool_calls']} Tool-Calls")
    except Exception as e:
        fail(f"micro-graphRAG: {e}")
        errors.append("micro-graphRAG Smoke-Test fehlgeschlagen")
    finally:
        if str(ROOT / "micro-graphRAG-fedlex") in sys.path:
            sys.path.remove(str(ROOT / "micro-graphRAG-fedlex"))
    return errors


def check_macro_vrag() -> list[str]:
    errors = []
    try:
        sys.path.insert(0, str(ROOT / "macro-vRAG-fedlex"))
        from query_pipeline import query_rag

        result = query_rag(TEST_QUESTION)

        sources = result.get("quellen", result.get("sources", []))
        ok(f"macro-vRAG: Antwort erhalten, {len(sources)} Quellen, "
           f"{result['timing']['total_s']:.1f}s")

        has_eng = any(s.get("sr_number", "").startswith("730.0") for s in sources)
        if has_eng:
            ok("  → SR 730.0 (EnG) in Quellen gefunden")
        else:
            warn("  → SR 730.0 (EnG) NICHT in Quellen (Macro: andere Gesetze dominieren?)")
    except Exception as e:
        fail(f"macro-vRAG: {e}")
        errors.append("macro-vRAG Smoke-Test fehlgeschlagen")
    finally:
        if str(ROOT / "macro-vRAG-fedlex") in sys.path:
            sys.path.remove(str(ROOT / "macro-vRAG-fedlex"))
    return errors


def check_macro_graphrag() -> list[str]:
    errors = []
    try:
        sys.path.insert(0, str(ROOT / "macro-graphRAG-fedlex"))
        from google import genai
        from src.agents.pipeline import run as pipeline_run

        client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))
        result = pipeline_run(TEST_QUESTION, client=client, verbose=False)

        sources = result.get("verified_sources", [])
        ok(f"macro-graphRAG: Antwort erhalten, {len(sources)} verifizierte Quellen, "
           f"{result['total_duration_s']:.1f}s, {result['total_tool_calls']} Tool-Calls")

        if result.get("passed"):
            ok("  → Evaluator: PASSED")
        else:
            warn("  → Evaluator: NOT PASSED (Critique-Loop)")

        for s in sources[:3]:
            status = f" [{s.get('in_force', '')}]" if s.get("in_force") else ""
            ok(f"  → {s.get('eli', '?')} / {s.get('eid', '?')}{status}")
    except Exception as e:
        fail(f"macro-graphRAG: {e}")
        errors.append("macro-graphRAG Smoke-Test fehlgeschlagen")
    finally:
        if str(ROOT / "macro-graphRAG-fedlex") in sys.path:
            sys.path.remove(str(ROOT / "macro-graphRAG-fedlex"))
    return errors


# ── Main ─────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Health Check für Fedlex RAG Evaluation")
    parser.add_argument("--quick", action="store_true",
                        help="Nur Checks 1-2 (keine API-Calls)")
    args = parser.parse_args()

    print(f"\n{BOLD}═══════════════════════════════════════════════════════════{RESET}")
    print(f"{BOLD}  Fedlex RAG Evaluation – Health Check{RESET}")
    print(f"{BOLD}  Root: {ROOT}{RESET}")
    print(f"{BOLD}═══════════════════════════════════════════════════════════{RESET}")

    all_errors = []

    # 1. Environment
    all_errors.extend(check_environment())

    # 2. Daten
    all_errors.extend(check_data())

    if not args.quick:
        # 3. Modelle
        all_errors.extend(check_models())

        # 4. System Smoke-Tests
        header("4. System Smoke-Tests")
        print(f"  Testfrage: \"{TEST_QUESTION}\"\n")

        all_errors.extend(check_micro_vrag())
        print()
        all_errors.extend(check_micro_graphrag())
        print()
        all_errors.extend(check_macro_vrag())
        print()
        all_errors.extend(check_macro_graphrag())
    else:
        print(f"\n  {YELLOW}⏭  --quick: Checks 3-4 übersprungen (keine API-Calls){RESET}")

    # ── Zusammenfassung ──────────────────────────────────────────
    header("Zusammenfassung")
    if not all_errors:
        print(f"  {GREEN}{BOLD}Alle Checks bestanden ✓{RESET}")
        print(f"  Systeme sind bereit für die Evaluation.\n")
    else:
        print(f"  {RED}{BOLD}{len(all_errors)} Fehler gefunden:{RESET}")
        for e in all_errors:
            print(f"    {RED}•{RESET} {e}")
        print()

    sys.exit(len(all_errors))


if __name__ == "__main__":
    main()
