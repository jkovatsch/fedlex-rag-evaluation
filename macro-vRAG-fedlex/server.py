"""
server.py – FastAPI-Wrapper für den Macro vRAG Chatbot
======================================================
Exponiert die Query-Pipeline aus 4_query.py als HTTP-API.

Start:  uvicorn server:app --port 8001 --reload
"""

import os
import sys
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# .env aus dem Root laden
env_file = Path(__file__).parent.parent / ".env"
if env_file.exists():
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, val = line.split("=", 1)
            os.environ.setdefault(key.strip(), val.strip())

from query_pipeline import get_client, retrieve_chunks, rank_documents, build_prompt, SYSTEM_PROMPT, CHROMA_DIR, COLLECTION_NAME, LLM_MODEL

import chromadb
from google import genai

# --- Globals (lazy init) ---
_chroma_collection = None
_genai_client = None


def _init():
    global _chroma_collection, _genai_client
    if _chroma_collection is None:
        _genai_client = get_client()
        chroma = chromadb.PersistentClient(path=str(CHROMA_DIR))
        _chroma_collection = chroma.get_collection(COLLECTION_NAME)


@asynccontextmanager
async def lifespan(app: FastAPI):
    _init()
    yield

app = FastAPI(title="Macro vRAG Fedlex", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    history: list[dict] | None = None


class Source(BaseModel):
    collection: str
    sr_number: str
    title: str
    score: float
    n_hits: int
    mean_dist: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    timing: dict


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    import time

    _init()

    # 1. Retrieval
    t0 = time.time()
    hits = retrieve_chunks(req.message, _chroma_collection, _genai_client)
    t_retrieve = time.time() - t0

    # 2. Reranking
    top_docs = rank_documents(hits)

    # 3. Generation
    prompt = build_prompt(req.message, top_docs)

    t1 = time.time()
    response = _genai_client.models.generate_content(
        model=LLM_MODEL,
        contents=prompt,
        config=genai.types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.2,
            max_output_tokens=4096,
        ),
    )
    t_generate = time.time() - t1

    return ChatResponse(
        answer=response.text,
        sources=[
            Source(
                collection=d["collection"],
                sr_number=d["sr_number"],
                title=d["title"],
                score=round(d["score"], 2),
                n_hits=d["n_hits"],
                mean_dist=round(d["mean_dist"], 4),
            )
            for d in top_docs
        ],
        timing={
            "retrieval_s": round(t_retrieve, 3),
            "generation_s": round(t_generate, 3),
            "total_s": round(t_retrieve + t_generate, 3),
        },
    )


@app.get("/health")
async def health():
    return {"status": "ok", "system": "macro-vrag"}
