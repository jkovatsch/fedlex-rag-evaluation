#!/usr/bin/env python3
"""
calc_metrics.py – Berechnet Metriken aus Experiment-Ergebnissen.
================================================================

Liest die CSV-Datei (all_results.csv) und berechnet aggregierte
Metriken pro Experiment/System/Level.

Usage:
  python evaluation/analysis/metrics.py                          # Alle Runs
  python evaluation/analysis/metrics.py --run-id smoke_001       # Ein Run
  python evaluation/analysis/metrics.py --aggregate exp1_flash_r1 exp1_flash_r2 ...  # Varianz
"""

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent  # analysis/ → evaluation/ → Projekt-Root
RESULTS_BASE = ROOT / "evaluation" / "results"


def _resolve_paths(scope: str = "runs") -> tuple[Path, Path, Path]:
    """Gibt (results_dir, csv_file, analysis_dir) für den gewählten Scope zurück."""
    results_dir = RESULTS_BASE / scope
    analysis_dir = RESULTS_BASE / "analysis"
    return results_dir, results_dir / "all_results.csv", analysis_dir


def load_data(run_ids: list[str] | None = None, scope: str = "runs") -> pd.DataFrame:
    """Lädt CSV und filtert optional auf bestimmte Runs."""
    _, csv_file, _ = _resolve_paths(scope)
    if not csv_file.exists():
        print(f"Keine Ergebnisse gefunden: {csv_file}")
        sys.exit(1)

    df = pd.read_csv(csv_file)

    # Types sicherstellen
    for col in ["hit", "candidate_match", "error"]:
        if col in df.columns:
            df[col] = df[col].astype(int)
    for col in ["recall", "precision_law", "precision_art", "total_duration_s"]:
        if col in df.columns:
            df[col] = df[col].astype(float)

    if run_ids:
        df = df[df["run_id"].isin(run_ids)]

    return df


# ══════════════════════════════════════════════════════════════════
#  Dimension 1: Retrieval-Effektivität
# ══════════════════════════════════════════════════════════════════

def calc_effectiveness(df: pd.DataFrame) -> dict:
    """Berechnet D1-Metriken pro System × Level.  Recall ist Primärmetrik."""
    groups = df.groupby(["experiment", "system", "model", "level"])

    results = {}
    for name, group in groups:
        n = len(group)
        key = f"{name[0]}_{name[1]}_{name[2]}_{name[3]}"

        metrics = {
            "experiment": name[0],
            "system": name[1],
            "model": name[2],
            "level": name[3],
            "n": n,
            # Recall (Primärmetrik)
            "recall_mean": round(group["recall"].mean(), 4),
            "recall_perfect": int((group["recall"] == 1.0).sum()),
            # Hit@1 (vRAG) / Found Rate (graphRAG)
            "hit_at_1": round(group["hit"].mean(), 4),
            "hit_at_1_count": int(group["hit"].sum()),
            # Candidate Match
            "candidate_match_rate": round(group["candidate_match"].mean(), 4),
            # Norm Distance Verteilung
            "norm_distance_dist": group["norm_distance"].value_counts().sort_index().to_dict(),
            "norm_distance_median": int(group["norm_distance"].median()),
            # Context Precision
            "precision_law_mean": round(group["precision_law"].mean(), 4),
            "precision_art_mean": round(group["precision_art"].mean(), 4),
            # Fehlerrate
            "error_rate": round(group["error"].mean(), 4),
        }
        results[key] = metrics

    return results


# ══════════════════════════════════════════════════════════════════
#  Dimension 2a: Robustheit – Sprachkomplexität (Level A/B/C)
# ══════════════════════════════════════════════════════════════════

def calc_robustness(df: pd.DataFrame) -> dict:
    """Berechnet Δ Recall zwischen Sprachlevels."""
    results = {}

    for (exp, sys_name, model), group in df.groupby(["experiment", "system", "model"]):
        recall_by_level = group.groupby("level")["recall"].mean()

        if "A" in recall_by_level.index and "C" in recall_by_level.index:
            recall_a = recall_by_level["A"]
            recall_c = recall_by_level["C"]
            delta = (recall_a - recall_c) / recall_a * 100 if recall_a > 0 else 0
        else:
            recall_a = recall_c = delta = None

        key = f"{exp}_{sys_name}_{model}"
        results[key] = {
            "experiment": exp,
            "system": sys_name,
            "model": model,
            "recall_by_level": {k: round(v, 4) for k, v in recall_by_level.to_dict().items()},
            "delta_recall_A_C": round(delta, 1) if delta is not None else None,
        }

    return results


