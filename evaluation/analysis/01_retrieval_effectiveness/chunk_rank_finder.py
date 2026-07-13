#!/usr/bin/env python3
"""
chunk_rank_finder.py – Wo liegen die Ground-Truth-Chunks im Embedding-Raum?
=============================================================================

Für jede Cross-Law-Frage (Level D) wird die Embedding-Suche mit einem
sehr grossen Top-K (Standard: 10 000) wiederholt. Dann wird geprüft,
auf welchem Rang die erwarteten Ground-Truth-Chunks landen.

So lässt sich das «Embedding-Ceiling» des Vektor-RAG exakt quantifizieren:
  - Liegt der Chunk in den Top-100?  → Er könnte gefunden werden.
  - Liegt er auf Rang 500+?          → Keine Chance im aktuellen Pipeline-Setup.

Usage:
  python evaluation/analysis/Recall/chunk_rank_finder.py
  python evaluation/analysis/Recall/chunk_rank_finder.py --question D1
  python evaluation/analysis/Recall/chunk_rank_finder.py --top-k 50000
"""

import argparse
import json
import os
import sys
from pathlib import Path

import chromadb
from google import genai
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

# --- Projekt-Pfade ---
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
VRAG_DIR = PROJECT_ROOT / "macro-vRAG-fedlex"
CHROMA_DIR = VRAG_DIR / "data" / "vector_db"
COLLECTION_NAME = "fedlex"
QUESTIONS_FILE = PROJECT_ROOT / "evaluation" / "question" / "cross_law" / "questions.json"

# Embedding-Konfiguration (identisch mit Pipeline)
sys.path.insert(0, str(PROJECT_ROOT))
from config import EMBEDDING_MODEL

EMBEDDING_DIMS = 768

console = Console()


def _get_client() -> genai.Client:
    """Gemini-Client initialisieren."""
    api_key = os.environ.get("GOOGLE_API_KEY", "")
    if not api_key:
        for env_file in [PROJECT_ROOT / ".env", VRAG_DIR / ".env"]:
            if env_file.exists():
                for line in env_file.read_text().splitlines():
                    if line.startswith("GOOGLE_API_KEY="):
                        api_key = line.split("=", 1)[1].strip()
                        break
            if api_key:
                break
    if not api_key:
        console.print("[red]FEHLER: GOOGLE_API_KEY nicht gefunden[/red]")
        sys.exit(1)
    return genai.Client(api_key=api_key, http_options={"timeout": 120_000})


def _embed_query(client: genai.Client, query: str) -> list[float]:
    """Query embedden (identisch mit Pipeline)."""
    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=[query],
        config={"output_dimensionality": EMBEDDING_DIMS},
    )
    return result.embeddings[0].values


def _load_questions() -> list[dict]:
    """Cross-Law-Fragen laden."""
    with open(QUESTIONS_FILE) as f:
        data = json.load(f)
    return data["fragen"]


def _rank_color(rank: int | None, top_k_pipeline: int = 100) -> str:
    if rank is None:
        return "bold red"
    if rank <= top_k_pipeline:
        return "bold green"
    elif rank <= 500:
        return "yellow"
    elif rank <= 2000:
        return "red"
    else:
        return "bold red"


def find_chunk_ranks(
    question: dict,
    collection,
    client: genai.Client,
    top_k: int = 10_000,
) -> list[dict]:
    """
    Für eine Frage: Alle Ground-Truth-Chunks im Embedding-Raum suchen
    und ihren Rang zurückgeben.
    """
    query = question["frage"]
    gt_norms = question["ground_truth_normen"]

    # Embedding-Suche mit grossem Top-K
    query_embedding = _embed_query(client, query)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["metadatas", "distances"],
    )

    # Ergebnis-Index aufbauen: (sr_number, eid) → (rank, distance)
    # Speichere sowohl exakte als auch Prefix-Matches (art_6 matcht art_6/para_1)
    chunk_index: dict[tuple[str, str], tuple[int, float]] = {}
    for i in range(len(results["ids"][0])):
        meta = results["metadatas"][0][i]
        dist = results["distances"][0][i]
        sr = meta.get("sr_number", "")
        eid = meta.get("eid", "")
        key = (sr, eid)
        if key not in chunk_index:
            chunk_index[key] = (i + 1, dist)  # 1-basiert

    def _find_best_match(sr: str, eid: str) -> tuple[int | None, float | None, str | None]:
        """Sucht exakt oder per Prefix (art_6 → art_6/para_1)."""
        # Exakter Match
        if (sr, eid) in chunk_index:
            rank, dist = chunk_index[(sr, eid)]
            return rank, dist, eid
        # Prefix-Match: art_6 matcht art_6/para_1, art_6/para_4, ...
        best_rank, best_dist, best_eid = None, None, None
        for (s, e), (r, d) in chunk_index.items():
            if s == sr and (e.startswith(eid + "/") or e.startswith(eid + "_")):
                if best_rank is None or r < best_rank:
                    best_rank, best_dist, best_eid = r, d, e
        return best_rank, best_dist, best_eid

    # Ground-Truth-Chunks nachschlagen
    findings = []
    for norm in gt_norms:
        sr = norm["sr"]
        eid = norm["eId"]
        gesetz = norm.get("gesetz", "")
        artikel = norm.get("artikel", "")
        rolle = norm.get("rolle", "")

        key = (sr, eid)
        rank, distance, matched_eid = _find_best_match(sr, eid)
        if rank is not None:
            in_top100 = rank <= 100
        else:
            in_top100 = False

        findings.append({
            "sr": sr,
            "eid": eid,
            "matched_eid": matched_eid,
            "gesetz": gesetz,
            "artikel": artikel,
            "rolle": rolle,
            "rank": rank,
            "distance": distance,
            "cosine_sim": 1.0 - distance if distance is not None else None,
            "in_top100": in_top100,
        })

    return findings


