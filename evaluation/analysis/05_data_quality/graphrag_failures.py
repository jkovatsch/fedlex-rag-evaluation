#!/usr/bin/env python3
"""
graphrag_failures.py – Detailanalyse der graphRAG-Totalausfälle.
=================================================================

Untersucht gezielt alle error=1 Fälle bei micro-graphRAG und macro-graphRAG:
  - Welcher Agent verursacht den Timeout?
  - Welche Fragen/Levels sind betroffen?
  - Timeout-Dauern (120s Agent vs. 360s Pipeline)
  - Muster: deterministisch (immer) vs. sporadisch (nur manche Runs)?
  - Traceback-Analyse: wo im Code hängt es?

Output:
  - graphrag_failures.csv        Jeder einzelne Ausfall mit Details
  - graphrag_failure_patterns.csv Frage × Modell: Ausfallmuster über 5 Runs
  - graphrag_failure_agents.csv   Welcher Agent wie oft schuld ist
  - graphrag_failure_overview.json Kompakter Überblick

Usage:
  python evaluation/analysis/data_quality/error_analyse/graphrag_failures.py
  python evaluation/analysis/data_quality/error_analyse/graphrag_failures.py --scope test
"""

import argparse
import json
import re
import sys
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
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"


# ══════════════════════════════════════════════════════════════════
#  Daten laden – direkt aus den JSON-Dateien (mehr Detail als CSV)
# ══════════════════════════════════════════════════════════════════

def load_graphrag_results(scope: str) -> list[dict]:
    """Lädt alle graphRAG-JSONs (micro + macro) und extrahiert relevante Felder."""
    base = RESULTS_BASE / scope
    records = []

    for json_path in sorted(base.rglob("*.json")):
        # Nur graphRAG-Verzeichnisse
        if "graphRAG" not in str(json_path):
            continue
        try:
            data = json.loads(json_path.read_text())
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue

        if data.get("system") not in ("micro-graphRAG", "macro-graphRAG"):
            continue

        record = {
            "file": str(json_path.relative_to(base)),
            "run_id": data.get("run_id", ""),
            "system": data.get("system", ""),
            "model": data.get("model", ""),
            "question_id": data.get("question_id", ""),
            "level": data.get("level", ""),
            "questions_file": data.get("questions_file", ""),
            "question": data.get("question", ""),
            "error": int(data.get("error", 0)),
            "error_message": data.get("error_message", ""),
            "traceback": data.get("traceback", ""),
            "total_duration_s": data.get("total_duration_s", 0),
            "total_tokens": data.get("total_tokens", 0),
            "total_tool_calls": data.get("total_tool_calls", 0),
            "loops": data.get("loops", 0),
            "n_sources": len(data.get("sources", [])),
            "hit": int(data.get("hit", 0)),
            "recall": float(data.get("recall", 0)),
        }

        # Run-Nummer extrahieren
        m = re.search(r"_r(\d+)$", record["run_id"])
        record["run_nr"] = int(m.group(1)) if m else 0

        # Timeout-Typ und Agent klassifizieren
        record["failure_type"], record["failing_agent"] = _classify_failure(data)

        records.append(record)

    return records


def _classify_failure(data: dict) -> tuple[str, str]:
    """Klassifiziert den Fehler und identifiziert den verursachenden Agenten."""
    if not data.get("error"):
        return "ok", ""

    msg = str(data.get("error_message", ""))
    tb = str(data.get("traceback", ""))

    # Agent-Timeout: "planner: Gemini-API hat nach 120s nicht geantwortet"
    if "hat nach 120s nicht geantwortet" in msg:
        agent = msg.split(":")[0].strip()
        return "agent_timeout", agent

    # Pipeline-Timeout: "TIMEOUT nach 360s"
    if "TIMEOUT nach" in msg:
        # Versuche aus dem Traceback den hängenden Agent zu identifizieren
        agent = _extract_agent_from_traceback(tb)
        return "pipeline_timeout", agent

    # API-Fehler
    if "DEADLINE_EXCEEDED" in msg or "504" in msg:
        return "api_error", ""

    return "other", ""


def _extract_agent_from_traceback(tb: str) -> str:
    """Extrahiert den Agent-Namen aus dem Traceback wenn möglich."""
    # Suche nach "agents/xxx.py" oder "_step("agent_name"" Pattern
    m = re.search(r'_step\("(\w+)"', tb)
    if m:
        return m.group(1)
    m = re.search(r'agents/(\w+)\.py', tb)
    if m:
        return m.group(1)
    return "unknown"


