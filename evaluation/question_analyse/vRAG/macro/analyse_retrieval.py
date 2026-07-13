"""
analyse_retrieval.py – Retrieval-Qualität pro Frage messen
============================================================
Für jede Frage in questions_1.json:
  1. Frage embedden (Gemini Embedding)
  2. ChromaDB nach ALLEN Chunks abfragen (komplettes Ranking)
  3. Ziel-Chunk finden (sr_number + eid)
  4. Ausgabe: Cosine-Similarity, Rang, Distanz

Ergebnis wird als JSON gespeichert und als Tabelle ausgegeben.
"""

import json
import os
import sys
from pathlib import Path

import chromadb
from google import genai
from google.genai import types as embed_types

# ── Pfade ──────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parents[4]  # Fedlex-RAG-Evaluation
QUESTIONS_DIR = ROOT / "evaluation" / "question" / "enG"
CHROMA_DIR = ROOT / "macro-vRAG-fedlex" / "data" / "vector_db"
OUTPUT_DIR = Path(__file__).parent

COLLECTION_NAME = "fedlex"
EMBEDDING_MODEL = "gemini-embedding-001"


def get_client() -> genai.Client:
    api_key = os.environ.get("GOOGLE_API_KEY", "")
    if not api_key:
        for env_path in [ROOT / ".env", ROOT / "macro-vRAG-fedlex" / ".env"]:
            if env_path.exists():
                for line in env_path.read_text().splitlines():
                    if line.startswith("GOOGLE_API_KEY="):
                        api_key = line.split("=", 1)[1].strip()
                if api_key:
                    break
    if not api_key:
        print("FEHLER: GOOGLE_API_KEY nicht gefunden")
        sys.exit(1)
    return genai.Client(api_key=api_key)


def find_target_chunk_id(collection, sr_number: str, eid: str) -> str | None:
    """Finde die ChromaDB-ID des Ziel-Chunks über Metadaten.
    Probiert beide eId-Varianten: art_27_a und art_27a."""
    import re
    variants = [eid]
    # art_27_a → art_27a
    collapsed = re.sub(r'(art_\d+)_([a-z])$', r'\1\2', eid)
    if collapsed != eid:
        variants.append(collapsed)
    # art_27a → art_27_a
    expanded = re.sub(r'(art_\d+)([a-z])$', r'\1_\2', eid)
    if expanded != eid:
        variants.append(expanded)

    for v in variants:
        results = collection.get(
            where={"$and": [{"sr_number": sr_number}, {"eid": v}]},
            include=["metadatas"],
        )
        if results["ids"]:
            return results["ids"][0]
    return None


def analyse_question(question: dict, collection, client: genai.Client, total_chunks: int) -> dict:
    """Analysiert eine einzelne Frage gegen das gesamte Retrieval."""
    q_text = question["question"]
    sr = question["expected_sr"]
    eid = question["expected_eid"]

    # 1. Ziel-Chunk finden
    target_id = find_target_chunk_id(collection, sr, eid)
    if not target_id:
        return {
            "id": question["id"],
            "question": q_text,
            "expected_norm": question["expected_norm"],
            "error": f"Ziel-Chunk nicht gefunden: SR {sr}, eid {eid}",
        }

    # 2. Frage embedden
    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=[q_text],
        config=embed_types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=768,
        ),
    )
    query_embedding = result.embeddings[0].values

    # 3. Vollständiges Ranking (alle Chunks, nur distances – metadatas bei 242K sprengt SQLite)
    full_results = collection.query(
        query_embeddings=[query_embedding],
        n_results=total_chunks,
        include=["distances"],
    )

    full_ids = full_results["ids"][0]
    full_distances = full_results["distances"][0]

    # 4. Rang und Distanz des Ziel-Chunks finden
    rank = None
    target_distance = None
    for i, (cid, dist) in enumerate(zip(full_ids, full_distances)):
        if cid == target_id:
            rank = i + 1  # 1-basiert
            target_distance = dist
            break

    # Cosine-Similarity = 1 - cosine_distance (ChromaDB cosine space)
    similarity = 1 - target_distance if target_distance is not None else None

    # 5. Top-5 mit Metadaten (separate kleine Query)
    top5_results = collection.query(
        query_embeddings=[query_embedding],
        n_results=5,
        include=["metadatas", "distances"],
    )
    top5 = []
    for i in range(min(5, len(top5_results["ids"][0]))):
        top5.append({
            "rank": i + 1,
            "id": top5_results["ids"][0][i],
            "sr_number": top5_results["metadatas"][0][i].get("sr_number", ""),
            "eid": top5_results["metadatas"][0][i].get("eid", ""),
            "heading": top5_results["metadatas"][0][i].get("heading", ""),
            "distance": round(top5_results["distances"][0][i], 6),
            "similarity": round(1 - top5_results["distances"][0][i], 6),
        })

    return {
        "id": question["id"],
        "level": question["level"],
        "question": q_text,
        "expected_norm": question["expected_norm"],
        "target_chunk_id": target_id,
        "cosine_similarity": round(similarity, 6) if similarity is not None else None,
        "cosine_distance": round(target_distance, 6) if target_distance is not None else None,
        "rank": rank,
        "rank_of": total_chunks,
        "top5": top5,
    }


