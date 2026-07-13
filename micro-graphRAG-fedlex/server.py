"""
server.py – FastAPI-Wrapper für den Micro GraphRAG Agent (Energiegesetz)
=========================================================================
Start:  uvicorn server:app --port 8004 --reload
"""

import os
import time
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from google import genai

# .env laden
for env_path in [Path(__file__).parent / ".env", Path(__file__).parent.parent / ".env"]:
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ.setdefault(key.strip(), val.strip())

from agent import retrieve

# Globals
_client = None


def _init():
    global _client
    if _client is None:
        _client = genai.Client(
            api_key=os.environ.get("GOOGLE_API_KEY"),
            http_options={"timeout": 120_000},
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    _init()
    yield

app = FastAPI(title="Micro GraphRAG – Energiegesetz", lifespan=lifespan)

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

    result = retrieve(req.message, _client)

    sources = []
    if result["eid"]:
        sources.append({"eid": result["eid"], "tool_calls": result["tool_calls"]})
    for entry in result["tool_log"]:
        sources.append(entry)

    return ChatResponse(
        answer=result["output"],
        sources=sources,
        timing={
            "agent_s": result["timing_s"],
            "tool_calls": result["tool_calls"],
            "tokens": result["usage"]["total_tokens"],
        },
    )


@app.get("/health")
async def health():
    return {"status": "ok", "system": "micro-graphrag", "law": "SR 730.0 Energiegesetz"}
