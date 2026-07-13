#!/usr/bin/env python3
"""
run_all_experiments.py – Vollständige Reproduktion aller Fedlex RAG Experimente.
=================================================================================

Dieses Skript führt ALLE Experimente durch und erstellt die finale Analyse.
Es ist idempotent: bereits abgeschlossene Fragen werden übersprungen (Resume).

Phasen:
  1. Health-Check       – Prüft Umgebung, Daten, Modelle
  2. Flash-Experimente  – EXP1-4 mit Gemini Flash (8 Runs)
  3. Lite-Experimente   – EXP1-4 mit Gemini Flash Lite (8 Runs)
  4. Reproduzierbarkeit – 4 weitere Runs pro Konfiguration (r2-r5, Flash + Lite)
  5. CSV-Rebuild        – all_results.csv aus allen JSON-Dateien neu aufbauen
  6. Analyse            – Alle 7 Analyse-Skripte ausführen

Usage:
  # Alles ausführen (Standard):
  python run_all_experiments.py

  # Nur bestimmte Phasen:
  python run_all_experiments.py --phase flash
  python run_all_experiments.py --phase lite
  python run_all_experiments.py --phase repro
  python run_all_experiments.py --phase rebuild
  python run_all_experiments.py --phase analyze

  # Ab einer bestimmten Phase weitermachen:
  python run_all_experiments.py --from lite

  # Parallelisiert (4 Experimente gleichzeitig):
  python run_all_experiments.py --parallel 4

  # Nur CSV neu aufbauen + Analyse (nach manuellen Runs):
  python run_all_experiments.py --phase rebuild --phase analyze

  # Geschätzter Aufwand:
  #   Phase 2 (Flash):  ~8h  (macro-graphRAG dominiert: ~3min/Frage × 120+3)
  #   Phase 3 (Lite):   ~4h  (Lite ist schneller)
  #   Phase 4 (Repro):  ~32h (4 weitere Runs × Phase 2)
  #   Phase 5+6:        <1min

Voraussetzungen:
  - Python 3.11+ mit installiertem venv (chromadb, google-genai, etc.)
  - .env mit GOOGLE_API_KEY
  - Daten: ChromaDB-Collections, XML-Dateien, Frage-JSONs
  - GraphRAG-Server muss laufen (für micro-graphRAG und macro-graphRAG)
"""

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

# ── Projekt-Root ──────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

# ── Farb-Helpers ──────────────────────────────────────────────────
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"

PHASE_ORDER = ["health", "both", "repro", "rebuild", "analyze"]
VALID_PHASES = PHASE_ORDER + ["flash", "lite"]

# Wird von --parallel gesetzt (default: 1 = sequentiell)
PARALLEL = 1

# ── Experiment-Definitionen ───────────────────────────────────────
# Jede Zeile: (System, Dataset, Wrapper-Skript relativ zu ROOT)
EXPERIMENTS = [
    # EXP1: micro × enG
    ("micro-vRAG",      "enG",        "evaluation/experiment/micro_vRAG/run_exp_enG.py"),
    ("micro-graphRAG",  "enG",        "evaluation/experiment/micro_graphRAG/run_exp_enG.py"),
    # EXP2: macro × enG
    ("macro-vRAG",      "enG",        "evaluation/experiment/macro_vRAG/run_exp_enG.py"),
    # EXP3: macro × cross_law
    ("macro-vRAG",      "cross_law",  "evaluation/experiment/macro_vRAG/run_exp_cross_law.py"),
    # EXP4: micro × cross_law
    ("micro-vRAG",      "cross_law",  "evaluation/experiment/micro_vRAG/run_exp_cross_law.py"),
    ("micro-graphRAG",  "cross_law",  "evaluation/experiment/micro_graphRAG/run_exp_cross_law.py"),
    # NOTE: macro-graphRAG wird separat über run_macro_graphRAG.py gesteuert
    #       (zu langsam für den gemeinsamen Batch-Lauf)
]


# ══════════════════════════════════════════════════════════════════
#  Hilfsfunktionen
# ══════════════════════════════════════════════════════════════════

