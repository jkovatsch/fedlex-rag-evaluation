#!/usr/bin/env python3
"""
run_experiment.py – Einheitlicher Experiment-Runner für alle 4 RAG-Systeme.
============================================================================

Führt Fragen gegen ein RAG-System aus, matched gegen Ground Truth,
und speichert strukturierte Ergebnisse (JSON + CSV-Zeile).

Usage:
  python evaluation/experiment/run.py \
    --system micro-vRAG \
    --dataset test \
    --model flash \
    --run-id smoke_001

  python evaluation/experiment/run.py \
    --system macro-graphRAG \
    --dataset enG \
    --model flash \
    --run-id exp1_flash_r1 \
    --questions questions_1.json
"""

import argparse
import csv
import json
import os
import signal
import sys
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
from datetime import datetime, timezone
from pathlib import Path

# ── Projekt-Root ──────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent.parent  # experiment/ → evaluation/ → Projekt-Root
sys.path.insert(0, str(ROOT))

import config as _config_module
from config import LLM_PRIMARY, LLM_LITE, EMBEDDING_MODEL

# ── Konstanten ────────────────────────────────────────────────────
SYSTEMS = ["micro-vRAG", "micro-graphRAG", "macro-vRAG", "macro-graphRAG"]
MODELS = {"flash": LLM_PRIMARY, "lite": LLM_LITE}
RESULTS_BASE = ROOT / "evaluation" / "results"
RESULTS_TEST = RESULTS_BASE / "test"
RESULTS_RUNS = RESULTS_BASE / "runs"
QUESTION_TIMEOUT_S = 360  # Max 6 Min pro Frage (Sicherheitsnetz)

CSV_COLUMNS = [
    "run_id", "experiment", "system", "model", "model_name",
    "questions_file", "question_id", "level", "question",
    # Ground Truth Matching
    "hit", "candidate_match", "norm_distance",
    # Cross-Law Matching
    "recall", "precision_law", "precision_art",
    "matched_norms", "expected_norms_count",
    # vRAG-spezifisch
    "rank", "cosine_similarity",
    "hit_at_1", "hit_at_5", "hit_at_10", "hit_at_50", "hit_at_100",
    # Ökonomie
    "total_tokens", "input_tokens", "output_tokens",
    "total_duration_s", "total_tool_calls", "loops",
    # Stabilität
    "error", "error_message",
    # Zeitstempel
    "timestamp",
]


# ══════════════════════════════════════════════════════════════════
#  Fragen laden
# ══════════════════════════════════════════════════════════════════

def load_questions(dataset: str, questions_file: str | None = None) -> list[dict]:
    """Lädt Fragen und normalisiert auf einheitliches Format.

    Einheitlich: {"id", "level", "question", "ground_truth": [{"sr", "eid"}]}
    """
    q_dir = ROOT / "evaluation" / "question"

    if dataset == "test":
        if questions_file:
            files = [q_dir / "test" / questions_file]
        else:
            files = sorted((q_dir / "test").glob("questions_*.json"))
    elif dataset == "enG":
        if questions_file:
            files = [q_dir / "enG" / questions_file]
        else:
            files = sorted((q_dir / "enG").glob("questions_*.json"))
    elif dataset == "cross_law":
        files = [q_dir / "cross_law" / "questions.json"]
    else:
        raise ValueError(f"Unbekannter Datensatz: {dataset}")

    questions = []
    for f in files:
        if not f.exists():
            raise FileNotFoundError(f"Frage-Datei nicht gefunden: {f}")
        raw = json.loads(f.read_text())

        # cross_law/questions.json hat Wrapper-Objekt mit .fragen
        if isinstance(raw, dict) and "fragen" in raw:
            raw = raw["fragen"]

        for q in raw:
            normalized = {
                "id": q["id"],
                "level": q.get("level", "D"),
                "question": q.get("question", q.get("frage", "")),
                "ground_truth": [],
                "_source_file": f.name,
            }

            # Format 1: enG (expected_sr + expected_eid)
            if "expected_sr" in q:
                normalized["ground_truth"] = [{
                    "sr": q["expected_sr"],
                    "eid": q["expected_eid"],
                }]

            # Format 2: test / cross_law (ground_truth_normen[])
            elif "ground_truth_normen" in q:
                normalized["ground_truth"] = [
                    {"sr": n["sr"], "eid": n["eId"]}
                    for n in q["ground_truth_normen"]
                ]

            questions.append(normalized)

    return questions