# ══════════════════════════════════════════════════════════════════
#  Dimension 2b: Robustheit – Formulierungsvarianten (q1→q4)
# ══════════════════════════════════════════════════════════════════

VARIANT_LABELS = {
    "questions_1.json": "q1 (formal)",
    "questions_2.json": "q2 (standard)",
    "questions_3.json": "q3 (umgangssp.)",
    "questions_4.json": "q4 (Tippfehler)",
}


def calc_formulation_robustness(df: pd.DataFrame) -> dict:
    """Berechnet Δ Recall über Formulierungsvarianten (questions_1→4)."""
    results = {}

    for (exp, sys_name, model), group in df.groupby(["experiment", "system", "model"]):
        variants = sorted(group["questions_file"].unique())
        eng_variants = [v for v in variants if v in VARIANT_LABELS]
        if len(eng_variants) < 2:
            continue

        recall_by_variant = {}
        for v in eng_variants:
            vg = group[group["questions_file"] == v]
            recall_by_variant[v] = round(vg["recall"].mean(), 4)

        r_q1 = recall_by_variant.get("questions_1.json")
        r_q4 = recall_by_variant.get("questions_4.json")
        if r_q1 is not None and r_q4 is not None and r_q1 > 0:
            delta = (r_q1 - r_q4) / r_q1 * 100
        else:
            delta = None

        key = f"{exp}_{sys_name}_{model}"
        results[key] = {
            "experiment": exp,
            "system": sys_name,
            "model": model,
            "n_variants": len(eng_variants),
            "recall_by_variant": recall_by_variant,
            "delta_recall_q1_q4": round(delta, 1) if delta is not None else None,
        }

    return results


# ══════════════════════════════════════════════════════════════════
#  Dimension 3: Kosten & Effizienz
# ══════════════════════════════════════════════════════════════════

def calc_efficiency(df: pd.DataFrame) -> dict:
    """Berechnet D3-Metriken (nur über erfolgreiche Runs)."""
    results = {}

    for (exp, sys_name, model), group in df.groupby(["experiment", "system", "model"]):
        ok = group[group["error"] == 0]
        n_ok = len(ok)

        key = f"{exp}_{sys_name}_{model}"
        results[key] = {
            "experiment": exp,
            "system": sys_name,
            "model": model,
            "n_total": len(group),
            "n_ok": n_ok,
            "error_rate": round(group["error"].mean(), 4),
        }

        if n_ok > 0:
            results[key].update({
                "tokens_mean": round(ok["total_tokens"].mean(), 0),
                "tokens_std": round(ok["total_tokens"].std(), 0) if n_ok > 1 else 0,
                "tokens_median": round(ok["total_tokens"].median(), 0),
                "latency_mean_s": round(ok["total_duration_s"].mean(), 2),
                "latency_std_s": round(ok["total_duration_s"].std(), 2) if n_ok > 1 else 0,
                "latency_median_s": round(ok["total_duration_s"].median(), 2),
                "tool_calls_mean": round(ok["total_tool_calls"].mean(), 1),
                "loops_mean": round(ok["loops"].mean(), 2),
            })

    return results


# ══════════════════════════════════════════════════════════════════
#  Dimension 4: Reproduzierbarkeit (über mehrere Runs)
# ══════════════════════════════════════════════════════════════════

