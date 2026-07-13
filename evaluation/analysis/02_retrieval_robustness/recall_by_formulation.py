#!/usr/bin/env python3
"""
recall_by_formulation.py – Δ Recall über Formulierungsvarianten (Q1→Q4).
========================================================================

Liest all_results.csv, berechnet pro System × Modell:
  1. Recall pro Formulierungsvariante (Q1–Q4)
  2. Δ Recall Q1→Q4 (prozentuale Verschlechterung)
  3. Gepaarter t-Test (Q1 vs. Q4, gepaart nach question_id)
  4. Cohen's d (Effektstärke)

Adressiert Dimension 2b (Formulierungs-Robustheit) aus Thesis §3.4.

Usage:
  python evaluation/analysis/Recall/recall_by_formulation.py
  python evaluation/analysis/Recall/recall_by_formulation.py --scope test
  python evaluation/analysis/Recall/recall_by_formulation.py --system macro-graphRAG macro-vRAG
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from scipy import stats

# --- Import aus metrics.py ---
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from metrics import load_data, VARIANT_LABELS

console = Console()

SYSTEM_STYLES = {
    "macro-graphRAG": "bold cyan",
    "macro-vRAG": "bold blue",
    "micro-graphRAG": "cyan",
    "micro-vRAG": "blue",
}
MODEL_STYLES = {
    "flash": "bold green",
    "lite": "bold magenta",
}

VARIANT_ORDER = [
    "questions_1.json",
    "questions_2.json",
    "questions_3.json",
    "questions_4.json",
]
VARIANT_SHORT = {
    "questions_1.json": "Q1 formal",
    "questions_2.json": "Q2 standard",
    "questions_3.json": "Q3 umgangssp.",
    "questions_4.json": "Q4 Tippfehler",
}


def _recall_color(val: float) -> str:
    if val >= 0.95:
        return "bold green"
    elif val >= 0.85:
        return "green"
    elif val >= 0.70:
        return "yellow"
    elif val >= 0.50:
        return "red"
    else:
        return "bold red"


def _delta_color(val: float) -> str:
    """Farbcode für Δ% (Verschlechterung)."""
    if abs(val) < 2:
        return "green"
    elif abs(val) < 5:
        return "yellow"
    elif abs(val) < 10:
        return "red"
    else:
        return "bold red"


def _p_color(p: float, alpha: float) -> str:
    if p < alpha:
        return "bold red"
    elif p < 0.1:
        return "yellow"
    else:
        return "dim"


def cohens_d(a: np.ndarray, b: np.ndarray) -> float:
    """Cohen's d für gepaarte Stichproben (pooled std)."""
    n_a, n_b = len(a), len(b)
    if n_a < 2 or n_b < 2:
        return 0.0
    s_pooled = np.sqrt(((n_a - 1) * a.std(ddof=1)**2 + (n_b - 1) * b.std(ddof=1)**2) / (n_a + n_b - 2))
    if s_pooled == 0:
        return 0.0
    return (a.mean() - b.mean()) / s_pooled


def d_label(d: float) -> str:
    ad = abs(d)
    if ad < 0.2:
        return "vernachl."
    elif ad < 0.5:
        return "klein"
    elif ad < 0.8:
        return "mittel"
    else:
        return "gross"


def recall_by_formulation(df_clean: pd.DataFrame) -> pd.DataFrame:
    """Recall pro System × Modell × Formulierungsvariante."""
    # Nur EnG-Fragen (haben Q1–Q4), keine Cross-Law
    eng = df_clean[df_clean["questions_file"].isin(VARIANT_ORDER)].copy()

    grouped = eng.groupby(["system", "model", "questions_file"])["recall"]
    result = grouped.agg(
        recall_mean="mean",
        recall_std="std",
        n="count",
    ).reset_index()
    result["recall_std"] = result["recall_std"].fillna(0)
    return result.round(4).sort_values(["system", "model", "questions_file"])


