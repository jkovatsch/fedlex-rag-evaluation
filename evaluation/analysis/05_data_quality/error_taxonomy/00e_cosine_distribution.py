"""00e — Retrieval-Score-Verteilungen in den Run-JSONs (read-only).

WICHTIG — Architektur-Unterschied (sonst werden Zahlen falsch verglichen):
  • micro-vRAG  → klassischer Chunk-RAG. sources[i] = ein Chunk; Feld
    `distance` = rohe Chroma-Cosine-Distance der Query gegen einen Chunk.
  • macro-vRAG  → Document-Voting-RAG (siehe macro-vRAG-fedlex/4_query.py
    rank_documents()). sources[i] = ein Dokument; Felder:
        score      = n_hits / (mean_dist + 0.01)
        n_hits     = wie viele Chunks dieses Dokuments unter den Top-100 lagen
        mean_dist  = mittlere Chunk-Distanz dieses Dokuments
    Es gibt KEINE rohe Chunk-Distance auf Top-Level. mean_dist ist
    bereits über n_hits Chunks gemittelt; ein direkter Vergleich gegen
    Micros rohe `distance` ist methodisch unzulässig (Mittelwertbildung
    drückt Streuung künstlich nach unten).

  • graphRAG    → kein numerischer Retrieval-Score in sources.

Ziel: Verteilungen pro System getrennt zeigen, kein Δ-Vergleich
zwischen Macro und Micro.
"""
from __future__ import annotations

import json
import statistics
from collections import defaultdict
from pathlib import Path

from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[4]
RUNS = ROOT / "evaluation/results/runs"


def percentile(values: list[float], q: float) -> float:
    if not values:
        return float("nan")
    s = sorted(values)
    k = (len(s) - 1) * q
    lo = int(k)
    hi = min(lo + 1, len(s) - 1)
    frac = k - lo
    return s[lo] * (1 - frac) + s[hi] * frac


def make_dist_table(title: str) -> Table:
    t = Table(title=title)
    for col in ("System", "Modell", "Level", "n_runs", "n_items",
                "min", "p25", "median", "p75", "max", "mean", "stdev"):
        t.add_column(col, justify="right" if col not in
                     ("System", "Modell", "Level") else "left")
    return t


def fmt_dist_row(t: Table, key, all_vals: list[float],
                 top1: list[float]) -> None:
    t.add_row(
        key[0], key[1], key[2],
        f"{len(top1)}", f"{len(all_vals)}",
        f"{min(all_vals):.4f}", f"{percentile(all_vals, 0.25):.4f}",
        f"{statistics.median(all_vals):.4f}",
        f"{percentile(all_vals, 0.75):.4f}",
        f"{max(all_vals):.4f}", f"{statistics.mean(all_vals):.4f}",
        f"{statistics.pstdev(all_vals):.4f}",
    )


def make_top1_table(title: str) -> Table:
    t = Table(title=title)
    for col in ("System", "Modell", "Level", "n",
                "min", "p25", "median", "p75", "max", "mean"):
        t.add_column(col, justify="right" if col not in
                     ("System", "Modell", "Level") else "left")
    return t


def fmt_top1_row(t: Table, key, v: list[float]) -> None:
    t.add_row(
        key[0], key[1], key[2], f"{len(v)}",
        f"{min(v):.4f}", f"{percentile(v, 0.25):.4f}",
        f"{statistics.median(v):.4f}", f"{percentile(v, 0.75):.4f}",
        f"{max(v):.4f}", f"{statistics.mean(v):.4f}",
    )


