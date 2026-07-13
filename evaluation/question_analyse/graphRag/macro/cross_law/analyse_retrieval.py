"""
analyse_retrieval.py – GraphRAG Cross-Law Retrieval-Qualität
=============================================================
Für jede Frage in cross_law/*.json:
  1. Frage durch Orchestrator-Pipeline (multi-agent)
  2. Vergleich: gefundene Candidates vs. erwartete Normen (Multi-Norm)
  3. Ausgabe: Tabelle + JSON-Ergebnisse

Verwendung:
    python analyse_retrieval.py                       # alle cross_law-Dateien
    python analyse_retrieval.py questions_zev.json     # einzelne Datei
    python analyse_retrieval.py CL-ZEV-01              # einzelne Frage
"""

import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

# ── Pfade ──────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parents[5]  # Fedlex-RAG-Evaluation
GRAPHRAG_ROOT = ROOT / "macro-graphRAG-fedlex"
QUESTIONS_DIR = ROOT / "evaluation" / "question" / "cross_law"
OUTPUT_DIR = Path(__file__).parent

sys.path.insert(0, str(GRAPHRAG_ROOT))

from dotenv import load_dotenv
load_dotenv(ROOT / ".env")
load_dotenv(GRAPHRAG_ROOT / ".env")

from google import genai
from src.agents.pipeline import run as pipeline_run
import src.backend.jolux_tools as jolux


def get_client() -> genai.Client:
    api_key = os.environ.get("GOOGLE_API_KEY", "")
    if not api_key:
        for env_path in [ROOT / ".env", GRAPHRAG_ROOT / ".env"]:
            if env_path.exists():
                for line in env_path.read_text().splitlines():
                    if line.startswith("GOOGLE_API_KEY="):
                        api_key = line.split("=", 1)[1].strip()
                if api_key:
                    break
    if not api_key:
        print("FEHLER: GOOGLE_API_KEY nicht gefunden")
        sys.exit(1)
    return genai.Client(api_key=api_key)


# ── ELI → SR Mapping ──────────────────────────────────────────────────
_eli_sr_cache: dict[str, str] = {}

def eli_to_sr(eli: str) -> str:
    """Konvertiert eine ELI-URI zu einer SR-Nummer via SPARQL."""
    if eli in _eli_sr_cache:
        return _eli_sr_cache[eli]
    try:
        meta = jolux.get_law_metadata(eli)
        sr = meta.get("sr_number", "") if meta else ""
    except Exception:
        sr = ""
    _eli_sr_cache[eli] = sr
    return sr


def _build_candidates(result: dict) -> list[dict]:
    """Baut Candidates-Liste aus verified_sources + quellen."""
    seen = set()
    candidates = []
    for vs in result.get("verified_sources", []):
        eli = vs.get("eli", "")
        eid = vs.get("eid", "").strip().lower()
        sr = eli_to_sr(eli) if eli else ""
        key = f"{sr}:{eid}"
        if key not in seen and (sr or eid):
            seen.add(key)
            candidates.append({"sr": sr, "eid": eid, "eli": eli, "heading": vs.get("heading", "")})
    syl = result.get("syllogismus") or {}
    for q in syl.get("quellen", []):
        eli = q.get("eli", "")
        eid = q.get("eid", "").strip().lower()
        sr = eli_to_sr(eli) if eli else ""
        key = f"{sr}:{eid}"
        if key not in seen and (sr or eid):
            seen.add(key)
            candidates.append({"sr": sr, "eid": eid, "eli": eli})
    return candidates


def _normalize_eid(eid: str) -> str:
    """art_27a → art_27_a, art_45a → art_45_a."""
    return re.sub(r'(art_\d+)([a-z])', r'\1_\2', eid.strip().lower())


def _eid_variants(eid: str) -> set[str]:
    """Gibt Varianten eines eId zurück (collapsed/expanded)."""
    norm = _normalize_eid(eid)
    collapsed = re.sub(r'(art_\d+)_([a-z])\b', r'\1\2', norm)
    variants = {norm, collapsed}
    if eid.strip().lower() not in variants:
        variants.add(eid.strip().lower())
    return variants


def match_norm_in_candidates(norm: dict, candidates: list[dict]) -> bool:
    """Prüft ob eine erwartete Norm in den Candidates gefunden wurde."""
    expected_sr = norm["sr"].strip()
    expected_eid = norm.get("eid", "").strip()
    if not expected_eid:
        # Nur SR-Match prüfen
        return any(c.get("sr", "").strip() == expected_sr for c in candidates)
    variants = _eid_variants(expected_eid)
    for c in candidates:
        c_sr = c.get("sr", "").strip()
        c_eid = _normalize_eid(c.get("eid", ""))
        if c_sr == expected_sr and c_eid in variants:
            return True
    return False