def delta_q1_q4(df_clean: pd.DataFrame) -> pd.DataFrame:
    """Δ Recall Q1→Q4 pro System × Modell, mit gepaartem t-Test."""
    eng = df_clean[df_clean["questions_file"].isin(VARIANT_ORDER)].copy()
    rows = []

    for (sys_name, model), group in eng.groupby(["system", "model"]):
        # Mittlerer Recall pro Variante
        recalls = {}
        for v in VARIANT_ORDER:
            vg = group[group["questions_file"] == v]
            if len(vg) > 0:
                recalls[v] = vg["recall"].mean()

        r_q1 = recalls.get("questions_1.json")
        r_q4 = recalls.get("questions_4.json")
        if r_q1 is None or r_q4 is None:
            continue

        delta_pct = ((r_q1 - r_q4) / r_q1 * 100) if r_q1 > 0 else 0.0

        # Gepaarter t-Test: Q1 vs. Q4, gepaart nach question_id
        q1 = group[group["questions_file"] == "questions_1.json"].groupby("question_id")["recall"].mean()
        q4 = group[group["questions_file"] == "questions_4.json"].groupby("question_id")["recall"].mean()
        common = q1.index.intersection(q4.index)

        t_stat = p_value = d_val = np.nan
        n_paired = len(common)
        if n_paired >= 2:
            vals_q1 = q1.loc[common].values.astype(float)
            vals_q4 = q4.loc[common].values.astype(float)
            t_stat, p_value = stats.ttest_rel(vals_q1, vals_q4)
            d_val = cohens_d(vals_q1, vals_q4)

        # Auch paarweise Q1→Q2, Q1→Q3
        deltas_all = {}
        for v in VARIANT_ORDER[1:]:
            r_v = recalls.get(v)
            if r_v is not None and r_q1 > 0:
                deltas_all[v] = round((r_q1 - r_v) / r_q1 * 100, 1)

        rows.append({
            "system": sys_name,
            "model": model,
            "recall_q1": round(r_q1, 4),
            "recall_q2": round(recalls.get("questions_2.json", np.nan), 4),
            "recall_q3": round(recalls.get("questions_3.json", np.nan), 4),
            "recall_q4": round(r_q4, 4),
            "delta_q1_q4_pct": round(delta_pct, 1),
            "delta_q1_q2_pct": deltas_all.get("questions_2.json", np.nan),
            "delta_q1_q3_pct": deltas_all.get("questions_3.json", np.nan),
            "n_paired": n_paired,
            "t_stat": round(t_stat, 3) if not np.isnan(t_stat) else np.nan,
            "p_value": round(p_value, 4) if not np.isnan(p_value) else np.nan,
            "cohens_d": round(d_val, 3) if not np.isnan(d_val) else np.nan,
            "d_label": d_label(d_val) if not np.isnan(d_val) else "–",
        })

    return pd.DataFrame(rows)


def per_question_stability(df_clean: pd.DataFrame) -> pd.DataFrame:
    """Recall-Spannweite Q1–Q4 pro Frage, aggregiert über Runs."""
    eng = df_clean[df_clean["questions_file"].isin(VARIANT_ORDER)].copy()
    rows = []

    for (sys_name, model), group in eng.groupby(["system", "model"]):
        # Mittlerer Recall pro question_id × questions_file (über Runs)
        per_q = group.groupby(["question_id", "questions_file"])["recall"].mean().reset_index()
        pivot = per_q.pivot(index="question_id", columns="questions_file", values="recall")

        for qid, row in pivot.iterrows():
            vals = row.dropna().values
            if len(vals) < 2:
                continue
            rows.append({
                "system": sys_name,
                "model": model,
                "question_id": qid,
                "recall_min": round(vals.min(), 4),
                "recall_max": round(vals.max(), 4),
                "recall_range": round(vals.max() - vals.min(), 4),
                "n_variants": len(vals),
            })

    return pd.DataFrame(rows)


# ── Rendering ──────────────────────────────────────────────────────

