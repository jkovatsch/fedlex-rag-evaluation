"""00r — Repro-Fingerprints (read-only).

Reine Inventur der reproduzierbaren Identifikatoren:
  • git: aktueller HEAD-Hash + Commit-Datum + Working-Tree-Änderungen.
  • Python + relevante Library-Versionen.
  • meta.json je Run-Output (run_id, system, model, n_questions,
    timestamp).
  • Verteilung der Run-Timestamps je Tag.
"""
from __future__ import annotations

import importlib.metadata as ilm
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[4]
REPO_ROOT = ROOT.parent  # thesis.jonathan.support/
RUNS = ROOT / "evaluation/results/runs"


def git(*args: str) -> str:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), *args],
            stderr=subprocess.DEVNULL,
        )
        return out.decode().strip()
    except Exception as e:
        return f"<git error: {e}>"


def main() -> None:
    console = Console()

    # ── 1. Git ────────────────────────────────────────────────────────
    console.rule("[bold]Git-Fingerprint")
    head = git("log", "-1", "--format=%H%n%ci%n%s")
    parts = head.split("\n", 2)
    sha = parts[0] if parts else "?"
    cdate = parts[1] if len(parts) > 1 else "?"
    csubj = parts[2] if len(parts) > 2 else "?"
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    n_dirty = len([
        ln for ln in git("status", "--short").splitlines() if ln.strip()
    ])
    g = Table()
    g.add_column("Schlüssel")
    g.add_column("Wert", overflow="fold")
    g.add_row("Repo-Root", str(REPO_ROOT))
    g.add_row("Branch", branch)
    g.add_row("HEAD-SHA", sha)
    g.add_row("Commit-Datum", cdate)
    g.add_row("Commit-Subject", csubj)
    g.add_row("Working-Tree dirty (Anz. Files)", str(n_dirty))
    console.print(g)

    # ── 2. Python + Libs ──────────────────────────────────────────────
    console.rule("[bold]Python + relevante Pakete")
    p = Table()
    p.add_column("Schlüssel")
    p.add_column("Wert")
    p.add_row("Python", sys.version.split()[0])
    p.add_row("Implementation", sys.implementation.name)
    p.add_row("Plattform", sys.platform)
    for pkg in ["google-genai", "chromadb", "rich", "pyyaml", "numpy",
                "pandas", "scikit-learn", "matplotlib", "lxml", "rdflib"]:
        try:
            v = ilm.version(pkg)
        except ilm.PackageNotFoundError:
            v = "—"
        p.add_row(pkg, v)
    console.print(p)

    # ── 3. meta.json je Run-Output ────────────────────────────────────
    console.rule("[bold]meta.json je Run-Output")
    m = Table()
    m.add_column("Variante")
    m.add_column("Run")
    m.add_column("System")
    m.add_column("run_id")
    m.add_column("model_name")
    m.add_column("n_questions", justify="right")
    m.add_column("timestamp")
    n_total = n_with_meta = 0
    for variant in ("flash", "lite"):
        vbase = RUNS / variant
        if not vbase.exists():
            continue
        for r in sorted(vbase.glob("r*")):
            for sysdir in sorted(p_ for p_ in r.iterdir() if p_.is_dir()
                                 and "_enG" in p_.name):
                n_total += 1
                meta = sysdir / "meta.json"
                if not meta.exists():
                    m.add_row(variant, r.name, sysdir.name,
                              "[red]missing[/red]", "—", "—", "—")
                    continue
                try:
                    d = json.loads(meta.read_text())
                except Exception as e:
                    m.add_row(variant, r.name, sysdir.name,
                              f"[red]parse:{e}[/red]", "—", "—", "—")
                    continue
                n_with_meta += 1
                m.add_row(
                    variant, r.name, sysdir.name,
                    str(d.get("run_id", "")),
                    str(d.get("model_name") or d.get("model") or ""),
                    str(d.get("n_questions", "")),
                    str(d.get("timestamp", "")),
                )
    console.print(m)
    console.print(
        f"[dim]→ {n_with_meta}/{n_total} enG-Run-Outputs mit "
        f"meta.json[/dim]"
    )

    # ── 4. Timestamp-Verteilung ───────────────────────────────────────
    console.rule("[bold]Verteilung Q-File-Timestamps (Datum)")
    days = Counter()
    for fp in RUNS.rglob("Q-*.json"):
        try:
            t = json.loads(fp.read_text()).get("timestamp", "")
        except Exception:
            continue
        if isinstance(t, str) and len(t) >= 10:
            days[t[:10]] += 1
    t4 = Table()
    t4.add_column("Datum")
    t4.add_column("# Q-Files", justify="right")
    for k in sorted(days):
        t4.add_row(k, str(days[k]))
    console.print(t4)

    console.rule("[bold]Lesehinweis")
    console.print(
        "[dim]"
        "• HEAD-SHA + Commit-Datum identifizieren den Codestand. "
        "Dirty-Working-Tree zeigt, ob unkommittierte Änderungen vorliegen.\n"
        "• Pakete-Spalte ist die exakte installierte Version im aktiven "
        "venv (.venv) — nicht zwingend identisch zur requirements.txt.\n"
        "• meta.json ist die SSoT für Run-Identität (run_id, model, "
        "questions_file, timestamp).\n"
        "• Die Timestamp-Tabelle zeigt, an welchem Tag die Run-Files "
        "erzeugt wurden — nützlich für die zeitliche Verortung der "
        "Evaluation."
        "[/dim]"
    )


if __name__ == "__main__":
    main()
