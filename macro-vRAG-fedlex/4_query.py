"""
4_query.py – Naive RAG Query Pipeline
=======================================
Retrieval aus ChromaDB → Dokument-Reranking → Gemini 2.5 Flash → Antwort.

Strategie: Top-K Chunks holen, nach Dokument (ELI) gruppieren,
die 5 Dokumente mit der höchsten Chunk-Dichte nehmen,
und ALLE Chunks dieser Dokumente in den Kontext packen.
"""

import os
import sys
import json
import time
from collections import defaultdict
from pathlib import Path

import chromadb
from google import genai
from config import LLM_MODEL, EMBEDDING_MODEL

CHROMA_DIR = Path(__file__).parent / "data" / "vector_db"
COLLECTION_NAME = "fedlex"
EMBEDDING_DIMS = 768

# Retrieval-Parameter
INITIAL_TOP_K = 100   # Breite Suche: viele Chunks holen
TOP_DOCS = 5          # Dann die besten 5 Dokumente auswählen

SYSTEM_PROMPT = """Du bist ein Schweizer Rechtsassistent. Beantworte die Frage basierend NUR auf den unten gelieferten Rechtstexten.

Regeln:
- Zitiere die relevanten Artikel mit SR-Nummer und Artikel-Bezeichnung
- Wenn die Antwort nicht in den Texten steht, sage das klar
- Antworte auf Deutsch
- Sei präzise und juristisch korrekt
"""


def get_client() -> genai.Client:
    api_key = os.environ.get("GOOGLE_API_KEY", "")
    if not api_key:
        env_file = Path(__file__).parent / ".env"
        if env_file.exists():
            for line in env_file.read_text().splitlines():
                if line.startswith("GOOGLE_API_KEY="):
                    api_key = line.split("=", 1)[1].strip()
    if not api_key:
        print("FEHLER: GOOGLE_API_KEY nicht gefunden")
        sys.exit(1)
    return genai.Client(api_key=api_key, http_options={"timeout": 120_000})


def retrieve_chunks(query: str, collection, client: genai.Client) -> list[dict]:
    """Holt die INITIAL_TOP_K nächsten Chunks per Embedding-Similarity."""
    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=[query],
        config={"output_dimensionality": EMBEDDING_DIMS},
    )
    query_embedding = result.embeddings[0].values

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=INITIAL_TOP_K,
        include=["documents", "metadatas", "distances"],
    )

    hits = []
    for i in range(len(results["ids"][0])):
        hits.append({
            "id": results["ids"][0][i],
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i],
        })
    return hits


def rank_documents(hits: list[dict]) -> list[dict]:
    """
    Gruppiert Chunks nach Dokument (ELI) und rankt Dokumente nach:
    - Anzahl Treffer (Chunk-Dichte)
    - Mittlerer Distanz (je kleiner desto besser)
    
    Score = hit_count / mean_distance  (höher = besser)
    
    Gibt die Top-N Dokumente mit allen ihren Chunks zurück.
    """
    doc_groups = defaultdict(list)
    for hit in hits:
        eli = hit["metadata"].get("eli", "") or hit["id"].split(":")[1] if ":" in hit["id"] else ""
        doc_groups[eli].append(hit)

    # Score berechnen
    doc_scores = []
    for eli, chunks in doc_groups.items():
        n_hits = len(chunks)
        mean_dist = sum(c["distance"] for c in chunks) / n_hits
        # Score: mehr Treffer + nähere Distanz = besseres Dokument
        score = n_hits / (mean_dist + 0.01)
        # Sortiere Chunks innerhalb des Dokuments nach eId für lesbare Reihenfolge
        chunks.sort(key=lambda c: c["metadata"].get("eid", ""))
        meta = chunks[0]["metadata"]
        doc_scores.append({
            "eli": eli,
            "collection": meta.get("collection", ""),
            "sr_number": meta.get("sr_number", ""),
            "title": meta.get("title", ""),
            "score": score,
            "n_hits": n_hits,
            "mean_dist": mean_dist,
            "min_dist": min(c["distance"] for c in chunks),
            "chunks": chunks,
        })

    # Nach Score sortieren (absteigend)
    doc_scores.sort(key=lambda d: d["score"], reverse=True)
    return doc_scores[:TOP_DOCS]


