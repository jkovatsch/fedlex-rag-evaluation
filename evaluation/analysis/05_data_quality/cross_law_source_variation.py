#!/usr/bin/env python3
"""
cross_law_source_variation.py – Variation der Antwortnormen bei macro-graphRAG (Level D).
=========================================================================================

Untersucht, wie stark die zurückgelieferten Sources von macro-graphRAG bei den
cross_law-Fragen über Runs variieren (Flash vs. Lite).

Analysen:
  1. Source-Inventar: Welche Normen (sr/eid) werden pro Frage × Modell überhaupt geliefert?
  2. Frequenz-Profil: Kern-Sources (immer da) vs. volatile Sources (sporadisch)
  3. Jaccard-Similarität: Paarweiser Vergleich der Source-Sets zwischen Runs
  4. Run-Matrix: Welche Norm erscheint in welchem Run? (Heatmap-Daten)

Output:
  - cross_law_source_inventory.csv   Alle Sources pro Frage × Modell mit Frequenz
  - cross_law_source_jaccard.csv     Paarweise Jaccard-Similarität zwischen Runs
  - cross_law_source_matrix.csv      Run × Norm Präsenz-Matrix

Usage:
  python evaluation/analysis/data_quality/question_type/cross_law_source_variation.py
  python evaluation/analysis/data_quality/question_type/cross_law_source_variation.py --scope test
"""

import argparse
import json
import re
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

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

def load_data(scope: str) -> list[dict]:
    """Lädt macro-graphRAG cross_law JSONs mit vollen Source-Details."""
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
        if data.get("error", 0):
            continue

        m = re.search(r"_r(\d+)$", data.get("run_id", ""))
        run_nr = int(m.group(1)) if m else 0

        # Source-Keys erstellen: sr/eid für Artikel, sr für Gesetze
        source_keys = []
        for s in data.get("sources", []):
            sr = s.get("sr", "")
            eid = s.get("eid", "")
            heading = s.get("heading", "")
            if sr and eid:
                source_keys.append({"key": f"{sr}/{eid}", "sr": sr, "eid": eid,
                                    "heading": heading, "level": "artikel"})
            elif sr:
                source_keys.append({"key": sr, "sr": sr, "eid": "",
                                    "heading": heading, "level": "gesetz"})
            elif eid:
                # Sources ohne sr aber mit eid (kommt bei Lite vor)
                source_keys.append({"key": f"?/{eid}", "sr": "", "eid": eid,
                                    "heading": heading, "level": "unvollständig"})

        # GT-Keys
        gt = data.get("ground_truth", [])
        gt_keys = list({f"{g['sr']}/{g['eid']}" for g in gt})

        records.append({
            "model": data.get("model", ""),
            "question_id": data.get("question_id", ""),
            "run_nr": run_nr,
            "sources": source_keys,
            "source_key_set": {s["key"] for s in source_keys},
            "gt_keys": gt_keys,
            "n_sources": len(data.get("sources", [])),
        })

    return records


# ══════════════════════════════════════════════════════════════════
#  Analyse 1: Source-Inventar mit Frequenz
# ══════════════════════════════════════════════════════════════════

def analyse_inventory(records: list[dict]) -> pd.DataFrame:
    """Welche Normen werden wie oft geliefert? Kern vs. volatil."""
    rows = []
    groups = defaultdict(list)
    for r in records:
        groups[(r["model"], r["question_id"])].append(r)

    for (model, qid), runs in sorted(groups.items()):
        n_runs = len(runs)
        gt_keys = set()
        for run in runs:
            gt_keys.update(run["gt_keys"])

        # Zähle Frequenz pro Source-Key
        source_freq = defaultdict(int)
        source_info = {}
        for run in runs:
            for s in run["sources"]:
                source_freq[s["key"]] += 1
                if s["key"] not in source_info:
                    source_info[s["key"]] = {
                        "heading": s["heading"], "level": s["level"],
                        "sr": s["sr"], "eid": s["eid"],
                    }

        for key, freq in sorted(source_freq.items(), key=lambda x: -x[1]):
            info = source_info[key]
            is_gt = key in gt_keys
            rate = freq / n_runs

            if rate == 1.0:
                stability = "kern"
            elif rate >= 0.6:
                stability = "häufig"
            elif rate >= 0.2:
                stability = "sporadisch"
            else:
                stability = "selten"

            rows.append({
                "model": model,
                "question_id": qid,
                "source_key": key,
                "sr": info["sr"],
                "eid": info["eid"],
                "level": info["level"],
                "heading": info["heading"][:80],
                "is_gt": int(is_gt),
                "frequency": freq,
                "n_runs": n_runs,
                "rate": round(rate, 2),
                "stability": stability,
            })

    return pd.DataFrame(rows)


# ══════════════════════════════════════════════════════════════════
#  Analyse 2: Jaccard-Similarität zwischen Runs
# ══════════════════════════════════════════════════════════════════