def banner(title: str):
    w = 64
    print(f"\n{BOLD}{'═' * w}{RESET}")
    print(f"{BOLD}  {title}{RESET}")
    print(f"{BOLD}{'═' * w}{RESET}\n")


def phase_header(num: int, title: str):
    print(f"\n{BOLD}{'─' * 60}{RESET}")
    print(f"{BOLD}  Phase {num}: {title}{RESET}")
    print(f"{BOLD}{'─' * 60}{RESET}")


def run_python(script: str, args: list[str], label: str) -> bool:
    """Führt ein Python-Skript als Subprocess aus. Gibt True bei Erfolg zurück."""
    cmd = [sys.executable, str(ROOT / script)] + args
    print(f"\n  {BOLD}▶ {label}{RESET}")
    print(f"  {DIM}$ {' '.join(cmd)}{RESET}")
    t0 = time.time()
    result = subprocess.run(cmd, cwd=str(ROOT))
    elapsed = time.time() - t0
    if result.returncode == 0:
        print(f"  {GREEN}✓{RESET} {label} ({elapsed:.0f}s)")
        return True
    else:
        print(f"  {RED}✗{RESET} {label} fehlgeschlagen (exit={result.returncode}, {elapsed:.0f}s)")
        return False


def _run_experiment_subprocess(script: str, args: list[str], label: str, log_file: Path) -> tuple[str, bool, float]:
    """Führt ein Experiment als Subprocess mit Log-File. Für Parallelisierung."""
    cmd = [sys.executable, str(ROOT / script)] + args
    t0 = time.time()
    with open(log_file, "w") as f:
        result = subprocess.run(cmd, cwd=str(ROOT), stdout=f, stderr=subprocess.STDOUT)
    elapsed = time.time() - t0
    return label, result.returncode == 0, elapsed


def _run_batch_parallel(jobs: list[tuple[str, list[str], str]], log_dir: Path, max_workers: int | None = None):
    """Führt eine Liste von Experiment-Jobs parallel aus.

    jobs: [(script, args, label), ...]
    max_workers: Explizites Worker-Limit (default: PARALLEL).
    """
    log_dir.mkdir(parents=True, exist_ok=True)
    n = len(jobs)
    workers = min(max_workers or PARALLEL, n)
    print(f"\n  {BOLD}▶ {n} Experiment{'e' if n != 1 else ''} starten "
          f"({workers}× parallel){RESET}")
    for _, _, lbl in jobs:
        print(f"    → {lbl}")

    futures = {}
    success = 0
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, (script, args, label) in enumerate(jobs, 1):
            safe_name = label.replace(" ", "_").replace("/", "_").replace("×", "x")
            log_file = log_dir / f"{safe_name}.log"
            future = pool.submit(_run_experiment_subprocess, script, args, label, log_file)
            futures[future] = (i, label, log_file)

        for future in as_completed(futures):
            idx, label, log_file = futures[future]
            try:
                _, ok, elapsed = future.result()
            except Exception as e:
                ok, elapsed = False, 0
                print(f"  {RED}✗{RESET} {label}: Exception: {e}")
                continue

            if ok:
                success += 1
                print(f"  {GREEN}✓{RESET} {label} ({elapsed:.0f}s)")
            else:
                print(f"  {RED}✗{RESET} {label} fehlgeschlagen ({elapsed:.0f}s)")
                print(f"    Log: {log_file}")

    print(f"\n  Ergebnis: {success}/{n} erfolgreich")
    return success


def count_jsons(run_dir: Path) -> int:
    """Zählt Ergebnis-JSONs (ohne meta.json) in einem Run-Verzeichnis."""
    if not run_dir.exists():
        return 0
    return sum(1 for f in run_dir.rglob("*.json") if f.name != "meta.json")


def run_dir_path(results_dir: Path, model: str, rn: int, system: str, dataset: str) -> Path:
    """Baut den Pfad zu einem Run-Verzeichnis in der neuen Struktur:
       runs/{model}/r{N}/{system}_{dataset}/
    """
    return results_dir / model / f"r{rn}" / f"{system}_{dataset}"


