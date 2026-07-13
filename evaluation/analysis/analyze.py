#!/usr/bin/env python3
"""
analyze.py – Tiefere Analyse der Experiment-Ergebnisse.
========================================================

Liest die CSV (all_results.csv), berechnet Metriken via metrics.py,
und erzeugt zusätzliche Analysen:
  - Per-Question Detailansicht  (detail_per_question.csv)
  - Source-Analyse aus JSONs     (source_analysis.json)
  - Vergleichstabelle            (comparison.csv)
  - Vollständiger Metriken-Dump  (metrics_summary.json)

Output landet in: evaluation/results/analysis/{scope}/

Usage:
  python evaluation/analysis/analyze.py --scope test
  python evaluation/analysis/analyze.py --scope runs
  python evaluation/analysis/analyze.py --scope runs --run-id exp1_flash_r1
"""

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import numpy as np

# ── Imports aus metrics.py ──────────────────────────────────────
from metrics import (
    ROOT, RESULTS_BASE,
    _resolve_paths, load_data,
    calc_all_metrics, print_summary,
    build_comparison_table, print_comparison_table,
)


# ══════════════════════════════════════════════════════════════════
#  1. Per-Question Detail
# ══════════════════════════════════════════════════════════════════

def detail_per_question(df: pd.DataFrame, out_dir: Path):
    """Erzeugt eine detaillierte CSV mit allen Fragen + Bewertung."""
    cols = [
        "run_id", "system", "model", "experiment", "questions_file",
        "question_id", "level",
        "recall", "hit", "candidate_match", "norm_distance",
        "precision_law", "precision_art",
        "matched_norms", "expected_norms_count",
        "total_tokens", "total_duration_s", "total_tool_calls", "loops",
        "error", "error_message",
    ]
    available = [c for c in cols if c in df.columns]
    detail = df[available].copy()
    detail = detail.sort_values(["system", "experiment", "level", "question_id"])

    path = out_dir / "detail_per_question.csv"
    detail.to_csv(path, index=False)
    print(f"  ✔ Per-Question Detail: {path}  ({len(detail)} Zeilen)")
    return detail


# ══════════════════════════════════════════════════════════════════
#  2. Source-Analyse (aus JSON-Rohdaten)
# ══════════════════════════════════════════════════════════════════

def analyze_sources(scope: str, out_dir: Path):
    """Analysiert die JSON-Rohdaten: welche Quellen wurden geliefert?"""
    results_dir = RESULTS_BASE / scope
    json_files = sorted(results_dir.rglob("*.json"))
    # meta.json ausschliessen
    json_files = [f for f in json_files if f.name != "meta.json"]

    if not json_files:
        print("  ⚠ Keine JSON-Rohdaten gefunden – Source-Analyse übersprungen")
        return None

    records = []
    for jf in json_files:
        try:
            data = json.loads(jf.read_text())
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue

        sources = data.get("sources", [])
        gt = data.get("ground_truth", [])
        q_id = data.get("question_id", jf.stem)
        system = data.get("system", "?")

        records.append({
            "question_id": q_id,
            "system": system,
            "n_sources": len(sources),
            "n_ground_truth": len(gt),
            "sources_sr": sorted({s.get("sr", "") for s in sources} - {""}),
            "sources_eids": [s.get("eid", "") for s in sources[:10]],  # Top 10
            "gt_norms": [f"{g.get('sr','')}/{g.get('eid','')}" for g in gt],
            "top1_distance": sources[0].get("distance") if sources else None,
            "recall": data.get("recall", 0),
            "hit": data.get("hit", 0),
        })

    if not records:
        print("  ⚠ Keine verwertbaren JSON-Rohdaten")
        return None

    path = out_dir / "source_analysis.json"
    path.write_text(json.dumps(records, indent=2, ensure_ascii=False, default=str))
    print(f"  ✔ Source-Analyse: {path}  ({len(records)} Fragen)")
    return records


# ══════════════════════════════════════════════════════════════════
#  3. Fehler-Analyse
# ══════════════════════════════════════════════════════════════════

def analyze_errors(df: pd.DataFrame, out_dir: Path):
    """Listet alle fehlerhaften Fragen auf."""
    errors = df[df["error"] == 1].copy()
    cols = ["run_id", "system", "question_id", "level", "error_message"]
    available = [c for c in cols if c in errors.columns]
    path = out_dir / "errors.csv"

    if errors.empty:
        # Leere CSV schreiben (nur Header), damit keine stale Datei verbleibt
        pd.DataFrame(columns=available).to_csv(path, index=False)
        print("  ✔ Keine Fehler gefunden")
        return None

    errors[available].to_csv(path, index=False)
    print(f"  ✔ Fehler-Analyse: {path}  ({len(errors)} Fehler)")
    return errors


# ══════════════════════════════════════════════════════════════════
#  4. Recall-Verteilung
# ══════════════════════════════════════════════════════════════════

