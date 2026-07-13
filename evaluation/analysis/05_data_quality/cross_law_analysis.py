#!/usr/bin/env python3
"""
cross_law_analysis.py – Detailanalyse der Level-D-Fragen (Cross-Law / Multi-Hop).
==================================================================================

Untersucht die cross_law-Fragen (D1, D2, D3) ausschliesslich
für macro-graphRAG (Flash und Lite) – nur fehlerfreie Ergebnisse.

Analysen:
  1. Recall pro Frage × System × Modell: Wie viele der erwarteten Normen gefunden?
  2. Norm-Konsistenz: Liefert dasselbe System über Runs dieselben Normen?
  3. Modellvergleich: Flash vs. Lite bei identischer Frage
  4. Token- und Latenz-Verbrauch

Output:
  - cross_law_recall.csv          Recall pro Frage × System × Modell × Run
  - cross_law_norms.csv           Welche Normen werden pro Frage × System gefunden?
  - cross_law_tokens.csv          Token- und Latenz-Statistik
  - cross_law_overview.json       Kompakter Überblick

Usage:
  python evaluation/analysis/data_quality/question_type/cross_law_analysis.py
  python evaluation/analysis/data_quality/question_type/cross_law_analysis.py --scope test
"""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd
import numpy as np

# ── Projekt-Root ──────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(ROOT))

RESULTS_BASE = ROOT / "evaluation" / "results"

# ── Farb-Helpers ──────────────────────────────────────────────────
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"


# ══════════════════════════════════════════════════════════════════
#  Daten laden
# ══════════════════════════════════════════════════════════════════

def load_cross_law(scope: str) -> list[dict]:
    """Lädt alle cross_law-JSONs und extrahiert Detail-Informationen."""
    base = RESULTS_BASE / scope
    records = []

    for json_path in sorted(base.rglob("*.json")):
        if json_path.name == "meta.json":
            continue
        if "cross_law" not in str(json_path):
            continue

        try:
            data = json.loads(json_path.read_text())
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue

        system = data.get("system", "")
        if system != "macro-graphRAG":
            continue

        sources = data.get("sources", [])
        ground_truth = data.get("ground_truth", [])

        # Normalisiere Ground-Truth-Keys
        gt_keys = set()
        for g in ground_truth:
            gt_keys.add(f"{g['sr']}/{g['eid']}")
        gt_srs = {g["sr"] for g in ground_truth}

        # Source-Keys und SR-Matching
        source_keys = set()
        source_srs = set()
        for s in sources:
            sr = s.get("sr", "")
            eid = s.get("eid", "")
            if sr:
                source_srs.add(sr)
            if sr and eid:
                source_keys.add(f"{sr}/{eid}")
            elif sr:
                source_keys.add(sr)

        # Welche GT-Normen gefunden?
        matched_norms = []
        for g in ground_truth:
            gt_key = f"{g['sr']}/{g['eid']}"
            found = gt_key in source_keys
            # Fallback: nur SR-Match (macro-graphRAG hat oft keine eids)
            sr_found = g["sr"] in source_srs
            matched_norms.append({
                "norm": gt_key,
                "sr": g["sr"],
                "eid": g["eid"],
                "exact_match": found,
                "sr_match": sr_found,
            })

        m = re.search(r"_r(\d+)$", data.get("run_id", ""))
        run_nr = int(m.group(1)) if m else 0

        # Dedupliziere GT-Normen für Recall-Berechnung
        unique_gt = list({f"{g['sr']}/{g['eid']}": g for g in ground_truth}.values())
        n_expected = len(unique_gt)

        records.append({
            "run_id": data.get("run_id", ""),
            "system": system,
            "model": data.get("model", ""),
            "question_id": data.get("question_id", ""),
            "run_nr": run_nr,
            "error": int(data.get("error", 0)),
            "hit": int(data.get("hit", 0)),
            "recall": float(data.get("recall", 0)),
            "precision_law": float(data.get("precision_law", 0)),
            "precision_art": float(data.get("precision_art", 0)),
            "n_sources": len(sources),
            "n_expected": n_expected,
            "matched_norms": matched_norms,
            "source_srs": sorted(source_srs),
            "gt_srs": sorted(gt_srs),
            "total_tokens": int(data.get("total_tokens", 0)),
            "input_tokens": int(data.get("input_tokens", 0)),
            "output_tokens": int(data.get("output_tokens", 0)),
            "total_duration_s": float(data.get("total_duration_s", 0)),
            "loops": int(data.get("loops", 0)),
            "total_tool_calls": int(data.get("total_tool_calls", 0)),
        })

    return records


# ══════════════════════════════════════════════════════════════════
#  Analyse 1: Recall-Details pro Frage × System × Modell
# ══════════════════════════════════════════════════════════════════