def clean_error_jsons(run_dir: Path) -> int:
    """Löscht JSON-Dateien mit error=true (damit Resume sie neu verarbeitet)."""
    cleaned = 0
    if not run_dir.exists():
        return 0
    for f in run_dir.rglob("*.json"):
        if f.name == "meta.json":
            continue
        try:
            data = json.loads(f.read_text())
            if data.get("error"):
                f.unlink()
                cleaned += 1
        except (json.JSONDecodeError, OSError):
            pass
    return cleaned


# ══════════════════════════════════════════════════════════════════
#  Phase 1: Health-Check
# ══════════════════════════════════════════════════════════════════

def phase_health():
    phase_header(1, "Health-Check")
    ok = run_python("evaluation/experiment/health_check.py", ["--quick"], "Health-Check (quick)")
    if not ok:
        print(f"\n  {YELLOW}⚠ Health-Check hatte Warnungen/Fehler (siehe oben).{RESET}")
        print(f"  {YELLOW}  Experimente werden trotzdem gestartet – fehlende Daten führen zu Fehlern im Run.{RESET}")


# ══════════════════════════════════════════════════════════════════
#  Phase 2/3: Experiment-Runs (Flash / Lite)
# ══════════════════════════════════════════════════════════════════

def _collect_experiment_jobs(model: str, n_runs: int = 1) -> tuple[list[tuple[str, list[str], str]], int]:
    """Sammelt ausstehende Experiment-Jobs für ein Modell.

    Returns: (jobs, already_complete_count)
    """
    label = "Flash" if model == "flash" else "Flash Lite"
    results_dir = ROOT / "evaluation" / "results" / "runs"
    total = len(EXPERIMENTS)
    complete = 0
    jobs = []

    for i, (system, dataset, script) in enumerate(EXPERIMENTS, 1):
        expected = _expected_questions(dataset) * n_runs
        existing = 0
        for rn in range(1, n_runs + 1):
            existing += count_jsons(run_dir_path(results_dir, model, rn, system, dataset))

        status = f"({existing}/{expected} vorhanden)"
        if existing >= expected:
            print(f"\n  {GREEN}⏭{RESET} [{i}/{total}] {system} × {dataset} × {label}: "
                  f"bereits komplett {status}")
            complete += 1
            continue

        for rn in range(1, n_runs + 1):
            rd = run_dir_path(results_dir, model, rn, system, dataset)
            cleaned = clean_error_jsons(rd)
            if cleaned:
                run_id = f"{system}_{dataset}_{model}_r{rn}"
                print(f"  {YELLOW}🧹{RESET} {cleaned} fehlerhafte JSONs bereinigt in {run_id}")

        exp_label = f"{system} × {dataset} × {label} {status}"
        exp_args = ["--model", model, "--n-runs", str(n_runs)]
        jobs.append((script, exp_args, exp_label))

    return jobs, complete


def phase_experiments(model: str, n_runs: int = 1):
    """Führt alle 8 Experiment-Konfigurationen für ein Modell aus."""
    label = "Flash" if model == "flash" else "Flash Lite"
    phase_num = 2 if model == "flash" else 3
    phase_header(phase_num, f"{label}-Experimente (n_runs={n_runs})")

    jobs, success = _collect_experiment_jobs(model, n_runs)
    total = len(EXPERIMENTS)

    if jobs:
        if PARALLEL > 1 and len(jobs) > 1:
            log_dir = ROOT / "evaluation" / "results" / "logs" / f"phase{phase_num}_{model}"
            success += _run_batch_parallel(jobs, log_dir)
        else:
            for script, exp_args, exp_label in jobs:
                ok = run_python(script, exp_args, exp_label)
                if ok:
                    success += 1

    print(f"\n  Ergebnis: {success}/{total} Konfigurationen erfolgreich")


def _expected_questions(dataset: str) -> int:
    """Erwartete Anzahl Fragen pro Run für einen Datensatz."""
    if dataset == "enG":
        return 120  # 4 × 30 (questions_1..4)
    elif dataset == "cross_law":
        return 3
    return 0


