#!/usr/bin/env python3
"""
significance.py – Dimension 5: Statistische Signifikanz.
=========================================================

Paarweise Vergleiche zwischen Systemen:
  - Gepaarter t-Test (scipy.stats.ttest_rel)
  - Cohen's d (Effektstärke)
  - Bonferroni-Korrektur bei Mehrfachvergleichen

Usage:
  python evaluation/analysis/significance.py --scope test
  python evaluation/analysis/significance.py --scope runs
  python evaluation/analysis/significance.py --scope runs --metric recall
"""

import argparse
import json
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import numpy as np
from scipy import stats

from metrics import _resolve_paths, load_data


def cohens_d(x: np.ndarray, y: np.ndarray) -> float:
    """Berechnet Cohen's d (Effektstärke) für zwei Gruppen."""
    nx, ny = len(x), len(y)
    if nx < 2 or ny < 2:
        return 0.0
    var_x, var_y = x.var(ddof=1), y.var(ddof=1)
    s_pooled = np.sqrt(((nx - 1) * var_x + (ny - 1) * var_y) / (nx + ny - 2))
    if s_pooled == 0:
        return 0.0
    return float((x.mean() - y.mean()) / s_pooled)


def interpret_d(d: float) -> str:
    """Interpretiert Cohen's d."""
    d_abs = abs(d)
    if d_abs < 0.2:
        return "vernachlässigbar"
    elif d_abs < 0.5:
        return "klein"
    elif d_abs < 0.8:
        return "mittel"
    else:
        return "gross"


def pairwise_tests(df: pd.DataFrame, metric: str = "recall",
                   alpha: float = 0.05) -> pd.DataFrame:
    """Führt paarweise t-Tests zwischen allen Systemen durch."""
    df = df[df["error"] == 0].copy()
    rows = []

    for (exp, level, model), group in df.groupby(["experiment", "level", "model"]):
        systems = sorted(group["system"].unique())
        alpha_corr = alpha / 3 if level in {"A", "B", "C"} else alpha

        for sys_a, sys_b in combinations(systems, 2):
            # Gepaarte Daten: gleiche question_ids (Duplikate mitteln)
            a = group[group["system"] == sys_a].groupby("question_id")[metric].mean()
            b = group[group["system"] == sys_b].groupby("question_id")[metric].mean()
            common = a.index.intersection(b.index)

            if len(common) < 3:
                continue

            vals_a = a.loc[common].values.astype(float)
            vals_b = b.loc[common].values.astype(float)

            # Gepaarter t-Test
            t_stat, p_value = stats.ttest_rel(vals_a, vals_b)
            d = cohens_d(vals_a, vals_b)
            d_interp = interpret_d(d)

            significant = p_value < alpha_corr
            practical = abs(d) >= 0.2

            rows.append({
                "experiment": exp,
                "level": level,
                "model": model,
                "system_a": sys_a,
                "system_b": sys_b,
                "metric": metric,
                "mean_a": round(float(vals_a.mean()), 4),
                "mean_b": round(float(vals_b.mean()), 4),
                "delta": round(float(vals_a.mean() - vals_b.mean()), 4),
                "n_paired": len(common),
                "t_statistic": round(float(t_stat), 4),
                "p_value": round(float(p_value), 6),
                "alpha_corrected": round(alpha_corr, 6),
                "significant": significant,
                "cohens_d": round(d, 4),
                "effect_size": d_interp,
                "practical": practical,
                "verdict": "A > B" if significant and practical and d > 0
                          else "B > A" if significant and practical and d < 0
                          else "kein Unterschied",
            })

    abc = df[df["level"].isin(["A", "B", "C"])]
    for (exp, model), group in abc.groupby(["experiment", "model"]):
        systems = sorted(group["system"].unique())

        for sys_a, sys_b in combinations(systems, 2):
            a = group[group["system"] == sys_a].groupby("question_id")[metric].mean()
            b = group[group["system"] == sys_b].groupby("question_id")[metric].mean()
            common = a.index.intersection(b.index)

            if len(common) < 3:
                continue

            vals_a = a.loc[common].values.astype(float)
            vals_b = b.loc[common].values.astype(float)

            t_stat, p_value = stats.ttest_rel(vals_a, vals_b)
            d = cohens_d(vals_a, vals_b)
            d_interp = interpret_d(d)
            significant = p_value < alpha
            practical = abs(d) >= 0.2

            rows.append({
                "experiment": exp,
                "level": "A--C",
                "model": model,
                "system_a": sys_a,
                "system_b": sys_b,
                "metric": metric,
                "mean_a": round(float(vals_a.mean()), 4),
                "mean_b": round(float(vals_b.mean()), 4),
                "delta": round(float(vals_a.mean() - vals_b.mean()), 4),
                "n_paired": len(common),
                "t_statistic": round(float(t_stat), 4),
                "p_value": round(float(p_value), 6),
                "alpha_corrected": round(alpha, 6),
                "significant": significant,
                "cohens_d": round(d, 4),
                "effect_size": d_interp,
                "practical": practical,
                "verdict": "A > B" if significant and practical and d > 0
                          else "B > A" if significant and practical and d < 0
                          else "kein Unterschied",
            })

    return pd.DataFrame(rows)


