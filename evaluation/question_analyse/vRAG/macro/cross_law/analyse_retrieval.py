"""
analyse_retrieval.py – Retrieval-Qualität pro Frage messen (Cross-Law)
=======================================================================
Für jede Frage in cross_law/questions.json:
  1. Frage embedden (Gemini Embedding)
  2. ChromaDB nach ALLEN Chunks abfragen (komplettes Ranking)
  3. Ziel-Chunks finden (sr_number + eid, Prefix-Matching)
  4. Ausgabe: Cosine-Similarity, Rang, Distanz pro Norm

Ergebnis wird als JSON gespeichert und als Tabelle ausgegeben.

Verwendung:
    python analyse_retrieval.py                   # alle Fragen
    python analyse_retrieval.py D3          # einzelne Frage
"""

import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

import chromadb
from google import genai

# ── Pfade ──────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parents[5]  # Fedlex-RAG-Evaluation
QUESTIONS_FILE = ROOT / "evaluation" / "question" / "cross_law" / "questions.json"
CHROMA_DIR = ROOT / "macro-vRAG-fedlex" / "data" / "vector_db"
OUTPUT_DIR = Path(__file__).parent

COLLECTION_NAME = "fedlex"
EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMS = 768

# Retrieval-Parameter (wie in 4_query.py)
INITIAL_TOP_K = 100
TOP_DOCS = 5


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


# ── eId-Matching ──────────────────────────────────────────────────────

def _normalize_eid(eid: str) -> str:
    """art_27a → art_27_a, art_8adecies → art_8_a_decies."""
    return re.sub(r'(art_\d+)([a-z])', r'\1_\2', eid.strip().lower())


def _eid_variants(eid: str) -> set[str]:
    """Gibt Varianten eines eId zurück."""
    norm = _normalize_eid(eid)
    collapsed = re.sub(r'(art_\d+)_([a-z])', r'\1\2', norm)
    return {norm, collapsed, eid.strip().lower()}


def find_target_chunks(collection, sr_number: str, eid: str) -> list[str]:
    """Finde alle ChromaDB-IDs für eine Norm (SR + eId).
    Nutzt Prefix-Matching: art_8_a_decies findet auch art_8_a_decies/para_6."""
    sr_results = collection.get(
        where={"sr_number": sr_number},
        include=["metadatas"],
    )
    variants = _eid_variants(eid)
    all_ids = []
    for cid, meta in zip(sr_results["ids"], sr_results["metadatas"]):
        chunk_eid = meta.get("eid", "")
        chunk_norm = _normalize_eid(chunk_eid)
        for v in variants:
            v_norm = _normalize_eid(v)
            if chunk_norm == v_norm or chunk_norm.startswith(v_norm + "/"):
                all_ids.append(cid)
                break
    return list(set(all_ids))


# ── Analyse ───────────────────────────────────────────────────────────