def phase_experiments_combined():
    """Führt Flash und Lite Experimente gleichzeitig aus (je PARALLEL workers)."""
    phase_header("2+3", "Flash + Lite Experimente (kombiniert)")

    flash_jobs, flash_done = _collect_experiment_jobs("flash")
    lite_jobs, lite_done = _collect_experiment_jobs("lite")

    all_jobs = flash_jobs + lite_jobs
    total = len(EXPERIMENTS) * 2
    already_done = flash_done + lite_done

    print(f"\n  Flash:   {flash_done} komplett, {len(flash_jobs)} ausstehend")
    print(f"  Lite:    {lite_done} komplett, {len(lite_jobs)} ausstehend")

    if all_jobs:
        combined_workers = PARALLEL * 2
        print(f"  Workers: {combined_workers} ({PARALLEL}× pro Modell)")
        log_dir = ROOT / "evaluation" / "results" / "logs" / "phase_both"
        already_done += _run_batch_parallel(all_jobs, log_dir, max_workers=combined_workers)

    print(f"\n  Ergebnis: {already_done}/{total} Konfigurationen erfolgreich")


# ══════════════════════════════════════════════════════════════════
#  Phase 4: Reproduzierbarkeit (r2-r5)
# ══════════════════════════════════════════════════════════════════

def phase_reproducibility():
    phase_header(4, "Reproduzierbarkeits-Runs (r2-r5, Flash + Lite)")

    results_dir = ROOT / "evaluation" / "results" / "runs"
    models = [("flash", "Flash"), ("lite", "Flash Lite")]
    total = len(EXPERIMENTS) * len(models)
    success = 0
    jobs = []

    for model_key, model_label in models:
        print(f"\n  {BOLD}── {model_label} ──{RESET}")
        for i, (system, dataset, script) in enumerate(EXPERIMENTS, 1):
            # r1 existiert bereits aus Phase 2/3 → nur r2-r5 nötig
            # Aber --n-runs 5 startet bei r1, und r1 wird per Resume übersprungen
            expected = _expected_questions(dataset) * 5  # r1-r5 gesamt
            existing = 0
            for rn in range(1, 6):
                existing += count_jsons(run_dir_path(results_dir, model_key, rn, system, dataset))

            status = f"({existing}/{expected} vorhanden)"
            if existing >= expected:
                print(f"\n  {GREEN}⏭{RESET} [{i}/{len(EXPERIMENTS)}] {system} × {dataset} × {model_label}: "
                      f"bereits komplett {status}")
                success += 1
                continue

            # Error-JSONs bereinigen
            for rn in range(1, 6):
                rd = run_dir_path(results_dir, model_key, rn, system, dataset)
                cleaned = clean_error_jsons(rd)
                if cleaned:
                    run_id = f"{system}_{dataset}_{model_key}_r{rn}"
                    print(f"  {YELLOW}🧹{RESET} {cleaned} fehlerhafte JSONs bereinigt in {run_id}")

            exp_label = f"{system} × {dataset} × {model_label} (r1-r5) {status}"
            exp_args = ["--model", model_key, "--n-runs", "5"]
            jobs.append((script, exp_args, exp_label))

    if jobs:
        if PARALLEL > 1 and len(jobs) > 1:
            log_dir = ROOT / "evaluation" / "results" / "logs" / "phase4_repro"
            success += _run_batch_parallel(jobs, log_dir)
        else:
            for script, exp_args, exp_label in jobs:
                ok = run_python(script, exp_args, exp_label)
                if ok:
                    success += 1

    print(f"\n  Ergebnis: {success}/{total} Konfigurationen erfolgreich")


# ══════════════════════════════════════════════════════════════════
#  Phase 5: CSV aus allen JSONs neu aufbauen
# ══════════════════════════════════════════════════════════════════