def analyse_question(q: dict, client: genai.Client) -> dict:
    """Analysiert eine einzelne Cross-Law Frage via 7-Agent-Pipeline."""
    question = q["question"]
    expected_norms = q.get("expected_norms", [])

    result = pipeline_run(question, client=client, verbose=True)

    # Candidates aus verified_sources + quellen
    candidates = _build_candidates(result)

    # Primary: erste Quelle aus dem Syllogismus
    primary_sr = ""
    primary_eid = ""
    syl = result.get("syllogismus") or {}
    quellen = syl.get("quellen", [])
    if quellen:
        primary_eid = quellen[0].get("eid", "").strip().lower()
        primary_sr = eli_to_sr(quellen[0].get("eli", ""))
    elif candidates:
        primary_sr = candidates[0]["sr"]
        primary_eid = candidates[0]["eid"]

    # Prüfe jede erwartete Norm
    norm_results = []
    for norm in expected_norms:
        found = match_norm_in_candidates(norm, candidates)
        norm_results.append({
            "law": norm.get("law", ""),
            "sr": norm["sr"],
            "eid": norm.get("eid", ""),
            "article": norm.get("article", ""),
            "role": norm.get("role", ""),
            "found": found,
        })

    n_expected = len(expected_norms)
    n_found = sum(1 for nr in norm_results if nr["found"])

    return {
        "id": q["id"],
        "category": q.get("category", ""),
        "level": q.get("level", "D"),
        "question": question,
        "expected_norms": expected_norms,
        "norm_results": norm_results,
        "n_expected": n_expected,
        "n_found": n_found,
        "recall": n_found / n_expected if n_expected else 0,
        "all_found": n_found == n_expected,
        "primary_sr": primary_sr,
        "primary_eid": primary_eid,
        "candidates": candidates,
        "total_tool_calls": result.get("total_tool_calls", 0),
        "duration_s": result.get("total_duration_s", 0),
        "total_tokens": result.get("total_tokens", 0),
        "input_tokens": result.get("input_tokens", 0),
        "output_tokens": result.get("output_tokens", 0),
        "usage_by_agent": result.get("usage_by_agent", {}),
        "tool_log": result.get("tool_log", []),
        "passed": result.get("passed", False),
        "loops": result.get("loops", 0),
        "verified_sources": result.get("verified_sources", []),
    }


def print_table(results: list[dict]):
    """Gibt die Ergebnistabelle aus."""
    print()
    print(f"{'ID':<14} {'Kat':<22} {'Recall':<10} {'Gefunden':<12} {'Prim.SR':<10} {'Prim.eId':<14} {'Tools':<6} {'Tok(k)':<8} {'s':<6}")
    print("─" * 110)

    total_expected = 0
    total_found = 0
    total_all = 0
    total_tools = 0
    total_time = 0.0
    total_tokens = 0

    for r in results:
        if r.get("error"):
            status = "ERR"
        elif r["all_found"]:
            status = "✓"
        elif r["n_found"] > 0:
            status = "△"
        else:
            status = "✗"

        tok_k = r.get("total_tokens", 0) / 1000
        recall_str = f"{r['n_found']}/{r['n_expected']} {status}"
        print(f"{r['id']:<14} {r.get('category',''):<22} {recall_str:<10} ", end="")

        # Zeige welche Normen gefunden/nicht gefunden
        found_laws = [nr["law"] for nr in r["norm_results"] if nr["found"]]
        missed_laws = [nr["law"] for nr in r["norm_results"] if not nr["found"]]
        found_str = ",".join(found_laws) if found_laws else "—"
        print(f"{found_str:<12} {r['primary_sr']:<10} {r['primary_eid']:<14} {r['total_tool_calls']:<6} {tok_k:<8.1f} {r['duration_s']:<6}")

        if missed_laws:
            print(f"{'':>14} {'':>22} {'':>10} ✗ fehlt: {', '.join(missed_laws)}")

        total_expected += r["n_expected"]
        total_found += r["n_found"]
        total_all += r["all_found"]
        total_tools += r["total_tool_calls"]
        total_time += r["duration_s"]
        total_tokens += r.get("total_tokens", 0)

    n = len(results)
    print("─" * 110)
    print(f"Fragen:                {n}")
    print(f"Normen gesamt:         {total_expected}")
    print(f"Normen gefunden:       {total_found}/{total_expected} ({100*total_found/total_expected:.0f}%)" if total_expected else "")
    print(f"Alle Normen korrekt:   {total_all}/{n} ({100*total_all/n:.0f}%)" if n else "")
    print(f"Ø Recall:              {total_found/total_expected:.2f}" if total_expected else "")
    if n:
        print(f"Ø Tool-Calls:          {total_tools/n:.1f}")
        print(f"Ø Dauer:               {total_time/n:.1f}s")
        print(f"Gesamt:                {total_time:.0f}s")

    # Detail: Candidates pro Frage
    print()
    print("── Candidates Detail ──")
    for r in results:
        cands_str = ", ".join(f"{c['sr']}:{c['eid']}" for c in r["candidates"][:8])
        print(f"  {r['id']}: [{cands_str}]")

    # Token-Verbrauch
    print()
    print("── Token-Verbrauch ──")
    print(f"Total:                 {total_tokens:,} ({total_tokens/1000:.1f}k)")
    if n:
        print(f"Ø pro Frage:           {total_tokens/n:,.0f} ({total_tokens/n/1000:.1f}k)")