# ══════════════════════════════════════════════════════════════════
#  System-Aufrufe + Normalisierung
# ══════════════════════════════════════════════════════════════════

def _load_env():
    """Lädt .env Dateien."""
    for env_path in [ROOT / ".env", ROOT / "macro-graphRAG-fedlex" / ".env"]:
        if env_path.exists():
            for line in env_path.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, _, val = line.partition("=")
                    os.environ.setdefault(key.strip(), val.strip())


# ── ELI → SR Cache (SPARQL-basiert) ──────────────────────────────
_eli_sr_cache: dict[str, str] = {}

def _eli_to_sr(eli: str) -> str:
    """Konvertiert eine Fedlex ELI-URI zu einer SR-Nummer via SPARQL.

    Nutzt get_law_metadata aus macro-graphRAG-fedlex/src/backend/jolux_tools.py
    mit In-Memory-Cache.
    """
    if not eli:
        return ""
    if eli in _eli_sr_cache:
        return _eli_sr_cache[eli]
    try:
        sys.path.insert(0, str(ROOT / "macro-graphRAG-fedlex"))
        from src.backend.jolux_tools import get_law_metadata
        meta = get_law_metadata(eli)
        sr = meta.get("sr_number", "") if meta else ""
    except Exception:
        sr = ""
    finally:
        if str(ROOT / "macro-graphRAG-fedlex") in sys.path:
            sys.path.remove(str(ROOT / "macro-graphRAG-fedlex"))
    _eli_sr_cache[eli] = sr
    return sr


def call_micro_vrag(question: str) -> dict:
    """micro-vRAG aufrufen → normalisiertes Ergebnis."""
    sys.path.insert(0, str(ROOT / "micro-vRAG-fedlex"))
    try:
        if "2_query" in sys.modules:
            del sys.modules["2_query"]
        from importlib import import_module
        mod = import_module("2_query")
        raw = mod.query_rag(question)

        # Normalisieren: micro-vRAG hat nur EnG → sr = 730.0
        sources = []
        for q in raw.get("quellen", []):
            sources.append({
                "sr": "730.0",
                "eid": q.get("eid", ""),
                "distance": q.get("distance"),
            })

        return {
            "sources": sources,
            "answer": raw.get("antwort", ""),
            "timing": raw.get("timing", {}),
            "tokens": {
                "total": raw.get("usage", {}).get("total_tokens", 0),
                "input": raw.get("usage", {}).get("input_tokens", 0),
                "output": raw.get("usage", {}).get("output_tokens", 0),
            },
            "tool_calls": 0,
            "loops": 0,
            "tool_log": [],
            "raw": raw,
        }
    finally:
        if str(ROOT / "micro-vRAG-fedlex") in sys.path:
            sys.path.remove(str(ROOT / "micro-vRAG-fedlex"))


def call_macro_vrag(question: str) -> dict:
    """macro-vRAG aufrufen → normalisiertes Ergebnis."""
    sys.path.insert(0, str(ROOT / "macro-vRAG-fedlex"))
    try:
        if "query_pipeline" in sys.modules:
            del sys.modules["query_pipeline"]
        if "4_query" in sys.modules:
            del sys.modules["4_query"]
        from importlib import import_module
        mod = import_module("query_pipeline")
        raw = mod.query_rag(question)

        sources = []
        for q in raw.get("quellen", []):
            sr = q.get("sr_number", "")
            eids = q.get("eids", [])
            if eids:
                for eid in eids:
                    sources.append({
                        "sr": sr,
                        "eid": eid,
                        "score": q.get("score"),
                        "n_hits": q.get("n_hits"),
                        "mean_dist": q.get("mean_dist"),
                    })
            else:
                sources.append({
                    "sr": sr,
                    "eid": "",
                    "score": q.get("score"),
                    "n_hits": q.get("n_hits"),
                    "mean_dist": q.get("mean_dist"),
                })

        return {
            "sources": sources,
            "answer": raw.get("antwort", ""),
            "timing": raw.get("timing", {}),
            "tokens": {
                "total": raw.get("usage", {}).get("total_tokens", 0),
                "input": raw.get("usage", {}).get("input_tokens", 0),
                "output": raw.get("usage", {}).get("output_tokens", 0),
            },
            "tool_calls": 0,
            "loops": 0,
            "tool_log": [],
            "raw": raw,
        }
    finally:
        if str(ROOT / "macro-vRAG-fedlex") in sys.path:
            sys.path.remove(str(ROOT / "macro-vRAG-fedlex"))