def render_recall_table(recall_df: pd.DataFrame) -> Table:
    """Rich-Tabelle: Recall pro Formulierungsvariante."""
    table = Table(
        title="Recall nach Formulierungsvariante (fehlerfreie Durchläufe, EnG)",
        show_lines=True,
        title_style="bold white",
        header_style="bold",
    )
    table.add_column("System", style="dim", width=18)
    table.add_column("Modell", width=7)
    table.add_column("Variante", width=16)
    table.add_column("Recall", justify="right", width=8)
    table.add_column("± Std", justify="right", width=8)
    table.add_column("n", justify="right", width=5)

    prev_key = None
    for _, row in recall_df.iterrows():
        key = (row["system"], row["model"])
        if prev_key and prev_key != key:
            table.add_section()
        prev_key = key

        v = row["questions_file"]
        table.add_row(
            Text(row["system"], style=SYSTEM_STYLES.get(row["system"], "")),
            Text(row["model"], style=MODEL_STYLES.get(row["model"], "")),
            Text(VARIANT_SHORT.get(v, v)),
            Text(f"{row['recall_mean']:.2f}", style=_recall_color(row["recall_mean"])),
            Text(f"{row['recall_std']:.3f}", style="dim"),
            Text(str(int(row["n"]))),
        )
    return table


def render_delta_table(delta_df: pd.DataFrame) -> Table:
    """Rich-Tabelle: Δ Q1→Q4 mit Signifikanztest."""
    table = Table(
        title="Δ Recall Q1→Q4 (formale → Tippfehler-Formulierung)",
        show_lines=True,
        title_style="bold white",
        header_style="bold",
    )
    table.add_column("System", style="dim", width=18)
    table.add_column("Modell", width=7)
    table.add_column("Q1", justify="right", width=6)
    table.add_column("Q2", justify="right", width=6)
    table.add_column("Q3", justify="right", width=6)
    table.add_column("Q4", justify="right", width=6)
    table.add_column("Δ Q1→Q4", justify="right", width=8)
    table.add_column("n", justify="center", width=4)
    table.add_column("t", justify="right", width=7)
    table.add_column("p", justify="right", width=7)
    table.add_column("d", justify="right", width=12)

    alpha = 0.05
    for _, row in delta_df.iterrows():
        p = row["p_value"]
        sig = "★" if (not np.isnan(p) and p < alpha) else ""
        table.add_row(
            Text(row["system"], style=SYSTEM_STYLES.get(row["system"], "")),
            Text(row["model"], style=MODEL_STYLES.get(row["model"], "")),
            Text(f"{row['recall_q1']:.2f}", style=_recall_color(row["recall_q1"])),
            Text(f"{row['recall_q2']:.2f}", style=_recall_color(row["recall_q2"])) if not np.isnan(row["recall_q2"]) else Text("–", style="dim"),
            Text(f"{row['recall_q3']:.2f}", style=_recall_color(row["recall_q3"])) if not np.isnan(row["recall_q3"]) else Text("–", style="dim"),
            Text(f"{row['recall_q4']:.2f}", style=_recall_color(row["recall_q4"])),
            Text(f"{row['delta_q1_q4_pct']:+.1f}%", style=_delta_color(row["delta_q1_q4_pct"])),
            Text(str(row["n_paired"])),
            Text(f"{row['t_stat']:.2f}" if not np.isnan(row["t_stat"]) else "–", style="dim"),
            Text(f"{row['p_value']:.3f}{sig}" if not np.isnan(row["p_value"]) else "–",
                 style=_p_color(p, alpha) if not np.isnan(p) else "dim"),
            Text(f"{row['cohens_d']:.2f} ({row['d_label']})" if not np.isnan(row["cohens_d"]) else "–"),
        )
    return table


