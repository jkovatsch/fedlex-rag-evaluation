#!/usr/bin/env python3
"""
norm_retrieval.py – Norm-Retrieval-Analyse für alle Systeme (ohne Errors).
===========================================================================

Prüft für alle nicht-fehlerhaften Ergebnisse:
  1. Found Rate: Wie oft wurde die erwartete Norm gefunden? (pro Frage × System × Modell)
  2. Source-Stabilität: Wie konsistent sind die zurückgegebenen Normen über Runs/Varianten?
  3. Source-Varianz: Welche Normen tauchen immer auf, welche nur sporadisch?

Scope: Alle 4 Systeme (micro-vRAG, micro-graphRAG, macro-vRAG, macro-graphRAG).

Output:
  - norm_found_rate.csv           Found Rate pro Frage × System × Modell
  - norm_source_stability.csv     Jaccard-Stabilität der Source-Sets über Runs
  - norm_source_frequency.csv     Wie oft kommt jede Norm vor (pro Frage × System × Modell)?
  - norm_retrieval_overview.json  Kompakter Überblick

Usage:
  python evaluation/analysis/data_quality/question_type/norm_retrieval.py
  python evaluation/analysis/data_quality/question_type/norm_retrieval.py --scope test
"""

import argparse
import json
import re
import sys
from collections import Counter
from itertools import combinations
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
#  Daten laden – aus den JSON-Dateien
# ══════════════════════════════════════════════════════════════════

def load_all_results(scope: str) -> list[dict]:
    """Lädt alle Ergebnis-JSONs und extrahiert Source-Details."""
    base = RESULTS_BASE / scope
    records = []

    for json_path in sorted(base.rglob("*.json")):
        if json_path.name == "meta.json":
            continue
        try:
            data = json.loads(json_path.read_text())
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue

        system = data.get("system", "")
        if not system:
            continue

        sources = data.get("sources", [])
        ground_truth = data.get("ground_truth", [])

        # Normalisierte Source-Keys: (sr, eid) wo verfügbar, sonst (eli, "")
        source_keys = []
        for s in sources:
            sr = s.get("sr", "")
            eid = s.get("eid", "")
            eli = s.get("eli", "")
            if sr and eid:
                source_keys.append(f"{sr}/{eid}")
            elif sr:
                source_keys.append(f"{sr}")
            elif eli:
                source_keys.append(eli.split("/eli/")[-1] if "/eli/" in eli else eli)

        # Ground-Truth-Keys
        gt_keys = []
        for g in ground_truth:
            sr = g.get("sr", "")
            eid = g.get("eid", "")
            gt_keys.append(f"{sr}/{eid}" if eid else sr)

        m = re.search(r"_r(\d+)$", data.get("run_id", ""))
        run_nr = int(m.group(1)) if m else 0

        records.append({
            "run_id": data.get("run_id", ""),
            "system": system,
            "model": data.get("model", ""),
            "question_id": data.get("question_id", ""),
            "level": data.get("level", ""),
            "questions_file": data.get("questions_file", ""),
            "dataset": "cross_law" if "cross_law" in data.get("run_id", "") else "enG",
            "run_nr": run_nr,
            "error": int(data.get("error", 0)),
            "hit": int(data.get("hit", 0)),
            "recall": float(data.get("recall", 0)),
            "n_sources": len(sources),
            "source_keys": source_keys,
            "gt_keys": gt_keys,
            "source_srs": sorted({s.get("sr", "") for s in sources} - {""}),
        })

    return records


# ══════════════════════════════════════════════════════════════════
#  Analyse 1: Found Rate pro Frage × System × Modell
# ══════════════════════════════════════════════════════════════════

