#!/usr/bin/env python3
"""Test: micro-vRAG × Cross-Law (1 Frage) — Pipeline-Validierung."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from run import run_experiment

if __name__ == "__main__":
    run_experiment(system="micro-vRAG", dataset="test", model_key="flash",
                   run_id="test_micro_vRAG_cross_law", questions_file="questions_cross_law.json")
