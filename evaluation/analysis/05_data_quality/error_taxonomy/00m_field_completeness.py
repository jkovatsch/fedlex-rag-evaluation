"""00m — Field-Completeness & Sources-Schema (read-only).

Pro System × Variante:
  T1  Top-Level-Felder: Anteil null/missing/empty pro Feld.
  T2  sources-Schema: pro System welche sub-Keys existieren in
      sources[i] und wie oft (Anteil).
  T3  Anteil Files mit error≠0 oder error_message≠"" (Cross-check
      gegen 00n).
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[4]
RUNS = ROOT / "evaluation/results/runs"

TOP_KEYS = [
    "run_id", "experiment", "system", "model", "model_name",
    "questions_file", "question_id", "level", "question",
    "timestamp", "hit", "candidate_match", "norm_distance",
    "recall", "precision_law", "precision_art",
    "matched_norms", "expected_norms_count",
    "total_tokens", "input_tokens", "output_tokens",
    "total_duration_s", "total_tool_calls", "loops",
    "error", "error_message",
    "ground_truth", "sources", "answer", "tool_log",
    "usage_by_agent",
]


def is_empty(v) -> bool:
    if v is None:
        return True
    if isinstance(v, str) and v.strip() == "":
        return True
    if isinstance(v, (list, dict)) and len(v) == 0:
        return True
    return False


def main() -> None:
    console = Console()

    # field_stats[(variant, system)][key] = (n_total, n_missing, n_empty)
    field_stats: dict[tuple[str, str], dict[str, list[int]]] = \
        defaultdict(lambda: defaultdict(lambda: [0, 0, 0]))
    sources_keys: dict[tuple[str, str], Counter] = defaultdict(Counter)
    sources_total_items: dict[tuple[str, str], int] = defaultdict(int)
    error_stats: dict[tuple[str, str], list[int]] = \
        defaultdict(lambda: [0, 0, 0])  # n_total, n_error_flag, n_msg

    for variant in ("flash", "lite"):
        vbase = RUNS / variant
        if not vbase.exists():
            continue
        for r in sorted(vbase.glob("r*")):
            for sysdir in sorted(p for p in r.iterdir() if p.is_dir()
                                 and "_enG" in p.name):
                system = sysdir.name.replace("_enG", "")
                key_vs = (variant, system)
                for fp in sysdir.rglob("Q-*.json"):
                    try:
                        d = json.loads(fp.read_text())
                    except Exception:
                        continue
                    # Top-level field stats
                    for k in TOP_KEYS:
                        stats = field_stats[key_vs][k]
                        stats[0] += 1
                        if k not in d:
                            stats[1] += 1
                        elif is_empty(d.get(k)):
                            stats[2] += 1
                    # Sources schema
                    sources = d.get("sources") or []
                    if isinstance(sources, list):
                        for item in sources:
                            sources_total_items[key_vs] += 1
                            if isinstance(item, dict):
                                for sk in item:
                                    sources_keys[key_vs][sk] += 1
                    # Error
                    es = error_stats[key_vs]
                    es[0] += 1
                    err_flag = d.get("error")
                    if err_flag not in (None, 0, False, ""):
                        es[1] += 1
                    em = d.get("error_message")
                    if isinstance(em, str) and em.strip():
                        es[2] += 1

    # ── T1 Top-Level Completeness ────────────────────────────────────
    console.rule("[bold]T1 · Top-Level-Felder: Anteil missing/empty")
    t1 = Table()
    t1.add_column("Variante")
    t1.add_column("System")
    t1.add_column("Feld")
    t1.add_column("missing", justify="right")
    t1.add_column("empty", justify="right")
    t1.add_column("present_nonempty %", justify="right")

    for (variant, system), keymap in sorted(field_stats.items()):
        for k in TOP_KEYS:
            n_tot, n_miss, n_emp = keymap[k]
            if n_tot == 0:
                continue
            present = n_tot - n_miss - n_emp
            pct = present / n_tot * 100
            # nur hervorheben, wenn nicht 100 %
            if pct >= 99.99:
                continue
            t1.add_row(variant, system, k,
                       f"{n_miss}", f"{n_emp}",
                       f"{pct:.1f}%")
    console.print(t1 if t1.row_count else
                  "[green]Alle Felder zu 100 % present_nonempty.[/green]")

    # Volle Tabelle als Übersicht
    console.rule("[bold]T1b · Vollständige Felder-Matrix (Median pro Feld)")
    # Aggregate über variant×system: pro Feld der schlechteste pct
    field_min_pct: dict[str, tuple[float, str]] = {}
    for (variant, system), keymap in field_stats.items():
        for k, (n_tot, n_miss, n_emp) in keymap.items():
            if n_tot == 0:
                continue
            pct = (n_tot - n_miss - n_emp) / n_tot * 100
            cur = field_min_pct.get(k)
            if cur is None or pct < cur[0]:
                field_min_pct[k] = (pct, f"{variant}/{system}")
    t1b = Table()
    t1b.add_column("Feld")
    t1b.add_column("schlechteste Coverage %", justify="right")
    t1b.add_column("wo")
    for k in TOP_KEYS:
        if k not in field_min_pct:
            continue
        pct, where = field_min_pct[k]
        t1b.add_row(k, f"{pct:.1f}%",
                    where if pct < 100 else "—")
    console.print(t1b)

    # ── T2 Sources-Schema ────────────────────────────────────────────
    console.rule("[bold]T2 · sources[i]-Schema pro System")
    t2 = Table()
    t2.add_column("Variante")
    t2.add_column("System")
    t2.add_column("Items total", justify="right")
    t2.add_column("Sub-Key")
    t2.add_column("# vorhanden", justify="right")
    t2.add_column("Anteil", justify="right")

    for (variant, system) in sorted(sources_keys.keys()):
        n_tot = sources_total_items[(variant, system)]
        if n_tot == 0:
            t2.add_row(variant, system, "0", "—", "—", "—")
            continue
        for sk, n in sources_keys[(variant, system)].most_common():
            t2.add_row(variant, system, f"{n_tot}", sk, f"{n}",
                       f"{n/n_tot*100:.1f}%")
    console.print(t2)

    # ── T3 Error-Felder ──────────────────────────────────────────────
    console.rule("[bold]T3 · error / error_message Häufigkeit")
    t3 = Table()
    t3.add_column("Variante")
    t3.add_column("System")
    t3.add_column("Files", justify="right")
    t3.add_column("error≠0/None/False", justify="right")
    t3.add_column("error_message gefüllt", justify="right")
    for (variant, system), (n_tot, n_err, n_msg) in sorted(
            error_stats.items()):
        t3.add_row(variant, system, f"{n_tot}",
                   f"{n_err} ({n_err/n_tot*100:.1f}%)" if n_tot else "—",
                   f"{n_msg} ({n_msg/n_tot*100:.1f}%)" if n_tot else "—")
    console.print(t3)

    # ── Lesehinweis ──────────────────────────────────────────────────
    console.rule("[bold]Lesehinweis")
    console.print(
        "[dim]"
        "• T1 listet nur Felder mit < 100 % present_nonempty Coverage; "
        "leere Tabelle = perfekte Vollständigkeit.\n"
        "• T1b zeigt für jedes Feld die schlechteste Coverage über "
        "alle 8 (variant, system)-Kombinationen.\n"
        "• T2 dokumentiert die heterogene sources[i]-Struktur:\n"
        "    macro-vRAG: {sr, eid, score, n_hits, mean_dist}\n"
        "    micro-vRAG: {sr, eid, distance}\n"
        "    macro-graphRAG: ELI/heading-Metadaten\n"
        "    micro-graphRAG: minimaler {sr, eid}.\n"
        "• T3 cross-checkt error≠0 Anteil, Detail-Katalog folgt in 00n."
        "[/dim]"
    )


if __name__ == "__main__":
    main()