def call_micro_graphrag(question: str) -> dict:
    """micro-graphRAG aufrufen → normalisiertes Ergebnis."""
    sys.path.insert(0, str(ROOT / "micro-graphRAG-fedlex"))
    try:
        if "agent" in sys.modules:
            del sys.modules["agent"]
        from importlib import import_module
        mod = import_module("agent")
        from google import genai
        client = genai.Client(
            api_key=os.environ.get("GOOGLE_API_KEY"),
            http_options={"timeout": 120_000},
        )
        raw = mod.retrieve(question, client)

        sources = []
        if raw.get("eid"):
            sources.append({
                "sr": "730.0",
                "eid": raw["eid"],
            })

        usage = raw.get("usage", {})
        return {
            "sources": sources,
            "answer": raw.get("output", ""),
            "timing": {"total_s": raw.get("timing_s", 0)},
            "tokens": {
                "total": usage.get("total_tokens", 0),
                "input": usage.get("input_tokens", 0),
                "output": usage.get("output_tokens", 0),
            },
            "tool_calls": raw.get("tool_calls", 0),
            "loops": 0,
            "tool_log": raw.get("tool_log", []),
            "raw": raw,
        }
    finally:
        if str(ROOT / "micro-graphRAG-fedlex") in sys.path:
            sys.path.remove(str(ROOT / "micro-graphRAG-fedlex"))


def call_macro_graphrag(question: str) -> dict:
    """macro-graphRAG aufrufen → normalisiertes Ergebnis."""
    sys.path.insert(0, str(ROOT / "macro-graphRAG-fedlex"))
    try:
        # Module-Cache aufräumen um sauberen Import zu gewährleisten
        mods_to_clear = [k for k in sys.modules if k.startswith("src.agents") or k.startswith("src.backend")]
        for m in mods_to_clear:
            del sys.modules[m]

        from src.agents.pipeline import run as pipeline_run
        from google import genai
        client = genai.Client(
            api_key=os.environ.get("GOOGLE_API_KEY"),
            http_options={"timeout": 120_000},
        )
        raw = pipeline_run(question, client=client, verbose=False)

        sources = []
        for s in raw.get("verified_sources", []):
            eli = s.get("eli", "")
            sr = _eli_to_sr(eli)
            sources.append({
                "sr": sr,
                "eid": s.get("eid", ""),
                "eli": eli,
                "heading": s.get("heading", ""),
                "in_force": s.get("in_force", ""),
            })

        return {
            "sources": sources,
            "answer": json.dumps(raw.get("syllogismus", {}), ensure_ascii=False),
            "timing": {"total_s": raw.get("total_duration_s", 0)},
            "tokens": {
                "total": raw.get("total_tokens", 0),
                "input": raw.get("input_tokens", 0),
                "output": raw.get("output_tokens", 0),
            },
            "tool_calls": raw.get("total_tool_calls", 0),
            "loops": raw.get("loops", 0),
            "tool_log": raw.get("tool_log", []),
            "usage_by_agent": raw.get("usage_by_agent", {}),
            "passed": raw.get("passed", False),
            "raw": raw,
        }
    finally:
        if str(ROOT / "macro-graphRAG-fedlex") in sys.path:
            sys.path.remove(str(ROOT / "macro-graphRAG-fedlex"))


SYSTEM_CALLERS = {
    "micro-vRAG": call_micro_vrag,
    "macro-vRAG": call_macro_vrag,
    "micro-graphRAG": call_micro_graphrag,
    "macro-graphRAG": call_macro_graphrag,
}


# ══════════════════════════════════════════════════════════════════
#  Ground Truth Matching
# ══════════════════════════════════════════════════════════════════

import re as _re

# Lateinische Ordinal-Suffixe (Schweizer Gesetzgebung)
_LATIN_SUFFIXES = r'(?:bis|ter|quater|quinquies|sexies|septies|octies|novies|decies)'