def calc_reproducibility(df: pd.DataFrame) -> dict | None:
    """Berechnet D4-Metriken wenn mehrere Runs vorhanden sind."""
    runs = df["run_id"].nunique()
    if runs < 2:
        return None

    results = {}

    for (exp, sys_name, model), group in df.groupby(["experiment", "system", "model"]):
        # Recall pro Run
        per_run = group.groupby("run_id")["recall"].mean()
        n_runs = len(per_run)

        if n_runs < 2:
            continue

        key = f"{exp}_{sys_name}_{model}"
        results[key] = {
            "experiment": exp,
            "system": sys_name,
            "model": model,
            "n_runs": n_runs,
            "recall_mean": round(per_run.mean(), 4),
            "recall_std": round(per_run.std(), 4),
            "recall_per_run": per_run.to_dict(),
        }

        # Frage-Level Recall-Varianz (Fragen mit >0.1 Schwankung = fragil)
        pivot = group.pivot_table(index="question_id", columns="run_id", values="recall", aggfunc="first")
        if len(pivot.columns) > 1:
            recall_range = pivot.max(axis=1) - pivot.min(axis=1)
            fragile = recall_range > 0.1
            results[key]["fragile_rate"] = round(fragile.mean(), 4)
            results[key]["fragile_questions"] = list(fragile[fragile].index)

    return results if results else None


# ══════════════════════════════════════════════════════════════════
#  Vergleichstabelle (System × Dataset)
# ══════════════════════════════════════════════════════════════════

def build_comparison_table(df: pd.DataFrame) -> pd.DataFrame:
    """Erstellt eine Vergleichstabelle: eine Zeile pro System × Dataset."""
    rows = []
    for (exp, sys_name, model), group in df.groupby(["experiment", "system", "model"]):
        ok = group[group["error"] == 0]
        n = len(group)
        n_ok = len(ok)
        row = {
            "experiment": exp,
            "system": sys_name,
            "model": model,
            "n": n,
            "recall_mean": round(group["recall"].mean(), 4),
            "recall_perfect": int((group["recall"] == 1.0).sum()),
            "hit_at_1": round(group["hit"].mean(), 4),
            "precision_law": round(ok["precision_law"].mean(), 4) if n_ok else None,
            "precision_art": round(ok["precision_art"].mean(), 4) if n_ok else None,
            "tokens_mean": round(ok["total_tokens"].mean(), 0) if n_ok else None,
            "latency_mean_s": round(ok["total_duration_s"].mean(), 2) if n_ok else None,
            "error_rate": round(group["error"].mean(), 4),
        }
        rows.append(row)
    return pd.DataFrame(rows)


def print_comparison_table(table: pd.DataFrame):
    """Gibt die Vergleichstabelle formatiert aus."""
    print("\n══════════════════════════════════════════════════════════════")
    print("  SYSTEM-VERGLEICH  (hit = Hit@1 für vRAG, Found Rate für graphRAG)")
    print("══════════════════════════════════════════════════════════════")
    cols = ["system", "experiment", "model", "n", "recall_mean",
            "hit_at_1", "precision_law", "precision_art", "tokens_mean", "latency_mean_s", "error_rate"]
    print(table[cols].to_string(index=False))
    print()


# ══════════════════════════════════════════════════════════════════
#  Zusammenfassung
# ══════════════════════════════════════════════════════════════════

def calc_all_metrics(run_ids: list[str] | None = None, scope: str = "runs") -> dict:
    """Berechnet alle Metriken und gibt Dict zurück."""
    df = load_data(run_ids, scope=scope)
    n = len(df)
    n_runs = df["run_id"].nunique()

    print(f"\n  Daten: {n} Zeilen, {n_runs} Run(s)")
    print(f"  Systeme: {sorted(df['system'].unique())}")
    print(f"  Experimente: {sorted(df['experiment'].unique())}")
    print()

    summary = {
        "meta": {
            "n_rows": n,
            "n_runs": n_runs,
            "run_ids": sorted(df["run_id"].unique()),
            "systems": sorted(df["system"].unique()),
            "experiments": sorted(df["experiment"].unique()),
        },
        "d1_effectiveness": calc_effectiveness(df),
        "d2a_robustness_level": calc_robustness(df),
        "d2b_robustness_formulation": calc_formulation_robustness(df),
        "d3_efficiency": calc_efficiency(df),
    }

    d4 = calc_reproducibility(df)
    if d4:
        summary["d4_reproducibility"] = d4

    # Vergleichstabelle
    comp = build_comparison_table(df)
    summary["comparison"] = comp.to_dict(orient="records")

    return summary, comp