def main() -> None:
    console = Console()

    # Macro = Dokument-Aggregate, Micro = rohe Chunks — strikt getrennt
    micro_dists: dict[tuple, list[float]] = defaultdict(list)
    micro_top1: dict[tuple, list[float]] = defaultdict(list)

    macro_md: dict[tuple, list[float]] = defaultdict(list)
    macro_md_top1: dict[tuple, list[float]] = defaultdict(list)
    macro_score: dict[tuple, list[float]] = defaultdict(list)
    macro_score_top1: dict[tuple, list[float]] = defaultdict(list)
    macro_nhits: dict[tuple, list[int]] = defaultdict(list)

    n_total = n_grag = n_macro = n_micro = n_no_data = 0
    for fp in sorted(RUNS.rglob("*.json")):
        try:
            data = json.loads(fp.read_text())
        except Exception:
            continue
        n_total += 1
        system = data.get("system", "?")
        if "graphRAG" in system or "graphrag" in system.lower():
            n_grag += 1
            continue
        model = str(data.get("model_name") or data.get("model", "?"))
        level = str(data.get("level", "?"))
        sources = data.get("sources") or []
        if not sources:
            n_no_data += 1
            continue
        key = (system, model, level)

        if system == "macro-vRAG":
            n_macro += 1
            md_vals: list[float] = []
            sc_vals: list[float] = []
            for s in sources:
                if not isinstance(s, dict):
                    continue
                md = s.get("mean_dist")
                sc = s.get("score")
                nh = s.get("n_hits")
                if isinstance(md, (int, float)):
                    md_vals.append(float(md))
                if isinstance(sc, (int, float)):
                    sc_vals.append(float(sc))
                if isinstance(nh, int):
                    macro_nhits[key].append(nh)
            if md_vals:
                macro_md[key].extend(md_vals)
                macro_md_top1[key].append(md_vals[0])
            if sc_vals:
                macro_score[key].extend(sc_vals)
                macro_score_top1[key].append(sc_vals[0])
        elif system == "micro-vRAG":
            n_micro += 1
            d_vals: list[float] = []
            for s in sources:
                if not isinstance(s, dict):
                    continue
                d = s.get("distance")
                if isinstance(d, (int, float)):
                    d_vals.append(float(d))
            if d_vals:
                micro_dists[key].extend(d_vals)
                micro_top1[key].append(d_vals[0])

    console.rule("[bold]Datei-Inventur")
    console.print(
        f"Run-JSONs gesamt: [b]{n_total}[/b]   |   "
        f"graphRAG (kein Score): [b]{n_grag}[/b]   |   "
        f"macro-vRAG: [b]{n_macro}[/b]   |   "
        f"micro-vRAG: [b]{n_micro}[/b]   |   "
        f"vRAG ohne sources: [b]{n_no_data}[/b]"
    )

    # ── Micro: rohe Chunk-Distance ─────────────────────────────────────
    console.rule("[bold cyan]micro-vRAG — rohe Chunk-Distance "
                 "(sources[i].distance)")
    console.print("[dim]ein Datenpunkt = eine Query×Chunk-Distance "
                  "(Top-10 Chunks je Frage).[/dim]")
    t = make_dist_table("micro-vRAG · alle Chunk-Distanzen")
    for k in sorted(micro_dists):
        fmt_dist_row(t, k, micro_dists[k], micro_top1[k])
    console.print(t)

    t = make_top1_table("micro-vRAG · Top-1 Chunk-Distance je Frage")
    for k in sorted(micro_top1):
        fmt_top1_row(t, k, micro_top1[k])
    console.print(t)

    # ── Macro: Dokument-Aggregate ──────────────────────────────────────
    console.rule("[bold magenta]macro-vRAG — Dokument-Aggregate "
                 "(Document-Voting)")
    console.print(
        "[dim]ein Datenpunkt = ein Dokument im Top-5-Voting (nicht ein "
        "Chunk). mean_dist ist über n_hits Chunks gemittelt; n_hits ist "
        "die tatsächliche Treiberkennzahl, "
        "score = n_hits / (mean_dist + 0.01).[/dim]"
    )

    t = make_dist_table(
        "macro-vRAG · mean_dist (Mittelwert pro Dokument, vor-aggregiert)"
    )
    for k in sorted(macro_md):
        fmt_dist_row(t, k, macro_md[k], macro_md_top1[k])
    console.print(t)

    t = make_top1_table(
        "macro-vRAG · mean_dist des Top-1-Dokuments je Frage"
    )
    for k in sorted(macro_md_top1):
        fmt_top1_row(t, k, macro_md_top1[k])
    console.print(t)

    t = make_dist_table(
        "macro-vRAG · score (Voting-Score pro Dokument)"
    )
    for k in sorted(macro_score):
        fmt_dist_row(t, k, macro_score[k], macro_score_top1[k])
    console.print(t)

    # n_hits separat (Integer, eigene Tabelle)
    t = Table(title="macro-vRAG · n_hits pro Dokument "
              "(Chunks im Top-100-Pool, die zum Dokument gehören)")
    for col in ("System", "Modell", "Level", "n_docs",
                "min", "p25", "median", "p75", "max", "mean"):
        t.add_column(col, justify="right" if col not in
                     ("System", "Modell", "Level") else "left")
    for k in sorted(macro_nhits):
        v = macro_nhits[k]
        if not v:
            continue
        t.add_row(
            k[0], k[1], k[2], f"{len(v)}",
            f"{min(v)}", f"{percentile(v, 0.25):.1f}",
            f"{statistics.median(v):.1f}", f"{percentile(v, 0.75):.1f}",
            f"{max(v)}", f"{statistics.mean(v):.2f}",
        )
    console.print(t)

    console.rule("[bold yellow]Lesehinweis")
    console.print(
        "macro-vRAG mean_dist [b]nicht[/b] direkt mit micro-vRAG distance "
        "vergleichen: das eine ist ein Mittelwert über mehrere Chunks, das "
        "andere eine rohe Einzeldistanz. Aussagekräftig sind nur die "
        "Verteilungen [b]innerhalb[/b] eines Systems über die Levels."
    )


if __name__ == "__main__":
    main()