def _convert_question(q: dict) -> dict:
    """Konvertiert questions.json-Format (frage/ground_truth_normen) → internes Format."""
    if "question" in q:
        return q  # bereits im alten Format
    return {
        "id": q["id"],
        "category": q.get("kategorie", ""),
        "level": q.get("stufe", ""),
        "question": q["frage"],
        "expected_norms": [
            {
                "law": n.get("gesetz", ""),
                "sr": n["sr"],
                "eid": n.get("eId", ""),
                "article": n.get("artikel", ""),
                "role": n.get("rolle", ""),
            }
            for n in q.get("ground_truth_normen", [])
        ],
    }


def load_questions(arg: str | None) -> tuple[list[dict], str]:
    """Lädt Fragen basierend auf CLI-Argument."""
    # Primär: questions.json (neues Format mit fragen[])
    main_file = QUESTIONS_DIR / "questions.json"

    if arg is None:
        if main_file.exists():
            data = json.loads(main_file.read_text())
            questions = [_convert_question(q) for q in data.get("fragen", [])]
            return questions, "questions.json"
        # Fallback: alle questions_*.json
        questions = []
        for f in sorted(QUESTIONS_DIR.glob("questions_*.json")):
            questions.extend(json.loads(f.read_text()))
        return questions, "alle cross_law"

    # Einzelne Frage-ID? (z.B. "D3")
    if not arg.endswith(".json") and main_file.exists():
        data = json.loads(main_file.read_text())
        for q in data.get("fragen", []):
            if q["id"] == arg:
                return [_convert_question(q)], f"{arg} (questions.json)"

    # Einzelne Datei?
    path = QUESTIONS_DIR / arg
    if path.exists():
        return json.loads(path.read_text()), arg

    # Suche in questions_*.json
    for f in sorted(QUESTIONS_DIR.glob("questions_*.json")):
        qs = json.loads(f.read_text())
        for q in qs:
            if q.get("id") == arg:
                return [q], f"{arg} ({f.name})"

    print(f"FEHLER: '{arg}' nicht gefunden")
    sys.exit(1)


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    questions, label = load_questions(arg)

    print(f"GraphRAG Cross-Law Analyse: {label} ({len(questions)} Fragen)")
    print(f"{'='*60}\n")

    # Fragen ohne eId in expected_norms warnen
    incomplete = [q for q in questions if any(not n.get("eid") for n in q.get("expected_norms", []))]
    if incomplete:
        print(f"⚠ {len(incomplete)} Fragen haben unvollständige expected_norms (fehlende eId):")
        for q in incomplete:
            missing = [n["law"] for n in q["expected_norms"] if not n.get("eid")]
            print(f"  {q['id']}: fehlt eId für {', '.join(missing)}")
        print()

    client = get_client()
    results = []

    # Sequenziell: Pipeline nutzt globalen State (Cache, verified_sources)
    for i, q in enumerate(questions):
        print(f"\n[{i+1}/{len(questions)}] START {q['id']}: {q['question'][:80]}...")
        try:
            r = analyse_question(q, client)
            print(f"  → {q['id']}  Recall: {r['n_found']}/{r['n_expected']}  Primary: {r['primary_sr']}:{r['primary_eid']}  ({r['total_tool_calls']} calls, {r['duration_s']}s)")
            results.append(r)
        except Exception as e:
            print(f"  → FEHLER {q['id']}: {e}")
            import traceback; traceback.print_exc()
            results.append({
                "id": q["id"],
                "category": q.get("category", ""),
                "level": q.get("level", "D"),
                "question": q["question"],
                "expected_norms": q.get("expected_norms", []),
                "norm_results": [],
                "n_expected": len(q.get("expected_norms", [])),
                "n_found": 0,
                "recall": 0,
                "all_found": False,
                "primary_sr": "",
                "primary_eid": "",
                "candidates": [],
                "total_tool_calls": 0,
                "duration_s": 0,
                "total_tokens": 0,
                "input_tokens": 0,
                "output_tokens": 0,
                "usage_by_agent": {},
                "error": str(e),
            })

    # Tabelle
    print_table(results)

    # JSON speichern
    if arg and not arg.endswith(".json"):
        output_name = f"{arg}_result.json"
    else:
        output_stem = Path(arg).stem if arg else "cross_law_all"
        output_name = f"{output_stem}_results.json"
    output_path = OUTPUT_DIR / output_name
    output_data = {
        "source": label,
        "total_questions": len(questions),
        "total_norms": sum(r["n_expected"] for r in results),
        "norms_found": sum(r["n_found"] for r in results),
        "all_correct": sum(1 for r in results if r["all_found"]),
        "results": results,
    }
    output_path.write_text(json.dumps(output_data, ensure_ascii=False, indent=2))
    print(f"\nErgebnisse gespeichert: {output_path}")


if __name__ == "__main__":
    main()