# ══════════════════════════════════════════════════════════════════
#  Analyse 1: Ausfallmuster pro Frage × Modell (über 5 Runs)
# ══════════════════════════════════════════════════════════════════

def analyse_patterns(df: pd.DataFrame) -> pd.DataFrame:
    """Zeigt pro Frage × System × Modell: in welchen Runs Ausfall, und ob deterministisch."""
    errs = df[df["error"] == 1]
    if errs.empty:
        return pd.DataFrame()

    # Pro Frage × System × Modell: jede Frage hat N Varianten × 5 Runs = total_attempts
    grp_keys = ["system", "model", "question_id", "level"]

    all_combos = df.groupby(grp_keys).agg(
        total_attempts=("error", "count"),
        n_variants=("questions_file", "nunique"),
        n_runs=("run_nr", "nunique"),
    ).reset_index()

    # Ausfälle pro Kombination
    fail_combos = errs.groupby(grp_keys).agg(
        fail_count=("error", "sum"),
        fail_runs=("run_nr", lambda x: sorted(x.tolist())),
        fail_variants=("questions_file", lambda x: sorted(x.unique().tolist())),
        dominant_type=("failure_type", lambda x: x.mode().iloc[0] if len(x) > 0 else ""),
        dominant_agent=("failing_agent", lambda x: x.mode().iloc[0] if len(x) > 0 else ""),
        avg_duration_s=("total_duration_s", "mean"),
    ).reset_index()

    patterns = all_combos.merge(fail_combos, on=grp_keys)
    patterns["fail_rate"] = (patterns["fail_count"] / patterns["total_attempts"]).round(3)
    patterns["fail_runs"] = patterns["fail_runs"].apply(
        lambda x: ",".join(f"r{r}" for r in x)
    )

    # fail_runs als lesbare Strings
    patterns["fail_runs"] = patterns["fail_runs"].apply(
        lambda x: ",".join(f"r{r}" for r in x)
    )
    patterns["fail_variants"] = patterns["fail_variants"].apply(
        lambda x: ",".join(v.replace(".json", "").replace("questions_", "q") for v in x)
    )

    # Klassifikation (basierend auf Anteil der Gesamtversuche)
    patterns["pattern"] = patterns["fail_rate"].apply(
        lambda r: "deterministisch" if r == 1.0
        else "häufig" if r >= 0.6
        else "sporadisch" if r >= 0.2
        else "selten"
    )

    return patterns.sort_values(["system", "model", "fail_count"], ascending=[True, True, False])


# ══════════════════════════════════════════════════════════════════
#  Analyse 2: Agent-Verantwortung
# ══════════════════════════════════════════════════════════════════

def analyse_agents(df: pd.DataFrame) -> pd.DataFrame:
    """Welcher Agent verursacht wie viele Ausfälle?"""
    errs = df[df["error"] == 1]
    if errs.empty:
        return pd.DataFrame()

    grouped = (
        errs.groupby(["system", "model", "failure_type", "failing_agent"])
        .agg(
            count=("error", "sum"),
            avg_duration_s=("total_duration_s", "mean"),
            questions_affected=("question_id", "nunique"),
        )
        .reset_index()
    )

    # Anteil berechnen
    totals = errs.groupby(["system", "model"]).size().reset_index(name="total")
    grouped = grouped.merge(totals, on=["system", "model"])
    grouped["share"] = (grouped["count"] / grouped["total"]).round(3)

    return grouped.sort_values(["system", "model", "count"], ascending=[True, True, False])


# ══════════════════════════════════════════════════════════════════
#  Analyse 3: Level-Effekt auf Ausfälle
# ══════════════════════════════════════════════════════════════════

def analyse_level_effect(df: pd.DataFrame) -> dict:
    """Gibt es einen Zusammenhang zwischen Sprachlevel und Ausfallrate?"""
    result = {}
    for (sys, mod), grp in df.groupby(["system", "model"]):
        if grp["error"].sum() == 0:
            continue
        key = f"{sys}_{mod}"
        levels = {}
        for level in ["A", "B", "C", "D"]:
            lgrp = grp[grp["level"] == level]
            if lgrp.empty:
                continue
            levels[level] = {
                "total": len(lgrp),
                "errors": int(lgrp["error"].sum()),
                "rate": round(lgrp["error"].mean(), 4),
            }
        # Delta A→C
        if "A" in levels and "C" in levels:
            delta = levels["C"]["rate"] - levels["A"]["rate"]
        else:
            delta = None
        result[key] = {"levels": levels, "delta_A_C": delta}
    return result


# ══════════════════════════════════════════════════════════════════
#  Konsolen-Report
# ══════════════════════════════════════════════════════════════════

