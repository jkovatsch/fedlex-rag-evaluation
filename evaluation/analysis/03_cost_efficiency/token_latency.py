#!/usr/bin/env python3
"""
token_latency.py – Token-Verbrauch und Latenz pro System × Modell × Level.
==========================================================================

Liest all_results.csv und berechnet pro System × Modell × Level (A–D3):
  - Median / Mean / Std der total_tokens
  - Median / Mean / Std der total_duration_s
  - Fehlerrate
  - Faktoren (macro-graphRAG vs. andere Systeme)

Für Thesis §4.4.1 (Kosten-Nutzen-Analyse).

Usage:
  python evaluation/analysis/Recall/token_latency.py
  python evaluation/analysis/Recall/token_latency.py --scope test
"""

import argparse
import sys
from pathlib import Path

import pandas as pd
import numpy as np
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

# --- Import aus metrics.py ---
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from metrics import load_data, _resolve_paths

console = Console()

SYSTEMS_ORDER = ["macro-graphRAG", "macro-vRAG", "micro-graphRAG", "micro-vRAG"]
MODELS_ORDER = ["flash", "lite"]
LEVELS_ORDER = ["A", "B", "C", "D1", "D2", "D3"]


def _apply_d_levels(df: pd.DataFrame) -> pd.DataFrame:
    """Level D aufschlüsseln: D1 → D1, D2 → D2, D3 → D3."""
    df = df.copy()
    d_questions = sorted(df.loc[df["level"] == "D", "question_id"].unique())
    d_map = {qid: f"D{i+1}" for i, qid in enumerate(d_questions)}
    mask_d = df["level"] == "D"
    df.loc[mask_d, "level"] = df.loc[mask_d, "question_id"].map(d_map)
    return df


def _fmt_int(val) -> str:
    """Formatiere Zahl mit Tausender-Trenner oder '–'."""
    if pd.isna(val):
        return "–"
    return f"{int(val):,}"


def _fmt_float(val, decimals=1) -> str:
    if pd.isna(val):
        return "–"
    return f"{val:.{decimals}f}"


# ── Aggregierte Tabellen (System × Modell) ───────────────────────

def print_summary_table(df: pd.DataFrame, metric: str, title: str, fmt_func=_fmt_int):
    """Aggregierte Tabelle: Median pro System × Modell."""
    stats = df.groupby(["system", "model"])[metric].agg(["median", "mean", "count"]).reset_index()

    table = Table(title=title, show_lines=True)
    table.add_column("System", style="bold")
    table.add_column("Flash (Median)", justify="right")
    table.add_column("Lite (Median)", justify="right")
    table.add_column("n", justify="right", style="dim")

    for sys_name in SYSTEMS_ORDER:
        row_f = stats[(stats["system"] == sys_name) & (stats["model"] == "flash")]
        row_l = stats[(stats["system"] == sys_name) & (stats["model"] == "lite")]
        table.add_row(
            sys_name,
            fmt_func(row_f["median"].iloc[0]) if len(row_f) else "–",
            fmt_func(row_l["median"].iloc[0]) if len(row_l) else "–",
            str(int(row_f["count"].iloc[0])) if len(row_f) else "–",
        )

    console.print(table)

    # Faktoren
    mg = stats[(stats["system"] == "macro-graphRAG") & (stats["model"] == "flash")]
    mv = stats[(stats["system"] == "macro-vRAG") & (stats["model"] == "flash")]
    miv = stats[(stats["system"] == "micro-vRAG") & (stats["model"] == "flash")]
    if len(mg) and len(mv) and mv["median"].iloc[0] > 0:
        f = mg["median"].iloc[0] / mv["median"].iloc[0]
        console.print(f"  Faktor macro-graphRAG vs. macro-vRAG (Flash): [bold]{f:.1f}×[/bold]")
    if len(mg) and len(miv) and miv["median"].iloc[0] > 0:
        f = mg["median"].iloc[0] / miv["median"].iloc[0]
        console.print(f"  Faktor macro-graphRAG vs. micro-vRAG (Flash): [bold]{f:.1f}×[/bold]")


# ── Level-Detail-Tabellen (System × Modell × Level) ──────────────

def print_level_table(df: pd.DataFrame, metric: str, title: str, fmt_func=_fmt_int):
    """Detail-Tabelle: Median pro System × Modell × Level."""
    stats = df.groupby(["system", "model", "level"])[metric].agg(
        ["median", "mean", "std", "count"]
    ).reset_index()

    table = Table(title=title, show_lines=True)
    table.add_column("System", style="bold")
    table.add_column("Modell", style="bold")
    for lvl in LEVELS_ORDER:
        table.add_column(lvl, justify="right")
    table.add_column("n", justify="right", style="dim")

    for sys_name in SYSTEMS_ORDER:
        for model in MODELS_ORDER:
            sub = stats[(stats["system"] == sys_name) & (stats["model"] == model)]
            if len(sub) == 0:
                continue

            vals = []
            for lvl in LEVELS_ORDER:
                row = sub[sub["level"] == lvl]
                vals.append(fmt_func(row["median"].iloc[0]) if len(row) else "–")

            n_total = int(sub["count"].sum())
            table.add_row(sys_name, model, *vals, str(n_total))

    console.print(table)