def _normalize_eid(eid: str) -> str:
    """Normalisiert eid-Formate für Vergleich.

    AKN-XML trennt Buchstaben-Suffixe mit '_': art_31_e, art_8_a_decies
    Pipeline gibt sie direkt aus:               art_31e,  art_8adecies

    Normalisierung:
      1. Digit_Letter:  art_31_e       → art_31e
      2. Letter_Suffix: art_8a_decies  → art_8adecies
                        art_17a_bis    → art_17abis

      art_6/para_1  → art_6/para_1  (unverändert, para_ bleibt)
    """
    # Schritt 1: Ziffer_Buchstabe → join  (art_8_a → art_8a)
    result = _re.sub(r'(\d)_([a-z])', r'\1\2', eid)
    # Schritt 2: Buchstabe_Latein-Suffix → join  (art_8a_decies → art_8adecies)
    result = _re.sub(r'([a-z])_(' + _LATIN_SUFFIXES + r')', r'\1\2', result)
    return result


def _eid_matches(retrieved_eid: str, gt_eid: str) -> bool:
    """Prüft ob ein retrievtes eid zum Ground-Truth eid passt.

    art_6          == art_6        → True  (exakt)
    art_6/para_1   ~  art_6        → True  (Absatz gehört zum Artikel)
    art_31e        ~  art_31_e     → True  (normalisiert)
    art_17         ~  art_1        → False (anderer Artikel)
    """
    r = _normalize_eid(retrieved_eid)
    g = _normalize_eid(gt_eid)
    if r == g:
        return True
    # art_6/para_1 matcht art_6 (Prefix + Separator)
    if r.startswith(g + "/"):
        return True
    return False


def match_ground_truth(result: dict, ground_truth: list[dict]) -> dict:
    """Matched System-Output gegen Ground Truth.

    Returns dict mit allen Matching-Metriken.
    """
    sources = result.get("sources", [])
    retrieved_srs = {s.get("sr", "") for s in sources if s.get("sr")}
    retrieved_eids = {s.get("eid", "") for s in sources if s.get("eid")}

    # === Single-Norm (DS1): Hit@1 + Norm Distance ===
    if len(ground_truth) == 1:
        gt = ground_truth[0]
        gt_sr, gt_eid = gt["sr"], gt["eid"]
        gt_pair = (gt_sr, gt_eid)

        hit = any(s.get("sr") == gt_sr and _eid_matches(s.get("eid", ""), gt_eid)
                   for s in sources if s.get("sr") and s.get("eid"))
        candidate_match = any(_eid_matches(s.get("eid", ""), gt_eid)
                              for s in sources if s.get("eid"))

        # Für micro-Systeme: kein SR im Output → Match nur auf eid
        if not any(s.get("sr") for s in sources):
            hit = any(_eid_matches(s.get("eid", ""), gt_eid) for s in sources if s.get("eid"))
            candidate_match = hit

        # Norm Distance
        if hit:
            norm_distance = 0
        elif any(s.get("eid", "").startswith(gt_eid.rsplit("_", 1)[0]) for s in sources if s.get("eid")):
            norm_distance = 1  # Gleicher Artikel, anderer Absatz/Variante
        elif gt_sr in retrieved_srs:
            norm_distance = 3  # Gleiches Gesetz, anderer Artikel
        elif sources:
            norm_distance = 4  # Anderes Rechtsgebiet
        else:
            norm_distance = 4  # Nichts gefunden

        # Precision: Wie viele der returned Sources sind relevant?
        n_retrieved = len(sources)
        if n_retrieved > 0:
            precision_law = sum(1 for s in sources if s.get("sr") == gt_sr) / n_retrieved
            # Für micro-Systeme ohne SR: alle Sources zählen zur korrekten Law
            if not any(s.get("sr") for s in sources):
                precision_law = 1.0  # micro-Systeme liefern nur eid, implizit korrekte Law
            precision_art = sum(1 for s in sources if
                (s.get("sr") == gt_sr or not s.get("sr")) and
                _eid_matches(s.get("eid", ""), gt_eid)
            ) / n_retrieved
        else:
            precision_law = 0.0
            precision_art = 0.0

        return {
            "hit": hit,
            "candidate_match": candidate_match,
            "norm_distance": norm_distance,
            "recall": 1.0 if hit else 0.0,
            "precision_law": round(precision_law, 4),
            "precision_art": round(precision_art, 4),
            "matched_norms": [gt] if hit else [],
            "expected_norms_count": 1,
        }

    # === Multi-Norm (DS2 / Cross-Law): Recall + Precision ===
    matched = []
    for gt in ground_truth:
        gt_sr, gt_eid = gt["sr"], gt["eid"]
        # Match: SR + eid (exakt oder Prefix, z.B. art_6/para_1 → art_6)
        if any(s.get("sr") == gt_sr and _eid_matches(s.get("eid", ""), gt_eid)
               for s in sources if s.get("sr") and s.get("eid")):
            matched.append(gt)
        # Fallback micro: nur eid
        elif not any(s.get("sr") for s in sources) and \
             any(_eid_matches(s.get("eid", ""), gt_eid) for s in sources if s.get("eid")):
            matched.append(gt)

    n_expected = len(ground_truth)
    n_matched = len(matched)
    recall = n_matched / n_expected if n_expected > 0 else 0.0

    # Precision: Wie viele der returned Sources sind relevant?
    expected_srs = {gt["sr"] for gt in ground_truth}
    expected_pairs = {(gt["sr"], gt["eid"]) for gt in ground_truth}

    n_retrieved = len(sources)
    if n_retrieved > 0:
        precision_law = sum(1 for s in sources if s.get("sr") in expected_srs) / n_retrieved
        precision_art = sum(1 for s in sources if any(
            s.get("sr") == gt_sr and _eid_matches(s.get("eid", ""), gt_eid)
            for gt_sr, gt_eid in expected_pairs
        )) / n_retrieved
    else:
        precision_law = 0.0
        precision_art = 0.0

    return {
        "hit": n_matched == n_expected,  # Alle gefunden
        "candidate_match": n_matched > 0,  # Mindestens eine gefunden
        "norm_distance": 0 if n_matched == n_expected else 4,
        "recall": round(recall, 4),
        "precision_law": round(precision_law, 4),
        "precision_art": round(precision_art, 4),
        "matched_norms": matched,
        "expected_norms_count": n_expected,
    }


