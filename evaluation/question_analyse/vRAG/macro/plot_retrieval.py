"""
plot_retrieval.py – Visualisierung der vRAG Retrieval-Ergebnisse
================================================================
Erzeugt eine Übersichtsgrafik mit:
  - Similarity pro Frage (nach Level gruppiert)
  - Rang-Verteilung (Histogramm)
  - Hit-Rate Kurve (kumulativ)

Verwendung:
    python plot_retrieval.py [questions_1_results.json]
"""

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np

OUTPUT_DIR = Path(__file__).parent


def load_results(path: Path) -> list[dict]:
    data = json.loads(path.read_text())
    return [r for r in data if "error" not in r and r.get("rank") is not None]


def plot(results: list[dict], title: str, output_path: Path):
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle(f"vRAG Retrieval – {title}", fontsize=14, fontweight="bold")

    # Farben nach Level
    level_colors = {"A": "#2196F3", "B": "#FF9800", "C": "#E91E63"}
    colors = [level_colors.get(r.get("level", "A"), "#999") for r in results]
    ids = [r["id"] for r in results]
    sims = [r["cosine_similarity"] for r in results]
    ranks = [r["rank"] for r in results]

    # ── 1. Similarity pro Frage (Bar) ──
    ax1 = axes[0, 0]
    x = np.arange(len(results))
    bars = ax1.bar(x, sims, color=colors, edgecolor="white", linewidth=0.5)
    ax1.set_ylabel("Cosine Similarity")
    ax1.set_title("Similarity pro Frage")
    ax1.set_xticks(x)
    ax1.set_xticklabels(ids, rotation=90, fontsize=6)
    ax1.axhline(y=np.mean(sims), color="red", linestyle="--", linewidth=1, label=f"Ø {np.mean(sims):.4f}")
    ax1.set_ylim(0.6, 0.9)
    ax1.legend(fontsize=8)
    ax1.grid(axis="y", alpha=0.3)

    # ── 2. Rang pro Frage (Bar) ──
    ax2 = axes[0, 1]
    bars2 = ax2.bar(x, ranks, color=colors, edgecolor="white", linewidth=0.5)
    ax2.set_ylabel("Rang")
    ax2.set_title("Rang des Ziel-Chunks")
    ax2.set_xticks(x)
    ax2.set_xticklabels(ids, rotation=90, fontsize=6)
    ax2.axhline(y=np.mean(ranks), color="red", linestyle="--", linewidth=1, label=f"Ø {np.mean(ranks):.1f}")
    ax2.legend(fontsize=8)
    ax2.grid(axis="y", alpha=0.3)

    # ── 3. Similarity-Verteilung (Histogram) ──
    ax3 = axes[1, 0]
    for level, color in level_colors.items():
        level_sims = [r["cosine_similarity"] for r in results if r.get("level") == level]
        if level_sims:
            ax3.hist(level_sims, bins=10, alpha=0.6, color=color, label=f"Level {level} (n={len(level_sims)})", edgecolor="white")
    ax3.set_xlabel("Cosine Similarity")
    ax3.set_ylabel("Anzahl Fragen")
    ax3.set_title("Similarity-Verteilung nach Level")
    ax3.legend(fontsize=8)
    ax3.grid(axis="y", alpha=0.3)

    # ── 4. Hit-Rate Kurve (kumulativ) ──
    ax4 = axes[1, 1]
    sorted_ranks = sorted(ranks)
    n = len(sorted_ranks)
    ks = list(range(1, max(sorted_ranks) + 1))
    hit_rates = [sum(1 for r in sorted_ranks if r <= k) / n for k in ks]

    ax4.plot(ks, hit_rates, color="#2196F3", linewidth=2)
    ax4.fill_between(ks, hit_rates, alpha=0.1, color="#2196F3")

    # Markierungen bei K=1, 3, 5, 10
    for k in [1, 3, 5, 10]:
        if k <= max(sorted_ranks):
            hr = sum(1 for r in sorted_ranks if r <= k) / n
            ax4.plot(k, hr, "o", color="#E91E63", markersize=8)
            ax4.annotate(f"@{k}: {hr:.0%}", (k, hr), textcoords="offset points",
                         xytext=(10, -5), fontsize=8, color="#E91E63")

    ax4.set_xlabel("Top-K")
    ax4.set_ylabel("Hit-Rate")
    ax4.set_title("Kumulative Hit-Rate")
    ax4.set_xlim(0.5, max(10, max(sorted_ranks) + 1))
    ax4.set_ylim(0, 1.05)
    ax4.yaxis.set_major_formatter(ticker.PercentFormatter(1.0))
    ax4.grid(alpha=0.3)

    # Legende für Levels
    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor=c, label=f"Level {l}") for l, c in level_colors.items()]
    fig.legend(handles=legend_elements, loc="lower center", ncol=3, fontsize=9,
               bbox_to_anchor=(0.5, 0.01))

    plt.tight_layout(rect=[0, 0.04, 1, 0.96])
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    print(f"Grafik gespeichert: {output_path}")
    plt.show()


def main():
    if len(sys.argv) > 1:
        results_file = Path(sys.argv[1])
        if not results_file.is_absolute():
            results_file = OUTPUT_DIR / results_file
    else:
        results_file = OUTPUT_DIR / "questions_1_results.json"

    if not results_file.exists():
        print(f"FEHLER: {results_file} nicht gefunden")
        sys.exit(1)

    results = load_results(results_file)
    title = results_file.stem.replace("_results", "")
    output_path = OUTPUT_DIR / f"{title}_plot.png"

    print(f"Lade {len(results)} Ergebnisse aus {results_file.name}")
    plot(results, title, output_path)


if __name__ == "__main__":
    main()
