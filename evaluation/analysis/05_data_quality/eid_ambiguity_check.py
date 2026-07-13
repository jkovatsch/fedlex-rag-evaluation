#!/usr/bin/env python3
"""
eid_ambiguity_check.py – Prüft ob eid-only-Matching bei Cross-Law-Fragen ambig ist.
====================================================================================

Bei macro-graphRAG fehlt oft die SR-Nummer in den Sources. Frage:
  Ist eid allein ausreichend um die korrekte Norm zu identifizieren,
  oder gibt es Fälle wo dieselbe eid in mehreren Gesetzen vorkommt?

Analysen:
  1. Ambiguitäts-Check: Welche eids kommen in Sources UND GT mit verschiedenen SRs vor?
  2. Match-Vergleich: exakt vs. SR-only vs. eid-only – wie ändern sich die Treffer?
  3. Fehl-Zuordnungs-Risiko: Könnte eid-only einen falschen Treffer erzeugen?

Usage:
  python evaluation/analysis/data_quality/error_analyse/eid_ambiguity_check.py
  python evaluation/analysis/data_quality/error_analyse/eid_ambiguity_check.py --scope test
"""

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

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
    """Lädt alle macro-graphRAG cross_law-Ergebnisse (fehlerfrei)."""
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

        if data.get("system", "") != "macro-graphRAG":
            continue
        if data.get("error", 0):
            continue

        m = re.search(r"_r(\d+)$", data.get("run_id", ""))
        run_nr = int(m.group(1)) if m else 0

        records.append({
            "model": data.get("model", ""),
            "question_id": data.get("question_id", ""),
            "run_nr": run_nr,
            "sources": data.get("sources", []),
            "ground_truth": data.get("ground_truth", []),
        })

    return records


# ══════════════════════════════════════════════════════════════════
#  Analyse 1: eid-Ambiguität in den Daten
# ══════════════════════════════════════════════════════════════════

def check_eid_ambiguity(records: list[dict]):
    """Prüft ob dieselbe eid mit verschiedenen SRs vorkommt."""

    # Sammle alle eid → sr Zuordnungen aus Sources UND GT
    eid_to_srs_sources = defaultdict(set)
    eid_to_srs_gt = defaultdict(set)

    for r in records:
        for s in r["sources"]:
            sr = s.get("sr", "")
            eid = s.get("eid", "")
            if eid and sr:
                eid_to_srs_sources[eid].add(sr)

        for g in r["ground_truth"]:
            sr = g.get("sr", "")
            eid = g.get("eid", "")
            if eid and sr:
                eid_to_srs_gt[eid].add(sr)

    return eid_to_srs_sources, eid_to_srs_gt


# ══════════════════════════════════════════════════════════════════
#  Analyse 2: Match-Vergleich (exakt vs. SR-only vs. eid-only)
# ══════════════════════════════════════════════════════════════════

def compare_matching(records: list[dict]) -> pd.DataFrame:
    """Vergleicht drei Matching-Stufen pro GT-Norm pro Run."""
    rows = []

    for r in records:
        gt = r["ground_truth"]
        sources = r["sources"]

        # Source-Indizes aufbauen
        source_keys = set()   # sr/eid
        source_srs = set()    # nur sr
        source_eids = set()   # nur eid
        for s in sources:
            sr = s.get("sr", "")
            eid = s.get("eid", "")
            if sr and eid:
                source_keys.add(f"{sr}/{eid}")
            if sr:
                source_srs.add(sr)
            if eid:
                source_eids.add(eid)

        # Pro GT-Norm (dedupliziert)
        seen_gt = set()
        for g in gt:
            gt_key = f"{g['sr']}/{g['eid']}"
            if gt_key in seen_gt:
                continue
            seen_gt.add(gt_key)

            exact = gt_key in source_keys
            sr_only = g["sr"] in source_srs
            eid_only = g["eid"] in source_eids

            rows.append({
                "model": r["model"],
                "question_id": r["question_id"],
                "run_nr": r["run_nr"],
                "gt_norm": gt_key,
                "gt_sr": g["sr"],
                "gt_eid": g["eid"],
                "match_exact": int(exact),
                "match_sr_only": int(sr_only),
                "match_eid_only": int(eid_only),
            })

    return pd.DataFrame(rows)


# ══════════════════════════════════════════════════════════════════
#  Analyse 3: Fehl-Zuordnungs-Risiko
# ══════════════════════════════════════════════════════════════════

