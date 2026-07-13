#!/usr/bin/env python3
"""
agent_cost_breakdown.py – Token-Aufschlüsselung pro Agent.
============================================================

Analysiert aus den JSON-Rohdaten (usage_by_agent, tool_log),
welcher Agent wie viele Tokens verbraucht und wie viele Tool-Calls
gemacht hat. Nur für graphRAG-Systeme relevant.

Usage:
  python evaluation/analysis/agent_cost_breakdown.py --scope test
  python evaluation/analysis/agent_cost_breakdown.py --scope runs
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from metrics import RESULTS_BASE, _resolve_paths

GRAPH_SYSTEMS = {"micro-graphRAG", "macro-graphRAG"}


def analyze_agent_costs(scope: str = "test") -> tuple[pd.DataFrame, pd.DataFrame]:
    """Analysiert Token-Verbrauch pro Agent und Tool-Log."""
    results_dir = RESULTS_BASE / scope
    _, _, analysis_dir = _resolve_paths(scope)
    out_dir = analysis_dir / "03_cost_efficiency"
    out_dir.mkdir(parents=True, exist_ok=True)

    agent_records = []
    tool_records = []       # mit duration_s (macro-graphRAG)
    tool_counts = []        # ohne duration_s (micro-graphRAG)

    for jf in sorted(results_dir.rglob("*.json")):
        if jf.name in ("meta.json", "metrics_summary.json"):
            continue
        try:
            data = json.loads(jf.read_text())
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue

        system = data.get("system", "")
        if system not in GRAPH_SYSTEMS:
            continue

        q_id = data.get("question_id")
        model = data.get("model")
        exp = data.get("experiment")

        # Agent-Level Token-Aufschlüsselung
        usage = data.get("usage_by_agent", {})
        for agent_name, tokens in usage.items():
            if isinstance(tokens, dict):
                agent_records.append({
                    "question_id": q_id,
                    "system": system,
                    "model": model,
                    "experiment": exp,
                    "agent": agent_name,
                    "input_tokens": tokens.get("input_tokens", tokens.get("input", 0)),
                    "output_tokens": tokens.get("output_tokens", tokens.get("output", 0)),
                    "total_tokens": tokens.get("total_tokens", tokens.get("total", 0)),
                })

        # Tool-Log (nur Einträge mit den erwarteten Feldern)
        tool_log = data.get("tool_log", [])
        for entry in tool_log:
            if "duration_s" in entry:
                # Strukturierte Einträge (macro-graphRAG)
                tool_records.append({
                    "question_id": q_id,
                    "system": system,
                    "model": model,
                    "experiment": exp,
                    "tool": entry.get("tool", ""),
                    "cached": entry.get("cached", False),
                    "result_chars": entry.get("result_chars", 0),
                    "duration_s": entry.get("duration_s", 0),
                })
            else:
                # Einfache Einträge (micro-graphRAG)
                tool_counts.append({
                    "question_id": q_id,
                    "system": system,
                    "model": model,
                    "experiment": exp,
                    "tool": entry.get("tool", ""),
                })

    # Agent-Kosten
    if agent_records:
        agents_df = pd.DataFrame(agent_records)
        agents_path = out_dir / "agent_costs_detail.csv"
        agents_df.to_csv(agents_path, index=False)
        print(f"  ✔ Agent-Kosten Detail: {agents_path}  ({len(agents_df)} Einträge)")

        # Aggregiert pro Agent
        agg = agents_df.groupby(["system", "agent"]).agg(
            n=("question_id", "count"),
            total_tokens_mean=("total_tokens", "mean"),
            total_tokens_sum=("total_tokens", "sum"),
            input_tokens_mean=("input_tokens", "mean"),
            output_tokens_mean=("output_tokens", "mean"),
        ).round(0).reset_index()
        agg_path = out_dir / "agent_costs_summary.csv"
        agg.to_csv(agg_path, index=False)

        print(f"\n  ── Token-Verbrauch pro Agent ──")
        for _, r in agg.iterrows():
            print(f"  {r['system']:20s} | {r['agent']:25s} | "
                  f"Ø {r['total_tokens_mean']:>8,.0f} tok | "
                  f"Σ {r['total_tokens_sum']:>10,.0f} tok")
        print(f"  → {agg_path}")
    else:
        agents_df = pd.DataFrame()
        print("  ⚠ Keine Agent-Kosten (usage_by_agent) gefunden")

    # Tool-Log
    if tool_records:
        tools_df = pd.DataFrame(tool_records)
        tools_path = out_dir / "tool_log_detail.csv"
        tools_df.to_csv(tools_path, index=False)

        # Aggregiert pro Tool
        tool_agg = tools_df.groupby(["system", "tool"]).agg(
            n_calls=("question_id", "count"),
            cached_pct=("cached", "mean"),
            result_chars_mean=("result_chars", "mean"),
            duration_mean_s=("duration_s", "mean"),
        ).round(4).reset_index()
        tool_agg_path = out_dir / "tool_usage_summary.csv"
        tool_agg.to_csv(tool_agg_path, index=False)

        print(f"\n  ── Tool-Nutzung ──")
        for _, r in tool_agg.iterrows():
            print(f"  {r['system']:20s} | {r['tool']:30s} | "
                  f"{r['n_calls']:>4} Aufrufe | "
                  f"cache={r['cached_pct']:.0%} | "
                  f"Ø {r['duration_mean_s']:.2f}s")
        print(f"  → {tool_agg_path}")
    else:
        tools_df = pd.DataFrame()
        print("  ⚠ Kein Tool-Log (mit Timing) gefunden")

    # Einfache Tool-Counts (micro-graphRAG)
    if tool_counts:
        counts_df = pd.DataFrame(tool_counts)
        counts_agg = counts_df.groupby(["system", "tool"]).agg(
            n_calls=("question_id", "count"),
            n_questions=("question_id", "nunique"),
        ).reset_index()
        counts_agg["calls_per_question"] = (
            counts_agg["n_calls"] / counts_agg["n_questions"]
        ).round(1)
        counts_path = out_dir / "tool_counts_summary.csv"
        counts_agg.to_csv(counts_path, index=False)

        print(f"\n  ── Tool-Aufrufe (ohne Timing) ──")
        for _, r in counts_agg.iterrows():
            print(f"  {r['system']:20s} | {r['tool']:30s} | "
                  f"{r['n_calls']:>4} Aufrufe | "
                  f"Ø {r['calls_per_question']:.1f}/Frage")
        print(f"  → {counts_path}")

    return agents_df, tools_df


def main():
    parser = argparse.ArgumentParser(description="Agent Cost Breakdown (graphRAG)")
    parser.add_argument("--scope", default="runs", choices=["test", "runs"])
    args = parser.parse_args()
    analyze_agent_costs(scope=args.scope)


if __name__ == "__main__":
    main()