def analyse_recall(records: list[dict]) -> pd.DataFrame:
    """Recall und Norm-Match-Details für jede Ausführung."""
    rows = []
    for r in records:
        if r["error"]:
            continue

        # Pro erwartete Norm: gefunden oder nicht?
        for mn in r["matched_norms"]:
            rows.append({
                "system": r["system"],
                "model": r["model"],
                "question_id": r["question_id"],
                "run_nr": r["run_nr"],
                "expected_norm": mn["norm"],
                "expected_sr": mn["sr"],
                "expected_eid": mn["eid"],
                "exact_match": int(mn["exact_match"]),
                "sr_match": int(mn["sr_match"]),
                "n_sources": r["n_sources"],
                "recall": r["recall"],
            })
    return pd.DataFrame(rows)


# ══════════════════════════════════════════════════════════════════
#  Analyse 2: Norm-Konsistenz über Runs
# ══════════════════════════════════════════════════════════════════

def analyse_norm_consistency(records: list[dict]) -> pd.DataFrame:
    """Wie konsistent findet ein System dieselben GT-Normen über Runs?"""
    groups = defaultdict(list)
    for r in records:
        if r["error"]:
            continue
        key = (r["system"], r["model"], r["question_id"])
        groups[key].append(r)

    rows = []
    for (sys, mod, qid), runs in groups.items():
        if not runs:
            continue

        # Für jede erwartete Norm: in wie vielen Runs gefunden?
        # Dedupliziere matched_norms pro Run (GT kann Duplikate enthalten)
        norm_hits = defaultdict(lambda: {"exact": 0, "sr": 0, "total": 0})
        for run in runs:
            seen = set()
            for mn in run["matched_norms"]:
                if mn["norm"] in seen:
                    continue
                seen.add(mn["norm"])
                key = mn["norm"]
                norm_hits[key]["total"] += 1
                if mn["exact_match"]:
                    norm_hits[key]["exact"] += 1
                if mn["sr_match"]:
                    norm_hits[key]["sr"] += 1

        n_runs = len(runs)
        for norm, counts in norm_hits.items():
            rows.append({
                "system": sys,
                "model": mod,
                "question_id": qid,
                "expected_norm": norm,
                "n_runs": n_runs,
                "exact_hits": counts["exact"],
                "sr_hits": counts["sr"],
                "exact_rate": round(counts["exact"] / n_runs, 3),
                "sr_rate": round(counts["sr"] / n_runs, 3),
                "consistency": (
                    "immer" if counts["exact"] == n_runs
                    else "immer (SR)" if counts["sr"] == n_runs
                    else "meistens" if counts["sr"] / n_runs >= 0.8
                    else "sporadisch" if counts["sr"] / n_runs > 0
                    else "nie"
                ),
            })

    return pd.DataFrame(rows)


# ══════════════════════════════════════════════════════════════════
#  Analyse 3: Token- und Latenz-Verbrauch
# ══════════════════════════════════════════════════════════════════

def analyse_tokens(records: list[dict]) -> pd.DataFrame:
    """Token- und Latenz-Statistik pro System × Modell × Frage."""
    ok = [r for r in records if not r["error"]]
    if not ok:
        return pd.DataFrame()

    rows = []
    groups = defaultdict(list)
    for r in ok:
        key = (r["system"], r["model"], r["question_id"])
        groups[key].append(r)

    for (sys, mod, qid), runs in groups.items():
        tokens = [r["total_tokens"] for r in runs]
        durations = [r["total_duration_s"] for r in runs]
        sources = [r["n_sources"] for r in runs]
        recalls = [r["recall"] for r in runs]

        rows.append({
            "system": sys,
            "model": mod,
            "question_id": qid,
            "n_runs": len(runs),
            "recall_mean": round(np.mean(recalls), 4),
            "tokens_mean": round(np.mean(tokens)),
            "tokens_std": round(np.std(tokens)),
            "tokens_min": min(tokens),
            "tokens_max": max(tokens),
            "duration_mean_s": round(np.mean(durations), 1),
            "duration_std_s": round(np.std(durations), 1),
            "n_sources_mean": round(np.mean(sources), 1),
        })

    return pd.DataFrame(rows)


# ══════════════════════════════════════════════════════════════════
#  Konsolen-Report
# ══════════════════════════════════════════════════════════════════