def print_summary(summary: dict):
    """Gibt eine lesbare Zusammenfassung aus."""
    print("═" * 60)
    print("  RETRIEVAL METRIKEN")
    print("═" * 60)

    # D1: Effektivität
    print("\n── Dimension 1: Effektivität ──")
    for key, m in sorted(summary["d1_effectiveness"].items()):
        recall = m["recall_mean"]
        hit = m["hit_at_1"]
        n = m["n"]
        perf = m["recall_perfect"]
        err = m["error_rate"]
        hit_label = "Found" if "graph" in m["system"].lower() else "Hit@1"
        print(f"  {m['system']:20s} | {m['level']:5s} | "
              f"Recall={recall:.2f} ({perf}/{n} perfekt) | "
              f"{hit_label}={hit:.2f} | Err={err:.2f}")

    # D2a: Robustheit – Sprachkomplexität
    print("\n── Dimension 2a: Robustheit – Sprachkomplexität (Level A/B/C) ──")
    for key, m in sorted(summary["d2a_robustness_level"].items()):
        delta = m.get("delta_recall_A_C")
        levels = m.get("recall_by_level", {})
        level_str = " ".join(f"{k}={v:.2f}" for k, v in sorted(levels.items()))
        delta_str = f"Δ Recall(A→C)={delta:.1f}%" if delta is not None else "Δ n/a"
        print(f"  {m['system']:20s} | {m['experiment']:4s} | {level_str} | {delta_str}")

    # D2b: Robustheit – Formulierungsvarianten
    d2b = summary.get("d2b_robustness_formulation", {})
    if d2b:
        print("\n── Dimension 2b: Robustheit – Formulierung (q1=formal → q4=Tippfehler) ──")
        for key, m in sorted(d2b.items()):
            variants = m.get("recall_by_variant", {})
            var_str = " ".join(
                f"q{i}={variants.get(f'questions_{i}.json', 0):.2f}"
                for i in range(1, 5) if f"questions_{i}.json" in variants
            )
            delta = m.get("delta_recall_q1_q4")
            delta_str = f"Δ(q1→q4)={delta:.1f}%" if delta is not None else "Δ n/a"
            print(f"  {m['system']:20s} | {m['experiment']:4s} | {var_str} | {delta_str}")

    # D3: Effizienz
    print("\n── Dimension 3: Kosten & Effizienz ──")
    for key, m in sorted(summary["d3_efficiency"].items()):
        tok = m.get("tokens_mean", 0)
        lat = m.get("latency_mean_s", 0)
        tc = m.get("tool_calls_mean", 0)
        print(f"  {m['system']:20s} | {m['experiment']:4s} | Ø {tok:,.0f} tok | Ø {lat:.1f}s | "
              f"Ø {tc:.0f} tools | err={m['error_rate']:.2f}")

    # D4: Reproduzierbarkeit
    d4 = summary.get("d4_reproducibility")
    if d4:
        print("\n── Dimension 4: Reproduzierbarkeit ──")
        for key, m in sorted(d4.items()):
            mean = m["recall_mean"]
            std = m["recall_std"]
            frag = m.get("fragile_rate", 0)
            print(f"  {m['system']:20s} | Recall={mean:.2f}±{std:.2f} "
                  f"(n={m['n_runs']}) | Fragil={frag:.2f}")

    print()


# ── CLI ──────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Fedlex RAG Metriken-Rechner")
    parser.add_argument("--run-id", nargs="*", default=None,
                        help="Bestimmte Run-IDs (leer = alle)")
    parser.add_argument("--aggregate", nargs="+", default=None,
                        help="Mehrere Runs für Varianz-Berechnung")
    parser.add_argument("--scope", default="runs", choices=["test", "runs"],
                        help="test oder runs (default: runs)")
    parser.add_argument("--output", default=None,
                        help="JSON-Datei für Ergebnisse")

    args = parser.parse_args()
    run_ids = args.aggregate or args.run_id
    scope = args.scope
    results_dir, _, analysis_dir = _resolve_paths(scope)

    summary, comp = calc_all_metrics(run_ids, scope=scope)
    print_summary(summary)
    print_comparison_table(comp)

    # Speichern (in analysis/)
    out_path = args.output
    if not out_path:
        if run_ids and len(run_ids) == 1:
            out_path = analysis_dir / run_ids[0] / "metrics_summary.json"
        else:
            out_path = analysis_dir / "metrics_summary.json"
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False, default=str))
    print(f"  Gespeichert: {out_path}\n")


if __name__ == "__main__":
    main()