def analyse_found_rate(df: pd.DataFrame) -> pd.DataFrame:
    """Wie oft wurde die erwartete Norm gefunden (ohne Errors)?"""
    ok = df[df["error"] == 0].copy()
    if ok.empty:
        return pd.DataFrame()

    grp_keys = ["system", "model", "dataset", "question_id", "level"]
    grouped = ok.groupby(grp_keys).agg(
        attempts=("hit", "count"),
        hits=("hit", "sum"),
        recall_mean=("recall", "mean"),
        n_sources_mean=("n_sources", "mean"),
    ).reset_index()

    grouped["found_rate"] = (grouped["hits"] / grouped["attempts"]).round(3)
    grouped["recall_mean"] = grouped["recall_mean"].round(4)
    grouped["n_sources_mean"] = grouped["n_sources_mean"].round(1)

    # Klassifikation
    grouped["reliability"] = grouped["found_rate"].apply(
        lambda r: "immer" if r == 1.0
        else "meistens" if r >= 0.8
        else "oft" if r >= 0.5
        else "selten" if r > 0
        else "nie"
    )

    return grouped.sort_values(grp_keys)


# ══════════════════════════════════════════════════════════════════
#  Analyse 2: Source-Stabilität (Jaccard über Runs)
# ══════════════════════════════════════════════════════════════════

def _jaccard(set_a: set, set_b: set) -> float:
    if not set_a and not set_b:
        return 1.0
    union = set_a | set_b
    if not union:
        return 1.0
    return len(set_a & set_b) / len(union)


def analyse_source_stability(records: list[dict]) -> pd.DataFrame:
    """Jaccard-Ähnlichkeit der Source-Sets über Runs für dieselbe Frage."""
    # Gruppiere nach System × Modell × Frage × Variante
    from collections import defaultdict
    groups = defaultdict(list)
    for r in records:
        if r["error"]:
            continue
        key = (r["system"], r["model"], r["question_id"], r["level"], r["questions_file"])
        groups[key].append(frozenset(r["source_keys"]))

    rows = []
    for (sys, mod, qid, level, qfile), source_sets in groups.items():
        if len(source_sets) < 2:
            continue

        # Paarweise Jaccard
        jaccards = []
        for a, b in combinations(source_sets, 2):
            jaccards.append(_jaccard(set(a), set(b)))

        rows.append({
            "system": sys,
            "model": mod,
            "question_id": qid,
            "level": level,
            "questions_file": qfile,
            "n_runs": len(source_sets),
            "jaccard_mean": round(np.mean(jaccards), 4),
            "jaccard_min": round(np.min(jaccards), 4),
            "jaccard_max": round(np.max(jaccards), 4),
            "avg_sources": round(np.mean([len(s) for s in source_sets]), 1),
            # Kern-Sources: in allen Runs vorhanden
            "core_sources": len(frozenset.intersection(*source_sets)) if source_sets else 0,
            "total_unique_sources": len(frozenset.union(*source_sets)) if source_sets else 0,
        })

    result = pd.DataFrame(rows)
    if not result.empty:
        result["core_ratio"] = (result["core_sources"] / result["total_unique_sources"]).round(3)
    return result


# ══════════════════════════════════════════════════════════════════
#  Analyse 3: Source-Frequenz (welche Normen immer, welche sporadisch?)
# ══════════════════════════════════════════════════════════════════

def analyse_source_frequency(records: list[dict]) -> pd.DataFrame:
    """Für jede Frage × System × Modell: wie oft kommt jede Source-Norm vor?"""
    from collections import defaultdict
    groups = defaultdict(list)
    for r in records:
        if r["error"]:
            continue
        key = (r["system"], r["model"], r["question_id"], r["level"])
        groups[key].append(r["source_keys"])

    rows = []
    for (sys, mod, qid, level), all_sources in groups.items():
        n_total = len(all_sources)
        if n_total == 0:
            continue

        # Zähle wie oft jede Norm vorkommt
        counter = Counter()
        for source_list in all_sources:
            for sk in set(source_list):  # set() um Duplikate innerhalb eines Runs zu vermeiden
                counter[sk] += 1

        for norm, count in counter.most_common():
            rows.append({
                "system": sys,
                "model": mod,
                "question_id": qid,
                "level": level,
                "source_norm": norm,
                "occurrences": count,
                "total_runs": n_total,
                "frequency": round(count / n_total, 3),
            })

    return pd.DataFrame(rows)


# ══════════════════════════════════════════════════════════════════
#  Konsolen-Report
# ══════════════════════════════════════════════════════════════════

