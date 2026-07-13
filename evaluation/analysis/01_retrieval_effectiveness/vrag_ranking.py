#!/usr/bin/env python3
"""
vrag_ranking.py – Ranking-Metriken für vRAG-Systeme.
=====================================================

Berechnet aus den JSON-Rohdaten:
  - MRR (Mean Reciprocal Rank)
  - nDCG@K (Normalized Discounted Cumulative Gain)
  - Hit@K-Kurve (K = 1, 5, 10, 50, 100)

Nur für vRAG-Systeme sinnvoll (haben geordnete Ranklisten).

Usage:
  python evaluation/analysis/vrag_ranking.py --scope test
  python evaluation/analysis/vrag_ranking.py --scope runs
"""

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import numpy as np

from metrics import ROOT, RESULTS_BASE, _resolve_paths, load_data

VRAG_SYSTEMS = {"micro-vRAG", "macro-vRAG"}

# Norm-Distance → Relevanz-Score (gemäss README)
RELEVANCE_MAP = {0: 4, 1: 3, 2: 2, 3: 1, 4: 0}
K_VALUES = [1, 5, 10, 50, 100]


def _load_jsons(scope: str) -> list[dict]:
    """Lädt alle JSON-Rohdaten aus dem Scope-Ordner."""
    results_dir = RESULTS_BASE / scope
    records = []
    for jf in sorted(results_dir.rglob("*.json")):
        if jf.name in ("meta.json", "metrics_summary.json"):
            continue
        try:
            data = json.loads(jf.read_text())
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        if data.get("system") in VRAG_SYSTEMS:
            records.append(data)
    return records


def _eid_matches(retrieved_eid: str, gt_eid: str) -> bool:
    """Prefix-Match: art_6/para_1 matcht art_6."""
    if not retrieved_eid or not gt_eid:
        return False
    if retrieved_eid == gt_eid:
        return True
    if retrieved_eid.startswith(gt_eid + "/"):
        return True
    return False


def _find_rank(sources: list[dict], gt_sr: str, gt_eid: str) -> int | None:
    """Findet den 1-basierten Rank der Ground-Truth-Norm in den Sources."""
    for i, s in enumerate(sources):
        if s.get("sr") == gt_sr and _eid_matches(s.get("eid", ""), gt_eid):
            return i + 1
    return None


def _norm_distance_for_source(source: dict, gt_sr: str, gt_eid: str) -> int:
    """Berechnet Norm-Distance für eine einzelne Source."""
    s_sr = source.get("sr", "")
    s_eid = source.get("eid", "")

    if s_sr == gt_sr and _eid_matches(s_eid, gt_eid):
        return 0  # Exakter Treffer
    if s_sr == gt_sr and s_eid.split("/")[0] == gt_eid.split("/")[0]:
        return 1  # Gleicher Artikel, anderer Absatz
    if s_sr == gt_sr:
        return 3  # Gleiches Gesetz, anderer Artikel
    return 4  # Anderes Rechtsgebiet


def _dcg(relevances: list[float], k: int) -> float:
    """Discounted Cumulative Gain bis Position k."""
    dcg = 0.0
    for i, rel in enumerate(relevances[:k]):
        dcg += rel / math.log2(i + 2)  # i+2 weil 1-basiert
    return dcg


def _ndcg_at_k(relevances: list[float], k: int) -> float:
    """Normalized DCG@K."""
    dcg = _dcg(relevances, k)
    ideal = _dcg(sorted(relevances, reverse=True), k)
    return dcg / ideal if ideal > 0 else 0.0


def calc_ranking_metrics(records: list[dict]) -> pd.DataFrame:
    """Berechnet MRR, nDCG@K und Hit@K pro Frage."""
    rows = []
    for data in records:
        sources = data.get("sources", [])
        gt_list = data.get("ground_truth", [])
        if not sources or not gt_list:
            continue

        # Für Single-Norm: erste Ground Truth
        gt = gt_list[0]
        gt_sr, gt_eid = gt.get("sr", ""), gt.get("eid", "")

        rank = _find_rank(sources, gt_sr, gt_eid)
        rr = 1.0 / rank if rank else 0.0

        # Relevanz-Scores für alle Sources berechnen
        relevances = []
        for s in sources:
            nd = _norm_distance_for_source(s, gt_sr, gt_eid)
            relevances.append(RELEVANCE_MAP.get(nd, 0))

        row = {
            "question_id": data.get("question_id"),
            "system": data.get("system"),
            "model": data.get("model"),
            "experiment": data.get("experiment"),
            "level": data.get("level"),
            "rank": rank,
            "reciprocal_rank": round(rr, 4),
            "n_sources": len(sources),
            "top1_distance": sources[0].get("distance") if sources else None,
        }

        # Hit@K
        for k in K_VALUES:
            row[f"hit_at_{k}"] = 1 if rank and rank <= k else 0

        # nDCG@K
        for k in K_VALUES:
            row[f"ndcg_at_{k}"] = round(_ndcg_at_k(relevances, k), 4)

        rows.append(row)

    return pd.DataFrame(rows)


def aggregate_ranking(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregiert Ranking-Metriken pro System × Experiment × Level."""
    if df.empty:
        return df

    agg_rows = []
    for (sys, exp, model, level), group in df.groupby(["system", "experiment", "model", "level"]):
        row = {
            "system": sys,
            "experiment": exp,
            "model": model,
            "level": level,
            "n": len(group),
            "mrr": round(group["reciprocal_rank"].mean(), 4),
            "rank_median": group["rank"].median() if group["rank"].notna().any() else None,
        }
        for k in K_VALUES:
            row[f"hit_at_{k}"] = round(group[f"hit_at_{k}"].mean(), 4)
            row[f"ndcg_at_{k}"] = round(group[f"ndcg_at_{k}"].mean(), 4)
        agg_rows.append(row)

    return pd.DataFrame(agg_rows)


def run_vrag_ranking(scope: str = "test"):
    """Berechnet und speichert vRAG-Ranking-Analysen."""
    _, _, analysis_dir = _resolve_paths(scope)
    out_dir = analysis_dir / "01_retrieval_effectiveness"
    out_dir.mkdir(parents=True, exist_ok=True)

    records = _load_jsons(scope)
    vrag_records = [r for r in records if r.get("system") in VRAG_SYSTEMS]

    if not vrag_records:
        print("  ⚠ Keine vRAG-Ergebnisse gefunden")
        return

    print(f"\n  vRAG-Ranking: {len(vrag_records)} Fragen")

    # Per-Question
    detail = calc_ranking_metrics(vrag_records)
    detail_path = out_dir / "vrag_ranking_detail.csv"
    detail.to_csv(detail_path, index=False)
    print(f"  ✔ Detail: {detail_path}")

    # Aggregiert
    agg = aggregate_ranking(detail)
    agg_path = out_dir / "vrag_ranking_summary.csv"
    agg.to_csv(agg_path, index=False)

    print(f"\n  ── vRAG Ranking-Metriken ──")
    for _, r in agg.iterrows():
        hit_k_str = " ".join(f"@{k}={r[f'hit_at_{k}']:.2f}" for k in K_VALUES)
        print(f"  {r['system']:20s} | {r['level']:5s} | "
              f"MRR={r['mrr']:.2f} | {hit_k_str}")
    print(f"  → {agg_path}")

    return detail, agg


def main():
    parser = argparse.ArgumentParser(description="vRAG Ranking-Analyse")
    parser.add_argument("--scope", default="runs", choices=["test", "runs"])
    args = parser.parse_args()
    run_vrag_ranking(scope=args.scope)


if __name__ == "__main__":
    main()