def print_error_table(df: pd.DataFrame):
    """Fehlerrate pro System × Modell × Level."""
    table = Table(title="Fehlerrate pro System × Modell × Level", show_lines=True)
    table.add_column("System", style="bold")
    table.add_column("Modell", style="bold")
    for lvl in LEVELS_ORDER:
        table.add_column(lvl, justify="right")
    table.add_column("Gesamt", justify="right", style="bold")

    for sys_name in SYSTEMS_ORDER:
        for model in MODELS_ORDER:
            sub = df[(df["system"] == sys_name) & (df["model"] == model)]
            if len(sub) == 0:
                continue

            vals = []
            for lvl in LEVELS_ORDER:
                lvl_sub = sub[sub["level"] == lvl]
                if len(lvl_sub) == 0:
                    vals.append("–")
                else:
                    n_err = int(lvl_sub["error"].sum())
                    n_tot = len(lvl_sub)
                    rate = n_err / n_tot
                    style = "green" if rate == 0 else ("yellow" if rate < 0.1 else "bold red")
                    vals.append(f"[{style}]{rate:.0%}[/{style}] ({n_err}/{n_tot})")

            # Gesamt
            n_err_all = int(sub["error"].sum())
            n_tot_all = len(sub)
            rate_all = n_err_all / n_tot_all
            style_all = "green" if rate_all == 0 else ("yellow" if rate_all < 0.1 else "bold red")
            total = f"[{style_all}]{rate_all:.1%}[/{style_all}]"

            table.add_row(sys_name, model, *vals, total)

    console.print(table)


def main():
    parser = argparse.ArgumentParser(description="Token-Verbrauch und Latenz pro System × Modell × Level")
    parser.add_argument("--scope", default="runs", help="Scope (default: runs)")
    args = parser.parse_args()

    df = load_data(scope=args.scope)
    df = _apply_d_levels(df)
    df_ok = df[df["error"] == 0].copy()

    n_total = len(df)
    n_err = int(df["error"].sum())
    console.print(Panel(
        f"[bold]Token-Verbrauch & Latenz – Scope: {args.scope}[/bold]\n"
        f"Zeilen: {n_total:,}  ·  Fehler: {n_err:,}  ·  "
        f"Levels: {', '.join(sorted(df['level'].unique()))}"
    ))

    # ── 1. Token-Verbrauch ────────────────────────────────────────
    console.print()
    print_summary_table(df_ok, "total_tokens", "Median Token-Verbrauch pro Anfrage (aggregiert, fehlerfreie Runs)")
    console.print()
    print_level_table(df_ok, "total_tokens", "Median Token-Verbrauch pro Level (fehlerfreie Runs)",
                      fmt_func=_fmt_int)

    # ── 2. Latenz ─────────────────────────────────────────────────
    console.print()
    print_summary_table(df_ok, "total_duration_s", "Median Dauer (s) pro Anfrage (aggregiert, fehlerfreie Runs)",
                        fmt_func=lambda v: _fmt_float(v, 1))
    console.print()
    print_level_table(df_ok, "total_duration_s", "Median Dauer (s) pro Level (fehlerfreie Runs)",
                      fmt_func=lambda v: _fmt_float(v, 1))

    # ── 3. Fehlerrate ─────────────────────────────────────────────
    console.print()
    print_error_table(df)

    # ── CSV-Export ────────────────────────────────────────────────
    _, _, analysis_dir = _resolve_paths(args.scope)
    out_dir = analysis_dir / "03_cost_efficiency"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Aggregiert
    agg_tokens = df_ok.groupby(["system", "model"])["total_tokens"].agg(["median", "mean", "std"]).reset_index()
    agg_tokens.columns = ["system", "model", "tokens_median", "tokens_mean", "tokens_std"]
    agg_latency = df_ok.groupby(["system", "model"])["total_duration_s"].agg(["median", "mean", "std"]).reset_index()
    agg_latency.columns = ["system", "model", "latency_median_s", "latency_mean_s", "latency_std_s"]
    combined = agg_tokens.merge(agg_latency, on=["system", "model"])
    out_agg = out_dir / "token_latency_summary.csv"
    combined.to_csv(out_agg, index=False)

    # Pro Level
    level_tokens = df_ok.groupby(["system", "model", "level"])["total_tokens"].agg(["median", "mean", "std", "count"]).reset_index()
    level_tokens.columns = ["system", "model", "level", "tokens_median", "tokens_mean", "tokens_std", "n"]
    level_latency = df_ok.groupby(["system", "model", "level"])["total_duration_s"].agg(["median", "mean", "std"]).reset_index()
    level_latency.columns = ["system", "model", "level", "latency_median_s", "latency_mean_s", "latency_std_s"]
    level_combined = level_tokens.merge(level_latency, on=["system", "model", "level"])
    out_level = out_dir / "token_latency_by_level.csv"
    level_combined.to_csv(out_level, index=False)

    console.print(f"\n[dim]CSV: {out_agg}[/dim]")
    console.print(f"[dim]CSV: {out_level}[/dim]")


if __name__ == "__main__":
    main()
