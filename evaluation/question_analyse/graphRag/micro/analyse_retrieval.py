"""
analyse_retrieval.py – Micro GraphRAG Retrieval-Qualität (nur EnG)
====================================================================
Für jede Frage in questions_*.json (EnG-Einzelfragen):
  1. Frage durch micro-graphRAG Agent (Function Calling auf AKN XML)
  2. Vergleich: gefundene eId vs. erwartete eId
  3. Ausgabe: Tabelle + JSON-Ergebnisse

Verwendung:
    python analyse_retrieval.py                       # questions_1.json (default)
    python analyse_retrieval.py questions_2.json       # andere Datei
"""

import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from random import uniform

# ── Pfade ──────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parents[4]  # Fedlex-RAG-Evaluation
MICRO_GRAPHRAG_ROOT = ROOT / "micro-graphRAG-fedlex"
QUESTIONS_DIR = ROOT / "evaluation" / "question" / "enG"
OUTPUT_DIR = Path(__file__).parent

sys.path.insert(0, str(MICRO_GRAPHRAG_ROOT))

# .env laden
for env_path in [ROOT / ".env", MICRO_GRAPHRAG_ROOT / ".env"]:
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ.setdefault(key.strip(), val.strip())

from google import genai

# LLM-Modellname (für Metadaten-Ausgabe) – zieht aus zentraler config
sys.path.insert(0, str(ROOT))
from config import LLM_MODEL as _LLM_MODEL  # noqa: E402
from agent import retrieve


def get_client() -> genai.Client:
    api_key = os.environ.get("GOOGLE_API_KEY", "")
    if not api_key:
        print("FEHLER: GOOGLE_API_KEY nicht gefunden")
        sys.exit(1)
    return genai.Client(api_key=api_key)


def _normalize_eid(eid: str) -> str:
    """Normalisiert eId für Vergleich: art_27_a ↔ art_27a."""
    eid = eid.strip().lower()
    return re.sub(r"(art_\d+)_([a-z])$", r"\1\2", eid)


def analyse_question(q: dict, client: genai.Client, max_retries: int = 3) -> dict:
    """Analysiert eine einzelne Frage (mit Retry bei Rate-Limit)."""
    question = q["question"]
    expected_eid = q["expected_eid"]

    for attempt in range(max_retries + 1):
        try:
            result = retrieve(question, client)
            break
        except Exception as e:
            if "429" in str(e) and attempt < max_retries:
                wait = 30 * (attempt + 1) + uniform(0, 10)
                print(f"    ⏳ Rate-Limit, warte {wait:.0f}s (Versuch {attempt+1}/{max_retries})...")
                time.sleep(wait)
                continue
            return {
                "id": q["id"],
                "level": q.get("level", ""),
                "question": question,
                "expected_eid": expected_eid,
                "expected_norm": q.get("expected_norm", ""),
                "found_eid": None,
                "eid_match": False,
                "error": str(e),
                "tool_calls": 0,
                "tool_log": [],
                "timing_s": 0,
                "total_tokens": 0,
                "output": "",
            }

    found_eid = result.get("eid") or ""
    eid_match = _normalize_eid(found_eid) == _normalize_eid(expected_eid) if found_eid else False

    return {
        "id": q["id"],
        "level": q.get("level", ""),
        "question": question,
        "expected_eid": expected_eid,
        "expected_norm": q.get("expected_norm", ""),
        "found_eid": found_eid or None,
        "eid_match": eid_match,
        "tool_calls": result["tool_calls"],
        "tool_log": result["tool_log"],
        "timing_s": result["timing_s"],
        "total_tokens": result["usage"]["total_tokens"],
        "input_tokens": result["usage"]["input_tokens"],
        "output_tokens": result["usage"]["output_tokens"],
        "output": result["output"],
    }


def print_table(results: list[dict]):
    """Gibt die Ergebnistabelle aus."""
    print()
    print(f"{'ID':<10} {'Lvl':<4} {'Stat':<5} {'Erw. eId':<14} {'Gef. eId':<14} {'Tools':<6} {'Tok(k)':<8} {'s':<6}  Frage")
    print("─" * 110)

    eid_ok = 0
    total_tools = 0
    total_time = 0.0
    total_tokens = 0
    errors = 0

    for r in results:
        if r.get("error"):
            status = "ERR"
            errors += 1
        elif r["eid_match"]:
            status = " ✓ "
        else:
            status = " ✗ "

        found = r["found_eid"] or "—"
        tok_k = r.get("total_tokens", 0) / 1000
        q_short = r["question"][:40]

        print(f"{r['id']:<10} {r['level']:<4} {status:<5} {r['expected_eid']:<14} {found:<14} {r['tool_calls']:<6} {tok_k:<8.1f} {r['timing_s']:<6}  {q_short}")

        if not r.get("error"):
            eid_ok += r["eid_match"]
            total_tools += r["tool_calls"]
            total_time += r["timing_s"]
            total_tokens += r.get("total_tokens", 0)

    n = len(results)
    n_run = n - errors
    print("─" * 110)
    print(f"Ausgeführt:            {n_run}/{n}  (Fehler: {errors})")
    if n_run:
        print(f"eId korrekt:           {eid_ok}/{n_run} ({100*eid_ok/n_run:.0f}%)")
        print(f"Ø Tool-Calls:          {total_tools/n_run:.1f}")
        print(f"Ø Dauer:               {total_time/n_run:.1f}s")
        print(f"Ø Tokens:              {total_tokens/n_run:,.0f} ({total_tokens/n_run/1000:.1f}k)")
        print(f"Gesamt:                {total_time:.0f}s  |  {total_tokens:,} Tokens")


def main():
    questions_file = sys.argv[1] if len(sys.argv) > 1 else "questions_1.json"
    questions_path = QUESTIONS_DIR / questions_file

    if not questions_path.exists():
        print(f"FEHLER: {questions_path} nicht gefunden")
        sys.exit(1)

    questions = json.loads(questions_path.read_text())
    print(f"Micro GraphRAG Retrieval-Analyse (EnG SR 730.0)")
    print(f"Question-File: {questions_file} ({len(questions)} Fragen)")
    print(f"{'='*60}\n")

    client = get_client()
    results = [None] * len(questions)
    MAX_WORKERS = 3

    def _run(idx_q):
        i, q = idx_q
        print(f"[{i+1}/{len(questions)}] START {q['id']}: {q['question'][:70]}...")
        r = analyse_question(q, client)
        status = "✓" if r["eid_match"] else ("ERR" if r.get("error") else "✗")
        found = r["found_eid"] or "—"
        print(f"  → {status}  {q['id']}  eId: {found}  ({r['tool_calls']} calls, {r['timing_s']}s)")
        return i, r

    print(f"Starte {MAX_WORKERS} parallele Agents...\n")
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {pool.submit(_run, (i, q)): i for i, q in enumerate(questions)}
        for future in as_completed(futures):
            i, r = future.result()
            results[i] = r

    print_table(results)

    # JSON speichern
    output_stem = Path(questions_file).stem
    output_path = OUTPUT_DIR / f"{output_stem}_results.json"
    output_data = {
        "source": questions_file,
        "system": "micro-graphRAG",
        "model": _LLM_MODEL,
        "total_questions": len(questions),
        "errors": sum(1 for r in results if r.get("error")),
        "eid_correct": sum(1 for r in results if r.get("eid_match")),
        "results": results,
    }
    output_path.write_text(json.dumps(output_data, ensure_ascii=False, indent=2))
    print(f"\nErgebnisse gespeichert: {output_path}")


if __name__ == "__main__":
    main()
