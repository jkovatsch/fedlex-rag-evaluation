"""Re-export der Query-Pipeline-Funktionen aus 4_query.py für den Server-Import."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_query", Path(__file__).parent / "4_query.py")
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

get_client = _mod.get_client
retrieve_chunks = _mod.retrieve_chunks
rank_documents = _mod.rank_documents
build_prompt = _mod.build_prompt
query_rag = _mod.query_rag

SYSTEM_PROMPT = _mod.SYSTEM_PROMPT
CHROMA_DIR = _mod.CHROMA_DIR
COLLECTION_NAME = _mod.COLLECTION_NAME
LLM_MODEL = _mod.LLM_MODEL
EMBEDDING_MODEL = _mod.EMBEDDING_MODEL