def check_false_positives(records: list[dict]) -> list[dict]:
    """Findet Fälle wo eid-only matcht, aber die SR falsch wäre."""
    cases = []

    for r in records:
        gt = r["ground_truth"]
        sources = r["sources"]

        seen_gt = set()
        for g in gt:
            gt_key = f"{g['sr']}/{g['eid']}"
            if gt_key in seen_gt:
                continue
            seen_gt.add(gt_key)

            # Suche Sources die dieselbe eid haben
            matching_sources = []
            for s in sources:
                if s.get("eid", "") == g["eid"]:
                    matching_sources.append(s)

            if not matching_sources:
                continue

            # Prüfe ob eine davon eine ANDERE sr hat
            for s in matching_sources:
                s_sr = s.get("sr", "")
                if s_sr and s_sr != g["sr"]:
                    cases.append({
                        "model": r["model"],
                        "question_id": r["question_id"],
                        "run_nr": r["run_nr"],
                        "gt_norm": gt_key,
                        "gt_sr": g["sr"],
                        "gt_eid": g["eid"],
                        "source_sr": s_sr,
                        "source_eid": s.get("eid", ""),
                        "source_heading": s.get("heading", "")[:80],
                        "risk": "false_positive",
                    })

    return cases


# ══════════════════════════════════════════════════════════════════
#  Report
# ══════════════════════════════════════════════════════════════════