def analyse_jaccard(records: list[dict]) -> pd.DataFrame:
    """Paarweiser Jaccard-Vergleich der Source-Sets zwischen Runs."""
    rows = []
    groups = defaultdict(list)
    for r in records:
        groups[(r["model"], r["question_id"])].append(r)

    for (model, qid), runs in sorted(groups.items()):
        runs_sorted = sorted(runs, key=lambda x: x["run_nr"])

        for (a, b) in combinations(runs_sorted, 2):
            set_a = a["source_key_set"]
            set_b = b["source_key_set"]
            intersection = set_a & set_b
            union = set_a | set_b

            jaccard = len(intersection) / len(union) if union else 1.0
            only_a = set_a - set_b
            only_b = set_b - set_a

            rows.append({
                "model": model,
                "question_id": qid,
                "run_a": a["run_nr"],
                "run_b": b["run_nr"],
                "sources_a": len(set_a),
                "sources_b": len(set_b),
                "intersection": len(intersection),
                "union": len(union),
                "jaccard": round(jaccard, 3),
                "only_in_a": len(only_a),
                "only_in_b": len(only_b),
            })

    return pd.DataFrame(rows)


# ══════════════════════════════════════════════════════════════════
#  Analyse 3: Run × Norm Präsenz-Matrix
# ══════════════════════════════════════════════════════════════════

def analyse_matrix(records: list[dict]) -> pd.DataFrame:
    """Welche Norm in welchem Run? 1/0-Matrix."""
    rows = []
    groups = defaultdict(list)
    for r in records:
        groups[(r["model"], r["question_id"])].append(r)

    for (model, qid), runs in sorted(groups.items()):
        # Alle vorkommenden Source-Keys sammeln
        all_keys = set()
        for run in runs:
            all_keys.update(run["source_key_set"])

        gt_keys = set()
        for run in runs:
            gt_keys.update(run["gt_keys"])

        for key in sorted(all_keys):
            row = {
                "model": model,
                "question_id": qid,
                "source_key": key,
                "is_gt": int(key in gt_keys),
            }
            for run in sorted(runs, key=lambda x: x["run_nr"]):
                row[f"r{run['run_nr']}"] = int(key in run["source_key_set"])
            rows.append(row)

    return pd.DataFrame(rows)


# ══════════════════════════════════════════════════════════════════
#  Konsolen-Report
# ══════════════════════════════════════════════════════════════════

