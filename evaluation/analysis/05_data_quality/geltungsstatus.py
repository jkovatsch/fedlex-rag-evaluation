#!/usr/bin/env python3
"""
geltungsstatus.py – Analyse des Geltungsstatus der zitierten Quellen.
======================================================================

Prüft aus den JSON-Rohdaten, ob die zurückgegebenen Quellen aktuell
in Kraft sind. Ein aufgehobener Artikel als Treffer ist juristisch wertlos.

Für Systeme OHNE in_force-Feld (micro-vRAG, micro-graphRAG, macro-vRAG)
wird der Geltungsstatus via SPARQL von fedlex.data.admin.ch nachgeschlagen.

Usage:
  python evaluation/analysis/geltungsstatus.py --scope runs
  python evaluation/analysis/geltungsstatus.py --scope test
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import requests

from metrics import RESULTS_BASE, _resolve_paths

# ── SPARQL-Lookup für Geltungsstatus ────────────────────────────
SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
_sr_status_cache: dict[str, str] = {}    # SR → "In Kraft" | "Nicht mehr in Kraft" | ""


def _sparql_in_force_status(sr: str) -> str:
    """Fragt den Geltungsstatus eines Gesetzes via SPARQL ab (gecacht)."""
    if not sr:
        return ""
    if sr in _sr_status_cache:
        return _sr_status_cache[sr]

    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>
    SELECT ?label WHERE {{
      ?act jolux:historicalLegalId "{sr}" ;
           jolux:inForceStatus/skos:prefLabel ?label .
      FILTER(LANG(?label) = "de")
    }} LIMIT 1
    """
    try:
        headers = {"Accept": "application/sparql-results+json"}
        r = requests.post(SPARQL_ENDPOINT, data={"query": query},
                          headers=headers, timeout=15)
        r.raise_for_status()
        bindings = r.json().get("results", {}).get("bindings", [])
        status = bindings[0]["label"]["value"] if bindings else ""
    except Exception:
        status = ""

    _sr_status_cache[sr] = status
    return status


def _classify(raw: str) -> str:
    """Normalisiert in_force-Werte auf 'in_kraft' / 'nicht_in_kraft' / 'unknown'."""
    low = raw.strip().lower()
    if low in ("in kraft",):
        return "in_kraft"
    if low in ("nicht mehr in kraft", "aufgehoben"):
        return "nicht_in_kraft"
    return "unknown"


def _resolve_source_status(source: dict) -> str:
    """Bestimmt den Geltungsstatus einer Quelle (Feld oder SPARQL)."""
    # 1. Feld vorhanden? (macro-graphRAG)
    raw = source.get("in_force", "")
    if raw:
        return _classify(raw)
    # 2. SR-basierter SPARQL-Lookup
    sr = source.get("sr", "")
    if sr:
        return _classify(_sparql_in_force_status(sr))
    return "unknown"


def analyze_in_force(scope: str = "runs") -> pd.DataFrame:
    """Analysiert den Geltungsstatus aller Quellen aus JSON-Rohdaten."""
    results_dir = RESULTS_BASE / scope
    _, _, analysis_dir = _resolve_paths(scope)
    out_dir = analysis_dir / "05_data_quality"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Alle einzigartigen SRs sammeln für Batch-Lookup
    all_srs: set[str] = set()
    json_data: list[tuple[Path, dict]] = []
    for jf in sorted(results_dir.rglob("*.json")):
        if jf.name in ("meta.json", "metrics_summary.json"):
            continue
        try:
            data = json.loads(jf.read_text())
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        sources = data.get("sources", [])
        if not sources:
            continue
        json_data.append((jf, data))
        for s in sources:
            sr = s.get("sr", "")
            if sr and not s.get("in_force"):
                all_srs.add(sr)

    # Batch SPARQL-Lookup
    if all_srs:
        print(f"  SPARQL-Lookup für {len(all_srs)} SR-Nummern …", end=" ", flush=True)
        for sr in sorted(all_srs):
            _sparql_in_force_status(sr)
        n_resolved = sum(1 for v in _sr_status_cache.values() if v)
        print(f"{n_resolved}/{len(all_srs)} aufgelöst")

    records = []
    for jf, data in json_data:
        sources = data.get("sources", [])
        n_total = len(sources)

        statuses = [_resolve_source_status(s) for s in sources]
        n_in_force = statuses.count("in_kraft")
        n_nicht = statuses.count("nicht_in_kraft")
        n_unknown = statuses.count("unknown")

        records.append({
            "question_id": data.get("question_id"),
            "system": data.get("system"),
            "model": data.get("model"),
            "experiment": data.get("experiment"),
            "level": data.get("level"),
            "n_sources": n_total,
            "n_in_force": n_in_force,
            "n_aufgehoben": n_nicht,
            "n_unknown": n_unknown,
            "in_force_rate": round(n_in_force / n_total, 4) if n_total else 0,
            "aufgehoben_rate": round(n_nicht / n_total, 4) if n_total else 0,
        })

    if not records:
        print("  ⚠ Keine Quellen gefunden")
        return pd.DataFrame()

    detail = pd.DataFrame(records)
    detail_path = out_dir / "geltungsstatus_detail.csv"
    detail.to_csv(detail_path, index=False)
    print(f"  ✔ Detail: {detail_path}  ({len(detail)} Fragen)")

    # Aggregiert pro System
    agg_rows = []
    for system, group in detail.groupby("system"):
        total_src = int(group["n_sources"].sum())
        total_if = int(group["n_in_force"].sum())
        total_auf = int(group["n_aufgehoben"].sum())
        total_unk = int(group["n_unknown"].sum())
        has_data = total_unk < total_src
        agg_rows.append({
            "system": system,
            "n_questions": len(group),
            "total_sources": total_src,
            "total_in_force": total_if,
            "total_aufgehoben": total_auf,
            "total_unknown": total_unk,
            "in_force_rate": round(group["in_force_rate"].mean(), 4),
            "has_data": has_data,
        })

    agg = pd.DataFrame(agg_rows)
    agg_path = out_dir / "geltungsstatus_summary.csv"
    agg.to_csv(agg_path, index=False)

    print(f"\n  ── Geltungsstatus ──")
    for _, r in agg.iterrows():
        if r["has_data"]:
            print(f"  {r['system']:20s} | "
                  f"in Kraft: {r['total_in_force']}/{r['total_sources']} ({r['in_force_rate']:.0%}) | "
                  f"aufgehoben: {r['total_aufgehoben']} | "
                  f"unbekannt: {r['total_unknown']}")
        else:
            print(f"  {r['system']:20s} | Geltungsstatus nicht verfügbar")
    print(f"  → {agg_path}")

    return detail


def main():
    parser = argparse.ArgumentParser(description="Geltungsstatus-Analyse")
    parser.add_argument("--scope", default="runs", choices=["test", "runs"])
    args = parser.parse_args()
    analyze_in_force(scope=args.scope)


if __name__ == "__main__":
    main()
