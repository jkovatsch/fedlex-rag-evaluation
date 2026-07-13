#!/usr/bin/env python3
"""
Scientific Figure Generation for Fedlex RAG Evaluation
=======================================================
Generates publication-ready figures (PDF + PNG) from analysis CSVs/JSONs.

Usage:
    python evaluation/analysis/plots/plots.py
    python evaluation/analysis/plots/plots.py --only chunk_score
"""
from __future__ import annotations

import argparse

from _common import ANALYSIS_DIR, setup_style
from chunk_score_distribution import fig_f10

# ── Registry ──────────────────────────────────────────────────────
FIGURES = {
    "chunk_score": ("Chunk Score Distribution", fig_f10),
}


def main():
    parser = argparse.ArgumentParser(description="Fedlex RAG – Scientific Figures")
    parser.add_argument("--only", nargs="*", choices=list(FIGURES.keys()),
                        help="Nur bestimmte Figures generieren")
    args = parser.parse_args()

    data_dir = ANALYSIS_DIR
    out_dir = data_dir / "plots"
    out_dir.mkdir(parents=True, exist_ok=True)

    setup_style()

    selected = args.only or list(FIGURES.keys())

    print(f"\n{'═' * 50}")
    print(f"  Fedlex RAG – Figure Generation")
    print(f"  Input:  {data_dir}")
    print(f"  Output: {out_dir}")
    print(f"  Figures: {', '.join(selected)}")
    print(f"{'═' * 50}\n")

    failures = []

    for key in selected:
        desc, func = FIGURES[key]
        print(f"  [{key.upper()}] {desc}")
        try:
            func(data_dir, out_dir)
        except Exception as e:
            print(f"  ✗ FEHLER: {e}")
            failures.append((key, str(e)))

    if failures:
        print("\n  Figure Generation fehlgeschlagen:")
        for key, message in failures:
            print(f"    - {key}: {message}")
        raise SystemExit(1)

    print(f"\n  Fertig! → {out_dir}/\n")


if __name__ == "__main__":
    main()
