"""
Zentrale Modell-Konfiguration für die Fedlex RAG Evaluation.

Alle RAG-Systeme und Evaluation-Skripte importieren die Modellnamen von hier.
Modellwechsel (z.B. Flash ↔ Flash Lite) nur an dieser Stelle nötig.

Usage (aus RAG-Systemen):
    from config import LLM_MODEL, EMBEDDING_MODEL

Usage (aus Evaluation-Skripten):
    from config import LLM_PRIMARY, LLM_LITE, EMBEDDING_MODEL
"""

# ── Reasoning / Generation LLMs ──────────────────────────────────
LLM_PRIMARY = "gemini-3-flash-preview"
LLM_LITE = "gemini-3.1-flash-lite-preview"

# ── Aktives Modell (von RAG-Systemen verwendet) ──────────────────
# Für Modellwechsel: LLM_PRIMARY ↔ LLM_LITE austauschen
LLM_MODEL = LLM_PRIMARY

# ── Embedding (konstant über alle Experimente) ────────────────────
EMBEDDING_MODEL = "gemini-embedding-001"

# ── Alle Modelle als Liste (für Health Checks) ───────────────────
ALL_MODELS = [LLM_PRIMARY, LLM_LITE]
