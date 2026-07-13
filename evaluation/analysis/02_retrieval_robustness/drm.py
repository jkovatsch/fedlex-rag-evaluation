#!/usr/bin/env python3
"""
drm.py – Document-Level Retrieval Mismatch (DRM).
===================================================

Misst den Anteil der Quellen, die aus dem völlig falschen Gesetz stammen.
Zeigt, ob Vektorsuchen im Macro-Bereich durch irrelevantes Rauschen
abgelenkt werden.

Usage:
  python evaluation/analysis/drm.py --scope test
  python evaluation/analysis/drm.py --scope runs
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from metrics import RESULTS_BASE, _resolve_paths


def calc_drm(scope: str = "test") -> pd.DataFrame:
    """Berechnet Document-Level Retrieval Mismatch pro Frage."""
    results_dir = RESULTS_BASE / scope
    _, _, analysis_dir = _resolve_paths(scope)
    out_dir = analysis_dir / "02_retrieval_robustness"
    out_dir.mkdir(parents=True, exist_ok=True)

    records = []
    for jf in sorted(results_dir.rglob("*.json")):
        if jf.name in ("meta.json", "metrics_summary.json"):
            continue
        try:
            data = json.loads(jf.read_text())
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue

        sources = data.get("sources", [])
        gt_list = data.get("ground_truth", [])
        if not sources or not gt_list:
            continue

        # Erwartete SR-Nummern
        expected_srs = {g.get("sr", "") for g in gt_list} - {""}
        if not expected_srs:
            continue

        # Wie viele Sources haben eine falsche SR?
        retrieved_srs = [s.get("sr", "") for s in sources]
        n_total = len(retrieved_srs)
        n_correct_sr = sum(1 for sr in retrieved_srs if sr in expected_srs)
        n_wrong_sr = n_total - n_correct_sr

        # Welche falschen Gesetze?
        wrong_srs = sorted({sr for sr in retrieved_srs if sr and sr not in expected_srs})

        records.append({
            "question_id": data.get("question_id"),
            "system": data.get("system"),
            "model": data.get("model"),
            "experiment": data.get("experiment"),
            "level": data.get("level"),
            "n_sources": n_total,
            "n_correct_sr": n_correct_sr,
            "n_wrong_sr": n_wrong_sr,
            "drm": round(n_wrong_sr / n_total, 4) if n_total else 0,
            "expected_srs": sorted(expected_srs),
            "wrong_srs": wrong_srs,
        })

    if not records:
        print("  ⚠ Keine Daten für DRM-Analyse")
        return pd.DataFrame()

    detail = pd.DataFrame(records)
    detail_path = out_dir / "drm_detail.csv"
    detail.to_csv(detail_path, index=False)
    print(f"  ✔ Detail: {detail_path}  ({len(detail)} Fragen)")

    # Aggregiert pro System
    agg_rows = []
    for system, group in detail.groupby("system"):
        agg_rows.append({
            "system": system,
            "n_questions": len(group),
            "drm_mean": round(group["drm"].mean(), 4),
            "drm_median": round(group["drm"].median(), 4),
            "drm_zero_pct": round((group["drm"] == 0).mean() * 100, 1),
            "total_sources": int(group["n_sources"].sum()),
            "total_wrong_sr": int(group["n_wrong_sr"].sum()),
        })

    agg = pd.DataFrame(agg_rows)
    agg_path = out_dir / "drm_summary.csv"
    agg.to_csv(agg_path, index=False)

    print(f"\n  ── Document Retrieval Mismatch ──")
    for _, r in agg.iterrows():
        print(f"  {r['system']:20s} | "
              f"DRM={r['drm_mean']:.2f} (Ø) | "
              f"korrekte SR: {r['total_sources'] - r['total_wrong_sr']}/{r['total_sources']} | "
              f"100% korrekt: {r['drm_zero_pct']:.0f}% der Fragen")
    print(f"  → {agg_path}")

    return detail


def main():
    parser = argparse.ArgumentParser(description="Document Retrieval Mismatch (DRM)")
    parser.add_argument("--scope", default="runs", choices=["test", "runs"])
    args = parser.parse_args()
    calc_drm(scope=args.scope)


if __name__ == "__main__":
    main()