def analyse_question(q: dict, collection, client: genai.Client, total_chunks: int) -> dict:
    """Analysiert eine einzelne Cross-Law Frage gegen das gesamte Retrieval."""
    question = q["frage"]
    norms = q.get("ground_truth_normen", [])

    # 1. Ziel-Chunks für jede Norm finden
    norm_chunk_map = {}
    for norm in norms:
        chunk_ids = find_target_chunks(collection, norm["sr"], norm["eId"])
        norm_chunk_map[f"{norm['sr']}:{norm['eId']}"] = chunk_ids

    # 2. Frage embedden
    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=[question],
        config={"output_dimensionality": EMBEDDING_DIMS},
    )
    query_embedding = result.embeddings[0].values

    # 3. Vollständiges Ranking (nur IDs + Distanzen)
    full_results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(total_chunks, 50_000),
        include=["distances"],
    )
    full_ids = full_results["ids"][0]
    full_distances = full_results["distances"][0]
    id_rank = {cid: (i + 1, dist) for i, (cid, dist) in enumerate(zip(full_ids, full_distances))}

    # 4. Dokument-Reranking (Top-100 → Top-5 Docs, wie 4_query.py)
    top_k_results = collection.query(
        query_embeddings=[query_embedding],
        n_results=INITIAL_TOP_K,
        include=["metadatas", "distances"],
    )
    doc_groups = defaultdict(list)
    for i in range(len(top_k_results["ids"][0])):
        meta = top_k_results["metadatas"][0][i]
        doc_groups[meta.get("eli", "")].append({
            "sr_number": meta.get("sr_number", ""),
            "eid": meta.get("eid", ""),
            "distance": top_k_results["distances"][0][i],
        })
    doc_scores = []
    for eli, chunks in doc_groups.items():
        n_hits = len(chunks)
        mean_dist = sum(c["distance"] for c in chunks) / n_hits
        doc_scores.append({
            "eli": eli,
            "sr_number": chunks[0]["sr_number"],
            "score": round(n_hits / (mean_dist + 0.01), 2),
            "n_hits": n_hits,
            "eids": list({c["eid"] for c in chunks}),
        })
    doc_scores.sort(key=lambda d: d["score"], reverse=True)
    top_docs = doc_scores[:TOP_DOCS]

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

    # 6. Rang und Distanz pro Norm
    norm_results = []
    top100_ids = set(full_ids[:min(INITIAL_TOP_K, len(full_ids))])

    for norm in norms:
        key = f"{norm['sr']}:{norm['eId']}"
        chunk_ids = norm_chunk_map[key]

        if not chunk_ids:
            norm_results.append({
                "gesetz": norm.get("gesetz", ""),
                "artikel": norm.get("artikel", ""),
                "sr": norm["sr"],
                "eId": norm["eId"],
                "error": f"Chunk nicht gefunden: SR {norm['sr']}, eId {norm['eId']}",
            })
            continue

        ranks = [(id_rank[cid][0], id_rank[cid][1]) for cid in chunk_ids if cid in id_rank]
        best_rank, best_dist = min(ranks, key=lambda x: x[0]) if ranks else (None, None)
        similarity = round(1 - best_dist, 6) if best_dist is not None else None

        # In Top-100?
        in_top_100 = any(cid in top100_ids for cid in chunk_ids)

        # In Top-Docs?
        eid_vars = _eid_variants(norm["eId"])
        in_top_docs = False
        for doc in top_docs:
            if doc["sr_number"] != norm["sr"]:
                continue
            for doc_eid in doc["eids"]:
                doc_norm = _normalize_eid(doc_eid)
                for v in eid_vars:
                    v_norm = _normalize_eid(v)
                    if doc_norm == v_norm or doc_norm.startswith(v_norm + "/"):
                        in_top_docs = True
                        break
                if in_top_docs:
                    break
            if in_top_docs:
                break

        norm_results.append({
            "gesetz": norm.get("gesetz", ""),
            "artikel": norm.get("artikel", ""),
            "sr": norm["sr"],
            "eId": norm["eId"],
            "cosine_similarity": similarity,
            "cosine_distance": round(best_dist, 6) if best_dist is not None else None,
            "rank": best_rank,
            "rank_of": total_chunks,
            "n_chunks_in_db": len(chunk_ids),
            "in_top_100": in_top_100,
            "in_top_docs": in_top_docs,
        })

    return {
        "id": q["id"],
        "stufe": q.get("stufe", ""),
        "kategorie": q.get("kategorie", ""),
        "frage": question,
        "norm_results": norm_results,
        "top5": top5,
        "top_docs": top_docs,
    }


# ── Tabelle ───────────────────────────────────────────────────────────