def build_prompt(query: str, top_docs: list[dict]) -> str:
    """Baut den RAG-Prompt mit allen Chunks der Top-Dokumente."""
    context_parts = []
    for i, doc in enumerate(top_docs, 1):
        header = f"=== Dokument {i}: {doc['collection'].upper()}"
        if doc["sr_number"]:
            header += f" SR {doc['sr_number']}"
        if doc["title"]:
            header += f" – {doc['title']}"
        header += f" ({doc['n_hits']} relevante Stellen) ==="

        chunk_texts = []
        for chunk in doc["chunks"]:
            heading = chunk["metadata"].get("heading", "")
            if heading:
                chunk_texts.append(f"[{heading}]\n{chunk['text']}")
            else:
                chunk_texts.append(chunk["text"])

        context_parts.append(f"{header}\n\n" + "\n\n".join(chunk_texts))

    context = "\n\n" + "=" * 60 + "\n\n".join(context_parts)

    return f"""KONTEXT (Top-{len(top_docs)} relevanteste Dokumente mit allen gefundenen Stellen):

{context}

---

FRAGE: {query}"""


def query_rag(question: str, verbose: bool = False) -> dict:
    """Führt eine komplette RAG-Abfrage durch."""
    client = get_client()

    # ChromaDB laden
    chroma = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = chroma.get_collection(COLLECTION_NAME)

    # 1. Breite Chunk-Suche
    t0 = time.time()
    hits = retrieve_chunks(question, collection, client)
    t_retrieve = time.time() - t0

    # 2. Dokument-Reranking
    top_docs = rank_documents(hits)

    if verbose:
        print(f"\n--- Retrieval ({t_retrieve:.2f}s, {len(hits)} Chunks → {len(top_docs)} Dokumente) ---")
        for i, doc in enumerate(top_docs, 1):
            print(f"  [{i}] score={doc['score']:.2f} | {doc['n_hits']} Treffer | "
                  f"Ø dist={doc['mean_dist']:.4f} | min={doc['min_dist']:.4f} | "
                  f"{doc['collection'].upper()} {doc['sr_number']} {doc['title'][:50]}")

    # 3. LLM Generation
    prompt = build_prompt(question, top_docs)

    t1 = time.time()
    response = client.models.generate_content(
        model=LLM_MODEL,
        contents=prompt,
        config=genai.types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.2,
            max_output_tokens=4096,
        ),
    )
    t_generate = time.time() - t1
    answer = response.text

    # Token-Nutzung extrahieren
    usage = getattr(response, "usage_metadata", None)
    token_info = {
        "input_tokens": getattr(usage, "prompt_token_count", 0) or 0,
        "output_tokens": getattr(usage, "candidates_token_count", 0) or 0,
        "total_tokens": getattr(usage, "total_token_count", 0) or 0,
    }

    if verbose:
        print(f"\n--- Generierung ({t_generate:.2f}s, {token_info['total_tokens']} tok) ---")

    return {
        "frage": question,
        "antwort": answer,
        "quellen": [
            {
                "collection": d["collection"],
                "sr_number": d["sr_number"],
                "title": d["title"],
                "score": round(d["score"], 2),
                "n_hits": d["n_hits"],
                "mean_dist": round(d["mean_dist"], 4),
                "eids": sorted({c["metadata"].get("eid", "") for c in d["chunks"]} - {""}),
            }
            for d in top_docs
        ],
        "timing": {
            "retrieval_s": round(t_retrieve, 3),
            "generation_s": round(t_generate, 3),
            "total_s": round(t_retrieve + t_generate, 3),
        },
        "usage": token_info,
    }


def main():
    if len(sys.argv) < 2:
        print("Nutzung: python 4_query.py 'Deine Rechtsfrage'")
        print("         python 4_query.py -v 'Frage mit verbose Output'")
        return

    verbose = "-v" in sys.argv
    args = [a for a in sys.argv[1:] if a != "-v"]
    question = " ".join(args)

    result = query_rag(question, verbose=verbose)

    print(f"\n{'='*60}")
    print(f"FRAGE: {result['frage']}")
    print(f"{'='*60}")
    print(f"\n{result['antwort']}")
    print(f"\n--- Top-{len(result['quellen'])} Dokumente ---")
    for i, q in enumerate(result["quellen"], 1):
        src = f"{q['collection'].upper()}"
        if q["sr_number"]:
            src += f" SR {q['sr_number']}"
        if q["title"]:
            src += f" – {q['title'][:60]}"
        print(f"  [{i}] {src}")
        print(f"      Score: {q['score']} | Treffer: {q['n_hits']} | Ø Dist: {q['mean_dist']}")
    print(f"\n⏱ Retrieval: {result['timing']['retrieval_s']}s | "
          f"Generation: {result['timing']['generation_s']}s | "
          f"Total: {result['timing']['total_s']}s")


if __name__ == "__main__":
    main()
