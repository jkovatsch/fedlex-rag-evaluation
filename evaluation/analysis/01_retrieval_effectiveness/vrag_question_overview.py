#!/usr/bin/env python3
"""
vrag_question_overview.py – Alle Vektor-RAG-Antworten auf einen Blick.
======================================================================

Zeigt für jede der 30 EnG-Fragen und 3 Cross-Law-Fragen:
  - Frage, Antwort (gekürzt), Recall, Hit, gematchte/erwartete Normen

Usage:
  python evaluation/analysis/Recall/vrag_question_overview.py
  python evaluation/analysis/Recall/vrag_question_overview.py --full       # Volle Antworten
  python evaluation/analysis/Recall/vrag_question_overview.py --level D    # Nur Level D
  python evaluation/analysis/Recall/vrag_question_overview.py --run r2 --model lite
"""

import argparse
import json
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.columns import Columns

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
RESULTS_DIR = PROJECT_ROOT / "evaluation" / "results" / "runs"

console = Console()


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


def _load_results(model: str, run: str, questions_file: str = "questions_1") -> list[dict]:
    """Lädt alle macro-vRAG Ergebnisse für einen Run."""
    results = []

    # EnG Fragen (questions_1 bis questions_4)
    eng_dir = RESULTS_DIR / model / run / "macro-vRAG_enG" / questions_file
    if eng_dir.exists():
        for f in sorted(eng_dir.glob("Q-*.json")):
            results.append(json.loads(f.read_text()))

    # Cross-Law Fragen
    cl_dir = RESULTS_DIR / model / run / "macro-vRAG_cross_law"
    if cl_dir.exists():
        for f in sorted(cl_dir.glob("CL-*.json")):
            results.append(json.loads(f.read_text()))

    return results


def _format_norms(norms_json: str) -> str:
    """matched_norms JSON → lesbare Darstellung."""
    try:
        norms = json.loads(norms_json) if isinstance(norms_json, str) else norms_json
        return ", ".join(f"{n['sr']} {n['eid']}" for n in norms)
    except (json.JSONDecodeError, KeyError):
        return "–"


def _format_gt(gt: list[dict]) -> str:
    """ground_truth → lesbare Darstellung."""
    return ", ".join(f"{n['sr']} {n['eid']}" for n in gt)


