"""
F10 – Chunk Score Distribution (alle ~222k Chunks)
===================================================
Zeigt für eine beispielhafte Cross-Law-Frage (M-vRAG) die Cosine-Similarity
aller 222'783 Chunks aus der Vektordatenbank, geordnet nach Rang.

X-Achse: Rang (1 = ähnlichster Chunk)
Y-Achse: Cosine Similarity (1 - distance)

Zusätzlich: Top-K-Schwelle und Markierung der tatsächlich relevanten Chunks.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from _common import ROOT, save, setup_style

# ── Config ────────────────────────────────────────────────────────
CHROMA_DIR = ROOT / "macro-vRAG-fedlex" / "data" / "vector_db"
COLLECTION_NAME = "fedlex"
EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMS = 768

# Beispiel-Frage: Cross-Law D3 (6 Normen, 4 Erlasse)
EXAMPLE_QUESTION = (
    "Haben Herr Müller und Frau Meier das Recht auf einen solchen "
    "Zusammenschluss, haben sie einen gesetzlichen Anspruch auf die "
    "intelligenten Messsysteme und in welcher exakten Frist muss der "
    "Netzbetreiber diese zwingend installieren?"
)
EXAMPLE_ID = "D3"

# Erwartete Normen (aus Ground-Truth): 6 Normen aus 4 Erlassen
# eid kann Prefix sein (z.B. art_8_a_decies → art_8_a_decies/para_6)
EXPECTED_NORMS = [
    {"sr": "730.0", "eid": "art_17"},
    {"sr": "730.01", "eid": "art_15"},
    {"sr": "734.7", "eid": "art_17_a_bis"},
    {"sr": "734.71", "eid": "art_8_a_decies"},  # /para_1..6
    {"sr": "734.71", "eid": "art_31e"},          # kein Unterstrich
]

TOP_K = 5  # Retrieval-Schwelle

# Cache-Datei für Distances (Embedding-Call ist teuer)
CACHE_FILE = ROOT / "evaluation" / "results" / "analysis" / "f10_distances_D3.json"


def _embed_query(query: str) -> list[float]:
    """Embed query via Gemini API."""
    from google import genai
    api_key = os.environ.get("GOOGLE_API_KEY", "")
    if not api_key:
        for env_file in [ROOT / ".env", ROOT / "macro-vRAG-fedlex" / ".env"]:
            if env_file.exists():
                for line in env_file.read_text().splitlines():
                    if line.startswith("GOOGLE_API_KEY="):
                        api_key = line.split("=", 1)[1].strip()
                        break
            if api_key:
                break
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY nicht gefunden")

    client = genai.Client(api_key=api_key, http_options={"timeout": 120_000})
    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=[query],
        config={"output_dimensionality": EMBEDDING_DIMS},
    )
    return result.embeddings[0].values


def _query_all_chunks(query_embedding: list[float]) -> tuple[list[float], list[dict]]:
    """Query ChromaDB for ALL chunks, returning distances and metadatas.

    ChromaDB/SQLite has a variable limit, so we query in batches using
    offset-based pagination via get() + manual distance computation.
    """
    import chromadb
    chroma = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = chroma.get_collection(COLLECTION_NAME)
    n_total = collection.count()

    print(f"    Querying {n_total:,} chunks ...")

    # ChromaDB query() has a SQLite variable limit (~32k).
    # Strategy: get all embeddings via get() in batches, compute distances manually.
    BATCH = 20_000
    all_embeddings = []
    all_metadatas = []
    all_ids = []

    for offset in range(0, n_total, BATCH):
        limit = min(BATCH, n_total - offset)
        batch = collection.get(
            offset=offset,
            limit=limit,
            include=["embeddings", "metadatas"],
        )
        all_embeddings.extend(batch["embeddings"])
        all_metadatas.extend(batch["metadatas"])
        all_ids.extend(batch["ids"])
        print(f"      {min(offset + limit, n_total):,}/{n_total:,} geladen")

    # Compute cosine distances manually
    q = np.array(query_embedding, dtype=np.float32)
    q_norm = q / (np.linalg.norm(q) + 1e-10)

    emb_matrix = np.array(all_embeddings, dtype=np.float32)
    norms = np.linalg.norm(emb_matrix, axis=1, keepdims=True) + 1e-10
    emb_normed = emb_matrix / norms

    # cosine similarity, then distance = 1 - similarity
    cos_sim = emb_normed @ q_norm
    distances = 1.0 - cos_sim

    # Sort by distance
    sort_idx = np.argsort(distances)
    sorted_distances = distances[sort_idx].tolist()
    sorted_metadatas = [all_metadatas[i] for i in sort_idx]

    return sorted_distances, sorted_metadatas


def _load_or_compute() -> tuple[np.ndarray, list[dict]]:
    """Load cached distances or compute from scratch."""
    if CACHE_FILE.exists():
        print(f"    Cache geladen: {CACHE_FILE.name}")
        data = json.loads(CACHE_FILE.read_text())
        return np.array(data["distances"]), data["metadatas"]

    print(f"    Kein Cache – berechne Embedding + Query ...")
    embedding = _embed_query(EXAMPLE_QUESTION)
    distances, metadatas = _query_all_chunks(embedding)

    # Cache speichern
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    CACHE_FILE.write_text(json.dumps({
        "question": EXAMPLE_QUESTION,
        "question_id": EXAMPLE_ID,
        "distances": distances,
        "metadatas": metadatas,
    }, ensure_ascii=False))
    print(f"    Cache gespeichert: {CACHE_FILE.name}")

    return np.array(distances), metadatas


def fig_f10(data_dir: Path, out_dir: Path):
    """Score-Verteilung aller Chunks als Punkt-Pyramide.

    Jeder der ~222k Chunks wird als einzelner Punkt gezeichnet.
    Oben (hohe Similarity): wenige Punkte → schmal.
    Unten (niedrige Similarity): viele Punkte → breit.
    Relevante Ground-Truth-Chunks werden grün hervorgehoben.
    """
    from matplotlib.colors import LinearSegmentedColormap

    distances, metadatas = _load_or_compute()
    similarities = 1.0 - distances
    n = len(similarities)

    # Finde relevante Chunks (Ground-Truth-Normen)
    relevant_mask = np.zeros(n, dtype=bool)
    relevant_labels = {}  # index → label
    for i, meta in enumerate(metadatas):
        sr = meta.get("sr_number", meta.get("sr", ""))
        eid = meta.get("eid", "")
        for norm in EXPECTED_NORMS:
            # Prefix-Match: eid "art_8_a_decies" matcht "art_8_a_decies/para_6"
            if sr == norm["sr"] and (eid == norm["eid"] or eid.startswith(norm["eid"] + "/")):
                relevant_mask[i] = True
                relevant_labels[i] = f"SR {sr} {eid.replace('_', ' ')}"
                break

    n_relevant = int(relevant_mask.sum())
    print(f"    {n_relevant} relevante Chunks gefunden (von {len(EXPECTED_NORMS)} Normen)")
    for idx in sorted(relevant_labels):
        print(f"      Rang {idx+1}: {relevant_labels[idx]}  (sim={similarities[idx]:.4f})")

    # Chunks oberhalb des letzten GT-Chunks (= schlechtester Rang)
    last_gt_rank = max(relevant_labels.keys()) + 1  # 1-basiert
    print(f"    → {last_gt_rank - 1:,} Chunks mit höherer Similarity als der letzte GT-Chunk (Rang {last_gt_rank})")

    # Kumulative Zeichen/Tokens bis zum letzten GT-Chunk
    total_chars = sum(metadatas[i].get("text_chars", 0) for i in range(last_gt_rank))
    est_tokens = total_chars // 4  # grobe Schätzung: ~4 Zeichen pro Token
    print(f"    → {total_chars:,} Zeichen / ~{est_tokens:,} Tokens kumulativ (Rang 1–{last_gt_rank})")

    # Bestimme pro Norm den besten Chunk (höchste Similarity = niedrigster Index)
    best_per_norm = {}  # norm_key → best index
    for idx, label in sorted(relevant_labels.items()):
        # Norm-Key: SR + Basis-eid (ohne /para_*)
        meta = metadatas[idx]
        sr = meta.get("sr_number", meta.get("sr", ""))
        eid_base = meta.get("eid", "").split("/")[0]
        key = f"{sr}|{eid_base}"
        if key not in best_per_norm:
            best_per_norm[key] = idx  # erster = bester (sortiert nach Rang)

    # Top-K Schwelle
    threshold_sim = float(similarities[TOP_K - 1]) if TOP_K < n else 0.0

    # ── Binning für Punkt-Positionen ──────────────────────────────
    # Feine Bins: jeder Punkt bekommt eine y-Position (Bin-Mitte)
    # und eine x-Position (Index innerhalb des Bins, zentriert bei 0)
    N_BINS = 200
    sim_min, sim_max = float(similarities[-1]), float(similarities[0])
    bin_edges = np.linspace(sim_min, sim_max, N_BINS + 1)
    bin_centers = 0.5 * (bin_edges[:-1] + bin_edges[1:])

    # Zuordnung jedes Chunks zu einem Bin
    bin_idx = np.digitize(similarities, bin_edges) - 1
    bin_idx = np.clip(bin_idx, 0, N_BINS - 1)

    # x- und y-Positionen für alle Punkte berechnen
    x_pos = np.zeros(n, dtype=np.float32)
    y_pos = np.zeros(n, dtype=np.float32)

    rng = np.random.default_rng(42)
    bin_height = bin_edges[1] - bin_edges[0]

    for b in range(N_BINS):
        mask = bin_idx == b
        count = mask.sum()
        if count == 0:
            continue
        # y: zufällig innerhalb des Bins verteilt (statt alle auf einer Linie)
        y_pos[mask] = bin_centers[b] + rng.uniform(-bin_height * 0.45, bin_height * 0.45, count)
        # x: symmetrisch verteilen + kleiner Jitter
        x_pos[mask] = np.linspace(-count / 2, count / 2, count) + rng.uniform(-0.5, 0.5, count)

    # ── Farbverlauf ───────────────────────────────────────────────
    cmap = LinearSegmentedColormap.from_list(
        "sim_heat",
        ["#0D47A1", "#1565C0", "#1976D2", "#FFCC80", "#FF9800", "#E65100"],
    )
    # Farbe pro Punkt basierend auf Similarity
    norm_c = (y_pos - sim_min) / (sim_max - sim_min + 1e-10)
    colors = cmap(norm_c)

    # ── Plot ──────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(10, 13))

    # Alle normalen Chunks (Punkte)
    normal = ~relevant_mask
    ax.scatter(x_pos[normal], y_pos[normal],
               s=0.08, c=colors[normal], alpha=0.5,
               linewidths=0, rasterized=True)

    # ── Top-K Schwelle ────────────────────────────────────────────
    max_x = np.abs(x_pos).max()
    ax.axhline(threshold_sim, color="#E91E63", linestyle="--", linewidth=2.0,
               zorder=4)

    # Top-100 Schwelle
    TOP_100 = 100
    threshold_100 = float(similarities[TOP_100 - 1]) if TOP_100 < n else 0.0
    ax.axhline(threshold_100, color="#FF9800", linestyle="--", linewidth=1.5,
               zorder=4)

    # Top-K Bereich einfärben
    ax.fill_betweenx([threshold_sim, sim_max + 0.015],
                     -max_x * 1.1, max_x * 1.1,
                     color="#E91E63", alpha=0.05, zorder=0)
    ax.text(-max_x * 0.95, threshold_sim + (sim_max - threshold_sim) / 2,
            f"Top-{TOP_K}\nRetrieval",
            ha="left", va="center", fontsize=22, color="#E91E63",
            fontweight="bold", fontstyle="italic")
    ax.text(-max_x * 0.95, threshold_100 - 0.005,
            f"Top-{TOP_100}",
            ha="left", va="top", fontsize=20, color="#FF9800",
            fontweight="bold", fontstyle="italic")

    # ── Relevante Chunks (grün, keine Labels) ─────────────────────
    if n_relevant > 0:
        ax.scatter(x_pos[relevant_mask], y_pos[relevant_mask],
                   s=40, c="#4CAF50", zorder=6,
                   edgecolors="white", linewidths=0.8, marker="o")

    # ── Achsen ────────────────────────────────────────────────────
    ax.set_xlim(-max_x * 1.15, max_x * 1.15)
    ax.set_ylim(sim_min - 0.005, sim_max + 0.015)

    # Keine Titel/Legende/Achsenbeschriftung – wird in LaTeX ergänzt
    ax.set_xticklabels([])
    ax.tick_params(axis='x', length=0)
    ax.tick_params(axis='y', labelsize=20)

    fig.tight_layout()
    save(fig, out_dir, "f10_chunk_score_distribution")


if __name__ == "__main__":
    setup_style()
    data_dir = ROOT / "evaluation" / "results" / "analysis"
    out_dir = data_dir / "plots"
    out_dir.mkdir(parents=True, exist_ok=True)
    fig_f10(data_dir, out_dir)
