#!/usr/bin/env python3
"""
error_analysis.py – Fehleranalyse über alle Experiment-Ergebnisse.
===================================================================

Analysiert Fehler (Timeouts, API-Fehler) in den Experiment-Daten und
erzeugt strukturierte Outputs für die Datenqualitäts-Bewertung.

Output:
  - error_summary.csv          Fehlerrate pro System × Modell × Level × Run
  - error_by_question.csv      Welche Fragen scheitern wie oft? (Repeat Offenders)
  - error_by_type.csv          Fehlertypen (Timeout, Agent-Timeout, API-Fehler)
  - error_overview.json        Kompakter Überblick für programmatischen Zugriff
  - Konsolenausgabe            Zusammenfassung mit Interpretationen

Usage:
  python evaluation/analysis/data_quality/error_analyse/error_analysis.py
  python evaluation/analysis/data_quality/error_analyse/error_analysis.py --scope test
"""

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import numpy as np

# ── Projekt-Root ──────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(ROOT))

RESULTS_BASE = ROOT / "evaluation" / "results"

# ── Farb-Helpers ──────────────────────────────────────────────────
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"


# ══════════════════════════════════════════════════════════════════
#  Daten laden
# ══════════════════════════════════════════════════════════════════

def load_data(scope: str) -> pd.DataFrame:
    csv_path = RESULTS_BASE / scope / "all_results.csv"
    if not csv_path.exists():
        print(f"  {RED}✗{RESET} CSV nicht gefunden: {csv_path}")
        sys.exit(1)

    df = pd.read_csv(csv_path)
    df["run_nr"] = df["run_id"].str.extract(r"_r(\d+)$").astype(int)
    df["dataset"] = df["run_id"].apply(
        lambda x: "cross_law" if "cross_law" in x else "enG"
    )
    # Fehlertyp klassifizieren
    df["error_type"] = df.apply(_classify_error, axis=1)
    return df


def _classify_error(row) -> str:
    if not row.get("error"):
        return "ok"
    msg = str(row.get("error_message", ""))
    if "TIMEOUT nach" in msg:
        return "pipeline_timeout"
    if "hat nach 120s nicht geantwortet" in msg:
        agent = msg.split(":")[0].strip()
        return f"agent_timeout_{agent}"
    if "DEADLINE_EXCEEDED" in msg or "504" in msg:
        return "api_deadline"
    return "other"


# ══════════════════════════════════════════════════════════════════
#  Analyse 1: Übersicht
# ══════════════════════════════════════════════════════════════════

def analyse_overview(df: pd.DataFrame) -> dict:
    """Kompakte Gesamtübersicht."""
    total = len(df)
    errors = int(df["error"].sum())
    return {
        "total_rows": total,
        "total_errors": errors,
        "error_rate": round(errors / total, 4) if total else 0,
        "systems": sorted(df["system"].unique().tolist()),
        "models": sorted(df["model"].unique().tolist()),
        "runs_per_config": int(df["run_nr"].max()),
        "datasets": sorted(df["dataset"].unique().tolist()),
    }


# ══════════════════════════════════════════════════════════════════
#  Analyse 2: Fehlerrate pro System × Modell × Level × Run
# ══════════════════════════════════════════════════════════════════