def print_report(records: list[dict], recall_df: pd.DataFrame,
                 consistency_df: pd.DataFrame, tokens_df: pd.DataFrame):
    ok = [r for r in records if not r["error"]]
    errs = [r for r in records if r["error"]]

    print(f"\n{'=' * 64}")
    print(f"  CROSS-LAW (LEVEL D) – DETAILANALYSE")
    print(f"{'=' * 64}\n")

    print(f"  Ergebnisse gesamt: {len(records)}")
    print(f"  Fehlerfrei:        {len(ok)}")
    print(f"  Fehler:            {len(errs)}")

    # Fragen-Übersicht
    questions = {}
    for r in records:
        qid = r["question_id"]
        if qid not in questions:
            questions[qid] = r["n_expected"]
    print(f"  Fragen:            {len(questions)}")
    for qid, n_exp in sorted(questions.items()):
        print(f"    {qid}: {n_exp} erwartete Normen")
    print()

    # ── Recall pro System × Modell × Frage ───────────────────
    print(f"  {BOLD}── Recall pro System × Modell × Frage (Ø über Runs) ──{RESET}\n")

    if not tokens_df.empty:
        # Header
        q_ids = sorted(tokens_df["question_id"].unique())
        header = f"    {'System':20s} {'Modell':6s}  " + "  ".join(f"{q:10s}" for q in q_ids)
        print(header)
        print(f"    {'-'*20} {'-'*6}  " + "  ".join("-" * 10 for _ in q_ids))

        for (sys, mod), grp in tokens_df.groupby(["system", "model"]):
            parts = []
            for qid in q_ids:
                match = grp[grp["question_id"] == qid]
                if match.empty:
                    parts.append(f"{'—':>10s}")
                else:
                    recall = match.iloc[0]["recall_mean"]
                    color = GREEN if recall >= 0.8 else YELLOW if recall >= 0.5 else RED
                    parts.append(f"{color}{recall:>9.0%}{RESET} ")

            print(f"    {sys:20s} {mod:6s}  " + "  ".join(parts))
        print()

    # ── Norm-Konsistenz ───────────────────────────────────────
    if not consistency_df.empty:
        print(f"  {BOLD}── Norm-Konsistenz: Wird dieselbe GT-Norm über Runs zuverlässig gefunden? ──{RESET}\n")

        for qid in sorted(consistency_df["question_id"].unique()):
            q_data = consistency_df[consistency_df["question_id"] == qid]
            norms = sorted(q_data["expected_norm"].unique())

            print(f"    {CYAN}{qid}{RESET} ({len(norms)} erwartete Normen):")
            for norm in norms:
                print(f"      {norm}:")
                norm_data = q_data[q_data["expected_norm"] == norm]
                for _, r in norm_data.sort_values(["system", "model"]).iterrows():
                    exact = r["exact_rate"]
                    sr = r["sr_rate"]
                    n = int(r["n_runs"])

                    if exact == 1.0:
                        status = f"{GREEN}immer exakt{RESET}"
                    elif sr == 1.0:
                        status = f"{GREEN}immer SR{RESET}"
                    elif sr > 0:
                        status = f"{YELLOW}sporadisch{RESET}"
                    else:
                        status = f"{RED}nie{RESET}"

                    print(f"        {r['system']:20s} × {r['model']:6s}: "
                          f"exakt={exact:.0%}  SR={sr:.0%}  ({n} Runs)  [{status}]")
            print()

    # ── Flash vs. Lite Vergleich ──────────────────────────────
    if not tokens_df.empty:
        print(f"  {BOLD}── Flash vs. Lite Vergleich ──{RESET}\n")
        print(f"    {'System':20s} {'Frage':10s} {'Metrik':12s} {'Flash':>10s} {'Lite':>10s} {'Δ':>10s}")
        print(f"    {'-'*20} {'-'*10} {'-'*12} {'-'*10} {'-'*10} {'-'*10}")

        for sys in sorted(tokens_df["system"].unique()):
            sys_data = tokens_df[tokens_df["system"] == sys]
            for qid in sorted(sys_data["question_id"].unique()):
                flash = sys_data[(sys_data["model"] == "flash") & (sys_data["question_id"] == qid)]
                lite = sys_data[(sys_data["model"] == "lite") & (sys_data["question_id"] == qid)]
                if flash.empty or lite.empty:
                    continue

                f_row = flash.iloc[0]
                l_row = lite.iloc[0]

                # Recall
                f_rec, l_rec = f_row["recall_mean"], l_row["recall_mean"]
                d_rec = f_rec - l_rec
                color = GREEN if abs(d_rec) < 0.05 else YELLOW if abs(d_rec) < 0.2 else RED
                print(f"    {sys:20s} {qid:10s} {'Recall':12s} "
                      f"{f_rec:>9.0%} {l_rec:>9.0%}  {color}{d_rec:>+9.0%}{RESET}")

                # Tokens
                f_tok, l_tok = f_row["tokens_mean"], l_row["tokens_mean"]
                ratio = f_tok / l_tok if l_tok > 0 else 0
                print(f"    {'':20s} {'':10s} {'Tokens Ø':12s} "
                      f"{f_tok:>10,.0f} {l_tok:>10,.0f}  {DIM}{ratio:.1f}×{RESET}")

                # Latenz
                f_lat, l_lat = f_row["duration_mean_s"], l_row["duration_mean_s"]
                ratio_lat = f_lat / l_lat if l_lat > 0 else 0
                print(f"    {'':20s} {'':10s} {'Latenz Ø':12s} "
                      f"{f_lat:>9.1f}s {l_lat:>9.1f}s  {DIM}{ratio_lat:.1f}×{RESET}")

                # Sources
                f_src, l_src = f_row["n_sources_mean"], l_row["n_sources_mean"]
                print(f"    {'':20s} {'':10s} {'Sources Ø':12s} "
                      f"{f_src:>10.0f} {l_src:>10.0f}")
                print()

    # ── Token-Übersicht pro System ────────────────────────────
    if not tokens_df.empty:
        print(f"  {BOLD}── Token-Verbrauch Übersicht ──{RESET}\n")
        agg = tokens_df.groupby(["system", "model"]).agg(
            tokens_mean=("tokens_mean", "mean"),
            duration_mean=("duration_mean_s", "mean"),
            sources_mean=("n_sources_mean", "mean"),
            recall_mean=("recall_mean", "mean"),
        ).round(1)

        for (sys, mod), row in agg.iterrows():
            tok = row["tokens_mean"]
            dur = row["duration_mean"]
            src = row["sources_mean"]
            rec = row["recall_mean"]
            color = GREEN if rec >= 0.8 else YELLOW if rec >= 0.5 else RED
            print(f"    {sys:20s} × {mod:6s}:  "
                  f"Recall={color}{rec:.0%}{RESET}  "
                  f"Tokens={tok:,.0f}  "
                  f"Latenz={dur:.0f}s  "
                  f"Sources={src:.0f}")
        print()