def print_report(df: pd.DataFrame, found_rate: pd.DataFrame,
                 stability: pd.DataFrame, overview: dict):
    ok = df[df["error"] == 0]

    print(f"\n{'=' * 64}")
    print(f"  NORM-RETRIEVAL-ANALYSE (nur fehlerfreie Ergebnisse)")
    print(f"{'=' * 64}\n")

    total = len(ok)
    hits = int(ok["hit"].sum())
    print(f"  Fehlerfreie Ergebnisse: {total}")
    print(f"  Davon Treffer (hit=1):  {hits}  ({hits/total:.1%})")
    print()

    # ── Found Rate pro System × Modell (aggregiert) ──────────
    print(f"  {BOLD}── Found Rate pro System × Modell (aggregiert) ──{RESET}\n")
    for (sys, mod), grp in ok.groupby(["system", "model"]):
        n = len(grp)
        h = int(grp["hit"].sum())
        rate = h / n
        color = GREEN if rate >= 0.8 else YELLOW if rate >= 0.5 else RED
        print(f"    {sys:20s} × {mod:6s}: {color}{rate:6.1%}{RESET}  ({h}/{n})")
    print()

    # ── Found Rate pro System × Modell × Level ───────────────
    print(f"  {BOLD}── Found Rate nach Level (nur enG, aggregiert) ──{RESET}\n")
    eng = ok[ok["dataset"] == "enG"]
    for (sys, mod), grp in eng.groupby(["system", "model"]):
        rates = []
        parts = []
        for level in ["A", "B", "C"]:
            lgrp = grp[grp["level"] == level]
            if lgrp.empty:
                continue
            r = lgrp["hit"].mean()
            rates.append(r)
            color = GREEN if r >= 0.8 else YELLOW if r >= 0.5 else RED
            parts.append(f"{level}={color}{r:.0%}{RESET}")

        if rates:
            delta = rates[-1] - rates[0] if len(rates) >= 2 else None
            delta_str = f"  Δ(A→C)={delta:+.1%}" if delta is not None else ""
            print(f"    {sys:20s} × {mod:6s}:  {'  '.join(parts)}{delta_str}")
    print()

    # ── Nie gefunden (found_rate == 0) ────────────────────────
    if not found_rate.empty:
        never = found_rate[found_rate["found_rate"] == 0]
        if not never.empty:
            print(f"  {BOLD}── Fragen die NIE gefunden werden (found_rate=0, kein Error) ──{RESET}\n")
            for _, r in never.iterrows():
                print(f"    {r['system']:20s} × {r['model']:6s}  "
                      f"{r['question_id']:10s} (Lvl {r['level']})  "
                      f"{RED}0/{int(r['attempts'])}{RESET}  "
                      f"Ø {r['n_sources_mean']:.0f} Sources zurückgegeben")
            print()

        # Immer gefunden
        always = found_rate[found_rate["found_rate"] == 1.0]
        print(f"  {BOLD}── Zusammenfassung Found-Rate-Verteilung ──{RESET}\n")
        for (sys, mod), grp in found_rate.groupby(["system", "model"]):
            n_q = len(grp)
            n_always = len(grp[grp["reliability"] == "immer"])
            n_most = len(grp[grp["reliability"] == "meistens"])
            n_oft = len(grp[grp["reliability"] == "oft"])
            n_selten = len(grp[grp["reliability"] == "selten"])
            n_nie = len(grp[grp["reliability"] == "nie"])
            print(f"    {sys:20s} × {mod:6s}:  "
                  f"{GREEN}immer={n_always}{RESET}  "
                  f"meistens={n_most}  "
                  f"oft={n_oft}  "
                  f"{YELLOW}selten={n_selten}{RESET}  "
                  f"{RED}nie={n_nie}{RESET}  "
                  f"(von {n_q} Fragen)")
        print()

    # ── Source-Stabilität ─────────────────────────────────────
    if not stability.empty:
        print(f"  {BOLD}── Source-Stabilität über Runs (Jaccard-Ähnlichkeit) ──{RESET}\n")
        for (sys, mod), grp in stability.groupby(["system", "model"]):
            j_mean = grp["jaccard_mean"].mean()
            j_min = grp["jaccard_mean"].min()
            core = grp["core_ratio"].mean()
            color = GREEN if j_mean >= 0.8 else YELLOW if j_mean >= 0.5 else RED
            print(f"    {sys:20s} × {mod:6s}:  "
                  f"Jaccard Ø={color}{j_mean:.2f}{RESET}  "
                  f"(min Ø {j_min:.2f})  "
                  f"Kern-Sources={core:.0%}"
                  )

        print(f"\n    {DIM}Jaccard=1.0: identische Sources über Runs. "
              f"Jaccard=0.0: komplett unterschiedlich.{RESET}")
        print(f"    {DIM}Kern-Sources: Anteil der Normen die in ALLEN Runs vorkommen.{RESET}")

        # Instabilste Fragen
        unstable = stability[stability["jaccard_mean"] < 0.3].sort_values("jaccard_mean")
        if not unstable.empty:
            print(f"\n  {BOLD}── Instabilste Fragen (Jaccard < 0.3) ──{RESET}\n")
            for _, r in unstable.head(10).iterrows():
                print(f"    {r['system']:20s} × {r['model']:6s}  "
                      f"{r['question_id']:10s} (Lvl {r['level']})  "
                      f"Jaccard={RED}{r['jaccard_mean']:.2f}{RESET}  "
                      f"Kern={r['core_sources']}/{r['total_unique_sources']}")
            if len(unstable) > 10:
                print(f"    ... und {len(unstable) - 10} weitere")
        print()


