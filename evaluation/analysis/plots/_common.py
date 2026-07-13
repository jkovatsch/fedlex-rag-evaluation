"""Shared constants, helpers and style setup for all plot modules."""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

# ── Paths ─────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent.parent.parent
ANALYSIS_DIR = ROOT / "evaluation" / "results" / "analysis"

# ── Canonical orders & labels ─────────────────────────────────────
SYSTEM_ORDER = ["micro-vRAG", "micro-graphRAG", "macro-vRAG", "macro-graphRAG"]
SYSTEM_LABELS = {
    "micro-vRAG": "μ-vRAG",
    "micro-graphRAG": "μ-graphRAG",
    "macro-vRAG": "M-vRAG",
    "macro-graphRAG": "M-graphRAG",
}
SYSTEM_COLORS = {
    "micro-vRAG": "#2196F3",
    "micro-graphRAG": "#4CAF50",
    "macro-vRAG": "#FF9800",
    "macro-graphRAG": "#E91E63",
}
LEVEL_LABELS = {"A": "A (einfach)", "B": "B (mittel)", "C": "C (schwer)", "D": "D (cross-law)"}
VARIANT_LABELS = {
    "questions_1.json": "q1 (formal)",
    "questions_2.json": "q2 (standard)",
    "questions_3.json": "q3 (umgangspr.)",
    "questions_4.json": "q4 (Tippfehler)",
}


# ── Style ─────────────────────────────────────────────────────────
def setup_style():
    sns.set_theme(style="whitegrid", font_scale=1.1)
    plt.rcParams.update({
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "font.family": "sans-serif",
        "axes.titlesize": 13,
        "axes.labelsize": 11,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "legend.fontsize": 9,
        "figure.titlesize": 14,
    })


# ── Data loaders ──────────────────────────────────────────────────
def load_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))

def sys_label(name: str) -> str:
    return SYSTEM_LABELS.get(name, name)

def sys_color(name: str) -> str:
    return SYSTEM_COLORS.get(name, "#999999")


# ── Save helper ───────────────────────────────────────────────────
def save(fig: plt.Figure, out_dir: Path, name: str):
    for ext in ("pdf", "png"):
        path = out_dir / f"{name}.{ext}"
        fig.savefig(path)
    plt.close(fig)
    print(f"  ✓ {name} (.pdf + .png)")
