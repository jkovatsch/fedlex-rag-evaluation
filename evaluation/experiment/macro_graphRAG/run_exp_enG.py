#!/usr/bin/env python3
"""
macro-graphRAG – EnG Experiment Runner
========================================
Usage:
  python evaluation/experiment/macro_graphRAG/run_exp_enG.py --model flash --n-runs 5
  python evaluation/experiment/macro_graphRAG/run_exp_enG.py --model flash --questions questions_1.json
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from run import run_experiment

SYSTEM = "macro-graphRAG"
QUESTION_FILES = ["questions_1.json", "questions_2.json", "questions_3.json", "questions_4.json"]

def main():
    parser = argparse.ArgumentParser(description=f"{SYSTEM} EnG Experiment")
    parser.add_argument("--model", default="flash", choices=["flash", "lite"])
    parser.add_argument("--n-runs", type=int, default=1)
    parser.add_argument("--run-nr", type=int, help="Nur einen bestimmten Run ausführen (z.B. 3 für r3)")
    parser.add_argument("--questions", help="Nur eine Frage-Datei (z.B. questions_1.json)")
    args = parser.parse_args()

    runs = [args.run_nr] if args.run_nr else range(1, args.n_runs + 1)
    for run_nr in runs:
        run_id = f"{SYSTEM}_enG_{args.model}_r{run_nr}"
        q_files = [args.questions] if args.questions else QUESTION_FILES
        for qf in q_files:
            run_experiment(system=SYSTEM, dataset="enG", model_key=args.model,
                           run_id=run_id, questions_file=qf)

if __name__ == "__main__":
    main()