# ══════════════════════════════════════════════════════════════════
#  CSV-Zeile schreiben
# ══════════════════════════════════════════════════════════════════

def ensure_csv_header(results_dir: Path, csv_file: Path):
    """Erstellt CSV-Datei mit Header falls sie nicht existiert."""
    results_dir.mkdir(parents=True, exist_ok=True)
    if not csv_file.exists():
        with open(csv_file, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
            writer.writeheader()


def append_csv_row(row: dict, csv_file: Path):
    """Hängt eine Zeile an die CSV-Datei an."""
    with open(csv_file, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS, extrasaction="ignore")
        writer.writerow(row)


# ══════════════════════════════════════════════════════════════════
#  Experiment-Mapping
# ══════════════════════════════════════════════════════════════════

def infer_experiment(system: str, dataset: str) -> str:
    """Leitet das Experiment aus System + Dataset ab."""
    is_micro = "micro" in system
    if dataset in ("enG", "test"):
        return "EXP1" if is_micro else "EXP2"
    elif dataset == "cross_law":
        return "EXP4" if is_micro else "EXP3"
    return "UNKNOWN"


# ══════════════════════════════════════════════════════════════════
#  Hauptlogik
# ══════════════════════════════════════════════════════════════════

def run_experiment(
    system: str,
    dataset: str,
    model_key: str,
    run_id: str,
    questions_file: str | None = None,
    verbose: bool = True,
) -> list[dict]:
    """Führt ein komplettes Experiment durch.

    Returns: Liste aller Ergebnis-Dicts.
    """
    _load_env()

    # Test-Runs → results/test/, echte Runs → results/runs/
    results_dir = RESULTS_TEST if dataset == "test" else RESULTS_RUNS
    csv_file = results_dir / "all_results.csv"
    ensure_csv_header(results_dir, csv_file)

    model_name = MODELS[model_key]
    # Dynamisch config.LLM_MODEL setzen, damit (re-)importierte RAG-Module
    # das richtige Modell verwenden (Flash vs Lite).
    _config_module.LLM_MODEL = model_name
    experiment = infer_experiment(system, dataset)
    caller = SYSTEM_CALLERS[system]

    # Fragen laden
    questions = load_questions(dataset, questions_file)
    n = len(questions)

    if verbose:
        print(f"\n{'═' * 60}")
        print(f"  Experiment: {experiment}")
        print(f"  System:     {system}")
        print(f"  Modell:     {model_name} ({model_key})")
        print(f"  Datensatz:  {dataset} ({n} Fragen)")
        print(f"  Run-ID:     {run_id}")
        print(f"{'═' * 60}\n")

    # Ergebnis-Ordner – Struktur: {model}/r{N}/{system}_{dataset}/[questions_X]/
    # run_id hat Format "{system}_{dataset}_{model}_r{N}"
    run_nr = run_id.rsplit("_r", 1)[-1]  # z.B. "1"
    config_name = f"{system}_{dataset}"             # z.B. "micro-vRAG_enG"
    run_base = results_dir / model_key / f"r{run_nr}" / config_name
    run_dir = run_base
    if questions_file:
        run_dir = run_dir / Path(questions_file).stem   # z.B. "questions_1"
    run_dir.mkdir(parents=True, exist_ok=True)

    # Meta-Daten speichern
    meta = {
        "run_id": run_id,
        "experiment": experiment,
        "system": system,
        "model": model_key,
        "model_name": model_name,
        "dataset": dataset,
        "questions_file": questions_file,
        "n_questions": n,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    meta_file = run_base / "meta.json"
    if not meta_file.exists():
        meta_file.write_text(json.dumps(meta, indent=2, ensure_ascii=False))

    all_results = []
    skipped = 0

    for i, q in enumerate(questions, 1):
        qid = q["id"]

        # ── Resume: vorhandene Ergebnisse überspringen ──
        json_path = run_dir / f"{qid}.json"
        if json_path.exists():
            skipped += 1
            if verbose:
                print(f"  [{i}/{n}] {qid}: ⏭ übersprungen (existiert bereits)")
            try:
                existing = json.loads(json_path.read_text())
                row_from_file = {col: existing.get(col, "") for col in CSV_COLUMNS}
                all_results.append(row_from_file)
            except Exception:
                pass
            continue

        if verbose:
            print(f"  [{i}/{n}] {qid}: {q['question'][:60]}...", end=" ", flush=True)

        row = {
            "run_id": run_id,
            "experiment": experiment,
            "system": system,
            "model": model_key,
            "model_name": model_name,
            "questions_file": q.get("_source_file", questions_file or ""),
            "question_id": qid,
            "level": q["level"],
            "question": q["question"],
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

        try:
            t0 = time.time()
            pool = ThreadPoolExecutor(max_workers=1)
            future = pool.submit(caller, q["question"])
            try:
                result = future.result(timeout=QUESTION_TIMEOUT_S)
            finally:
                pool.shutdown(wait=False, cancel_futures=True)
            elapsed = time.time() - t0

            # Matching
            matching = match_ground_truth(result, q["ground_truth"])

            # CSV-Zeile füllen
            row.update({
                "hit": int(matching["hit"]),
                "candidate_match": int(matching["candidate_match"]),
                "norm_distance": matching["norm_distance"],
                "recall": matching["recall"],
                "precision_law": matching["precision_law"],
                "precision_art": matching["precision_art"],
                "matched_norms": json.dumps(matching["matched_norms"], ensure_ascii=False),
                "expected_norms_count": matching["expected_norms_count"],
                "total_tokens": result.get("tokens", {}).get("total", 0),
                "input_tokens": result.get("tokens", {}).get("input", 0),
                "output_tokens": result.get("tokens", {}).get("output", 0),
                "total_duration_s": round(result.get("timing", {}).get("total_s", elapsed), 3),
                "total_tool_calls": result.get("tool_calls", 0),
                "loops": result.get("loops", 0),
                "error": 0,
                "error_message": "",
            })

            # Reichhaltiges JSON pro Frage
            detailed = {
                **row,
                "ground_truth": q["ground_truth"],
                "sources": result.get("sources", []),
                "answer": result.get("answer", ""),
                "tool_log": result.get("tool_log", []),
                "usage_by_agent": result.get("usage_by_agent", {}),
            }

            if verbose:
                r = matching["recall"]
                n_m = len(matching["matched_norms"])
                n_e = matching["expected_norms_count"]
                icon = "✅" if r == 1.0 else "⚠️" if r > 0 else "❌"
                dur = row["total_duration_s"]
                tok = row["total_tokens"]
                print(f"{icon} {dur:.1f}s {tok:,}tok  recall={r:.2f} ({n_m}/{n_e} Normen)")

        except Exception as e:
            is_timeout = isinstance(e, (FuturesTimeoutError, TimeoutError))
            err_msg = f"TIMEOUT nach {QUESTION_TIMEOUT_S}s" if is_timeout else str(e)[:500]
            row.update({
                "hit": 0,
                "candidate_match": 0,
                "norm_distance": 4,
                "recall": 0.0,
                "precision_law": 0.0,
                "precision_art": 0.0,
                "matched_norms": "[]",
                "expected_norms_count": len(q["ground_truth"]),
                "total_tokens": 0,
                "input_tokens": 0,
                "output_tokens": 0,
                "total_duration_s": round(time.time() - t0, 3) if 't0' in dir() else 0,
                "total_tool_calls": 0,
                "loops": 0,
                "error": 1,
                "error_message": err_msg,
            })

            detailed = {
                **row,
                "ground_truth": q["ground_truth"],
                "sources": [],
                "answer": "",
                "traceback": traceback.format_exc(),
            }

            if verbose:
                print(f"{'⏱️ TIMEOUT' if is_timeout else '💥 ERROR'}: {err_msg}")

        # Speichern
        json_path = run_dir / f"{qid}.json"
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(detailed, indent=2, ensure_ascii=False, default=str))
        append_csv_row(row, csv_file)
        all_results.append(row)

    # ── Zusammenfassung ──────────────────────────────────────────
    if verbose:
        n_total = len(all_results)
        n_hit = sum(1 for r in all_results if r.get("hit"))
        n_err = sum(1 for r in all_results if r.get("error"))
        avg_tok = sum(r.get("total_tokens", 0) for r in all_results) / n_total if n_total else 0
        avg_dur = sum(r.get("total_duration_s", 0) for r in all_results) / n_total if n_total else 0
        avg_recall = sum(r.get("recall", 0) for r in all_results) / n_total if n_total else 0
        total_matched = sum(
            len(json.loads(r["matched_norms"])) if isinstance(r["matched_norms"], str)
            else len(r["matched_norms"])
            for r in all_results
        )
        total_expected = sum(r.get("expected_norms_count", 1) for r in all_results)
        print(f"\n{'─' * 60}")
        if skipped:
            print(f"  Übersprungen: {skipped}/{n} (bereits vorhanden)")
        print(f"  Normen:     {total_matched}/{total_expected} gefunden ({total_matched/total_expected*100:.0f}%)" if total_expected else "")
        print(f"  Ø Recall:   {avg_recall:.2f}")
        print(f"  Vollst.:    {n_hit}/{n_total} Fragen alle Normen ({n_hit/n_total*100:.0f}%)" if n_total else "")
        print(f"  Errors:     {n_err}/{n_total}")
        print(f"  Ø Tokens:   {avg_tok:,.0f}")
        print(f"  Ø Latenz:   {avg_dur:.1f}s")
        print(f"  Ergebnisse: {run_dir}")
        print(f"  CSV:        {csv_file}")
        print(f"{'─' * 60}\n")

    return all_results


# ── CLI ──────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="Fedlex RAG Experiment Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--system", required=True, choices=SYSTEMS,
                        help="RAG-System")
    parser.add_argument("--dataset", required=True, choices=["test", "enG", "cross_law"],
                        help="Datensatz")
    parser.add_argument("--model", required=True, choices=["flash", "lite"],
                        help="LLM-Variante")
    parser.add_argument("--run-id", required=True,
                        help="Eindeutiger Bezeichner für diesen Durchlauf")
    parser.add_argument("--questions", default=None,
                        help="Spezifische Frage-Datei (z.B. questions_1.json)")
    parser.add_argument("--quiet", action="store_true",
                        help="Keine Konsolen-Ausgabe")

    args = parser.parse_args()
    run_experiment(
        system=args.system,
        dataset=args.dataset,
        model_key=args.model,
        run_id=args.run_id,
        questions_file=args.questions,
        verbose=not args.quiet,
    )


if __name__ == "__main__":
    main()
