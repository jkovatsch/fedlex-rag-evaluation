#!/usr/bin/env python3
"""
run_macro_graphRAG.py – Dedizierter Runner für macro-graphRAG Experimente.
==========================================================================

Macro-graphRAG ist deutlich langsamer als die anderen Systeme (~3-4 min/Frage
für Flash, ~1 min für Lite) und wird deshalb separat gesteuert.

Dieses Skript führt macro-graphRAG für beide Datensätze (enG + cross_law)
aus und unterstützt Parallelisierung pro Frage-Datei.

Usage:
  # Alles (Flash + Lite, enG + cross_law):
  python run_macro_graphRAG.py

  # Nur ein Modell:
  python run_macro_graphRAG.py --model flash
  python run_macro_graphRAG.py --model lite

  # Nur ein Datensatz:
  python run_macro_graphRAG.py --dataset enG
  python run_macro_graphRAG.py --dataset cross_law

  # Parallelisierung: 8 Workers (je ein questions_X.json pro Worker):
  python run_macro_graphRAG.py --parallel 8

  # Nur bestimmte Frage-Dateien (enG):
  python run_macro_graphRAG.py --questions questions_1.json questions_2.json

  # Reproduzierbarkeit (r1-r5):
  python run_macro_graphRAG.py --n-runs 5

  # Dry-Run (zeigt was ausgeführt würde):
  python run_macro_graphRAG.py --dry-run
"""

import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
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

SYSTEM = "macro-graphRAG"

# ── Experiment-Definitionen ───────────────────────────────────────
DATASETS = {
    "enG": {
        "script": "evaluation/experiment/macro_graphRAG/run_exp_enG.py",
        "question_files": ["questions_1.json", "questions_2.json",
                           "questions_3.json", "questions_4.json"],
        "expected_per_run": 120,  # 4 × 30
    },
    "cross_law": {
        "script": "evaluation/experiment/macro_graphRAG/run_exp_cross_law.py",
        "question_files": None,  # keine Aufteilung möglich
        "expected_per_run": 3,
    },
}


# ══════════════════════════════════════════════════════════════════
#  Hilfsfunktionen
# ══════════════════════════════════════════════════════════════════

def banner(title: str):
    w = 64
    print(f"\n{BOLD}{'═' * w}{RESET}")
    print(f"{BOLD}  {title}{RESET}")
    print(f"{BOLD}{'═' * w}{RESET}\n")


def count_jsons(run_dir: Path) -> int:
    if not run_dir.exists():
        return 0
    return sum(1 for f in run_dir.rglob("*.json") if f.name != "meta.json")


def run_dir_path(model: str, rn: int, dataset: str) -> Path:
    return ROOT / "evaluation" / "results" / "runs" / model / f"r{rn}" / f"{SYSTEM}_{dataset}"


def clean_error_jsons(run_dir: Path) -> int:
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


def _run_subprocess(script: str, args: list[str], label: str, log_file: Path) -> tuple[str, bool, float]:
    cmd = [sys.executable, str(ROOT / script)] + args
    t0 = time.time()
    with open(log_file, "w") as f:
        result = subprocess.run(cmd, cwd=str(ROOT), stdout=f, stderr=subprocess.STDOUT)
    elapsed = time.time() - t0
    return label, result.returncode == 0, elapsed


# ══════════════════════════════════════════════════════════════════
#  Job-Builder
# ══════════════════════════════════════════════════════════════════

def collect_jobs(models: list[str], datasets: list[str], n_runs: int,
                 question_filter: list[str] | None) -> list[tuple[str, list[str], str]]:
    """Sammelt alle ausstehenden Jobs.

    Returns: [(script, args, label), ...]
    """
    jobs = []

    for model in models:
        model_label = "Flash" if model == "flash" else "Lite"
        for ds_name in datasets:
            ds = DATASETS[ds_name]
            script = ds["script"]

            for rn in range(1, n_runs + 1):
                rd = run_dir_path(model, rn, ds_name)
                existing = count_jsons(rd)
                expected = ds["expected_per_run"]

                if existing >= expected:
                    print(f"  {GREEN}⏭{RESET} {SYSTEM} × {ds_name} × {model_label} r{rn}: "
                          f"komplett ({existing}/{expected})")
                    continue

                # Error-JSONs bereinigen
                cleaned = clean_error_jsons(rd)
                if cleaned:
                    print(f"  {YELLOW}🧹{RESET} {cleaned} fehlerhafte JSONs bereinigt "
                          f"({SYSTEM}_{ds_name}_{model}_r{rn})")

                if ds_name == "enG" and ds["question_files"]:
                    # enG: pro Frage-Datei ein Job (feinere Parallelisierung)
                    q_files = question_filter or ds["question_files"]
                    for qf in q_files:
                        label = f"{SYSTEM} × {ds_name} × {model_label} r{rn} [{qf}]"
                        args = ["--model", model, "--run-nr", str(rn), "--questions", qf]
                        jobs.append((script, args, label))
                else:
                    # cross_law: ein Job pro Run
                    label = f"{SYSTEM} × {ds_name} × {model_label} r{rn} ({existing}/{expected})"
                    args = ["--model", model, "--run-nr", str(rn)]
                    jobs.append((script, args, label))

    return jobs


# ══════════════════════════════════════════════════════════════════
#  Hauptlogik
# ══════════════════════════════════════════════════════════════════