def render_overview(results: list[dict], full: bool, level_filter: str | None):
    """Haupttabelle."""
    if level_filter:
        results = [r for r in results if r["level"] == level_filter]

    if not results:
        console.print("[red]Keine Ergebnisse gefunden.[/red]")
        return

    # Statistiken
    recalls = [r["recall"] for r in results if r["error"] == 0]
    hits = [r["hit"] for r in results if r["error"] == 0]
    errors = [r for r in results if r["error"] == 1]

    console.print(Panel(
        f"[bold]{len(results)}[/bold] Fragen  ·  "
        f"[green]{sum(hits)}/{len(hits)} Hits[/green]  ·  "
        f"Ø Recall [bold]{sum(recalls)/len(recalls):.2f}[/bold]  ·  "
        f"[red]{len(errors)} Fehler[/red]",
        title="Macro-Vektor-RAG: Übersicht aller Antworten",
        border_style="yellow",
    ))

    for r in results:
        recall = r["recall"]
        hit = r["hit"]
        error = r["error"]
        qid = r["question_id"]
        level = r["level"]

        # Header
        status = "[green]✓ HIT[/green]" if hit else "[red]✗ MISS[/red]"
        if error:
            status = "[red]⚠ ERROR[/red]"

        recall_text = f"[{_recall_color(recall)}]{recall:.2f}[/]"

        console.print(f"\n{'─' * 90}")
        console.print(
            f"  [{_recall_color(recall)}]●[/] [bold]{qid}[/bold]  "
            f"Level {level}  ·  Recall {recall_text}  ·  {status}  ·  "
            f"{r['total_tokens']:,} Tokens  ·  {r['total_duration_s']:.1f}s"
        )

        # Frage
        console.print(f"  [bold]Frage:[/bold] {r['question']}")

        # Normen
        gt_str = _format_gt(r["ground_truth"])
        matched_str = _format_norms(r["matched_norms"])
        n_expected = r["expected_norms_count"]
        n_matched = len(json.loads(r["matched_norms"]) if isinstance(r["matched_norms"], str) else r["matched_norms"])

        console.print(f"  [bold]Erwartet ({n_expected}):[/bold] [dim]{gt_str}[/dim]")
        console.print(
            f"  [bold]Gefunden ({n_matched}):[/bold] "
            f"[{'green' if n_matched == n_expected else 'red'}]{matched_str or '–'}[/]"
        )

        # Fehlende Normen
        if n_matched < n_expected:
            gt_set = {(n["sr"], n["eid"]) for n in r["ground_truth"]}
            try:
                matched = json.loads(r["matched_norms"]) if isinstance(r["matched_norms"], str) else r["matched_norms"]
                matched_set = {(n["sr"], n["eid"]) for n in matched}
            except (json.JSONDecodeError, KeyError):
                matched_set = set()
            missing = gt_set - matched_set
            if missing:
                miss_str = ", ".join(f"{sr} {eid}" for sr, eid in sorted(missing))
                console.print(f"  [bold red]Fehlend:[/bold red] [red]{miss_str}[/red]")

        # Antwort
        answer = r.get("answer", "")
        if error and r.get("error_message"):
            console.print(f"  [red]Fehler: {r['error_message']}[/red]")
        elif answer:
            if full:
                console.print(f"  [bold]Antwort:[/bold]")
                for line in answer.split("\n"):
                    console.print(f"    {line}")
            else:
                truncated = answer.replace("\n", " ")[:200]
                if len(answer) > 200:
                    truncated += "…"
                console.print(f"  [bold]Antwort:[/bold] [dim]{truncated}[/dim]")

        # Quellen-Zusammenfassung
        sources = r.get("sources", [])
        if sources:
            sr_counts = {}
            for s in sources:
                sr = s["sr"]
                sr_counts[sr] = sr_counts.get(sr, 0) + 1
            src_str = ", ".join(f"{sr} ({n})" for sr, n in sorted(sr_counts.items(), key=lambda x: -x[1])[:5])
            console.print(f"  [bold]Quellen:[/bold] [dim]{len(sources)} Artikel aus: {src_str}[/dim]")

    # Zusammenfassung pro Level
    console.print(f"\n{'═' * 90}")
    console.print("\n[bold]Zusammenfassung nach Level:[/bold]")

    levels = sorted(set(r["level"] for r in results))
    table = Table(show_lines=True, header_style="bold")
    table.add_column("Level", justify="center", width=8)
    table.add_column("n", justify="right", width=5)
    table.add_column("Ø Recall", justify="right", width=10)
    table.add_column("Hits", justify="right", width=10)
    table.add_column("Perfekt", justify="right", width=10)
    table.add_column("Fehler", justify="right", width=8)

    for level in levels:
        lvl_results = [r for r in results if r["level"] == level]
        lvl_clean = [r for r in lvl_results if r["error"] == 0]
        n = len(lvl_results)
        n_err = len([r for r in lvl_results if r["error"] == 1])
        if lvl_clean:
            avg_r = sum(r["recall"] for r in lvl_clean) / len(lvl_clean)
            n_hits = sum(r["hit"] for r in lvl_clean)
            n_perfect = sum(1 for r in lvl_clean if r["recall"] == 1.0)
        else:
            avg_r, n_hits, n_perfect = 0, 0, 0

        table.add_row(
            Text(level, style="bold"),
            str(n),
            Text(f"{avg_r:.2f}", style=_recall_color(avg_r)),
            f"{n_hits}/{len(lvl_clean)}",
            f"{n_perfect}/{len(lvl_clean)}",
            Text(str(n_err), style="red" if n_err else "green"),
        )

    console.print(table)


def main():
    parser = argparse.ArgumentParser(description="Macro-Vektor-RAG: Alle Antworten anzeigen")
    parser.add_argument("--model", default="flash", help="flash oder lite (Standard: flash)")
    parser.add_argument("--run", default="r1", help="Run-ID (Standard: r1)")
    parser.add_argument("--questions", default="questions_1",
                        help="Fragen-Set: questions_1 (formal), questions_2 (einfach), "
                             "questions_3 (umgangssprache), questions_4 (tippfehler)")
    parser.add_argument("--level", help="Nur dieses Level anzeigen (A, B, C, D)")
    parser.add_argument("--full", action="store_true", help="Volle Antworten anzeigen")
    args = parser.parse_args()

    results = _load_results(args.model, args.run, args.questions)
    if not results:
        console.print(f"[red]Keine Ergebnisse für {args.model}/{args.run} gefunden.[/red]")
        console.print(f"[dim]Gesucht in: {RESULTS_DIR / args.model / args.run}[/dim]")
        sys.exit(1)

    console.print(Panel(
        f"Modell: [bold]{args.model}[/bold]  ·  Run: [bold]{args.run}[/bold]  ·  "
        f"Fragen: [bold]{args.questions}[/bold]"
        + (f"  ·  Level: [bold]{args.level}[/bold]" if args.level else ""),
        title="Filter",
        border_style="dim",
    ))

    render_overview(results, full=args.full, level_filter=args.level)


if __name__ == "__main__":
    main()