def analyze_recall_distribution(df: pd.DataFrame, out_dir: Path):
    """Recall-Verteilung pro System."""
    rows = []
    for system, group in df.groupby("system"):
        n = len(group)
        recall_0 = int((group["recall"] == 0).sum())
        recall_partial = int(((group["recall"] > 0) & (group["recall"] < 1)).sum())
        recall_1 = int((group["recall"] == 1).sum())
        rows.append({
            "system": system,
            "n": n,
            "recall=0": recall_0,
            "0<recall<1": recall_partial,
            "recall=1": recall_1,
            "pct_perfect": round(recall_1 / n * 100, 1) if n else 0,
            "pct_zero": round(recall_0 / n * 100, 1) if n else 0,
            "recall_mean": round(group["recall"].mean(), 4),
            "recall_median": round(group["recall"].median(), 4),
            "recall_std": round(group["recall"].std(), 4) if n > 1 else 0,
        })

    table = pd.DataFrame(rows)
    path = out_dir / "recall_distribution.csv"
    table.to_csv(path, index=False)

    print(f"\n  ── Recall-Verteilung ──")
    for _, r in table.iterrows():
        print(f"  {r['system']:20s} | "
              f"Ø {r['recall_mean']:.2f} | "
              f"perfekt={r['recall=1']}/{r['n']} ({r['pct_perfect']}%) | "
              f"null={r['recall=0']}/{r['n']} ({r['pct_zero']}%)")
    print(f"  → {path}")
    return table


# ══════════════════════════════════════════════════════════════════
#  5. Token-Effizienz pro Recall-Punkt
# ══════════════════════════════════════════════════════════════════

def analyze_efficiency_per_recall(df: pd.DataFrame, out_dir: Path):
    """Tokens pro Recall-Punkt – Kosten-Nutzen-Verhältnis."""
    ok = df[df["error"] == 0].copy()
    if ok.empty:
        return None

    rows = []
    for system, group in ok.groupby("system"):
        recall_mean = group["recall"].mean()
        tokens_mean = group["total_tokens"].mean()
        latency_mean = group["total_duration_s"].mean()

        # Tokens pro Recall-Punkt (recall=0 → inf)
        tok_per_recall = tokens_mean / recall_mean if recall_mean > 0 else float("inf")
        lat_per_recall = latency_mean / recall_mean if recall_mean > 0 else float("inf")

        rows.append({
            "system": system,
            "recall_mean": round(recall_mean, 4),
            "tokens_mean": round(tokens_mean, 0),
            "latency_mean_s": round(latency_mean, 2),
            "tokens_per_recall_point": round(tok_per_recall, 0),
            "latency_per_recall_point_s": round(lat_per_recall, 2),
        })

    table = pd.DataFrame(rows)
    path = out_dir / "efficiency_per_recall.csv"
    table.to_csv(path, index=False)
    print(f"\n  ── Kosten pro Recall-Punkt ──")
    for _, r in table.iterrows():
        print(f"  {r['system']:20s} | "
              f"Ø {r['tokens_mean']:,.0f} tok / Recall={r['recall_mean']:.2f} "
              f"→ {r['tokens_per_recall_point']:,.0f} tok/Recall")
    print(f"  → {path}")
    return table


# ══════════════════════════════════════════════════════════════════
#  Hauptroutine
# ══════════════════════════════════════════════════════════════════

def run_analysis(scope: str = "test", run_ids: list[str] | None = None):
    """Führt alle Analysen aus und speichert in analysis/{scope}/."""
    _, _, analysis_dir = _resolve_paths(scope)
    analysis_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n{'═' * 60}")
    print(f"  ANALYSE  (scope={scope})")
    print(f"  Output → {analysis_dir}")
    print(f"{'═' * 60}\n")

    # Daten laden
    df = load_data(run_ids, scope=scope)
    print(f"  Daten: {len(df)} Zeilen, {df['run_id'].nunique()} Run(s)")
    print(f"  Systeme: {sorted(df['system'].unique())}")

    # 1. Metriken (via metrics.py)
    print(f"\n── Metriken ──")
    summary, comp = calc_all_metrics(run_ids, scope=scope)
    print_summary(summary)

    # Metriken speichern
    metrics_path = analysis_dir / "metrics_summary.json"
    metrics_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False, default=str))
    print(f"  ✔ Metriken: {metrics_path}")

    # Vergleichstabelle
    print_comparison_table(comp)
    comp_path = analysis_dir / "comparison.csv"
    comp.to_csv(comp_path, index=False)
    print(f"  ✔ Vergleichstabelle: {comp_path}")

    # 2. Per-Question Detail
    print(f"\n── Per-Question Detail ──")
    detail_per_question(df, analysis_dir)

    # 3. Source-Analyse
    print(f"\n── Source-Analyse ──")
    analyze_sources(scope, analysis_dir)

    # 4. Fehler-Analyse
    print(f"\n── Fehler ──")
    analyze_errors(df, analysis_dir)

    # 5. Recall-Verteilung
    analyze_recall_distribution(df, analysis_dir)

    # 6. Effizienz pro Recall
    analyze_efficiency_per_recall(df, analysis_dir)

    print(f"\n{'═' * 60}")
    print(f"  Fertig. Alle Ergebnisse in: {analysis_dir}")
    print(f"{'═' * 60}\n")


# ── CLI ──────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Fedlex RAG Analyse")
    parser.add_argument("--scope", default="runs", choices=["test", "runs"],
                        help="test oder runs (default: runs)")
    parser.add_argument("--run-id", nargs="*", default=None,
                        help="Bestimmte Run-IDs (leer = alle)")
    args = parser.parse_args()

    run_analysis(scope=args.scope, run_ids=args.run_id)


if __name__ == "__main__":
    main()