def print_report(df: pd.DataFrame, patterns: pd.DataFrame,
                 agents: pd.DataFrame, level_effect: dict):
    errs = df[df["error"] == 1]
    total_graphrag = len(df)
    total_errors = len(errs)

    print(f"\n{'=' * 64}")
    print(f"  GRAPHRAG TOTALAUSFÄLLE – DETAILANALYSE")
    print(f"{'=' * 64}\n")

    # ── Übersicht ─────────────────────────────────────────────
    print(f"  graphRAG-Ergebnisse gesamt: {total_graphrag}")
    print(f"  davon Totalausfälle:        {RED}{total_errors}{RESET}")
    print(f"  Ausfallrate:                {RED}{total_errors/total_graphrag:.1%}{RESET}\n")

    for (sys, mod), grp in df.groupby(["system", "model"]):
        n = len(grp)
        e = int(grp["error"].sum())
        rate = e / n if n else 0
        color = GREEN if rate == 0 else YELLOW if rate < 0.10 else RED
        print(f"    {sys:20s} × {mod:6s}: {color}{rate:6.1%}{RESET}  ({e}/{n})")
    print()

    # ── Agent-Verantwortung ───────────────────────────────────
    if not agents.empty:
        print(f"  {BOLD}── Welcher Agent verursacht den Ausfall? ──{RESET}\n")
        for (sys, mod), grp in agents.groupby(["system", "model"]):
            print(f"    {sys} × {mod}:")
            for _, r in grp.iterrows():
                agent_str = r["failing_agent"] if r["failing_agent"] else "(nicht identifiziert)"
                print(f"      {r['failure_type']:20s} → {agent_str:25s}  "
                      f"{int(r['count']):3d}× ({r['share']:.0%})  "
                      f"Ø {r['avg_duration_s']:.0f}s  "
                      f"({int(r['questions_affected'])} Fragen)")
            print()

    # ── Level-Effekt ──────────────────────────────────────────
    print(f"  {BOLD}── Ausfallrate nach Sprachlevel ──{RESET}\n")
    for key, data in level_effect.items():
        print(f"    {key}:")
        for level, stats in data["levels"].items():
            rate = stats["rate"]
            color = GREEN if rate == 0 else YELLOW if rate < 0.10 else RED
            bar = "█" * int(rate * 30)
            print(f"      Level {level}: {color}{rate:5.1%}{RESET}  "
                  f"({stats['errors']}/{stats['total']})  {DIM}{bar}{RESET}")
        if data["delta_A_C"] is not None:
            d = data["delta_A_C"]
            sign = "+" if d >= 0 else ""
            print(f"      Δ(A→C): {sign}{d:.1%}")
        print()

    # ── Ausfallmuster ─────────────────────────────────────────
    if not patterns.empty:
        print(f"  {BOLD}── Ausfallmuster (deterministisch vs. sporadisch) ──{RESET}\n")
        for (sys, mod), grp in patterns.groupby(["system", "model"]):
            det = len(grp[grp["pattern"] == "deterministisch"])
            freq = len(grp[grp["pattern"] == "häufig"])
            spor = len(grp[grp["pattern"] == "sporadisch"])
            rare = len(grp[grp["pattern"] == "selten"])
            print(f"    {sys} × {mod}:  "
                  f"{RED}deterministisch={det}{RESET}  "
                  f"{YELLOW}häufig={freq}{RESET}  "
                  f"sporadisch={spor}  selten={rare}")
        print()

        # Top deterministische Ausfälle
        det = patterns[patterns["pattern"] == "deterministisch"]
        if not det.empty:
            print(f"  {BOLD}── Deterministisch (alle Varianten × alle Runs = Ausfall) ──{RESET}\n")
            for _, r in det.head(15).iterrows():
                print(f"    {r['system']:20s} × {r['model']:6s}  "
                      f"{r['question_id']:10s} (Lvl {r['level']})  "
                      f"{RED}{int(r['fail_count'])}/{int(r['total_attempts'])}{RESET}  "
                      f"{r['dominant_type']} → {r['dominant_agent']}  "
                      f"Ø {r['avg_duration_s']:.0f}s")
            if len(det) > 15:
                print(f"    ... und {len(det) - 15} weitere")
            print()

        # Sporadische (interessant: warum nur manchmal?)
        spor = patterns[patterns["pattern"].isin(["sporadisch", "häufig"])]
        if not spor.empty:
            print(f"  {BOLD}── Häufig/Sporadisch (nicht alle Versuche) ──{RESET}\n")
            for _, r in spor.head(15).iterrows():
                print(f"    {r['system']:20s} × {r['model']:6s}  "
                      f"{r['question_id']:10s} (Lvl {r['level']})  "
                      f"{YELLOW}{int(r['fail_count'])}/{int(r['total_attempts'])}{RESET}  "
                      f"Varianten: [{r['fail_variants']}]  "
                      f"{r['dominant_type']} → {r['dominant_agent']}")
            if len(spor) > 15:
                print(f"    ... und {len(spor) - 15} weitere")
            print()

    # ── Zusammenfassung ───────────────────────────────────────
    print(f"  {BOLD}── Zusammenfassung ──{RESET}\n")

    if total_errors == 0:
        print(f"    {GREEN}✓ Keine graphRAG-Totalausfälle.{RESET}")
        return

    # macro vs micro
    macro_errs = len(errs[errs["system"] == "macro-graphRAG"])
    micro_errs = len(errs[errs["system"] == "micro-graphRAG"])
    print(f"    macro-graphRAG: {macro_errs} Ausfälle")
    print(f"    micro-graphRAG: {micro_errs} Ausfälle")

    if not patterns.empty:
        det_count = len(patterns[patterns["pattern"] == "deterministisch"])
        spor_count = len(patterns[patterns["pattern"].isin(["sporadisch", "häufig", "selten"])])
        print(f"\n    Deterministische Ausfälle (immer): {det_count} Frage×Modell-Kombinationen")
        print(f"    Sporadische Ausfälle (manchmal):   {spor_count} Frage×Modell-Kombinationen")

        if det_count > 0:
            print(f"\n    {YELLOW}→ Deterministische Ausfälle deuten auf systematische Probleme hin")
            print(f"      (Frage zu komplex, Agent-Loop, Kontextlänge).{RESET}")
        if spor_count > 0:
            print(f"    {DIM}→ Sporadische Ausfälle deuten auf API-Instabilität oder")
            print(f"      Race Conditions hin.{RESET}")


