"""
server.py – FastAPI-Wrapper für den Micro vRAG Chatbot (Energiegesetz)
=======================================================================
Start:  uvicorn server:app --port 8003 --reload
"""

import os
import time
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import chromadb
from google import genai

# .env laden
for env_path in [Path(__file__).parent / ".env", Path(__file__).parent.parent / ".env"]:
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ.setdefault(key.strip(), val.strip())

# Import query functions via importlib (avoid filename starting with digit)
import importlib.util
_spec = importlib.util.spec_from_file_location("_query", Path(__file__).parent / "2_query.py")
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

get_client = _mod.get_client
retrieve_chunks = _mod.retrieve_chunks
build_prompt = _mod.build_prompt
SYSTEM_PROMPT = _mod.SYSTEM_PROMPT
CHROMA_DIR = _mod.CHROMA_DIR
COLLECTION_NAME = _mod.COLLECTION_NAME
LLM_MODEL = _mod.LLM_MODEL

# Globals
_collection = None
_client = None


def _init():
    global _collection, _client
    if _collection is None:
        _client = get_client()
        chroma = chromadb.PersistentClient(path=str(CHROMA_DIR))
        _collection = chroma.get_collection(COLLECTION_NAME)


@asynccontextmanager
async def lifespan(app: FastAPI):
    _init()
    yield

app = FastAPI(title="Micro vRAG – Energiegesetz", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    history: list[dict] | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[dict]
    timing: dict


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    _init()

    t0 = time.time()
    hits = retrieve_chunks(req.message, _collection, _client)
    t_retrieve = time.time() - t0

    prompt = build_prompt(req.message, hits)

    t1 = time.time()
    response = _client.models.generate_content(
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
            {
                "eid": h["metadata"].get("eid", ""),
                "heading": h["metadata"].get("heading", ""),
                "distance": round(h["distance"], 4),
            }
            for h in hits[:10]
        ],
        timing={
            "retrieval_s": round(t_retrieve, 3),
            "generation_s": round(t_generate, 3),
            "total_s": round(t_retrieve + t_generate, 3),
        },
    )


@app.get("/health")
async def health():
    return {"status": "ok", "system": "micro-vrag", "law": "SR 730.0 Energiegesetz"}