# ══════════════════════════════════════════════════════════════════
#  Main
# ══════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Norm-Retrieval-Analyse")
    parser.add_argument("--scope", default="runs", choices=["runs", "test"],
                        help="Datenquelle (default: runs)")
    args = parser.parse_args()

    print(f"  Lade Ergebnisse aus {RESULTS_BASE / args.scope} ...")
    records = load_all_results(args.scope)

    if not records:
        print(f"  {RED}✗ Keine Ergebnisse gefunden.{RESET}")
        sys.exit(1)

    df = pd.DataFrame(records)
    print(f"  {len(df)} Ergebnisse geladen, "
          f"davon {len(df[df['error']==0])} fehlerfrei")

    out_dir = RESULTS_BASE / "analysis" / "05_data_quality"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Analysen
    found_rate = analyse_found_rate(df)
    stability = analyse_source_stability(records)
    freq = analyse_source_frequency(records)

    # CSVs speichern
    if not found_rate.empty:
        found_rate.to_csv(out_dir / "norm_found_rate.csv", index=False)
    if not stability.empty:
        stability.to_csv(out_dir / "norm_source_stability.csv", index=False)
    if not freq.empty:
        freq.to_csv(out_dir / "norm_source_frequency.csv", index=False)

    # JSON-Überblick
    ok = df[df["error"] == 0]
    overview = {
        "total_results": len(df),
        "total_ok": len(ok),
        "total_hits": int(ok["hit"].sum()),
        "overall_found_rate": round(ok["hit"].mean(), 4) if len(ok) else 0,
        "by_system_model": {},
    }
    for (sys, mod), grp in ok.groupby(["system", "model"]):
        overview["by_system_model"][f"{sys}_{mod}"] = {
            "n": len(grp),
            "hits": int(grp["hit"].sum()),
            "found_rate": round(grp["hit"].mean(), 4),
            "recall_mean": round(grp["recall"].mean(), 4),
            "n_sources_mean": round(grp["n_sources"].mean(), 1),
        }
    if not stability.empty:
        overview["stability_by_system_model"] = {}
        for (sys, mod), grp in stability.groupby(["system", "model"]):
            overview["stability_by_system_model"][f"{sys}_{mod}"] = {
                "jaccard_mean": round(grp["jaccard_mean"].mean(), 4),
                "core_ratio_mean": round(grp["core_ratio"].mean(), 4),
            }

    with open(out_dir / "norm_retrieval_overview.json", "w") as f:
        json.dump(overview, f, indent=2, ensure_ascii=False, default=str)

    # Report
    print_report(df, found_rate, stability, overview)

    print(f"\n  Output → {out_dir}/")
    print(f"    norm_found_rate.csv, norm_source_stability.csv,")
    print(f"    norm_source_frequency.csv, norm_retrieval_overview.json")


if __name__ == "__main__":
    main()