def render_question_results(question: dict, findings: list[dict], top_k: int):
    """Ergebnisse einer Frage hübsch ausgeben."""
    qid = question["id"]
    frage = question["frage"]

    # Header
    console.print(Panel(
        f"[bold]{qid}[/bold]: {frage[:120]}…" if len(frage) > 120 else f"[bold]{qid}[/bold]: {frage}",
        title=f"Frage {qid}",
        border_style="cyan",
    ))

    # Tabelle
    table = Table(show_lines=True, title_style="bold white", header_style="bold")
    table.add_column("Norm", width=25)
    table.add_column("Gesetz", width=8)
    table.add_column("Rang", justify="right", width=10)
    table.add_column("Matched eId", width=22)
    table.add_column("Distanz", justify="right", width=10)
    table.add_column("Cos Sim", justify="right", width=10)
    table.add_column("In Top-100?", justify="center", width=12)
    table.add_column("Rolle", width=40)

    for f in findings:
        rank = f["rank"]
        rank_str = str(rank) if rank is not None else f"> {top_k}"
        dist_str = f"{f['distance']:.4f}" if f["distance"] is not None else "–"
        sim_str = f"{f['cosine_sim']:.4f}" if f["cosine_sim"] is not None else "–"
        matched = f.get("matched_eid", "") or "–"
        in100 = "✓" if f["in_top100"] else "✗"
        in100_style = "green" if f["in_top100"] else "red"

        table.add_row(
            Text(f"{f['sr']} {f['artikel']}", style="bold"),
            Text(f["gesetz"]),
            Text(rank_str, style=_rank_color(rank)),
            Text(matched, style="dim"),
            Text(dist_str, style="dim"),
            Text(sim_str, style="dim"),
            Text(in100, style=in100_style),
            Text(f["rolle"][:40] if f["rolle"] else ""),
        )

    console.print(table)

    # Zusammenfassung
    found = sum(1 for f in findings if f["in_top100"])
    total = len(findings)
    missed = [f for f in findings if not f["in_top100"]]
    console.print(f"  → [bold]{found}/{total}[/bold] Ground-Truth-Chunks in Top-100", end="")
    if missed:
        miss_str = ", ".join(f"{m['sr']} {m['artikel']} (Rang {m['rank'] or '>' + str(top_k)})" for m in missed)
        console.print(f"  ·  [red]Fehlend: {miss_str}[/red]")
    else:
        console.print(f"  ·  [green]Alle gefunden[/green]")
    console.print()


def main():
    parser = argparse.ArgumentParser(description="Wo liegen Ground-Truth-Chunks im Embedding-Raum?")
    parser.add_argument("--question", "-q", help="Nur diese Frage analysieren (z.B. D1)")
    parser.add_argument("--top-k", type=int, default=10_000,
                        help="Suchtiefe für Embedding-Suche (Standard: 10000)")
    parser.add_argument("--csv", action="store_true", help="Ergebnis als CSV speichern")
    args = parser.parse_args()

    # --- Setup ---
    console.print(Panel(
        f"Suchtiefe: [bold]{args.top_k:,}[/bold] Chunks\n"
        f"Pipeline Top-K: [bold]100[/bold] (INITIAL_TOP_K)\n"
        f"ChromaDB: [dim]{CHROMA_DIR}[/dim]\n"
        f"Embedding: [dim]{EMBEDDING_MODEL}[/dim]",
        title="Chunk Rank Finder",
        border_style="yellow",
    ))

    client = _get_client()
    chroma = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = chroma.get_collection(COLLECTION_NAME)
    console.print(f"  ChromaDB: [bold]{collection.count():,}[/bold] Chunks geladen\n")

    questions = _load_questions()

    if args.question:
        questions = [q for q in questions if q["id"] == args.question]
        if not questions:
            console.print(f"[red]Frage '{args.question}' nicht gefunden.[/red]")
            sys.exit(1)

    # --- Analyse ---
    all_findings = []
    for question in questions:
        findings = find_chunk_ranks(question, collection, client, top_k=args.top_k)
        render_question_results(question, findings, args.top_k)
        for f in findings:
            f["question_id"] = question["id"]
        all_findings.extend(findings)

    # --- Zusammenfassung ---
    if len(questions) > 1:
        total = len(all_findings)
        in100 = sum(1 for f in all_findings if f["in_top100"])
        missed = [f for f in all_findings if not f["in_top100"]]

        console.print(Panel(
            f"[bold]{in100}/{total}[/bold] Ground-Truth-Chunks in Top-100\n"
            f"[red]{len(missed)}[/red] ausserhalb der Pipeline-Reichweite",
            title="Gesamt",
            border_style="green" if not missed else "red",
        ))

    # --- CSV speichern ---
    if args.csv:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from metrics import _resolve_paths
        _, _, analysis_dir = _resolve_paths("runs")
        out_dir = analysis_dir / "01_retrieval_effectiveness"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / "chunk_rank_finder.csv"

        import csv
        with open(out_file, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=[
                "question_id", "sr", "eid", "matched_eid", "gesetz", "artikel",
                "rank", "distance", "cosine_sim", "in_top100", "rolle",
            ])
            writer.writeheader()
            for row in all_findings:
                writer.writerow({k: row[k] for k in writer.fieldnames})

        console.print(f"\n  [green]Gespeichert:[/green] {out_file}")


if __name__ == "__main__":
    main()