def print_significance(results: pd.DataFrame):
    """Gibt Signifikanz-Ergebnisse formatiert aus."""
    if results.empty:
        print("  ⚠ Nicht genug Daten für Signifikanztests (min. 2 Systeme, 3 Fragen)")
        return

    print(f"\n  ── Signifikanztests ({results['metric'].iloc[0]}) ──")
    for _, r in results.iterrows():
        sig_marker = "***" if r["significant"] else "n.s."
        print(f"  {r['experiment']:5s} {r['level']:4s} {r['model']:5s} | "
              f"{r['system_a']:20s} vs {r['system_b']:20s} | "
              f"{r['mean_a']:.2f} vs {r['mean_b']:.2f} (Δ={r['delta']:+.2f}) | "
              f"p={r['p_value']:.4f} {sig_marker} | "
              f"d={r['cohens_d']:+.2f} [{r['effect_size']}] | "
              f"{r['verdict']}")


# ══════════════════════════════════════════════════════════════════
#  Formulierungsvarianten-Tests (innerhalb eines Systems: q1 vs q4)
# ══════════════════════════════════════════════════════════════════

def formulation_tests(df: pd.DataFrame, metric: str = "recall",
                      alpha: float = 0.05) -> pd.DataFrame:
    """Gepaarter t-Test innerhalb eines Systems: q1 (formal) vs q4 (Tippfehler)."""
    df = df[df["error"] == 0].copy()
    rows = []

    for (exp, sys_name, model), group in df.groupby(["experiment", "system", "model"]):
        variants = sorted(group["questions_file"].unique())
        eng_variants = [v for v in variants
                        if v.startswith("questions_") and v != "questions.json"]
        if len(eng_variants) < 2:
            continue

        n_comparisons = len(list(combinations(eng_variants, 2)))
        alpha_corr = alpha / n_comparisons if n_comparisons > 0 else alpha

        for va, vb in combinations(eng_variants, 2):
            a = group[group["questions_file"] == va].groupby("question_id")[metric].mean()
            b = group[group["questions_file"] == vb].groupby("question_id")[metric].mean()
            common = a.index.intersection(b.index)

            if len(common) < 3:
                continue

            vals_a = a.loc[common].values.astype(float)
            vals_b = b.loc[common].values.astype(float)

            t_stat, p_value = stats.ttest_rel(vals_a, vals_b)
            d = cohens_d(vals_a, vals_b)
            d_interp = interpret_d(d)
            significant = p_value < alpha_corr
            practical = abs(d) >= 0.2

            rows.append({
                "experiment": exp,
                "level": "all",
                "system_a": f"{sys_name} [{va}]",
                "system_b": f"{sys_name} [{vb}]",
                "metric": f"{metric}_formulation",
                "mean_a": round(float(vals_a.mean()), 4),
                "mean_b": round(float(vals_b.mean()), 4),
                "delta": round(float(vals_a.mean() - vals_b.mean()), 4),
                "n_paired": len(common),
                "t_statistic": round(float(t_stat), 4),
                "p_value": round(float(p_value), 6),
                "alpha_corrected": round(alpha_corr, 6),
                "significant": significant,
                "cohens_d": round(d, 4),
                "effect_size": d_interp,
                "practical": practical,
                "verdict": "A > B" if significant and practical and d > 0
                          else "B > A" if significant and practical and d < 0
                          else "kein Unterschied",
            })

    return pd.DataFrame(rows)