def render_fragile_questions(stability_df: pd.DataFrame, threshold: float = 0.2):
    """Zeigt Fragen, deren Recall-Spannweite über Q1–Q4 > threshold ist."""
    fragile = stability_df[stability_df["recall_range"] > threshold].sort_values(
        "recall_range", ascending=False
    )
    if fragile.empty:
        console.print(f"\n  [green]Keine Fragen mit Recall-Spannweite > {threshold} über Q1–Q4.[/green]")
        return

    table = Table(
        title=f"Formulierungs-fragile Fragen (Recall-Range > {threshold} über Q1–Q4)",
        show_lines=True,
        title_style="bold white",
        header_style="bold",
    )
    table.add_column("System", style="dim", width=18)
    table.add_column("Modell", width=7)
    table.add_column("Frage", width=12)
    table.add_column("Min", justify="right", width=6)
    table.add_column("Max", justify="right", width=6)
    table.add_column("Range", justify="right", width=6)

    for _, row in fragile.iterrows():
        table.add_row(
            Text(row["system"], style=SYSTEM_STYLES.get(row["system"], "")),
            Text(row["model"], style=MODEL_STYLES.get(row["model"], "")),
            Text(row["question_id"], style="bold"),
            Text(f"{row['recall_min']:.2f}", style=_recall_color(row["recall_min"])),
            Text(f"{row['recall_max']:.2f}", style=_recall_color(row["recall_max"])),
            Text(f"{row['recall_range']:.2f}", style="bold red"),
        )
    console.print(table)


# ── Main ───────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Δ Recall über Formulierungsvarianten (Q1→Q4)")
    parser.add_argument("--scope", default="runs", help="runs oder test")
    parser.add_argument("--system", nargs="*", help="Filter auf bestimmte Systeme")
    parser.add_argument("--model", nargs="*", help="Filter auf bestimmte Modelle")
    args = parser.parse_args()

    # --- Daten laden ---
    df_all = load_data(scope=args.scope)
    if args.system:
        df_all = df_all[df_all["system"].isin(args.system)]
    if args.model:
        df_all = df_all[df_all["model"].isin(args.model)]

    # Nur fehlerfreie Durchläufe
    df_clean = df_all[df_all["error"] == 0].copy()
    # Nur EnG-Fragen (haben Formulierungsvarianten)
    eng_all = df_all[df_all["questions_file"].isin(VARIANT_ORDER)]
    eng_clean = df_clean[df_clean["questions_file"].isin(VARIANT_ORDER)]

    n_total = len(eng_all)
    n_clean = len(eng_clean)

    # --- Header ---
    console.print(Panel(
        f"[bold]{n_total}[/bold] EnG-Zeilen  ·  "
        f"[green]{n_clean} OK[/green]  ·  "
        f"[red]{n_total - n_clean} Fehler[/red]\n"
        f"Systeme: {', '.join(sorted(eng_clean['system'].unique()))}\n"
        f"Modelle: {', '.join(sorted(eng_clean['model'].unique()))}  ·  "
        f"Varianten: {len(eng_clean['questions_file'].unique())}",
        title="Δ Recall: Formulierungsvarianten (Q1→Q4)",
        border_style="blue",
    ))

    # --- 1. Recall pro Variante ---
    recall_df = recall_by_formulation(df_clean)
    console.print()
    console.print(render_recall_table(recall_df))

    # --- 2. Δ Q1→Q4 mit Signifikanztest ---
    delta_df = delta_q1_q4(df_clean)
    console.print()
    console.print(render_delta_table(delta_df))

    # --- 3. Formulierungs-fragile Fragen ---
    stability_df = per_question_stability(df_clean)
    console.print()
    render_fragile_questions(stability_df)

    # --- 4. Zusammenfassung ---
    console.print("\n")
    console.print(Panel(
        "[bold]Interpretation:[/bold]\n"
        "• Δ Q1→Q4 misst den Recall-Verlust durch Tippfehler-Formulierungen.\n"
        "• Vektor-RAG ist anfällig für lexikalische Varianz (Embedding-Distanz steigt).\n"
        "• Graph-RAG kann Tippfehler durch LLM-Reasoning im Query Planner kompensieren.\n"
        "• ★ = signifikant bei α = 0.05 (ungekorriert).",
        title="Legende",
        border_style="dim",
    ))


if __name__ == "__main__":
    main()