def print_table(results: list[dict]):
    """Gibt eine kompakte Übersichtstabelle aus."""
    print("\n" + "=" * 110)
    print(f"{'ID':<12} {'Norm':<28} {'Similarity':>10} {'Distance':>10} {'Rang':>16}  {'Top100':>6} {'TopDoc':>6}")
    print("-" * 110)
    for r in results:
        first = True
        for nr in r["norm_results"]:
            label = f"{nr['gesetz']} {nr['artikel']}"
            if "error" in nr:
                id_col = r["id"] if first else ""
                print(f"{id_col:<12} {label:<28} {'FEHLER':>10} {'':>10} {'':>16}  {'':>6} {'':>6}")
                first = False
                continue
            sim = f"{nr['cosine_similarity']:.4f}" if nr['cosine_similarity'] is not None else "N/A"
            dist = f"{nr['cosine_distance']:.4f}" if nr['cosine_distance'] is not None else "N/A"
            rank = f"{nr['rank']}/{nr['rank_of']}" if nr['rank'] is not None else "N/A"
            top100 = "✓" if nr["in_top_100"] else "✗"
            topdoc = "✓" if nr["in_top_docs"] else "✗"
            id_col = r["id"] if first else ""
            print(f"{id_col:<12} {label:<28} {sim:>10} {dist:>10} {rank:>16}  {top100:>6} {topdoc:>6}")
            first = False

    # Zusammenfassung
    all_norms = [nr for r in results for nr in r["norm_results"] if "error" not in nr and nr["rank"] is not None]
    if all_norms:
        avg_sim = sum(nr["cosine_similarity"] for nr in all_norms) / len(all_norms)
        avg_rank = sum(nr["rank"] for nr in all_norms) / len(all_norms)
        top1 = sum(1 for nr in all_norms if nr["rank"] == 1)
        top5 = sum(1 for nr in all_norms if nr["rank"] <= 5)
        top10 = sum(1 for nr in all_norms if nr["rank"] <= 10)
        top100 = sum(1 for nr in all_norms if nr["in_top_100"])
        topdoc = sum(1 for nr in all_norms if nr["in_top_docs"])
        n = len(all_norms)
        print("-" * 110)
        print(f"{'Ø':>12} {'':28} {avg_sim:>10.4f} {'':>10} {avg_rank:>16.1f}")
        print(f"\nHit-Rate:  Top-1: {top1}/{n}  |  Top-5: {top5}/{n}  |  Top-10: {top10}/{n}  |  Top-100: {top100}/{n}  |  Top-Docs: {topdoc}/{n}")
    print("=" * 110)


def main():
    # --file questions_natural.json  oder  D3
    qfile = QUESTIONS_FILE
    filter_id = None
    args = sys.argv[1:]
    while args:
        if args[0] == "--file" and len(args) > 1:
            qfile = QUESTIONS_FILE.parent / args[1]
            args = args[2:]
        else:
            filter_id = args[0]
            args = args[1:]

    data = json.loads(qfile.read_text())
    questions = data.get("fragen", [])

    if filter_id:
        questions = [q for q in questions if q["id"] == filter_id]
        if not questions:
            print(f"FEHLER: Frage '{filter_id}' nicht gefunden")
            all_ids = [q["id"] for q in json.loads(qfile.read_text()).get("fragen", [])]
            print(f"Verfügbare IDs: {', '.join(all_ids)}")
            sys.exit(1)

    variant = qfile.stem.replace("questions", "").strip("_") or "default"
    results_file = OUTPUT_DIR / f"cross_law_results_{variant}.json" if variant != "default" else OUTPUT_DIR / "cross_law_results.json"

    print(f"Question-File: {qfile.name}")
    print(f"Geladene Fragen: {len(questions)}")

    client = get_client()
    chroma = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = chroma.get_collection(COLLECTION_NAME)
    total_chunks = collection.count()
    print(f"Chunks in ChromaDB: {total_chunks:,}")

    results = []
    for i, q in enumerate(questions, 1):
        print(f"[{i}/{len(questions)}] {q['id']} – {q['frage'][:60]}...")
        r = analyse_question(q, collection, client, total_chunks)
        results.append(r)
        for nr in r["norm_results"]:
            if "error" in nr:
                print(f"         → {nr['error']}")
            elif nr["rank"] is not None:
                label = f"{nr['gesetz']} {nr['artikel']}"
                print(f"         → {label:<24} Sim: {nr['cosine_similarity']:.4f}  Rang: {nr['rank']}/{nr['rank_of']}")

    print_table(results)

    results_file.write_text(json.dumps(results, ensure_ascii=False, indent=2))
    print(f"\nErgebnisse gespeichert: {results_file}")


if __name__ == "__main__":
    main()