def print_table(results: list[dict]):
    """Gibt eine kompakte Übersichtstabelle aus."""
    print("\n" + "=" * 100)
    print(f"{'ID':<8} {'Norm':<22} {'Similarity':>10} {'Distance':>10} {'Rang':>16}  Frage")
    print("-" * 100)
    for r in results:
        if "error" in r:
            print(f"{r['id']:<8} {r['expected_norm']:<22} {'FEHLER':>10} {'':>10} {'':>16}  {r['question'][:40]}")
            continue
        sim = f"{r['cosine_similarity']:.4f}" if r['cosine_similarity'] is not None else "N/A"
        dist = f"{r['cosine_distance']:.4f}" if r['cosine_distance'] is not None else "N/A"
        rank = f"{r['rank']}/{r['rank_of']}" if r['rank'] is not None else "N/A"
        print(f"{r['id']:<8} {r['expected_norm']:<22} {sim:>10} {dist:>10} {rank:>16}  {r['question'][:40]}")

    # Zusammenfassung
    valid = [r for r in results if "error" not in r and r["rank"] is not None]
    if valid:
        avg_sim = sum(r["cosine_similarity"] for r in valid) / len(valid)
        avg_rank = sum(r["rank"] for r in valid) / len(valid)
        top1 = sum(1 for r in valid if r["rank"] == 1)
        top5 = sum(1 for r in valid if r["rank"] <= 5)
        top10 = sum(1 for r in valid if r["rank"] <= 10)
        top100 = sum(1 for r in valid if r["rank"] <= 100)
        n = len(valid)
        print("-" * 100)
        print(f"{'Ø':>8} {'':22} {avg_sim:>10.4f} {'':>10} {avg_rank:>16.1f}")
        print(f"\nHit-Rate:  Top-1: {top1}/{n}  |  Top-5: {top5}/{n}  |  Top-10: {top10}/{n}  |  Top-100: {top100}/{n}")
    print("=" * 100)


def main():
    # Question-File per Argument oder Default
    if len(sys.argv) > 1:
        questions_file = Path(sys.argv[1])
        if not questions_file.is_absolute():
            questions_file = QUESTIONS_DIR / questions_file
    else:
        questions_file = QUESTIONS_DIR / "questions_1.json"

    if not questions_file.exists():
        print(f"FEHLER: {questions_file} nicht gefunden")
        sys.exit(1)

    # Output-Name = Input-Name ohne .json + _results.json
    results_file = OUTPUT_DIR / f"{questions_file.stem}_results.json"

    questions = json.loads(questions_file.read_text())
    print(f"Question-File: {questions_file.name}")
    print(f"Geladene Fragen: {len(questions)}")

    client = get_client()
    chroma = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = chroma.get_collection(COLLECTION_NAME)
    total_chunks = collection.count()
    print(f"Chunks in ChromaDB: {total_chunks}")

    results = []
    for i, q in enumerate(questions, 1):
        print(f"[{i}/{len(questions)}] {q['id']} – {q['question'][:60]}...")
        r = analyse_question(q, collection, client, total_chunks)
        results.append(r)
        if "error" not in r and r["rank"] is not None:
            print(f"         → Similarity: {r['cosine_similarity']:.4f}  |  Rang: {r['rank']}/{r['rank_of']}")
        elif "error" in r:
            print(f"         → {r['error']}")
        else:
            print(f"         → Ziel-Chunk nicht in DB gefunden")

    # Tabelle ausgeben
    print_table(results)

    # JSON speichern
    results_file.write_text(json.dumps(results, ensure_ascii=False, indent=2))
    print(f"\nErgebnisse gespeichert: {results_file}")


if __name__ == "__main__":
    main()