def print_formulation_significance(results: pd.DataFrame):
    """Gibt Formulierungs-Signifikanztests aus."""
    if results.empty:
        return

    print(f"\n  ── Formulierungsvarianten ({results['metric'].iloc[0]}) ──")
    for _, r in results.iterrows():
        sig_marker = "***" if r["significant"] else "n.s."
        print(f"  {r['experiment']:5s} | "
              f"{r['system_a']:40s} vs {r['system_b']:40s} | "
              f"{r['mean_a']:.2f} vs {r['mean_b']:.2f} (Δ={r['delta']:+.2f}) | "
              f"p={r['p_value']:.4f} {sig_marker} | "
              f"d={r['cohens_d']:+.2f} [{r['effect_size']}]")


def run_significance(scope: str = "test", metric: str = "recall",
                     alpha: float = 0.05):
    """Führt alle Signifikanztests durch und speichert Ergebnisse."""
    _, _, analysis_dir = _resolve_paths(scope)
    out_dir = analysis_dir / "04_reproducibility"
    out_dir.mkdir(parents=True, exist_ok=True)

    df = load_data(scope=scope)

    if df["system"].nunique() < 2:
        print("  ⚠ Nur ein System vorhanden – Signifikanztests brauchen min. 2")
        return

    # Tests für primäre Metrik
    results = pairwise_tests(df, metric=metric, alpha=alpha)
    print_significance(results)

    # Auch für sekundäre Metriken
    all_results = [results]
    for secondary in ["hit", "precision_law", "precision_art"]:
        if secondary != metric and secondary in df.columns:
            sec = pairwise_tests(df, metric=secondary, alpha=alpha)
            if not sec.empty:
                all_results.append(sec)
                print_significance(sec)

    # Formulierungsvarianten-Tests (innerhalb eines Systems: q1 vs q4)
    formulation_results = formulation_tests(df, metric=metric, alpha=alpha)
    if not formulation_results.empty:
        all_results.append(formulation_results)
        print_formulation_significance(formulation_results)

    combined = pd.concat(all_results, ignore_index=True) if all_results else pd.DataFrame()

    if not combined.empty:
        path = out_dir / "significance_tests.csv"
        combined.to_csv(path, index=False)
        print(f"\n  → {path}")

        # JSON für detaillierte Nutzung
        json_path = out_dir / "significance_tests.json"
        json_path.write_text(json.dumps(
            combined.to_dict(orient="records"), indent=2, ensure_ascii=False, default=str
        ))

    return combined


def main():
    parser = argparse.ArgumentParser(description="Statistische Signifikanztests (D5)")
    parser.add_argument("--scope", default="runs", choices=["test", "runs"])
    parser.add_argument("--metric", default="recall",
                        help="Primärmetrik für Tests (default: recall)")
    parser.add_argument("--alpha", type=float, default=0.05)
    args = parser.parse_args()
    run_significance(scope=args.scope, metric=args.metric, alpha=args.alpha)


if __name__ == "__main__":
    main()