def print_report(records: list[dict], eid_src: dict, eid_gt: dict,
                 match_df: pd.DataFrame, fp_cases: list[dict]):

    print(f"\n{'=' * 64}")
    print(f"  EID-AMBIGUITÄTS-CHECK – CROSS-LAW (MACRO-GRAPHRAG)")
    print(f"{'=' * 64}\n")

    print(f"  {len(records)} fehlerfreie Ergebnisse analysiert\n")

    # ── 1. Ambige eids ───────────────────────────────────────
    print(f"  {BOLD}── 1. eid-Ambiguität: Kommt dieselbe eid in verschiedenen Gesetzen vor? ──{RESET}\n")

    ambig_src = {eid: srs for eid, srs in eid_src.items() if len(srs) > 1}
    ambig_gt = {eid: srs for eid, srs in eid_gt.items() if len(srs) > 1}

    print(f"    eids in Sources:     {len(eid_src)} unique")
    print(f"    → davon ambig:       {len(ambig_src)} (in >1 Gesetz)")
    print(f"    eids in Ground Truth: {len(eid_gt)} unique")
    print(f"    → davon ambig:       {len(ambig_gt)} (in >1 Gesetz)\n")

    if ambig_src:
        print(f"    {YELLOW}Ambige eids in Sources:{RESET}")
        for eid, srs in sorted(ambig_src.items()):
            print(f"      {eid:25s} → {sorted(srs)}")
        print()

    if ambig_gt:
        print(f"    {RED}Ambige eids in Ground Truth:{RESET}")
        for eid, srs in sorted(ambig_gt.items()):
            print(f"      {eid:25s} → {sorted(srs)}")
        print()

    # Welche GT-eids sind in Sources ambig?
    gt_eids_all = set()
    for r in records:
        for g in r["ground_truth"]:
            gt_eids_all.add(g["eid"])

    gt_eids_ambig_in_src = {eid for eid in gt_eids_all if eid in ambig_src}
    if gt_eids_ambig_in_src:
        print(f"    {RED}GT-eids die in Sources ambig sind:{RESET}")
        for eid in sorted(gt_eids_ambig_in_src):
            gt_sr = eid_gt.get(eid, set())
            src_srs = eid_src.get(eid, set())
            print(f"      {eid:25s}  GT-SR: {sorted(gt_sr)}  Source-SRs: {sorted(src_srs)}")
        print()
    else:
        print(f"    {GREEN}✓ Keine GT-eid ist in Sources ambig → eid-only wäre sicher{RESET}\n")

    # ── 2. Match-Vergleich ────────────────────────────────────
    if not match_df.empty:
        print(f"  {BOLD}── 2. Match-Vergleich: exakt vs. SR-only vs. eid-only ──{RESET}\n")

        # Aggregiert pro Modell × Frage
        for (model, qid), grp in match_df.groupby(["model", "question_id"]):
            n = len(grp)
            exact_sum = grp["match_exact"].sum()
            sr_sum = grp["match_sr_only"].sum()
            eid_sum = grp["match_eid_only"].sum()

            print(f"    {CYAN}{model:6s} × {qid}{RESET}  ({n} Norm-Prüfungen):")
            print(f"      exakt (sr+eid):  {exact_sum:3d}/{n} = {exact_sum/n:5.0%}")
            print(f"      SR-only:         {sr_sum:3d}/{n} = {sr_sum/n:5.0%}")
            print(f"      eid-only:        {eid_sum:3d}/{n} = {eid_sum/n:5.0%}")

            # Delta
            delta_eid_vs_exact = eid_sum - exact_sum
            delta_eid_vs_sr = eid_sum - sr_sum
            if delta_eid_vs_exact > 0:
                print(f"      → eid-only findet {GREEN}+{delta_eid_vs_exact}{RESET} mehr als exakt")
            if delta_eid_vs_sr > 0:
                print(f"      → eid-only findet {GREEN}+{delta_eid_vs_sr}{RESET} mehr als SR-only")
            print()

        # Gesamt-Übersicht
        print(f"    {BOLD}Gesamt-Vergleich:{RESET}")
        for model in sorted(match_df["model"].unique()):
            m_data = match_df[match_df["model"] == model]
            n = len(m_data)
            print(f"      {model:6s}: exakt={m_data['match_exact'].sum()}/{n} "
                  f" SR={m_data['match_sr_only'].sum()}/{n} "
                  f" eid={m_data['match_eid_only'].sum()}/{n}")
        print()

        # Pro GT-Norm: wo unterscheiden sich die Stufen?
        print(f"    {BOLD}Fälle wo eid-only ≠ exakt:{RESET}")
        diff = match_df[match_df["match_eid_only"] != match_df["match_exact"]]
        if diff.empty:
            print(f"      {GREEN}✓ Keine Differenzen{RESET}")
        else:
            for _, row in diff.drop_duplicates(subset=["model", "question_id", "gt_norm"]).iterrows():
                sub = diff[(diff["model"] == row["model"]) &
                           (diff["question_id"] == row["question_id"]) &
                           (diff["gt_norm"] == row["gt_norm"])]
                n_diff = len(sub)
                print(f"      {row['model']:6s} {row['question_id']:10s} {row['gt_norm']:25s} "
                      f"exakt={row['match_exact']} → eid={row['match_eid_only']}  "
                      f"({n_diff} Runs betroffen)")
        print()

    # ── 3. Fehl-Zuordnungs-Risiko ────────────────────────────
    print(f"  {BOLD}── 3. Fehl-Zuordnungs-Risiko: eid matcht aber SR ist falsch ──{RESET}\n")

    if not fp_cases:
        print(f"    {GREEN}✓ Kein einziger Fall gefunden wo eid-only eine falsche SR zuordnen würde.{RESET}")
        print(f"    → eid-only Matching ist bei diesen Daten sicher.\n")
    else:
        print(f"    {RED}✗ {len(fp_cases)} potentielle Fehl-Zuordnungen:{RESET}\n")
        for c in fp_cases:
            print(f"      {c['model']:6s} {c['question_id']:10s} r{c['run_nr']}: "
                  f"GT={c['gt_norm']}  Source-SR={c['source_sr']}  "
                  f"({c['source_heading']})")
        print()


# ══════════════════════════════════════════════════════════════════
#  Main
# ══════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="eid-Ambiguitäts-Check für Cross-Law")
    parser.add_argument("--scope", default="runs", choices=["runs", "test"],
                        help="Datenquelle (default: runs)")
    args = parser.parse_args()

    print(f"  Lade macro-graphRAG cross_law-Ergebnisse ...")
    records = load_data(args.scope)

    if not records:
        print(f"  {RED}✗ Keine Ergebnisse gefunden.{RESET}")
        sys.exit(1)

    print(f"  {len(records)} fehlerfreie Ergebnisse geladen")

    out_dir = RESULTS_BASE / "analysis" / "05_data_quality"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Analysen
    eid_src, eid_gt = check_eid_ambiguity(records)
    match_df = compare_matching(records)
    fp_cases = check_false_positives(records)

    # CSV speichern
    if not match_df.empty:
        match_df.to_csv(out_dir / "eid_match_comparison.csv", index=False)
    if fp_cases:
        pd.DataFrame(fp_cases).to_csv(out_dir / "eid_false_positives.csv", index=False)

    # Report
    print_report(records, eid_src, eid_gt, match_df, fp_cases)

    print(f"  Output → {out_dir}/")
    print(f"    eid_match_comparison.csv")


if __name__ == "__main__":
    main()