# ══════════════════════════════════════════════════════════════════
#  Main
# ══════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="GraphRAG Totalausfälle – Detailanalyse")
    parser.add_argument("--scope", default="runs", choices=["runs", "test"],
                        help="Datenquelle (default: runs)")
    args = parser.parse_args()

    print(f"  Lade graphRAG-Ergebnisse aus {RESULTS_BASE / args.scope} ...")
    records = load_graphrag_results(args.scope)

    if not records:
        print(f"  {RED}✗ Keine graphRAG-Ergebnisse gefunden.{RESET}")
        sys.exit(1)

    df = pd.DataFrame(records)
    print(f"  {len(df)} graphRAG-Ergebnisse geladen "
          f"({df['system'].value_counts().to_dict()})")

    out_dir = RESULTS_BASE / "analysis" / "05_data_quality"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Analysen
    patterns = analyse_patterns(df)
    agents = analyse_agents(df)
    level_effect = analyse_level_effect(df)

    # CSVs speichern
    errs = df[df["error"] == 1]
    failure_cols = [
        "run_id", "system", "model", "question_id", "level", "questions_file", "run_nr",
        "failure_type", "failing_agent", "total_duration_s",
        "total_tokens", "loops", "error_message",
    ]
    errs[failure_cols].to_csv(out_dir / "graphrag_failures.csv", index=False)

    if not patterns.empty:
        patterns.to_csv(out_dir / "graphrag_failure_patterns.csv", index=False)

    if not agents.empty:
        agents.to_csv(out_dir / "graphrag_failure_agents.csv", index=False)

    # JSON-Überblick
    overview = {
        "total_graphrag_results": len(df),
        "total_errors": len(errs),
        "error_rate": round(len(errs) / len(df), 4) if len(df) else 0,
        "by_system_model": {},
        "level_effect": level_effect,
        "pattern_counts": patterns["pattern"].value_counts().to_dict() if not patterns.empty else {},
    }
    for (sys, mod), grp in df.groupby(["system", "model"]):
        overview["by_system_model"][f"{sys}_{mod}"] = {
            "total": len(grp),
            "errors": int(grp["error"].sum()),
            "rate": round(grp["error"].mean(), 4),
        }

    with open(out_dir / "graphrag_failure_overview.json", "w") as f:
        json.dump(overview, f, indent=2, ensure_ascii=False, default=str)

    # Report
    print_report(df, patterns, agents, level_effect)

    print(f"\n  Output → {out_dir}/")
    print(f"    graphrag_failures.csv, graphrag_failure_patterns.csv,")
    print(f"    graphrag_failure_agents.csv, graphrag_failure_overview.json")


if __name__ == "__main__":
    main()