def phase_rebuild_csv():
    phase_header(5, "CSV-Rebuild aus JSON-Dateien")

    # Import CSV_COLUMNS from run.py
    sys.path.insert(0, str(ROOT / "evaluation" / "experiment"))
    from run import CSV_COLUMNS

    results_dir = ROOT / "evaluation" / "results" / "runs"
    csv_file = results_dir / "all_results.csv"

    # Backup
    if csv_file.exists():
        bak = csv_file.with_suffix(".csv.bak")
        shutil.copy2(csv_file, bak)
        print(f"  Backup: {bak.name}")

    # Alle JSON-Dateien sammeln
    rows = []
    errors = 0
    for json_path in sorted(results_dir.rglob("*.json")):
        if json_path.name == "meta.json":
            continue
        try:
            data = json.loads(json_path.read_text())
            row = {col: data.get(col, "") for col in CSV_COLUMNS}
            rows.append(row)
            if data.get("error"):
                errors += 1
        except (json.JSONDecodeError, OSError) as e:
            print(f"  {RED}✗{RESET} Fehler beim Lesen: {json_path} ({e})")

    # CSV schreiben
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"  {GREEN}✓{RESET} {len(rows)} Zeilen geschrieben → {csv_file.name}")
    if errors:
        print(f"  {YELLOW}⚠{RESET} Davon {errors} mit error=true")

    # Statistik
    runs = set()
    for r in rows:
        runs.add(r.get("run_id", ""))
    print(f"  Runs: {len(runs)}")
    print(f"  Zeilen: {len(rows)}")


# ══════════════════════════════════════════════════════════════════
#  Phase 6: Analyse
# ══════════════════════════════════════════════════════════════════

ANALYSIS_SCRIPTS = [
    ("evaluation/analysis/analyze.py",             ["--scope", "runs"]),
    ("evaluation/analysis/metrics.py",             []),
    ("evaluation/analysis/significance.py",        ["--scope", "runs"]),
    ("evaluation/analysis/vrag_ranking.py",        ["--scope", "runs"]),
    ("evaluation/analysis/drm.py",                 ["--scope", "runs"]),
    ("evaluation/analysis/geltungsstatus.py",      ["--scope", "runs"]),
    ("evaluation/analysis/agent_cost_breakdown.py", ["--scope", "runs"]),
]


def phase_analyze():
    phase_header(6, "Analyse")

    total = len(ANALYSIS_SCRIPTS)
    success = 0
    for i, (script, args) in enumerate(ANALYSIS_SCRIPTS, 1):
        name = Path(script).stem
        ok = run_python(script, args, f"[{i}/{total}] {name}")
        if ok:
            success += 1

    print(f"\n  Ergebnis: {success}/{total} Analyse-Skripte erfolgreich")
    print(f"  Ausgaben: evaluation/analysis/output/runs/")


# ══════════════════════════════════════════════════════════════════
#  Main
# ══════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="Fedlex RAG – Vollständige Experiment-Reproduktion",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Beispiele:
  python run_all_experiments.py                    # Alles
  python run_all_experiments.py --phase flash      # Nur Flash-Experimente
  python run_all_experiments.py --phase rebuild --phase analyze
  python run_all_experiments.py --from lite        # Ab Lite weiter
  python run_all_experiments.py --parallel 4       # 4 Experimente gleichzeitig
  python run_all_experiments.py --phase both --parallel 6  # Flash+Lite je 6 parallel
  python run_all_experiments.py --dry-run          # Nur zeigen, was passiert
