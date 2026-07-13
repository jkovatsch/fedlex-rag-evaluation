"""Lokale Config — delegiert an zentrale Workspace-Konfiguration."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "_root_config", Path(__file__).resolve().parent.parent / "config.py"
)
_root = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_root)

LLM_MODEL = _root.LLM_MODEL
LLM_PRIMARY = _root.LLM_PRIMARY
LLM_LITE = _root.LLM_LITE
EMBEDDING_MODEL = _root.EMBEDDING_MODEL
ALL_MODELS = _root.ALL_MODELS