def run_jobs(jobs: list[tuple[str, list[str], str]], parallel: int):
    if not jobs:
        print(f"\n  {GREEN}✓ Keine ausstehenden Jobs – alles komplett!{RESET}")
        return

    log_dir = ROOT / "evaluation" / "results" / "logs" / "macro_graphRAG"
    log_dir.mkdir(parents=True, exist_ok=True)

    n = len(jobs)
    workers = min(parallel, n)
    print(f"\n  {BOLD}▶ {n} Job{'s' if n != 1 else ''} starten "
          f"({workers}× parallel){RESET}")
    for _, _, lbl in jobs:
        print(f"    → {lbl}")

    success = 0
    t0 = time.time()

    if workers == 1:
        # Sequentiell: direkte Ausgabe
        for script, args, label in jobs:
            cmd = [sys.executable, str(ROOT / script)] + args
            print(f"\n  {BOLD}▶ {label}{RESET}")
            print(f"  {DIM}$ {' '.join(cmd)}{RESET}")
            t1 = time.time()
            result = subprocess.run(cmd, cwd=str(ROOT))
            elapsed = time.time() - t1
            if result.returncode == 0:
                success += 1
                print(f"  {GREEN}✓{RESET} {label} ({elapsed:.0f}s)")
            else:
                print(f"  {RED}✗{RESET} {label} fehlgeschlagen ({elapsed:.0f}s)")
    else:
        # Parallel
        futures = {}
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for script, args, label in jobs:
                safe = label.replace(" ", "_").replace("/", "_").replace("×", "x")
                log_file = log_dir / f"{safe}.log"
                future = pool.submit(_run_subprocess, script, args, label, log_file)
                futures[future] = (label, log_file)

            for future in as_completed(futures):
                label, log_file = futures[future]
                try:
                    _, ok, elapsed = future.result()
                except Exception as e:
                    print(f"  {RED}✗{RESET} {label}: Exception: {e}")
                    continue

                if ok:
                    success += 1
                    print(f"  {GREEN}✓{RESET} {label} ({elapsed:.0f}s)")
                else:
                    print(f"  {RED}✗{RESET} {label} fehlgeschlagen ({elapsed:.0f}s)")
                    print(f"    Log: {log_file}")

    total_elapsed = time.time() - t0
    mins = int(total_elapsed // 60)
    secs = int(total_elapsed % 60)
    print(f"\n  Ergebnis: {success}/{n} erfolgreich ({mins}m {secs}s)")


def show_status(models: list[str], datasets: list[str], n_runs: int):
    """Zeigt den aktuellen Fortschritt."""
    print(f"\n  {BOLD}Status:{RESET}")
    for model in models:
        model_label = "Flash" if model == "flash" else "Lite"
        for ds_name in datasets:
            expected = DATASETS[ds_name]["expected_per_run"]
            for rn in range(1, n_runs + 1):
                rd = run_dir_path(model, rn, ds_name)
                existing = count_jsons(rd)
                pct = existing / expected * 100 if expected else 0
                color = GREEN if existing >= expected else YELLOW
                print(f"    {SYSTEM} × {ds_name} × {model_label} r{rn}: "
                      f"{color}{existing}/{expected}{RESET} ({pct:.0f}%)")


# ══════════════════════════════════════════════════════════════════
#  Main
# ══════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="macro-graphRAG – Dedizierter Experiment-Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Beispiele:
  python run_macro_graphRAG.py                          # Alles (Flash+Lite, enG+cross_law)
  python run_macro_graphRAG.py --model flash            # Nur Flash
  python run_macro_graphRAG.py --model lite --parallel 4
  python run_macro_graphRAG.py --dataset enG --questions questions_1.json questions_2.json
  python run_macro_graphRAG.py --n-runs 5               # Reproduzierbarkeit (r1-r5)
  python run_macro_graphRAG.py --dry-run                # Nur Status zeigen
""",
    )
    parser.add_argument("--model", choices=["flash", "lite"],
                        help="Nur ein Modell (default: beide)")
    parser.add_argument("--dataset", choices=["enG", "cross_law"],
                        help="Nur ein Datensatz (default: beide)")
    parser.add_argument("--questions", nargs="+",
                        help="Nur bestimmte Frage-Dateien für enG (z.B. questions_1.json)")
    parser.add_argument("--n-runs", type=int, default=1,
                        help="Anzahl Runs (default: 1)")
    parser.add_argument("--parallel", type=int, default=8,
                        help="Parallele Workers (default: 8)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Nur Status anzeigen, nichts ausführen")

    args = parser.parse_args()

    models = [args.model] if args.model else ["flash", "lite"]
    datasets = [args.dataset] if args.dataset else ["enG", "cross_law"]

    banner(f"macro-graphRAG – Experiment-Runner")
    print(f"  Modelle:    {', '.join(models)}")
    print(f"  Datensätze: {', '.join(datasets)}")
    print(f"  Runs:       r1{f'-r{args.n_runs}' if args.n_runs > 1 else ''}")
    print(f"  Parallel:   {args.parallel}")
    print(f"  Zeitpunkt:  {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    show_status(models, datasets, args.n_runs)

    if args.dry_run:
        print(f"\n  {YELLOW}DRY RUN – keine Aktionen{RESET}")
        jobs = collect_jobs(models, datasets, args.n_runs, args.questions)
        if jobs:
            print(f"\n  Ausstehende Jobs ({len(jobs)}):")
            for _, _, lbl in jobs:
                print(f"    → {lbl}")
        return

    jobs = collect_jobs(models, datasets, args.n_runs, args.questions)
    run_jobs(jobs, args.parallel)


if __name__ == "__main__":
    main()