def print_report(records: list[dict], inventory_df: pd.DataFrame,
                 jaccard_df: pd.DataFrame, matrix_df: pd.DataFrame):

    print(f"\n{'=' * 64}")
    print(f"  MACRO-GRAPHRAG – SOURCE-VARIATION BEI CROSS-LAW (LEVEL D)")
    print(f"{'=' * 64}\n")

    n_flash = len([r for r in records if r["model"] == "flash"])
    n_lite = len([r for r in records if r["model"] == "lite"])
    print(f"  Fehlerfreie Ergebnisse: Flash={n_flash}, Lite={n_lite}\n")

    # ── Jaccard-Übersicht ─────────────────────────────────────
    if not jaccard_df.empty:
        print(f"  {BOLD}── Jaccard-Similarität zwischen Runs ──{RESET}\n")
        print(f"    {'Modell':6s} {'Frage':10s} {'Ø Jaccard':>10s} {'Min':>8s} {'Max':>8s} {'Paare':>6s}")
        print(f"    {'-'*6} {'-'*10} {'-'*10} {'-'*8} {'-'*8} {'-'*6}")

        for (model, qid), grp in jaccard_df.groupby(["model", "question_id"]):
            j_mean = grp["jaccard"].mean()
            j_min = grp["jaccard"].min()
            j_max = grp["jaccard"].max()
            n = len(grp)

            color = GREEN if j_mean >= 0.8 else YELLOW if j_mean >= 0.5 else RED
            print(f"    {model:6s} {qid:10s} {color}{j_mean:>9.2f}{RESET} "
                  f"{j_min:>8.2f} {j_max:>8.2f} {n:>6d}")
        print()

    # ── Source-Inventar: Kern vs. volatil ─────────────────────
    if not inventory_df.empty:
        print(f"  {BOLD}── Source-Profil: Kern vs. volatile Normen ──{RESET}\n")

        for (model, qid), grp in inventory_df.groupby(["model", "question_id"]):
            total = len(grp)
            kern = len(grp[grp["stability"] == "kern"])
            haeufig = len(grp[grp["stability"] == "häufig"])
            sporadisch = len(grp[grp["stability"] == "sporadisch"])
            selten = len(grp[grp["stability"] == "selten"])
            gt_in_kern = len(grp[(grp["stability"] == "kern") & (grp["is_gt"] == 1)])
            gt_total = grp["is_gt"].sum()

            print(f"    {CYAN}{model:6s} × {qid}{RESET}:  "
                  f"{total} unique Sources  "
                  f"[kern={kern}, häufig={haeufig}, sporad.={sporadisch}, selten={selten}]  "
                  f"GT in kern: {gt_in_kern}/{gt_total}")
        print()

    # ── Run-Matrix (Artikel-Ebene) ────────────────────────────
    if not matrix_df.empty:
        print(f"  {BOLD}── Run × Norm Präsenz-Matrix (nur Artikel) ──{RESET}\n")

        for (model, qid), grp in matrix_df.groupby(["model", "question_id"]):
            # Nur Artikel-Level (mit eid)
            art_grp = grp[grp["source_key"].str.contains("/")]
            if art_grp.empty:
                continue

            run_cols = [c for c in art_grp.columns if c.startswith("r")]
            print(f"    {CYAN}{model:6s} × {qid}{RESET}:")

            # Header
            header = f"      {'Norm':30s} {'GT':>3s} " + " ".join(f"{c:>3s}" for c in run_cols) + f" {'Σ':>3s}"
            print(header)
            print(f"      {'-'*30} {'-'*3} " + " ".join("-"*3 for _ in run_cols) + f" {'-'*3}")

            for _, r in art_grp.sort_values("source_key").iterrows():
                key = r["source_key"][:30]
                gt = f"{GREEN}GT{RESET} " if r["is_gt"] else "   "
                cells = []
                total = 0
                for c in run_cols:
                    v = int(r[c]) if not pd.isna(r[c]) else 0
                    total += v
                    if v:
                        cells.append(f"{GREEN}  ✓{RESET}")
                    else:
                        cells.append(f"{DIM}  ·{RESET}")
                print(f"      {key:30s} {gt}" + " ".join(cells) + f" {total:>3d}")
            print()

    # ── Flash vs. Lite Zusammenfassung ────────────────────────
    if not inventory_df.empty:
        print(f"  {BOLD}── Flash vs. Lite: Variations-Vergleich ──{RESET}\n")
        print(f"    {'Frage':10s} {'Metrik':25s} {'Flash':>8s} {'Lite':>8s}")
        print(f"    {'-'*10} {'-'*25} {'-'*8} {'-'*8}")

        for qid in sorted(inventory_df["question_id"].unique()):
            q_data = inventory_df[inventory_df["question_id"] == qid]

            for model in ["flash", "lite"]:
                m_data = q_data[q_data["model"] == model]
                if m_data.empty:
                    continue

            flash_data = q_data[q_data["model"] == "flash"]
            lite_data = q_data[q_data["model"] == "lite"]

            if flash_data.empty or lite_data.empty:
                continue

            f_total = len(flash_data)
            l_total = len(lite_data)
            f_kern = len(flash_data[flash_data["stability"] == "kern"])
            l_kern = len(lite_data[lite_data["stability"] == "kern"])
            f_kern_pct = f_kern / f_total if f_total else 0
            l_kern_pct = l_kern / l_total if l_total else 0

            # Jaccard
            j_flash = jaccard_df[(jaccard_df["model"] == "flash") & (jaccard_df["question_id"] == qid)]
            j_lite = jaccard_df[(jaccard_df["model"] == "lite") & (jaccard_df["question_id"] == qid)]
            f_j = j_flash["jaccard"].mean() if not j_flash.empty else 0
            l_j = j_lite["jaccard"].mean() if not j_lite.empty else 0

            print(f"    {qid:10s} {'Unique Sources':25s} {f_total:>8d} {l_total:>8d}")
            print(f"    {'':10s} {'Kern-Sources':25s} {f_kern:>8d} {l_kern:>8d}")
            print(f"    {'':10s} {'Kern-Anteil':25s} {f_kern_pct:>7.0%} {l_kern_pct:>7.0%}")
            print(f"    {'':10s} {'Ø Jaccard':25s} {f_j:>8.2f} {l_j:>8.2f}")
            print()


# ══════════════════════════════════════════════════════════════════
#  Main
# ══════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Source-Variation bei macro-graphRAG (Level D)")
    parser.add_argument("--scope", default="runs", choices=["runs", "test"],
                        help="Datenquelle (default: runs)")
    args = parser.parse_args()

    print(f"  Lade macro-graphRAG cross_law-Ergebnisse aus {RESULTS_BASE / args.scope} ...")
    records = load_data(args.scope)

    if not records:
        print(f"  {RED}✗ Keine Ergebnisse gefunden.{RESET}")
        sys.exit(1)

    print(f"  {len(records)} fehlerfreie macro-graphRAG cross_law-Ergebnisse geladen")

    out_dir = RESULTS_BASE / "analysis" / "05_data_quality"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Analysen
    inventory_df = analyse_inventory(records)
    jaccard_df = analyse_jaccard(records)
    matrix_df = analyse_matrix(records)

    # CSVs speichern
    if not inventory_df.empty:
        inventory_df.to_csv(out_dir / "cross_law_source_inventory.csv", index=False)
    if not jaccard_df.empty:
        jaccard_df.to_csv(out_dir / "cross_law_source_jaccard.csv", index=False)
    if not matrix_df.empty:
        matrix_df.to_csv(out_dir / "cross_law_source_matrix.csv", index=False)

    # Report
    print_report(records, inventory_df, jaccard_df, matrix_df)

    print(f"  Output → {out_dir}/")
    print(f"    cross_law_source_inventory.csv, cross_law_source_jaccard.csv,")
    print(f"    cross_law_source_matrix.csv")


if __name__ == "__main__":
    main()