def analyse_error_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Fehlerrate aggregiert nach System, Modell, Dataset, Level."""
    grouped = (
        df.groupby(["system", "model", "dataset", "level"])
        .agg(
            total=("error", "count"),
            errors=("error", "sum"),
        )
        .reset_index()
    )
    grouped["error_rate"] = (grouped["errors"] / grouped["total"]).round(4)
    grouped = grouped.sort_values(
        ["system", "model", "dataset", "level"]
    )
    return grouped


def analyse_error_by_run(df: pd.DataFrame) -> pd.DataFrame:
    """Fehlerrate pro System × Modell × Run-Nr (Varianz über Runs)."""
    grouped = (
        df.groupby(["system", "model", "dataset", "run_nr"])
        .agg(
            total=("error", "count"),
            errors=("error", "sum"),
        )
        .reset_index()
    )
    grouped["error_rate"] = (grouped["errors"] / grouped["total"]).round(4)
    return grouped


# ══════════════════════════════════════════════════════════════════
#  Analyse 3: Fehlertypen
# ══════════════════════════════════════════════════════════════════

def analyse_error_types(df: pd.DataFrame) -> pd.DataFrame:
    """Aufschlüsselung nach Fehlertyp."""
    errs = df[df["error"] == 1]
    if errs.empty:
        return pd.DataFrame()

    grouped = (
        errs.groupby(["system", "model", "error_type"])
        .size()
        .reset_index(name="count")
    )
    total_per = (
        errs.groupby(["system", "model"])
        .size()
        .reset_index(name="total_errors")
    )
    grouped = grouped.merge(total_per, on=["system", "model"])
    grouped["share"] = (grouped["count"] / grouped["total_errors"]).round(3)
    return grouped.sort_values(["system", "model", "count"], ascending=[True, True, False])


# ══════════════════════════════════════════════════════════════════
#  Analyse 4: Repeat Offenders (Fragen die oft scheitern)
# ══════════════════════════════════════════════════════════════════

def analyse_repeat_offenders(df: pd.DataFrame) -> pd.DataFrame:
    """Welche Fragen scheitern am häufigsten?"""
    errs = df[df["error"] == 1]
    if errs.empty:
        return pd.DataFrame()

    grouped = (
        errs.groupby(["system", "model", "question_id", "level"])
        .agg(
            fail_count=("error", "sum"),
            fail_runs=("run_nr", lambda x: sorted(x.tolist())),
        )
        .reset_index()
    )

    # Wie oft wurde die Frage insgesamt versucht?
    attempts = (
        df.groupby(["system", "model", "question_id", "level"])
        .size()
        .reset_index(name="total_attempts")
    )
    grouped = grouped.merge(attempts, on=["system", "model", "question_id", "level"])
    grouped["fail_rate"] = (grouped["fail_count"] / grouped["total_attempts"]).round(3)
    grouped["fail_runs"] = grouped["fail_runs"].apply(
        lambda x: ",".join(f"r{r}" for r in x)
    )
    return grouped.sort_values("fail_count", ascending=False)


# ══════════════════════════════════════════════════════════════════
#  Analyse 5: Fehler-Konzentration
# ══════════════════════════════════════════════════════════════════

def analyse_concentration(df: pd.DataFrame) -> dict:
    """Wie konzentriert sind die Fehler? Wenige Fragen oder breit gestreut?"""
    errs = df[df["error"] == 1]
    if errs.empty:
        return {"total_errors": 0}

    result = {}
    for (sys, model), group in errs.groupby(["system", "model"]):
        key = f"{sys}_{model}"
        q_counts = group.groupby("question_id").size()
        n_questions_with_errors = len(q_counts)
        total_questions = df[(df["system"] == sys) & (df["model"] == model)]["question_id"].nunique()

        result[key] = {
            "total_errors": int(len(group)),
            "unique_questions_affected": n_questions_with_errors,
            "total_unique_questions": total_questions,
            "question_coverage": round(n_questions_with_errors / total_questions, 3),
            "top_3_offenders": [
                {"question": q, "count": int(c)}
                for q, c in q_counts.sort_values(ascending=False).head(3).items()
            ],
            "errors_in_top_3_pct": round(
                q_counts.sort_values(ascending=False).head(3).sum() / len(group), 3
            ),
        }
    return result


# ══════════════════════════════════════════════════════════════════
#  Konsolen-Report
# ══════════════════════════════════════════════════════════════════

def print_report(df: pd.DataFrame, overview: dict, summary: pd.DataFrame,
                 types_df: pd.DataFrame, offenders: pd.DataFrame,
                 concentration: dict):
    print(f"\n{'=' * 64}")
    print(f"  FEHLERANALYSE")
    print(f"{'=' * 64}\n")

    # ── Übersicht ─────────────────────────────────────────────
    total = overview["total_rows"]
    errs = overview["total_errors"]
    rate = overview["error_rate"]
    color = GREEN if rate < 0.05 else YELLOW if rate < 0.10 else RED
    print(f"  Gesamt:      {total} Einträge, {color}{errs} Fehler ({rate:.1%}){RESET}")
    print(f"  Systeme:     {', '.join(overview['systems'])}")
    print(f"  Modelle:     {', '.join(overview['models'])}")
    print(f"  Runs:        r1–r{overview['runs_per_config']}")

    # ── Fehlerrate pro System × Modell ────────────────────────
    print(f"\n  {BOLD}── Fehlerrate pro System × Modell ──{RESET}\n")
    sys_model = (
        df.groupby(["system", "model"])["error"]
        .agg(["sum", "count", "mean"])
        .round(4)
    )
    for (sys, mod), row in sys_model.iterrows():
        rate = row["mean"]
        color = GREEN if rate == 0 else YELLOW if rate < 0.10 else RED
        bar = "█" * int(rate * 40)
        print(f"    {sys:20s} × {mod:6s}: {color}{rate:6.1%}{RESET}  "
              f"({int(row['sum']):3d}/{int(row['count']):3d})  {DIM}{bar}{RESET}")

    # ── Fehlerrate nach Level (nur Systeme mit Fehlern) ───────
    print(f"\n  {BOLD}── Fehlerrate nach Sprachlevel (nur fehlerhafte Systeme) ──{RESET}\n")
    for (sys, mod), grp in df.groupby(["system", "model"]):
        if grp["error"].sum() == 0:
            continue
        print(f"    {sys} × {mod}:")
        for level in ["A", "B", "C", "D"]:
            lgrp = grp[grp["level"] == level]
            if lgrp.empty:
                continue
            n_err = int(lgrp["error"].sum())
            n_tot = len(lgrp)
            rate = n_err / n_tot
            color = GREEN if rate == 0 else YELLOW if rate < 0.10 else RED
            print(f"      Level {level}: {color}{rate:5.1%}{RESET}  ({n_err}/{n_tot})")
        print()

    # ── Fehlertypen ───────────────────────────────────────────
    if not types_df.empty:
        print(f"  {BOLD}── Fehlertypen ──{RESET}\n")
        for (sys, mod), grp in types_df.groupby(["system", "model"]):
            if grp.empty:
                continue
            print(f"    {sys} × {mod}:")
            for _, r in grp.iterrows():
                print(f"      {r['error_type']:35s}  {int(r['count']):3d}  ({r['share']:.0%})")
            print()

    # ── Run-Varianz ───────────────────────────────────────────
    print(f"  {BOLD}── Fehlerrate pro Run (Varianz) ──{RESET}\n")
    run_data = analyse_error_by_run(df)
    for (sys, mod), grp in run_data.groupby(["system", "model"]):
        if grp["errors"].sum() == 0:
            continue
        rates = grp.sort_values("run_nr")["error_rate"].values
        print(f"    {sys} × {mod}:  "
              f"r1={rates[0]:.1%}  r2={rates[1]:.1%}  r3={rates[2]:.1%}  "
              f"r4={rates[3]:.1%}  r5={rates[4]:.1%}  "
              f"(σ={np.std(rates):.3f})")

    # ── Top Repeat Offenders ──────────────────────────────────
    if not offenders.empty:
        print(f"\n  {BOLD}── Top Repeat Offenders (Fragen die >50% scheitern) ──{RESET}\n")
        chronic = offenders[offenders["fail_rate"] > 0.5]
        if chronic.empty:
            print(f"    {GREEN}Keine chronischen Fehler (>50% Fail-Rate){RESET}")
        else:
            for _, r in chronic.head(20).iterrows():
                print(f"    {r['system']:20s} × {r['model']:6s}  "
                      f"{r['question_id']:10s} (Lvl {r['level']}): "
                      f"{RED}{int(r['fail_count'])}/{int(r['total_attempts'])}{RESET}  "
                      f"[{r['fail_runs']}]")

    # ── Konzentration ─────────────────────────────────────────
    print(f"\n  {BOLD}── Fehler-Konzentration ──{RESET}\n")
    for key, c in concentration.items():
        if c.get("total_errors", 0) == 0:
            continue
        print(f"    {key}:")
        print(f"      {c['unique_questions_affected']}/{c['total_unique_questions']} "
              f"Fragen betroffen ({c['question_coverage']:.0%})")
        print(f"      Top 3 Offenders vereinen {c['errors_in_top_3_pct']:.0%} aller Fehler")
        for o in c["top_3_offenders"]:
            print(f"        {o['question']}: {o['count']}×")
        print()

    # ── Bewertung ─────────────────────────────────────────────
    print(f"  {BOLD}── Bewertung ──{RESET}\n")
    total_rate = overview["error_rate"]
    if total_rate < 0.05:
        print(f"    {GREEN}✓ Gesamtfehlerrate {total_rate:.1%} — akzeptabel für die Auswertung.{RESET}")
    elif total_rate < 0.10:
        print(f"    {YELLOW}⚠ Gesamtfehlerrate {total_rate:.1%} — grenzwertig, Fehler sind konzentriert.{RESET}")
    else:
        print(f"    {RED}✗ Gesamtfehlerrate {total_rate:.1%} — hoch, Ergebnisse mit Vorsicht interpretieren.{RESET}")

    # System-spezifisch
    for (sys, mod), grp in df.groupby(["system", "model"]):
        rate = grp["error"].mean()
        if rate > 0.15:
            print(f"    {RED}✗ {sys} × {mod}: {rate:.0%} Fehlerrate — "
                  f"Metriken systematisch nach unten verzerrt.{RESET}")
        elif rate > 0.05:
            print(f"    {YELLOW}⚠ {sys} × {mod}: {rate:.0%} — "
                  f"moderate Verzerrung, Fehler als hit=0 gewertet.{RESET}")


# ══════════════════════════════════════════════════════════════════
#  Main
# ══════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Fehleranalyse der Experiment-Ergebnisse")
    parser.add_argument("--scope", default="runs", choices=["runs", "test"],
                        help="Datenquelle (default: runs)")
    args = parser.parse_args()

    df = load_data(args.scope)
    out_dir = RESULTS_BASE / "analysis" / "05_data_quality"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Analysen berechnen
    overview = analyse_overview(df)
    summary = analyse_error_summary(df)
    types_df = analyse_error_types(df)
    offenders = analyse_repeat_offenders(df)
    concentration = analyse_concentration(df)

    # CSVs speichern
    summary.to_csv(out_dir / "error_summary.csv", index=False)
    types_df.to_csv(out_dir / "error_by_type.csv", index=False)
    offenders.to_csv(out_dir / "error_by_question.csv", index=False)

    # JSON-Überblick
    overview["concentration"] = concentration
    overview["error_types"] = (
        types_df.groupby("error_type")["count"].sum().to_dict() if not types_df.empty else {}
    )
    with open(out_dir / "error_overview.json", "w") as f:
        json.dump(overview, f, indent=2, ensure_ascii=False, default=str)

    # Report
    print_report(df, overview, summary, types_df, offenders, concentration)

    print(f"\n  Output → {out_dir}/")
    print(f"    error_summary.csv, error_by_type.csv, error_by_question.csv, error_overview.json")


if __name__ == "__main__":
    main()
