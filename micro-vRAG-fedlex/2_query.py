"""
2_query.py – Micro vRAG Query Pipeline für das Energiegesetz (SR 730.0)
========================================================================
Retrieval aus ChromaDB → Gemini Flash → Antwort.
Fokus auf ein einzelnes Gesetz → kein Dokument-Reranking nötig.
"""

import os
import sys
import time
from pathlib import Path

import chromadb
from google import genai
from config import LLM_MODEL, EMBEDDING_MODEL

CHROMA_DIR = Path(__file__).parent / "data" / "chroma_db"
COLLECTION_NAME = "eng_micro"
TOP_K = 20

SYSTEM_PROMPT = """Du bist ein Schweizer Rechtsassistent, spezialisiert auf das Energiegesetz (EnG, SR 730.0).
Beantworte die Frage basierend NUR auf den unten gelieferten Gesetzestexten.

Regeln:
- Zitiere die relevanten Artikel mit Artikelnummer
- Wenn die Antwort nicht in den Texten steht, sage das klar
- Antworte auf Deutsch
- Sei präzise und juristisch korrekt
"""


def get_client() -> genai.Client:
    api_key = os.environ.get("GOOGLE_API_KEY", "")
    if not api_key:
        for env_path in [Path(__file__).parent / ".env", Path(__file__).parent.parent / ".env"]:
            if env_path.exists():
                for line in env_path.read_text().splitlines():
                    if line.startswith("GOOGLE_API_KEY="):
                        api_key = line.split("=", 1)[1].strip()
                        break
            if api_key:
                break
    if not api_key:
        print("FEHLER: GOOGLE_API_KEY nicht gefunden")
        sys.exit(1)
    return genai.Client(api_key=api_key, http_options={"timeout": 120_000})


def retrieve_chunks(query: str, collection, client: genai.Client) -> list[dict]:
    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=[query],
    )
    query_embedding = result.embeddings[0].values

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=TOP_K,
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


def build_prompt(query: str, hits: list[dict]) -> str:
    context_parts = []
    for i, hit in enumerate(hits, 1):
        heading = hit["metadata"].get("heading", "")
        label = f"[{heading}]" if heading else f"[Chunk {i}]"
        context_parts.append(f"{label}\n{hit['text']}")

    context = "\n\n---\n\n".join(context_parts)
    return f"""KONTEXT (Top-{len(hits)} relevanteste Stellen aus dem Energiegesetz SR 730.0):

{context}

---

FRAGE: {query}"""


def query_rag(question: str, verbose: bool = False) -> dict:
    client = get_client()
    chroma = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = chroma.get_collection(COLLECTION_NAME)

    t0 = time.time()
    hits = retrieve_chunks(question, collection, client)
    t_retrieve = time.time() - t0

    if verbose:
        print(f"\n--- Retrieval ({t_retrieve:.2f}s, {len(hits)} Chunks) ---")
        for i, hit in enumerate(hits[:5], 1):
            heading = hit["metadata"].get("heading", "?")
            print(f"  [{i}] dist={hit['distance']:.4f} | {heading[:60]}")

    prompt = build_prompt(question, hits)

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
        print(f"--- Generierung ({t_generate:.2f}s, {token_info['total_tokens']} tok) ---")

    return {
        "frage": question,
        "antwort": answer,
        "quellen": [
            {
                "eid": h["metadata"].get("eid", ""),
                "heading": h["metadata"].get("heading", ""),
                "distance": round(h["distance"], 4),
            }
            for h in hits[:10]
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
        print("Nutzung: python 2_query.py 'Frage zum Energiegesetz'")
        print("         python 2_query.py -v 'Frage mit verbose Output'")
        return

    verbose = "-v" in sys.argv
    args = [a for a in sys.argv[1:] if a != "-v"]
    question = " ".join(args)

    result = query_rag(question, verbose=verbose)

    print(f"\n{'='*60}")
    print(f"FRAGE: {result['frage']}")
    print(f"{'='*60}")
    print(f"\n{result['antwort']}")
    print(f"\n--- Top Quellen ---")
    for i, q in enumerate(result["quellen"][:5], 1):
        print(f"  [{i}] {q['heading'][:60]} (dist={q['distance']})")
    print(f"\n⏱ Retrieval: {result['timing']['retrieval_s']}s | "
          f"Generation: {result['timing']['generation_s']}s | "
          f"Total: {result['timing']['total_s']}s")


if __name__ == "__main__":
    main()