# ══════════════════════════════════════════════════════════════════
#  Main
# ══════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Cross-Law (Level D) Detailanalyse")
    parser.add_argument("--scope", default="runs", choices=["runs", "test"],
                        help="Datenquelle (default: runs)")
    args = parser.parse_args()

    print(f"  Lade cross_law-Ergebnisse aus {RESULTS_BASE / args.scope} ...")
    records = load_cross_law(args.scope)

    if not records:
        print(f"  {RED}✗ Keine cross_law-Ergebnisse gefunden.{RESET}")
        sys.exit(1)

    print(f"  {len(records)} cross_law-Ergebnisse geladen, "
          f"davon {len([r for r in records if not r['error']])} fehlerfrei")

    out_dir = RESULTS_BASE / "analysis" / "05_data_quality"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Analysen
    recall_df = analyse_recall(records)
    consistency_df = analyse_norm_consistency(records)
    tokens_df = analyse_tokens(records)

    # CSVs speichern
    if not recall_df.empty:
        recall_df.to_csv(out_dir / "cross_law_recall.csv", index=False)
    if not consistency_df.empty:
        consistency_df.to_csv(out_dir / "cross_law_norms.csv", index=False)
    if not tokens_df.empty:
        tokens_df.to_csv(out_dir / "cross_law_tokens.csv", index=False)

    # JSON-Überblick
    ok = [r for r in records if not r["error"]]
    overview = {
        "total_results": len(records),
        "total_ok": len(ok),
        "total_errors": len(records) - len(ok),
        "questions": sorted({r["question_id"] for r in records}),
        "by_system_model": {},
    }
    for sys in sorted({r["system"] for r in ok}):
        for mod in sorted({r["model"] for r in ok}):
            subset = [r for r in ok if r["system"] == sys and r["model"] == mod]
            if not subset:
                continue
            key = f"{sys}_{mod}"
            overview["by_system_model"][key] = {
                "n": len(subset),
                "recall_mean": round(np.mean([r["recall"] for r in subset]), 4),
                "tokens_mean": round(np.mean([r["total_tokens"] for r in subset])),
                "duration_mean_s": round(np.mean([r["total_duration_s"] for r in subset]), 1),
                "n_sources_mean": round(np.mean([r["n_sources"] for r in subset]), 1),
            }

    with open(out_dir / "cross_law_overview.json", "w") as f:
        json.dump(overview, f, indent=2, ensure_ascii=False, default=str)

    # Report
    print_report(records, recall_df, consistency_df, tokens_df)

    print(f"  Output → {out_dir}/")
    print(f"    cross_law_recall.csv, cross_law_norms.csv,")
    print(f"    cross_law_tokens.csv, cross_law_overview.json")


if __name__ == "__main__":
    main()
