"""00j — Experiment-YAML ↔ Run-Output-Inventar (read-only).

Manifests in `experiments/*.yaml` sind die Single-Source-of-Truth (SSoT)
für die Evaluation. Dieses Skript prüft, ob jedes Manifest tatsächlich
zu Output-Dateien geführt hat.

Produkt-Tabellen:
  1. YAML-Inventar (id, type, category, status, n_runs, model, top_k).
  2. SSoT-Run × Filesystem: pro deklariertem Run-Output-Verzeichnis die
     Anzahl Q-*.json bzw. CL-*.json + meta.json + Status (✓ vorhanden,
     leer oder fehlend).
  3. Cross-Law-Sektion separat: enG-Verzeichnisse enthalten 30 Q-Files
     (4 Stilstufen → 120 Q-IDs), cross_law-Verzeichnisse enthalten
     CL-S2-01/CL-S2-02/CL-S3-01.json (3 Files) plus meta.json.
"""
from __future__ import annotations

import collections
from pathlib import Path

import yaml
from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[4]
EXP_DIR = ROOT / "experiments"
RUNS_BASE = ROOT / "evaluation/results/runs"


def main() -> None:
    console = Console()

    # ── 1. YAML-Inventar ──────────────────────────────────────────────
    console.rule("[bold]Experiment-Manifeste (experiments/*.yaml)")
    t = Table()
    t.add_column("Datei")
    t.add_column("id")
    t.add_column("type")
    t.add_column("category")
    t.add_column("status")
    t.add_column("n_runs", justify="right")
    t.add_column("model (r1)")
    t.add_column("top_k", justify="right")

    manifests: list[tuple[Path, dict]] = []
    for fp in sorted(EXP_DIR.glob("*.yaml")):
        try:
            d = yaml.safe_load(fp.read_text())
        except Exception as e:
            t.add_row(fp.name, f"[red]parse error: {e}[/red]",
                      "", "", "", "", "", "")
            continue
        if not isinstance(d, dict):
            continue
        manifests.append((fp, d))
        runs = d.get("runs") or []
        first = runs[0] if runs else {}
        params = (first.get("params") or {}) if isinstance(first, dict) else {}
        t.add_row(
            fp.name,
            str(d.get("id", "")),
            str(d.get("type", "")),
            str(d.get("category", "")),
            str(d.get("status", "")),
            str(len(runs)),
            str(params.get("model", "—")),
            str(params.get("top_k", "—")),
        )
    console.print(t)

    # ── 2. Manifest-Run × Filesystem-Konsistenz ───────────────────────
    console.rule("[bold]Deklarierte Run-Outputs vs. tatsächliche Dateien")
    t2 = Table()
    t2.add_column("Manifest")
    t2.add_column("run_index", justify="right")
    t2.add_column("Output-Dir (relativ)", overflow="fold")
    t2.add_column("Q-Files", justify="right")
    t2.add_column("CL-Files", justify="right")
    t2.add_column("meta.json", justify="center")
    t2.add_column("Status")

    declared_total = 0
    found_total = 0
    for fp, d in manifests:
        runs = d.get("runs") or []
        for r in runs:
            if not isinstance(r, dict):
                continue
            outdir_str = ((r.get("outputs") or {}).get("dir")) or ""
            if not outdir_str:
                continue
            declared_total += 1
            # Pfad relativ zu repo root oder absolut
            p = Path(outdir_str)
            if "Fedlex-RAG-Evaluation" in p.parts:
                idx = p.parts.index("Fedlex-RAG-Evaluation")
                p = Path(*p.parts[idx + 1:])
            full = ROOT / p
            run_index = (r.get("params") or {}).get("run_index", "—")
            if not full.exists():
                t2.add_row(fp.name, str(run_index), str(p),
                           "—", "—", "—",
                           "[red]missing[/red]")
                continue
            qn = sum(1 for _ in full.rglob("Q-*.json"))
            cln = sum(1 for _ in full.rglob("CL-*.json"))
            meta = (full / "meta.json").exists()
            if qn + cln > 0:
                found_total += 1
            status = ("[green]✓ ok[/green]" if qn + cln > 0
                      else "[yellow]leer[/yellow]")
            t2.add_row(fp.name, str(run_index), str(p),
                       f"{qn}", f"{cln}",
                       "[green]✓[/green]" if meta else "[red]✗[/red]",
                       status)
    console.print(t2)
    console.print(
        f"[dim]→ deklarierte Run-Outputs: {declared_total} | "
        f"mit Daten gefüllt: {found_total}[/dim]"
    )

    # ── 3. Globale Filesystem-Übersicht ───────────────────────────────
    console.rule("[bold]Filesystem-Übersicht runs/")
    t3 = Table()
    t3.add_column("Variante")
    t3.add_column("Run")
    t3.add_column("System-Verzeichnis")
    t3.add_column("Q-Files", justify="right")
    t3.add_column("CL-Files", justify="right")
    t3.add_column("meta", justify="center")

    qsum = clsum = metasum = 0
    for variant in ("flash", "lite"):
        vbase = RUNS_BASE / variant
        if not vbase.exists():
            continue
        for r in sorted(vbase.glob("r*")):
            for sysdir in sorted(p for p in r.iterdir() if p.is_dir()):
                qn = sum(1 for _ in sysdir.rglob("Q-*.json"))
                cln = sum(1 for _ in sysdir.rglob("CL-*.json"))
                meta = (sysdir / "meta.json").exists()
                qsum += qn
                clsum += cln
                metasum += int(meta)
                t3.add_row(variant, r.name, sysdir.name,
                           f"{qn}", f"{cln}",
                           "[green]✓[/green]" if meta
                           else "[red]✗[/red]")
    console.print(t3)
    console.print(
        f"[dim]Σ Q-Files: {qsum} · CL-Files: {clsum} · "
        f"meta.json: {metasum} Verzeichnisse[/dim]"
    )

    # ── 4. Lesehinweise ───────────────────────────────────────────────
    console.rule("[bold]Lesehinweis")
    console.print(
        "[dim]"
        "• 8 Evaluation-Manifeste (macro/micro × graphRAG/vRAG × "
        "flash/lite) deklarieren je 5 Runs → 40 Run-Output-Verzeichnisse.\n"
        "• Jedes enG-Verzeichnis enthält 120 Q-Files (4 Stilstufen × 30 "
        "Q-IDs aus dem enG-Fragenkatalog), summa 4 800 Q-Files (siehe "
        "00 Inventory).\n"
        "• cross_law-Verzeichnisse existieren parallel und enthalten "
        "3 CL-Files pro System × Run × Variante (gesamt 120) plus "
        "meta.json (80 Verzeichnisse).\n"
        "• 5 Analysis-Manifeste haben kein runs:-Array; ihre Outputs "
        "liegen in evaluation/results/analysis/0{1..5}_*. Diese werden "
        "in 00j nicht weiter aufgelöst.\n"
        "• run_all_experiments.yaml ist ein Orchestrator-Manifest "
        "(parallel=4, phases=[flash, lite, repro, rebuild, analyze]) "
        "und referenziert die anderen Manifeste."
        "[/dim]"
    )


if __name__ == "__main__":
    main()
