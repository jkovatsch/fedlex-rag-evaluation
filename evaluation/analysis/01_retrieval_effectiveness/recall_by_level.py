#!/usr/bin/env python3
"""
recall_by_level.py – Recall-Analyse nach Komplexitätsstufe (Level A–D).
=======================================================================

Liest all_results.csv, filtert auf Graph-RAG-Systeme und entfernt
Error-/Timeout-Zeilen. Berechnet:
  1. Recall pro System × Modell × Level (Mittelwert, Std, n)
  2. Reproduzierbarkeit: Recall-Std über die 5 Runs pro Frage
  3. Fehlerrate pro System × Modell × Level

Nur Graph-RAG (Flash vs. Lite) über Level A–D für Thesis §4.2.1.

Usage:
  python evaluation/analysis/Recall/recall_by_level.py
  python evaluation/analysis/Recall/recall_by_level.py --scope test
"""

import argparse
import sys
from pathlib import Path

import pandas as pd
import numpy as np
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

# --- Import aus metrics.py ---
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from metrics import load_data, _resolve_paths

console = Console()

# Farben pro System (nur Macro-Graph-RAG)
SYSTEM_STYLES = {
    "macro-graphRAG": "bold cyan",
}
MODEL_STYLES = {
    "flash": "bold green",
    "lite": "bold magenta",
}


def _recall_color(val: float) -> str:
    """Farbcode für Recall-Werte."""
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


def _error_color(val: float) -> str:
    if val == 0:
        return "green"
    elif val < 0.05:
        return "yellow"
    elif val < 0.15:
        return "red"
    else:
        return "bold red"


