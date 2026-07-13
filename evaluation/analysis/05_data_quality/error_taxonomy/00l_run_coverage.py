"""00l — Run-Coverage Q-IDs (read-only).

Erwartung pro Evaluation-Run-Output:
  • enG-Verzeichnis     → 30 Q-IDs aus dem Fragenkatalog (Q-01-A …
    Q-30-C); jede Q-ID einmal.  Über vier Stufendateien (questions_1..4)
    ist der ID-Satz identisch, deshalb 30 Q-IDs ≠ 120 Files.  Die Run-
    Engine schreibt aber ein File pro (Stufe × Q-ID) → 4 × 30 = 120.
  • cross_law-Verzeichnis → 3 IDs (CL-S2-01, CL-S2-02, CL-S3-01).

Dieses Skript prüft pro (variant, run, system_dir):
  1. enG: vorhandene Q-ID×Stufen-Files vs. erwartete 4 × 30 = 120.
  2. cross_law: vorhandene CL-Files vs. erwartete 3.
  3. Globale Sicht: welche Q-IDs des Katalogs fehlen jemals
     irgendwo? — sollte leer sein, wenn alles vollständig ist.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[4]
QBASE = ROOT / "evaluation/question"
RUNS = ROOT / "evaluation/results/runs"


def main() -> None:
    console = Console()

    # ── Katalog laden ─────────────────────────────────────────────────
    eng_files = sorted((QBASE / "enG").glob("questions_*.json"))
    eng_ids_per_stufe: dict[int, list[str]] = {}
    for f in eng_files:
        try:
            data = json.loads(f.read_text())
        except Exception:
            continue
        stufe = int(f.stem.split("_")[-1])
        eng_ids_per_stufe[stufe] = [it.get("id") for it in data
                                    if isinstance(it, dict)]
    eng_id_set = set().union(*[set(v) for v in eng_ids_per_stufe.values()])

    cl_data = json.loads((QBASE / "cross_law" /
                          "questions.json").read_text())
    cl_ids = [f.get("id") for f in (cl_data.get("fragen") or [])
              if isinstance(f, dict)]

    console.print(
        f"[dim]Katalog enG: {len(eng_id_set)} Q-IDs × "
        f"{len(eng_ids_per_stufe)} Stufen = "
        f"{len(eng_id_set) * len(eng_ids_per_stufe)} erwartete Files.\n"
        f"Katalog cross_law: {len(cl_ids)} Q-IDs (1 File je ID = "
        f"{len(cl_ids)}).[/dim]"
    )

    # ── enG-Coverage pro Run ──────────────────────────────────────────
    expected_eng = sum(len(v) for v in eng_ids_per_stufe.values())
    console.rule(f"[bold]enG-Run-Coverage  (Soll: {expected_eng} Files je Run)")
    t1 = Table()
    t1.add_column("Variante")
    t1.add_column("Run")
    t1.add_column("System")
    t1.add_column("Q-Files", justify="right")
    t1.add_column("unique Q-IDs", justify="right")
    t1.add_column("fehlende IDs", justify="right")
    t1.add_column("Status")

    missing_global: dict[str, set[str]] = defaultdict(set)

    for variant in ("flash", "lite"):
        vbase = RUNS / variant
        if not vbase.exists():
            continue
        for r in sorted(vbase.glob("r*")):
            for sysdir in sorted(p for p in r.iterdir() if p.is_dir()
                                 and "_enG" in p.name):
                files = list(sysdir.rglob("Q-*.json"))
                ids = set()
                for fp in files:
                    try:
                        d = json.loads(fp.read_text())
                        qid = d.get("question_id") or fp.stem
                    except Exception:
                        qid = fp.stem
                    ids.add(qid)
                missing = eng_id_set - ids
                if missing:
                    missing_global[sysdir.name] |= missing
                status = ("[green]✓[/green]" if len(files) == expected_eng
                          and not missing
                          else "[red]✗[/red]")
                t1.add_row(variant, r.name, sysdir.name,
                           f"{len(files)}", f"{len(ids)}",
                           f"{len(missing)}", status)
    console.print(t1)

    # ── cross_law-Coverage pro Run ────────────────────────────────────
    cl_set = set(cl_ids)
    console.rule(f"[bold]cross_law-Run-Coverage  (Soll: {len(cl_ids)} Files)")
    t2 = Table()
    t2.add_column("Variante")
    t2.add_column("Run")
    t2.add_column("System")
    t2.add_column("CL-Files", justify="right")
    t2.add_column("unique IDs", justify="right")
    t2.add_column("fehlende IDs")
    t2.add_column("Status")
    for variant in ("flash", "lite"):
        vbase = RUNS / variant
        if not vbase.exists():
            continue
        for r in sorted(vbase.glob("r*")):
            for sysdir in sorted(p for p in r.iterdir() if p.is_dir()
                                 and "_cross_law" in p.name):
                files = list(sysdir.rglob("CL-*.json"))
                ids = set(fp.stem for fp in files)
                missing = cl_set - ids
                status = ("[green]✓[/green]"
                          if len(files) == len(cl_ids) and not missing
                          else "[red]✗[/red]")
                t2.add_row(variant, r.name, sysdir.name,
                           f"{len(files)}", f"{len(ids)}",
                           ", ".join(sorted(missing)) if missing else "—",
                           status)
    console.print(t2)

    # ── Globale Q-ID-Lücken ───────────────────────────────────────────
    console.rule("[bold]Globale enG-Lücken pro System")
    t3 = Table()
    t3.add_column("System-Verzeichnis")
    t3.add_column("Q-IDs jemals fehlend")
    if missing_global:
        for sys_, miss in sorted(missing_global.items()):
            t3.add_row(sys_, ", ".join(sorted(miss)))
    else:
        t3.add_row("[green]keine[/green]",
                   "alle 30 Q-IDs in jedem Run-Output enthalten")
    console.print(t3)

    # ── Lesehinweis ──────────────────────────────────────────────────
    console.rule("[bold]Lesehinweis")
    console.print(
        "[dim]"
        "• enG: 30 Q-IDs (Q-01..Q-30-X) sind über alle 4 Stufendateien "
        "identisch; pro Run werden 30 × 4 = 120 Q-Files erwartet.\n"
        "• cross_law: 3 Q-IDs (CL-S2-01, CL-S2-02, CL-S3-01); 1 File "
        "pro ID pro Run.\n"
        "• Vollständige Coverage = 100 % bedeutet nur, dass jede Frage "
        "abgearbeitet wurde — sagt nichts über Antwort-Korrektheit aus "
        "(siehe 00m, 00n)."
        "[/dim]"
    )


if __name__ == "__main__":
    main()