""",
    )
    parser.add_argument("--phase", action="append", dest="phases",
                        choices=VALID_PHASES,
                        help="Nur bestimmte Phase(n) ausführen (wiederholbar)")
    parser.add_argument("--from", dest="from_phase", choices=VALID_PHASES,
                        help="Ab dieser Phase weitermachen")
    parser.add_argument("--parallel", type=int, default=15, metavar="N",
                        help="Anzahl paralleler Experimente pro Modell (default: 6). "
                             "Bei --phase both: je N pro Modell = 2×N total.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Nur zeigen was ausgeführt würde")

    args = parser.parse_args()

    # Phasen bestimmen
    if args.phases:
        phases = args.phases
    elif args.from_phase:
        # "flash" und "lite" auf "both" mappen für --from
        fp = "both" if args.from_phase in ("flash", "lite") else args.from_phase
        idx = PHASE_ORDER.index(fp) if fp in PHASE_ORDER else 0
        phases = PHASE_ORDER[idx:]
    else:
        phases = PHASE_ORDER

    global PARALLEL
    PARALLEL = max(1, args.parallel)

    banner("Fedlex RAG – Vollständige Experiment-Reproduktion")
    print(f"  Phasen:     {', '.join(phases)}")
    print(f"  Parallel:   {PARALLEL}" + (" (sequentiell)" if PARALLEL == 1 else f" Experimente gleichzeitig"))
    print(f"  Projekt:    {ROOT}")
    print(f"  Python:     {sys.executable}")
    print(f"  Zeitpunkt:  {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    if args.dry_run:
        print(f"\n  {YELLOW}DRY RUN – keine Aktionen{RESET}\n")
        _dry_run(phases)
        return

    t0 = time.time()

    # Phase-Dispatcher
    dispatch = {
        "health":  phase_health,
        "flash":   lambda: phase_experiments("flash"),
        "lite":    lambda: phase_experiments("lite"),
        "both":    phase_experiments_combined,
        "repro":   phase_reproducibility,
        "rebuild": phase_rebuild_csv,
        "analyze": phase_analyze,
    }

    for phase in phases:
        dispatch[phase]()

    elapsed = time.time() - t0
    hours = int(elapsed // 3600)
    mins = int((elapsed % 3600) // 60)

    banner("Fertig!")
    print(f"  Gesamtdauer: {hours}h {mins}min")
    print(f"  Ergebnisse:  evaluation/results/runs/")
    print(f"  Analyse:     evaluation/analysis/output/runs/")


def _dry_run(phases: list[str]):
    """Zeigt was ausgeführt würde ohne tatsächlich zu starten."""
    results_dir = ROOT / "evaluation" / "results" / "runs"

    if "health" in phases:
        print("  Phase 1: Health-Check (quick)")

    if "flash" in phases:
        print("\n  Phase 2: Flash-Experimente")
        for system, dataset, script in EXPERIMENTS:
            n = count_jsons(run_dir_path(results_dir, "flash", 1, system, dataset))
            exp = _expected_questions(dataset)
            status = f"{GREEN}komplett{RESET}" if n >= exp else f"{YELLOW}{n}/{exp}{RESET}"
            print(f"    {system} × {dataset}: {status}")

    if "lite" in phases:
        print("\n  Phase 3: Lite-Experimente")
        for system, dataset, script in EXPERIMENTS:
            n = count_jsons(run_dir_path(results_dir, "lite", 1, system, dataset))
            exp = _expected_questions(dataset)
            status = f"{GREEN}komplett{RESET}" if n >= exp else f"{YELLOW}{n}/{exp}{RESET}"
            print(f"    {system} × {dataset}: {status}")

    if "both" in phases:
        print(f"\n  Phase 2+3: Flash + Lite kombiniert ({PARALLEL}× pro Modell = {PARALLEL * 2} parallel)")
        for model_key, model_label in [("flash", "Flash"), ("lite", "Lite")]:
            print(f"    {model_label}:")
            for system, dataset, script in EXPERIMENTS:
                n = count_jsons(run_dir_path(results_dir, model_key, 1, system, dataset))
                exp = _expected_questions(dataset)
                status = f"{GREEN}komplett{RESET}" if n >= exp else f"{YELLOW}{n}/{exp}{RESET}"
                print(f"      {system} × {dataset}: {status}")

    if "repro" in phases:
        print("\n  Phase 4: Reproduzierbarkeit (r1-r5, Flash + Lite)")
        for model_key, model_label in [("flash", "Flash"), ("lite", "Lite")]:
            print(f"    {model_label}:")
            for system, dataset, script in EXPERIMENTS:
                existing = 0
                for rn in range(1, 6):
                    existing += count_jsons(run_dir_path(results_dir, model_key, rn, system, dataset))
                exp = _expected_questions(dataset) * 5
                status = f"{GREEN}komplett{RESET}" if existing >= exp else f"{YELLOW}{existing}/{exp}{RESET}"
                print(f"      {system} × {dataset}: {status}")

    if "rebuild" in phases:
        n_jsons = sum(1 for f in results_dir.rglob("*.json") if f.name != "meta.json")
        print(f"\n  Phase 5: CSV-Rebuild ({n_jsons} JSONs → all_results.csv)")

    if "analyze" in phases:
        print("\n  Phase 6: Analyse")
        for script, _ in ANALYSIS_SCRIPTS:
            print(f"    {Path(script).stem}")


if __name__ == "__main__":
    main()
