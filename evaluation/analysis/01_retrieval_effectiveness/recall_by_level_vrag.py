#!/usr/bin/env python3
"""
recall_by_level_vrag.py – Recall-Analyse Vektor-RAG nach Komplexitätsstufe.
===========================================================================

Pendant zu recall_by_level.py, aber für Macro-Vektor-RAG.
Da Flash und Lite identische Ergebnisse liefern (deterministisches Retrieval),
wird nur ein Modell angezeigt.

Berechnet:
  1. Recall pro Level (Mittelwert, Std, n)
  2. Reproduzierbarkeit (Recall-Std pro Frage über 5 Runs)
  3. Level-D-Aufschlüsselung (D1/D2/D3 pro Frage)

Usage:
  python evaluation/analysis/Recall/recall_by_level_vrag.py
  python evaluation/analysis/Recall/recall_by_level_vrag.py --scope test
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

SYSTEM_STYLE = "bold yellow"
MODEL_STYLES = {
    "flash": "bold green",
    "lite": "bold magenta",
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


def filter_clean(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df_clean = df[df["error"] == 0].copy()
    df_errors = df[df["error"] == 1].copy()
    return df_clean, df_errors


def verify_determinism(df: pd.DataFrame) -> bool:
    """Prüft ob Flash und Lite identische Recall-Werte haben."""
    flash = df[df["model"] == "flash"].sort_values(["question_id", "run_id", "level"]).reset_index(drop=True)
    lite = df[df["model"] == "lite"].sort_values(["question_id", "run_id", "level"]).reset_index(drop=True)
    if len(flash) != len(lite):
        return False
    return (flash["recall"].values == lite["recall"].values).all()


def recall_by_level(df: pd.DataFrame) -> pd.DataFrame:
    """Recall pro Level (nur ein Modell, da deterministisch)."""
    # Nur flash nehmen (= lite)
    df_one = df[df["model"] == "flash"]
    grouped = df_one.groupby(["system", "level"])["recall"]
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
    return result.sort_values(["system", "level"])


def reproducibility_by_question(df: pd.DataFrame) -> pd.DataFrame:
    """Recall-Std pro Frage über Runs."""
    df_one = df[df["model"] == "flash"]
    grouped = df_one.groupby(["system", "question_id", "questions_file", "level"])
    per_question = grouped["recall"].agg(
        recall_mean="mean",
        recall_std="std",
        n_runs="count",
    ).reset_index()
    per_question["recall_std"] = per_question["recall_std"].fillna(0)

    agg = per_question.groupby(["system", "level"])["recall_std"].agg(
        mean_std="mean",
        max_std="max",
        n_fragile=lambda x: (x > 0.1).sum(),
        n_questions="count",
    ).reset_index()
    agg["fragile_rate"] = (agg["n_fragile"] / agg["n_questions"]).round(4)
    return agg.round(4).sort_values(["system", "level"])


def render_recall_table(recall_df: pd.DataFrame) -> Table:
    table = Table(
        title="Vektor-RAG: Recall nach Komplexitätsstufe (Flash = Lite)",
        show_lines=True,
        title_style="bold white",
        header_style="bold",
    )
    table.add_column("Level", justify="center", width=6)
    table.add_column("Recall", justify="right", width=8)
    table.add_column("± Std", justify="right", width=8)
    table.add_column("Min", justify="right", width=6)
    table.add_column("Max", justify="right", width=6)
    table.add_column("Perfekt", justify="right", width=10)
    table.add_column("n", justify="right", width=5)

    for _, row in recall_df.iterrows():
        recall = row["recall_mean"]
        table.add_row(
            Text(row["level"], style="bold"),
            Text(f"{recall:.2f}", style=_recall_color(recall)),
            Text(f"{row['recall_std']:.3f}", style="dim"),
            Text(f"{row['recall_min']:.2f}", style="dim"),
            Text(f"{row['recall_max']:.2f}", style="dim"),
            Text(f"{int(row['perfect'])}/{int(row['n'])}", style="green" if row['perfect'] == row['n'] else ""),
            Text(str(int(row["n"]))),
        )
    return table


def render_repro_table(repro_df: pd.DataFrame) -> Table:
    table = Table(
        title="Vektor-RAG: Reproduzierbarkeit (Recall-Std pro Frage über 5 Runs)",
        show_lines=True,
        title_style="bold white",
        header_style="bold",
    )
    table.add_column("Level", justify="center", width=6)
    table.add_column("∅ Std", justify="right", width=8)
    table.add_column("Max Std", justify="right", width=8)
    table.add_column("Fragil", justify="right", width=10)
    table.add_column("Rate", justify="right", width=8)

    for _, row in repro_df.iterrows():
        mean_std = row["mean_std"]
        fragile_rate = row["fragile_rate"]
        frag_style = "green" if fragile_rate == 0 else ("yellow" if fragile_rate < 0.2 else "red")

        table.add_row(
            Text(row["level"], style="bold"),
            Text(f"{mean_std:.3f}", style="green" if mean_std < 0.05 else "yellow" if mean_std < 0.15 else "red"),
            Text(f"{row['max_std']:.3f}", style="dim"),
            Text(f"{int(row['n_fragile'])}/{int(row['n_questions'])}"),
            Text(f"{fragile_rate:.0%}", style=frag_style),
        )
    return table


def render_comparison_table(df_clean: pd.DataFrame) -> Table:
    """Vergleich Graph-RAG Flash vs. Vektor-RAG pro Level."""
    # Graph-RAG Flash laden
    df_all_full = load_data(scope="runs")
    graphrag_flash = df_all_full[(df_all_full["system"] == "macro-graphRAG") &
                                 (df_all_full["model"] == "flash") &
                                 (df_all_full["error"] == 0)]
    vrag = df_clean[df_clean["model"] == "flash"]

    # Level D aufschlüsseln für graphRAG
    d_questions_g = sorted(graphrag_flash.loc[graphrag_flash["level"] == "D", "question_id"].unique())
    d_map_g = {qid: f"D{i+1}" for i, qid in enumerate(d_questions_g)}
    mask_g = graphrag_flash["level"] == "D"
    graphrag_flash = graphrag_flash.copy()
    graphrag_flash.loc[mask_g, "level"] = graphrag_flash.loc[mask_g, "question_id"].map(d_map_g)

    table = Table(
        title="Vergleich Graph-RAG Flash vs. Vektor-RAG (pro Level)",
        show_lines=True,
        title_style="bold white",
        header_style="bold",
    )
    table.add_column("Level", justify="center", width=6)
    table.add_column("Graph-RAG\nFlash", justify="right", width=12)
    table.add_column("Vektor-RAG", justify="right", width=12)
    table.add_column("Δ", justify="right", width=8)

    all_levels = sorted(set(vrag["level"].unique()) | set(graphrag_flash["level"].unique()))

    for level in all_levels:
        g = graphrag_flash[graphrag_flash["level"] == level]
        v = vrag[vrag["level"] == level]
        r_g = g["recall"].mean() if not g.empty else None
        r_v = v["recall"].mean() if not v.empty else None

        g_text = Text(f"{r_g:.2f}", style=_recall_color(r_g)) if r_g is not None else Text("–", style="dim")
        v_text = Text(f"{r_v:.2f}", style=_recall_color(r_v)) if r_v is not None else Text("–", style="dim")

        if r_g is not None and r_v is not None:
            delta = r_g - r_v
            d_style = "green" if delta > 0.05 else ("red" if delta < -0.05 else "dim")
            d_text = Text(f"{delta:+.2f}", style=d_style)
        else:
            d_text = Text("–", style="dim")

        table.add_row(
            Text(level, style="bold"),
            g_text,
            v_text,
            d_text,
        )

    return table


def render_level_d_detail(df_clean: pd.DataFrame):
    """Aufschlüsselung Level-D: Recall pro Frage."""
    level_d = df_clean[(df_clean["level"].str.startswith("D")) & (df_clean["model"] == "flash")]
    if level_d.empty:
        console.print("[dim]Keine Level-D-Daten vorhanden.[/dim]")
        return

    per_q = level_d.groupby(["question_id", "level"]).agg(
        recall_mean=("recall", "mean"),
        recall_std=("recall", "std"),
        n_runs=("recall", "count"),
    ).reset_index()
    per_q["recall_std"] = per_q["recall_std"].fillna(0)

    table = Table(
        title="Vektor-RAG: Level D – Recall pro Frage (Cross-Law, ∅ über 5 Runs)",
        show_lines=True,
        title_style="bold white",
        header_style="bold",
    )
    table.add_column("Level", justify="center", width=6)
    table.add_column("Frage", width=12)
    table.add_column("Recall", justify="right", width=8)
    table.add_column("± Std", justify="right", width=8)
    table.add_column("n", justify="right", width=5)

    for _, row in per_q.sort_values("level").iterrows():
        r = row["recall_mean"]
        table.add_row(
            Text(row["level"], style="bold"),
            Text(row["question_id"]),
            Text(f"{r:.2f}", style=_recall_color(r)),
            Text(f"{row['recall_std']:.3f}", style="dim"),
            Text(str(int(row["n_runs"]))),
        )

    # Zusammenfassung
    table.add_section()
    r_total = per_q["recall_mean"].mean()
    table.add_row(
        Text("∅", style="bold"),
        Text("Gesamt", style="bold"),
        Text(f"{r_total:.2f}", style=_recall_color(r_total)),
        Text("", style="dim"),
        Text(""),
    )

    console.print(table)


def main():
    parser = argparse.ArgumentParser(description="Recall-Analyse Vektor-RAG nach Komplexitätsstufe")
    parser.add_argument("--scope", default="runs", help="runs oder test")
    args = parser.parse_args()

    # --- Daten laden (nur Macro-Vektor-RAG) ---
    df_all = load_data(scope=args.scope)
    df_all = df_all[df_all["system"] == "macro-vRAG"]

    # Level D aufschlüsseln: D1/D2/D3
    d_questions = sorted(df_all.loc[df_all["level"] == "D", "question_id"].unique())
    d_map = {qid: f"D{i+1}" for i, qid in enumerate(d_questions)}
    mask_d = df_all["level"] == "D"
    df_all.loc[mask_d, "level"] = df_all.loc[mask_d, "question_id"].map(d_map)

    n_total = len(df_all)
    df_clean, df_errors = filter_clean(df_all)
    n_clean = len(df_clean)
    n_err = len(df_errors)

    # --- Determinismus prüfen ---
    is_det = verify_determinism(df_clean)

    # --- Header ---
    det_str = "[green]✓ deterministisch (Flash = Lite)[/green]" if is_det else "[red]✗ NICHT deterministisch[/red]"
    console.print(Panel(
        f"[bold]{n_total}[/bold] Zeilen  ·  "
        f"[green]{n_clean} OK[/green]  ·  "
        f"[red]{n_err} Fehler/Timeout[/red]\n"
        f"System: macro-vRAG  ·  {det_str}\n"
        f"Levels: {', '.join(sorted(df_all['level'].unique()))}",
        title="Vektor-RAG: Recall-Analyse nach Komplexitätsstufe",
        border_style="yellow",
    ))

    # --- 1. Recall nach Level ---
    recall_df = recall_by_level(df_clean)
    console.print()
    console.print(render_recall_table(recall_df))

    # --- 2. Reproduzierbarkeit ---
    repro_df = reproducibility_by_question(df_clean)
    console.print()
    console.print(render_repro_table(repro_df))

    # --- 3. Level-D Aufschlüsselung ---
    console.print()
    render_level_d_detail(df_clean)

    # --- 4. Vergleich mit Graph-RAG ---
    console.print()
    console.print(render_comparison_table(df_clean))

    # --- 5. Gesamt-Recall ---
    vrag_one = df_clean[df_clean["model"] == "flash"]
    r = vrag_one["recall"].mean()
    s = vrag_one["recall"].std()
    console.print(f"\n  [bold]Gesamt-Recall:[/bold] [{SYSTEM_STYLE}]macro-vRAG[/]: "
                  f"[{_recall_color(r)}]{r:.4f}[/] ± {s:.4f}  (n={len(vrag_one)})")

    # --- 6. Speichern ---
    _, _, analysis_dir = _resolve_paths(args.scope)
    out_dir = analysis_dir / "01_retrieval_effectiveness"
    out_dir.mkdir(parents=True, exist_ok=True)

    recall_df.to_csv(out_dir / "recall_by_level_vrag.csv", index=False)
    repro_df.to_csv(out_dir / "reproducibility_by_level_vrag.csv", index=False)

    console.print(Panel(
        f"[dim]{out_dir}/[/dim]\n"
        f"  • recall_by_level_vrag.csv\n"
        f"  • reproducibility_by_level_vrag.csv",
        title="Gespeichert",
        border_style="green",
    ))


if __name__ == "__main__":
    main()
