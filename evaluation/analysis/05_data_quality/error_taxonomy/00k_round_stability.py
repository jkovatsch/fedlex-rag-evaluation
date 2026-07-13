"""00k — Round-Stabilität r1–r5 pro Q-ID (read-only).

Für jede Kombination (variant, system, Q-ID) werden die fünf Runs
verglichen.  Erfasst:
  • numerisch:  hit, recall, precision_law, precision_art,
                norm_distance, total_tokens, total_duration_s,
                total_tool_calls, loops      → mean, stdev, range
  • kategorial: matched_norms-Set            → Anteil-runs-mit-Modus
  • Boolean:    error                        → Anteil 1en
Tabellen:
  T1  Pro Metrik die Verteilung der Stdevs (median, q90, max).
  T2  Top-Q-IDs mit grösster Recall-Schwankung (Range > 0).
  T3  Pro System: Anteil Q-IDs mit identischem matched_norms-Set
      über alle 5 Runs ("Set-Stabilität").
  T4  Run-Anwesenheit: wie oft pro (variant,system,Q-ID) sind
      tatsächlich 5 Werte vorhanden.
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

NUMERIC_KEYS = [
    "hit", "recall", "precision_law", "precision_art",
    "norm_distance", "total_tokens", "total_duration_s",
    "total_tool_calls", "loops",
]


def to_float(v):
    if v is None:
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def main() -> None:
    console = Console()

    # key: (variant, system, qid) → list of (run_index, json_dict)
    by_q: dict[tuple[str, str, str], list[tuple[int, dict]]] = defaultdict(list)
    n_files = 0
    for variant in ("flash", "lite"):
        vbase = RUNS / variant
        if not vbase.exists():
            continue
        for r in sorted(vbase.glob("r*")):
            try:
                run_idx = int(r.name.lstrip("r"))
            except ValueError:
                continue
            for sysdir in sorted(p for p in r.iterdir() if p.is_dir()):
                if "_enG" not in sysdir.name:
                    continue
                system = sysdir.name.replace("_enG", "")
                for fp in sysdir.rglob("Q-*.json"):
                    try:
                        d = json.loads(fp.read_text())
                    except Exception:
                        continue
                    n_files += 1
                    qid = d.get("question_id") or fp.stem
                    by_q[(variant, system, qid)].append((run_idx, d))

    console.print(f"[dim]Geparste Run-Files: {n_files}; "
                  f"unique (variant,system,qid)-Tripel: {len(by_q)}[/dim]")

    # ── T1 Stdev-Verteilung pro numerischer Metrik ───────────────────
    metric_stdevs: dict[str, list[float]] = {k: [] for k in NUMERIC_KEYS}
    metric_ranges: dict[str, list[float]] = {k: [] for k in NUMERIC_KEYS}
    for (_v, _s, _q), entries in by_q.items():
        if len(entries) < 2:
            continue
        for key in NUMERIC_KEYS:
            vals = [to_float(d.get(key)) for _i, d in entries]
            vals = [x for x in vals if x is not None]
            if len(vals) < 2:
                continue
            try:
                metric_stdevs[key].append(statistics.pstdev(vals))
                metric_ranges[key].append(max(vals) - min(vals))
            except statistics.StatisticsError:
                pass

    def quant(xs, q):
        if not xs:
            return float("nan")
        xs = sorted(xs)
        i = max(0, min(len(xs) - 1, int(q * (len(xs) - 1))))
        return xs[i]

    console.rule("[bold]T1 · Verteilung der Round-Stdevs pro Metrik")
    t1 = Table()
    t1.add_column("Metrik")
    t1.add_column("n Q-IDs", justify="right")
    t1.add_column("median(stdev)", justify="right")
    t1.add_column("q90(stdev)", justify="right")
    t1.add_column("max(stdev)", justify="right")
    t1.add_column("median(range)", justify="right")
    t1.add_column("max(range)", justify="right")
    for k in NUMERIC_KEYS:
        s = metric_stdevs[k]
        rg = metric_ranges[k]
        t1.add_row(
            k, str(len(s)),
            f"{quant(s, 0.5):.4g}" if s else "—",
            f"{quant(s, 0.9):.4g}" if s else "—",
            f"{max(s):.4g}" if s else "—",
            f"{quant(rg, 0.5):.4g}" if rg else "—",
            f"{max(rg):.4g}" if rg else "—",
        )
    console.print(t1)

    # ── T2 Top instabile Q-IDs nach Recall-Range ─────────────────────
    rows: list[tuple[float, str, str, str, list, float, float]] = []
    for (variant, system, qid), entries in by_q.items():
        vals = [to_float(d.get("recall")) for _i, d in entries]
        vals = [x for x in vals if x is not None]
        if len(vals) < 2:
            continue
        rg = max(vals) - min(vals)
        if rg > 0:
            rows.append((rg, variant, system, qid, sorted(vals),
                         statistics.mean(vals),
                         statistics.pstdev(vals)))
    rows.sort(reverse=True)
    console.rule(
        f"[bold]T2 · Q-IDs mit Recall-Schwankung "
        f"(n={len(rows)}, Top 25)"
    )
    t2 = Table()
    t2.add_column("Variante")
    t2.add_column("System")
    t2.add_column("Q-ID")
    t2.add_column("recall-Werte (sortiert)")
    t2.add_column("mean", justify="right")
    t2.add_column("stdev", justify="right")
    t2.add_column("range", justify="right")
    for rg, variant, system, qid, vals, m, s in rows[:25]:
        t2.add_row(variant, system, qid,
                   ", ".join(f"{v:.2f}" for v in vals),
                   f"{m:.3f}", f"{s:.3f}", f"{rg:.3f}")
    console.print(t2)

    # ── T3 Set-Stabilität matched_norms ──────────────────────────────
    sys_stable: dict[tuple[str, str], list[bool]] = defaultdict(list)
    for (variant, system, qid), entries in by_q.items():
        if len(entries) < 5:
            sys_stable[(variant, system)].append(False)
            continue
        sets = []
        for _i, d in entries:
            mn = d.get("matched_norms") or []
            try:
                key = tuple(sorted(json.dumps(m, sort_keys=True)
                                   for m in mn))
            except Exception:
                key = (str(mn),)
            sets.append(key)
        identical = len(set(sets)) == 1
        sys_stable[(variant, system)].append(identical)

    console.rule("[bold]T3 · matched_norms-Set-Stabilität "
                 "(alle 5 Runs identisch)")
    t3 = Table()
    t3.add_column("Variante")
    t3.add_column("System")
    t3.add_column("Q-IDs", justify="right")
    t3.add_column("alle 5 identisch", justify="right")
    t3.add_column("Anteil", justify="right")
    for (variant, system), arr in sorted(sys_stable.items()):
        n = len(arr)
        n_id = sum(arr)
        t3.add_row(variant, system, str(n), str(n_id),
                   f"{n_id/n*100:.1f}%" if n else "—")
    console.print(t3)

    # ── T4 Run-Anwesenheit ──────────────────────────────────────────
    presence: dict[int, int] = defaultdict(int)
    for entries in by_q.values():
        presence[len({i for i, _ in entries})] += 1
    console.rule("[bold]T4 · Wie viele Runs sind pro Q-ID vorhanden?")
    t4 = Table()
    t4.add_column("# distinct runs", justify="right")
    t4.add_column("# (variant,system,qid)-Tripel", justify="right")
    for k in sorted(presence):
        t4.add_row(str(k), str(presence[k]))
    console.print(t4)

    console.rule("[bold]Lesehinweis")
    console.print(
        "[dim]"
        "• Stdev von hit/recall ≈ 0 → deterministische Retrieval/Eval; "
        "Stdev > 0 in total_tokens/total_duration_s ist normal "
        "(LLM-Stochastik & Tool-Latenz).\n"
        "• T2 zeigt nur Q-IDs mit recall-Range > 0. Eine leere Tabelle "
        "bedeutet vollständige Recall-Stabilität.\n"
        "• Set-Stabilität in T3 ist die strengste Reproduzierbarkeits-"
        "Bedingung: nicht nur gleicher Recall, sondern wirklich derselbe "
        "Norm-Set in allen fünf Runs."
        "[/dim]"
    )


if __name__ == "__main__":
    main()
