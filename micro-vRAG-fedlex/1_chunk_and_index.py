"""
1_chunk_and_index.py – Parst das Energiegesetz (SR 730.0) und indexiert in ChromaDB
=====================================================================================
Einzelnes Skript: XML parsen → Artikel-Chunks → Gemini Embedding → ChromaDB.
"""

import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import chromadb
from google import genai
from tqdm import tqdm

DATA_DIR = Path(__file__).parent / "data"
XML_FILE = DATA_DIR / "xml" / "sr730_0_energiegesetz.xml"
CHUNKS_FILE = DATA_DIR / "chunks.jsonl"
CHROMA_DIR = DATA_DIR / "chroma_db"
COLLECTION_NAME = "eng_micro"
EMBEDDING_MODEL = "gemini-embedding-001"
BATCH_SIZE = 50

NS = "{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}"
CHUNK_TAGS = {"article", "section", "chapter"}


# ── Helpers ──────────────────────────────────────────────────────────

def _load_api_key() -> str:
    key = os.environ.get("GOOGLE_API_KEY", "")
    if not key:
        for env_path in [Path(__file__).parent / ".env", Path(__file__).parent.parent / ".env"]:
            if env_path.exists():
                for line in env_path.read_text().splitlines():
                    if line.startswith("GOOGLE_API_KEY="):
                        key = line.split("=", 1)[1].strip()
                        break
            if key:
                break
    if not key:
        print("FEHLER: GOOGLE_API_KEY nicht gefunden")
        sys.exit(1)
    return key


def _plain_text(el) -> str:
    parts = []
    if el.text:
        parts.append(el.text)
    for child in el:
        if not isinstance(child.tag, str):
            if child.tail:
                parts.append(child.tail)
            continue
        local = child.tag.replace(NS, "")
        if local == "authorialNote":
            if child.tail:
                parts.append(child.tail)
            continue
        parts.append(_plain_text(child))
        if child.tail:
            parts.append(child.tail)
    return "".join(parts)


def _extract_heading(el) -> str:
    parts = []
    for child in el:
        if not isinstance(child.tag, str):
            continue
        local = child.tag.replace(NS, "")
        if local in ("num", "heading"):
            parts.append(_plain_text(child).strip())
    return " ".join(parts)


def _ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


# ── 1. Parse XML → Chunks ───────────────────────────────────────────

def parse_xml() -> list[dict]:
    print(f"Parsing {XML_FILE.name} ...")
    tree = ET.parse(XML_FILE)
    root = tree.getroot()

    # Extrahiere Metadaten
    sr_number = ""
    title_text = ""
    for dn in root.iter(f"{NS}docNumber"):
        sr_number = _ws(_plain_text(dn))
    for dt in root.iter(f"{NS}docTitle"):
        title_text = _ws(_plain_text(dt))

    chunks = []
    seen_eids = set()

    for tag in CHUNK_TAGS:
        for el in root.iter(f"{NS}{tag}"):
            eid = el.get("eId", "")
            if eid in seen_eids:
                continue
            seen_eids.add(eid)

            heading = _extract_heading(el)
            text = _ws(_plain_text(el))

            if not text or len(text) < 30:
                continue

            chunks.append({
                "id": f"eng:{eid}" if eid else f"eng:{tag}_{len(chunks)}",
                "sr_number": sr_number,
                "title": title_text,
                "tag": tag,
                "eid": eid,
                "heading": heading,
                "text": text,
            })

    # Speichere als JSONL
    with open(CHUNKS_FILE, "w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print(f"  → {len(chunks)} Chunks extrahiert → {CHUNKS_FILE.name}")
    return chunks


# ── 2. Embed + Index ────────────────────────────────────────────────

def index_chunks(chunks: list[dict]):
    client = genai.Client(api_key=_load_api_key())

    # ChromaDB
    chroma = chromadb.PersistentClient(path=str(CHROMA_DIR))

    # Collection neu erstellen
    try:
        chroma.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    collection = chroma.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    print(f"Embedding + Indexierung ({len(chunks)} Chunks) ...")

    for i in tqdm(range(0, len(chunks), BATCH_SIZE)):
        batch = chunks[i : i + BATCH_SIZE]
        texts = [c["text"] for c in batch]

        result = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=texts,
        )

        ids = [c["id"] for c in batch]
        embeddings = [e.values for e in result.embeddings]
        documents = texts
        metadatas = [
            {
                "sr_number": c["sr_number"],
                "title": c["title"],
                "tag": c["tag"],
                "eid": c["eid"],
                "heading": c["heading"],
            }
            for c in batch
        ]

        collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )

    print(f"  → {collection.count()} Chunks in ChromaDB ({CHROMA_DIR.name})")


# ── Main ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    chunks = parse_xml()
    index_chunks(chunks)
    print("\nFertig! Micro vRAG Datenbank bereit.")