def filter_clean(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Gibt (df_clean, df_errors) zurück. Clean = error == 0."""
    df_clean = df[df["error"] == 0].copy()
    df_errors = df[df["error"] == 1].copy()
    return df_clean, df_errors


def recall_by_level(df: pd.DataFrame) -> pd.DataFrame:
    """Recall pro System × Modell × Level (nur fehlerfreie Zeilen)."""
    grouped = df.groupby(["system", "model", "level"])["recall"]
    result = grouped.agg(
        recall_mean="mean",
        recall_std="std",
        recall_min="min",
        recall_max="max",
        n="count",
        perfect=lambda x: (x == 1.0).sum(),
    ).reset_index()
    result["recall_std"] = result["recall_std"].fillna(0)
    result = result.round(4)
    return result.sort_values(["system", "model", "level"])


def error_rate_by_level(df_all: pd.DataFrame) -> pd.DataFrame:
    """Fehlerrate pro System × Modell × Level (ALLE Zeilen)."""
    grouped = df_all.groupby(["system", "model", "level"])
    result = grouped.agg(
        n_total=("error", "count"),
        n_errors=("error", "sum"),
    ).reset_index()
    result["error_rate"] = (result["n_errors"] / result["n_total"]).round(4)
    return result.sort_values(["system", "model", "level"])


def expected_recall_by_level(recall_df: pd.DataFrame, error_df: pd.DataFrame) -> pd.DataFrame:
    """Expected Recall = (1 - Fehlerrate) × Recall pro System × Modell × Level.

    Berücksichtigt den Survivorship Bias: Recall wird nur auf fehlerfreien
    Runs berechnet. Expected Recall gewichtet den Recall mit der
    Erfolgswahrscheinlichkeit und gibt so die tatsächliche Retrieval-Leistung an.
    """
    merged = recall_df[["system", "model", "level", "recall_mean"]].merge(
        error_df[["system", "model", "level", "error_rate"]],
        on=["system", "model", "level"],
        how="inner",
    )
    merged["success_rate"] = 1 - merged["error_rate"]
    merged["expected_recall"] = (merged["success_rate"] * merged["recall_mean"]).round(4)
    merged["recall_loss"] = (merged["recall_mean"] - merged["expected_recall"]).round(4)
    return merged.sort_values(["system", "model", "level"])


def reproducibility_by_question(df: pd.DataFrame) -> pd.DataFrame:
    """Recall-Std pro Frage über Runs (Reproduzierbarkeit)."""
    grouped = df.groupby(["system", "model", "question_id", "questions_file", "level"])
    per_question = grouped["recall"].agg(
        recall_mean="mean",
        recall_std="std",
        n_runs="count",
    ).reset_index()
    per_question["recall_std"] = per_question["recall_std"].fillna(0)

    agg = per_question.groupby(["system", "model", "level"])["recall_std"].agg(
        mean_std="mean",
        max_std="max",
        n_fragile=lambda x: (x > 0.1).sum(),
        n_questions="count",
    ).reset_index()
    agg["fragile_rate"] = (agg["n_fragile"] / agg["n_questions"]).round(4)
    return agg.round(4).sort_values(["system", "model", "level"])


def render_recall_table(recall_df: pd.DataFrame) -> Table:
    """Rich-Tabelle für Recall nach Level."""
    table = Table(
        title="Recall nach Komplexitätsstufe (nur fehlerfreie Durchläufe)",
        show_lines=True,
        title_style="bold white",
        header_style="bold",
    )
    table.add_column("System", style="dim", width=18)
    table.add_column("Modell", width=7)
    table.add_column("Level", justify="center", width=6)
    table.add_column("Recall", justify="right", width=8)
    table.add_column("± Std", justify="right", width=8)
    table.add_column("Perfekt", justify="right", width=10)
    table.add_column("n", justify="right", width=5)

    prev_system = None
    for _, row in recall_df.iterrows():
        sys_name = row["system"]
        model = row["model"]
        level = row["level"]
        recall = row["recall_mean"]
        std = row["recall_std"]
        perfect = int(row["perfect"])
        n = int(row["n"])

        # Separator zwischen Systemen
        if prev_system and prev_system != sys_name:
            table.add_section()
        prev_system = sys_name

        sys_style = SYSTEM_STYLES.get(sys_name, "")
        mdl_style = MODEL_STYLES.get(model, "")
        recall_style = _recall_color(recall)

        table.add_row(
            Text(sys_name, style=sys_style),
            Text(model, style=mdl_style),
            Text(level, style="bold"),
            Text(f"{recall:.2f}", style=recall_style),
            Text(f"{std:.3f}", style="dim"),
            Text(f"{perfect}/{n}", style="green" if perfect == n else ""),
            Text(str(n)),
        )
    return table


def render_error_table(error_df: pd.DataFrame) -> Table:
    """Rich-Tabelle für Fehlerrate nach Level."""
    table = Table(
        title="Fehlerrate nach Level (alle Durchläufe)",
        show_lines=True,
        title_style="bold white",
        header_style="bold",
    )
    table.add_column("System", style="dim", width=18)
    table.add_column("Modell", width=7)
    table.add_column("Level", justify="center", width=6)
    table.add_column("Fehler", justify="right", width=8)
    table.add_column("Total", justify="right", width=7)
    table.add_column("Rate", justify="right", width=8)

    prev_system = None
    for _, row in error_df.iterrows():
        sys_name = row["system"]
        model = row["model"]
        n_err = int(row["n_errors"])
        n_total = int(row["n_total"])
        rate = row["error_rate"]

        if prev_system and prev_system != sys_name:
            table.add_section()
        prev_system = sys_name

        table.add_row(
            Text(sys_name, style=SYSTEM_STYLES.get(sys_name, "")),
            Text(model, style=MODEL_STYLES.get(model, "")),
            Text(row["level"], style="bold"),
            Text(str(n_err), style="red" if n_err > 0 else "green"),
            Text(str(n_total)),
            Text(f"{rate:.1%}", style=_error_color(rate)),
        )
    return table


def render_expected_recall_table(exp_df: pd.DataFrame) -> Table:
    """Rich-Tabelle für Expected Recall (Recall × Erfolgsrate)."""
    table = Table(
        title="Expected Recall = (1 − Fehlerrate) × Recall",
        show_lines=True,
        title_style="bold white",
        header_style="bold",
    )
    table.add_column("System", style="dim", width=18)
    table.add_column("Modell", width=7)
    table.add_column("Level", justify="center", width=6)
    table.add_column("Recall", justify="right", width=8)
    table.add_column("Fehler", justify="right", width=8)
    table.add_column("Exp. Recall", justify="right", width=12)
    table.add_column("Verlust", justify="right", width=8)

    prev_model = None
    for _, row in exp_df.iterrows():
        model = row["model"]
        if prev_model and prev_model != model:
            table.add_section()
        prev_model = model

        recall = row["recall_mean"]
        err = row["error_rate"]
        exp_r = row["expected_recall"]
        loss = row["recall_loss"]

        table.add_row(
            Text(row["system"], style=SYSTEM_STYLES.get(row["system"], "")),
            Text(model, style=MODEL_STYLES.get(model, "")),
            Text(row["level"], style="bold"),
            Text(f"{recall:.2f}", style=_recall_color(recall)),
            Text(f"{err:.1%}", style=_error_color(err)),
            Text(f"{exp_r:.2f}", style=_recall_color(exp_r)),
            Text(f"−{loss:.2f}" if loss > 0 else "0", style="red" if loss > 0.05 else "dim"),
        )
    return table


def render_repro_table(repro_df: pd.DataFrame) -> Table:
    """Rich-Tabelle für Reproduzierbarkeit."""
    table = Table(
        title="Reproduzierbarkeit (Recall-Std pro Frage über 5 Runs)",
        show_lines=True,
        title_style="bold white",
        header_style="bold",
    )
    table.add_column("System", style="dim", width=18)
    table.add_column("Modell", width=7)
    table.add_column("Level", justify="center", width=6)
    table.add_column("∅ Std", justify="right", width=8)
    table.add_column("Max Std", justify="right", width=8)
    table.add_column("Fragil", justify="right", width=10)
    table.add_column("Rate", justify="right", width=8)

    prev_system = None
    for _, row in repro_df.iterrows():
        sys_name = row["system"]
        model = row["model"]
        mean_std = row["mean_std"]
        max_std = row["max_std"]
        n_fragile = int(row["n_fragile"])
        n_q = int(row["n_questions"])
        fragile_rate = row["fragile_rate"]

        if prev_system and prev_system != sys_name:
            table.add_section()
        prev_system = sys_name

        frag_style = "green" if fragile_rate == 0 else ("yellow" if fragile_rate < 0.2 else "red")

        table.add_row(
            Text(sys_name, style=SYSTEM_STYLES.get(sys_name, "")),
            Text(model, style=MODEL_STYLES.get(model, "")),
            Text(row["level"], style="bold"),
            Text(f"{mean_std:.3f}", style="green" if mean_std < 0.05 else "yellow" if mean_std < 0.15 else "red"),
            Text(f"{max_std:.3f}", style="dim"),
            Text(f"{n_fragile}/{n_q}"),
            Text(f"{fragile_rate:.0%}", style=frag_style),
        )
    return table


def render_graphrag_comparison(df_clean: pd.DataFrame):
    """Panel mit Graph-RAG Flash vs. Lite Detail."""
    graphrag = df_clean[df_clean["system"].str.contains("graphRAG")]
    if graphrag.empty:
        return

    table = Table(
        title="Graph-RAG: Flash vs. Lite",
        show_lines=True,
        title_style="bold white",
        header_style="bold",
    )
    table.add_column("System", width=18)
    table.add_column("Modell", width=7)
    table.add_column("Level", justify="center", width=6)
    table.add_column("Recall", justify="right", width=8)
    table.add_column("± Std", justify="right", width=8)
    table.add_column("Perfekt", justify="right", width=10)

    for sys_name in sorted(graphrag["system"].unique()):
        sg = graphrag[graphrag["system"] == sys_name]
        first_sys = True
        for model in ["flash", "lite"]:
            mg = sg[sg["model"] == model]
            if mg.empty:
                continue
            for level in sorted(mg["level"].unique()):
                lg = mg[mg["level"] == level]
                recall = lg["recall"].mean()
                std = lg["recall"].std() if len(lg) > 1 else 0
                perfect = int((lg["recall"] == 1.0).sum())
                n = len(lg)

                table.add_row(
                    Text(sys_name, style=SYSTEM_STYLES.get(sys_name, "")) if first_sys else Text(""),
                    Text(model, style=MODEL_STYLES.get(model, "")),
                    Text(level, style="bold"),
                    Text(f"{recall:.2f}", style=_recall_color(recall)),
                    Text(f"{std:.3f}", style="dim"),
                    Text(f"{perfect}/{n}"),
                )
                first_sys = False
            if model == "flash":
                table.add_section()
        table.add_section()

    console.print(table)

    # Gesamtvergleich
    console.print("\n  [bold]Gesamt-Recall (fehlerfreie Durchläufe):[/bold]")
    for sys_name in sorted(graphrag["system"].unique()):
        sg = graphrag[graphrag["system"] == sys_name]
        for model in ["flash", "lite"]:
            mg = sg[sg["model"] == model]
            if mg.empty:
                continue
            r = mg["recall"].mean()
            s = mg["recall"].std()
            style = _recall_color(r)
            mdl_style = MODEL_STYLES.get(model, "")
            console.print(f"    [{SYSTEM_STYLES.get(sys_name, '')}]{sys_name}[/] "
                          f"[{mdl_style}]{model}[/]: "
                          f"[{style}]{r:.4f}[/] ± {s:.4f}  (n={len(mg)})")


def render_level_d_detail(df_clean: pd.DataFrame):
    """Aufschlüsselung Level-D: Recall pro Frage × System × Modell."""
    level_d = df_clean[df_clean["level"] == "D"]
    if level_d.empty:
        console.print("[dim]Keine Level-D-Daten vorhanden.[/dim]")
        return

    # Mittlerer Recall pro Frage × System × Modell (über Runs)
    per_q = level_d.groupby(["question_id", "system", "model"]).agg(
        recall_mean=("recall", "mean"),
        recall_std=("recall", "std"),
        n_runs=("recall", "count"),
    ).reset_index()
    per_q["recall_std"] = per_q["recall_std"].fillna(0)

    # Pivot: Zeilen = question_id, Spalten = system+model
    questions = sorted(per_q["question_id"].unique())
    combos = sorted(per_q[["system", "model"]].drop_duplicates().apply(tuple, axis=1))

    table = Table(
        title="Level D – Recall pro Frage (Cross-Law, ∅ über Runs)",
        show_lines=True,
        title_style="bold white",
        header_style="bold",
    )
    table.add_column("Frage", width=12)
    for sys_name, model in combos:
        short = sys_name.replace("macro-", "M-").replace("micro-", "m-")
        table.add_column(f"{short}\n{model}", justify="right", width=12)

    for qid in questions:
        row_data = [Text(qid, style="bold")]
        for sys_name, model in combos:
            match = per_q[(per_q["question_id"] == qid) &
                          (per_q["system"] == sys_name) &
                          (per_q["model"] == model)]
            if match.empty:
                row_data.append(Text("–", style="dim"))
            else:
                r = match.iloc[0]["recall_mean"]
                std = match.iloc[0]["recall_std"]
                n = int(match.iloc[0]["n_runs"])
                label = f"{r:.2f} ±{std:.2f}" if n > 1 else f"{r:.2f}"
                row_data.append(Text(label, style=_recall_color(r)))
        table.add_row(*row_data)

    # Zusammenfassung
    table.add_section()
    summary_row = [Text("∅ Gesamt", style="bold")]
    for sys_name, model in combos:
        subset = per_q[(per_q["system"] == sys_name) & (per_q["model"] == model)]
        if subset.empty:
            summary_row.append(Text("–", style="dim"))
        else:
            r = subset["recall_mean"].mean()
            summary_row.append(Text(f"{r:.2f}", style=_recall_color(r)))
    table.add_row(*summary_row)

    console.print(table)


def main():
    parser = argparse.ArgumentParser(description="Recall-Analyse nach Komplexitätsstufe")
    parser.add_argument("--scope", default="runs", help="runs oder test")
    parser.add_argument("--system", nargs="*", help="Filter auf bestimmte Systeme")
    args = parser.parse_args()

    # --- Daten laden (nur Macro-Graph-RAG) ---
    df_all = load_data(scope=args.scope)
    df_all = df_all[df_all["system"] == "macro-graphRAG"]
    if args.system:
        df_all = df_all[df_all["system"].isin(args.system)]

    # Level D aufschlüsseln: jede Cross-Law-Frage wird D1/D2/D3
    d_questions = sorted(df_all.loc[df_all["level"] == "D", "question_id"].unique())
    d_map = {qid: f"D{i+1}" for i, qid in enumerate(d_questions)}
    mask_d = df_all["level"] == "D"
    df_all.loc[mask_d, "level"] = df_all.loc[mask_d, "question_id"].map(d_map)

    n_total = len(df_all)
    df_clean, df_errors = filter_clean(df_all)
    n_clean = len(df_clean)
    n_err = len(df_errors)

    # --- Header ---
    console.print(Panel(
        f"[bold]{n_total}[/bold] Zeilen  ·  "
        f"[green]{n_clean} OK[/green]  ·  "
        f"[red]{n_err} Fehler/Timeout[/red]\n"
        f"Systeme: {', '.join(sorted(df_all['system'].unique()))}\n"
        f"Modelle: {', '.join(sorted(df_all['model'].unique()))}  ·  "
        f"Levels: {', '.join(sorted(df_all['level'].unique()))}",
        title="Recall-Analyse nach Komplexitätsstufe",
        border_style="blue",
    ))

    # --- 1. Recall nach Level ---
    recall_df = recall_by_level(df_clean)
    console.print()
    console.print(render_recall_table(recall_df))

    # --- 2. Fehlerrate ---
    error_df = error_rate_by_level(df_all)
    console.print()
    console.print(render_error_table(error_df))

    # --- 3. Expected Recall ---
    exp_df = expected_recall_by_level(recall_df, error_df)
    console.print()
    console.print(render_expected_recall_table(exp_df))

    # --- 4. Reproduzierbarkeit ---
    repro_df = reproducibility_by_question(df_clean)
    console.print()
    console.print(render_repro_table(repro_df))

    # --- 5. Graph-RAG Detail ---
    console.print()
    render_graphrag_comparison(df_clean)

    # --- 6. Level-D Aufschlüsselung ---
    console.print()
    render_level_d_detail(df_clean)

    # --- 7. Speichern ---
    _, _, analysis_dir = _resolve_paths(args.scope)
    out_dir = analysis_dir / "01_retrieval_effectiveness"
    out_dir.mkdir(parents=True, exist_ok=True)

    recall_df.to_csv(out_dir / "recall_by_level.csv", index=False)
    error_df.to_csv(out_dir / "error_rate_by_level.csv", index=False)
    exp_df.to_csv(out_dir / "expected_recall_by_level.csv", index=False)
    repro_df.to_csv(out_dir / "reproducibility_by_level.csv", index=False)

    console.print(Panel(
        f"[dim]{out_dir}/[/dim]\n"
        f"  • recall_by_level.csv\n"
        f"  • error_rate_by_level.csv\n"
        f"  • expected_recall_by_level.csv\n"
        f"  • reproducibility_by_level.csv",
        title="Gespeichert",
        border_style="green",
    ))


if __name__ == "__main__":
    main()
