#!/usr/bin/env python3
"""Lokaler Offline-Check für macro-vRAG-fedlex.

Prüft, ob die Teilprojekt-Struktur, Build-Artefakte und lokale Abhängigkeiten
vorhanden sind, ohne API-Calls an Gemini auszuführen.

Usage:
  python macro-vRAG-fedlex/health_check.py
  python macro-vRAG-fedlex/health_check.py --json
  python macro-vRAG-fedlex/health_check.py --strict
"""

from __future__ import annotations

import argparse
import importlib
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path


APP_ROOT = Path(__file__).resolve().parent
WORKSPACE_ROOT = APP_ROOT.parent
DATA_DIR = APP_ROOT / "data"
XML_DIR = DATA_DIR / "xml"
CHUNKS_DIR = DATA_DIR / "chunks"
CHUNKS_FILE = CHUNKS_DIR / "chunks.jsonl"
EMBED_STATE_FILE = CHUNKS_DIR / "embed_state.json"
VECTOR_DB_DIR = DATA_DIR / "vector_db"
VECTOR_DB_SQLITE = VECTOR_DB_DIR / "chroma.sqlite3"
CURRENT_PYTHON = Path(sys.executable).absolute()

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BOLD = "\033[1m"
RESET = "\033[0m"

REQUIRED_PATHS = [
    ("Datei", APP_ROOT / "requirements.txt"),
    ("Datei", APP_ROOT / "config.py"),
    ("Datei", APP_ROOT / "4_query.py"),
    ("Datei", APP_ROOT / "query_pipeline.py"),
    ("Datei", APP_ROOT / "server.py"),
    ("Datei", APP_ROOT / "data" / "chunks" / "chunk_strategie" / "1_chunk.py"),
    ("Datei", APP_ROOT / "data" / "chunks" / "chunk_strategie" / "2_embed.py"),
    ("Datei", APP_ROOT / "data" / "chunks" / "chunk_strategie" / "STRATEGY.md"),
    ("Ordner", XML_DIR),
    ("Ordner", CHUNKS_DIR),
    ("Ordner", VECTOR_DB_DIR),
]

PYTHON_MODULES = {
    "requests": "requests",
    "chromadb": "chromadb",
    "google-genai": "google.genai",
    "tqdm": "tqdm",
}


def _candidate_pythons() -> list[Path]:
    candidates = [
        CURRENT_PYTHON,
        WORKSPACE_ROOT / "venv" / "bin" / "python",
        WORKSPACE_ROOT / ".venv" / "bin" / "python",
        APP_ROOT / "venv" / "bin" / "python",
        APP_ROOT / ".venv" / "bin" / "python",
    ]
    unique: list[Path] = []
    seen: set[Path] = set()
    for candidate in candidates:
        absolute = candidate.absolute()
        if candidate.exists() and absolute not in seen:
            seen.add(absolute)
            unique.append(absolute)
    return unique


PROJECT_PYTHONS = _candidate_pythons()


def color(level: str) -> str:
    if level == "ok":
        return GREEN
    if level == "warn":
        return YELLOW
    return RED


def symbol(level: str) -> str:
    if level == "ok":
        return "✓"
    if level == "warn":
        return "⚠"
    return "✗"


def add_result(results: list[dict], level: str, check: str, message: str, **extra):
    entry = {"level": level, "check": check, "message": message}
    if extra:
        entry.update(extra)
    results.append(entry)


def print_header(title: str):
    print(f"\n{BOLD}{'─' * 60}{RESET}")
    print(f"{BOLD}{title}{RESET}")
    print(f"{BOLD}{'─' * 60}{RESET}")


def print_results(title: str, entries: list[dict]):
    print_header(title)
    for entry in entries:
        col = color(entry["level"])
        sym = symbol(entry["level"])
        print(f"  {col}{sym}{RESET} {entry['message']}")


def module_available(module_name: str) -> bool:
    return importlib.util.find_spec(module_name) is not None


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(WORKSPACE_ROOT))
    except ValueError:
        return str(path)


def module_available_in_python(module_name: str, python_executable: Path) -> bool:
    code = (
        "import importlib.util, sys; "
        f"sys.exit(0 if importlib.util.find_spec({module_name!r}) else 1)"
    )
    try:
        completed = subprocess.run(
            [str(python_executable), "-c", code],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except Exception:
        return False
    return completed.returncode == 0


def find_python_with_module(module_name: str, *, exclude_current: bool = False) -> Path | None:
    for python_executable in PROJECT_PYTHONS:
        if exclude_current and python_executable == CURRENT_PYTHON:
            continue
        if module_available_in_python(module_name, python_executable):
            return python_executable
    return None


def preferred_project_python() -> Path | None:
    for candidate in PROJECT_PYTHONS:
        if candidate != CURRENT_PYTHON:
            return candidate
    return CURRENT_PYTHON if CURRENT_PYTHON.exists() else None


def query_chroma_count_with_python(python_executable: Path) -> int:
    code = (
        "import chromadb, json, sys; "
        "client = chromadb.PersistentClient(path=sys.argv[1]); "
        "collection = client.get_collection(sys.argv[2]); "
        "print(json.dumps({'count': collection.count()}))"
    )
    completed = subprocess.run(
        [str(python_executable), "-c", code, str(VECTOR_DB_DIR), "fedlex"],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    if completed.returncode != 0:
        stderr = (completed.stderr or completed.stdout or "").strip()
        raise RuntimeError(stderr or "Chroma-Subprozess fehlgeschlagen")
    payload = json.loads(completed.stdout.strip())
    return int(payload["count"])


def count_lines(path: Path) -> int:
    with path.open("r", encoding="utf-8") as handle:
        return sum(1 for _ in handle)


def read_first_chunk(path: Path) -> dict | None:
    with path.open("r", encoding="utf-8") as handle:
        first_line = handle.readline().strip()
    if not first_line:
        return None
    return json.loads(first_line)


def parse_env_files() -> dict[str, str]:
    values: dict[str, str] = {}
    for env_file in (APP_ROOT / ".env", WORKSPACE_ROOT / ".env"):
        if not env_file.exists():
            continue
        for line in env_file.read_text(encoding="utf-8").splitlines():
            raw = line.strip()
            if not raw or raw.startswith("#") or "=" not in raw:
                continue
            key, _, value = raw.partition("=")
            values.setdefault(key.strip(), value.strip())
    return values


def check_paths() -> list[dict]:
    results: list[dict] = []
    for kind, path in REQUIRED_PATHS:
        if path.exists():
            rel = path.relative_to(APP_ROOT)
            add_result(results, "ok", "paths", f"{kind} vorhanden: {rel}")
        else:
            rel = path.relative_to(APP_ROOT)
            add_result(results, "error", "paths", f"{kind} fehlt: {rel}")

    metadata_file = DATA_DIR / "metadata.jsonl"
    if metadata_file.exists():
        add_result(results, "ok", "paths", "Optionale Metadatei vorhanden: data/metadata.jsonl")
    else:
        add_result(results, "warn", "paths", "Optionale Metadatei fehlt: data/metadata.jsonl (Chunking faellt auf XML-Titel/FRBR zurueck)")

    return results


def check_environment() -> list[dict]:
    results: list[dict] = []
    env_values = parse_env_files()
    preferred_python = preferred_project_python()

    add_result(results, "ok", "env", f"Aktueller Interpreter: {display_path(CURRENT_PYTHON)}")
    if preferred_python and preferred_python != CURRENT_PYTHON:
        add_result(
            results,
            "warn",
            "env",
            f"Empfohlener Projekt-Interpreter: {display_path(preferred_python)}",
        )

    if os.environ.get("GOOGLE_API_KEY"):
        add_result(results, "ok", "env", "GOOGLE_API_KEY ist als Umgebungsvariable gesetzt")
    elif env_values.get("GOOGLE_API_KEY"):
        add_result(results, "ok", "env", "GOOGLE_API_KEY wurde in einer .env-Datei gefunden")
    else:
        add_result(results, "warn", "env", "GOOGLE_API_KEY fehlt (lokale Presence-Checks gehen trotzdem, Query/Embedding jedoch nicht)")

    for label, module_name in PYTHON_MODULES.items():
        if module_available(module_name):
            add_result(results, "ok", "env", f"Python-Modul importierbar: {label}")
        else:
            fallback_python = find_python_with_module(module_name, exclude_current=True)
            if fallback_python is not None:
                add_result(
                    results,
                    "warn",
                    "env",
                    f"Python-Modul fehlt im aktuellen Interpreter: {label} (vorhanden in {display_path(fallback_python)})",
                )
            else:
                add_result(results, "error", "env", f"Python-Modul fehlt: {label}")

    return results


def check_xml_corpus() -> list[dict]:
    results: list[dict] = []
    total_xml = 0
    for collection in ("cc", "oc", "fga"):
        collection_dir = XML_DIR / collection
        if not collection_dir.exists():
            add_result(results, "warn", "xml", f"Collection-Ordner fehlt: data/xml/{collection}")
            continue
        count = sum(1 for _ in collection_dir.glob("*.xml"))
        total_xml += count
        level = "ok" if count > 0 else "warn"
        add_result(results, level, "xml", f"XML-Dateien in {collection}: {count:,}", count=count, collection=collection)

    if XML_DIR.exists():
        if total_xml > 0:
            add_result(results, "ok", "xml", f"XML-Korpus gesamt: {total_xml:,} Dateien", count=total_xml)
        else:
            add_result(results, "error", "xml", "XML-Ordner vorhanden, aber keine XML-Dateien gefunden")

    return results


def check_chunks() -> list[dict]:
    results: list[dict] = []

    if not CHUNKS_FILE.exists():
        add_result(results, "error", "chunks", "Chunks-Datei fehlt: data/chunks/chunks.jsonl")
        return results

    line_count = count_lines(CHUNKS_FILE)
    if line_count == 0:
        add_result(results, "error", "chunks", "Chunks-Datei ist leer: data/chunks/chunks.jsonl")
        return results

    add_result(results, "ok", "chunks", f"Chunks-Datei vorhanden: {line_count:,} Zeilen", line_count=line_count)

    try:
        first_chunk = read_first_chunk(CHUNKS_FILE)
    except Exception as exc:
        add_result(results, "error", "chunks", f"Erste JSONL-Zeile konnte nicht gelesen werden: {exc}")
        return results

    if not isinstance(first_chunk, dict):
        add_result(results, "error", "chunks", "Erster Chunk ist kein JSON-Objekt")
        return results

    required_keys = {"id", "collection", "eli", "tag", "text", "text_chars"}
    missing = sorted(required_keys - set(first_chunk))
    if missing:
        add_result(results, "error", "chunks", f"Chunk-Schema unvollstaendig, fehlende Felder: {', '.join(missing)}")
    else:
        add_result(results, "ok", "chunks", "Chunk-Schema ist plausibel")

    if EMBED_STATE_FILE.exists():
        try:
            state = json.loads(EMBED_STATE_FILE.read_text(encoding="utf-8"))
        except Exception as exc:
            add_result(results, "error", "chunks", f"embed_state.json unlesbar: {exc}")
        else:
            processed = int(state.get("processed", 0))
            total = int(state.get("total", 0))
            if total == line_count and processed == total:
                add_result(results, "ok", "chunks", f"Embedding-State konsistent: {processed:,}/{total:,} verarbeitet")
            elif total == line_count:
                add_result(results, "warn", "chunks", f"Embedding-State unvollstaendig: {processed:,}/{total:,} verarbeitet")
            else:
                add_result(results, "warn", "chunks", f"Embedding-State weicht von chunks.jsonl ab: state.total={total:,}, chunks={line_count:,}")
    else:
        add_result(results, "warn", "chunks", "embed_state.json fehlt")

    return results


def check_vector_db() -> list[dict]:
    results: list[dict] = []

    if not VECTOR_DB_DIR.exists():
        add_result(results, "error", "vector_db", "Vektor-DB-Ordner fehlt: data/vector_db")
        return results

    if VECTOR_DB_SQLITE.exists():
        size_gb = VECTOR_DB_SQLITE.stat().st_size / (1024 ** 3)
        add_result(results, "ok", "vector_db", f"Chroma-SQLite vorhanden: {size_gb:.2f} GB", size_bytes=VECTOR_DB_SQLITE.stat().st_size)
    else:
        add_result(results, "warn", "vector_db", "chroma.sqlite3 fehlt in data/vector_db")

    segment_dirs = [p for p in VECTOR_DB_DIR.iterdir() if p.is_dir()]
    if segment_dirs:
        add_result(results, "ok", "vector_db", f"Chroma-Segmentordner vorhanden: {len(segment_dirs)}")
    else:
        add_result(results, "warn", "vector_db", "Keine Chroma-Segmentordner gefunden")

    try:
        if module_available("chromadb"):
            chromadb = importlib.import_module("chromadb")
            client = chromadb.PersistentClient(path=str(VECTOR_DB_DIR))
            collection = client.get_collection("fedlex")
            count = collection.count()
        else:
            fallback_python = find_python_with_module("chromadb", exclude_current=True)
            if fallback_python is None:
                add_result(results, "warn", "vector_db", "chromadb nicht importierbar, Collection-Check wurde uebersprungen")
                return results
            add_result(
                results,
                "warn",
                "vector_db",
                f"Collection-Check wird ueber {display_path(fallback_python)} ausgefuehrt",
            )
            count = query_chroma_count_with_python(fallback_python)
    except Exception as exc:
        add_result(results, "error", "vector_db", f"Chroma-Collection 'fedlex' nicht lesbar: {exc}")
        return results

    add_result(results, "ok", "vector_db", f"Chroma-Collection 'fedlex' lesbar: {count:,} Eintraege", count=count)

    if CHUNKS_FILE.exists():
        try:
            line_count = count_lines(CHUNKS_FILE)
        except Exception:
            line_count = None
        if line_count is not None and count != line_count:
            add_result(results, "warn", "vector_db", f"Collection-Groesse weicht von chunks.jsonl ab: DB={count:,}, chunks={line_count:,}")
        elif line_count is not None:
            add_result(results, "ok", "vector_db", "Collection-Groesse passt zu chunks.jsonl")

    return results


def summarize(all_results: list[dict]) -> dict:
    errors = sum(1 for entry in all_results if entry["level"] == "error")
    warnings = sum(1 for entry in all_results if entry["level"] == "warn")
    oks = sum(1 for entry in all_results if entry["level"] == "ok")
    return {"ok": oks, "warnings": warnings, "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser(description="Offline-Check fuer macro-vRAG-fedlex")
    parser.add_argument("--json", action="store_true", help="Ergebnis als JSON ausgeben")
    parser.add_argument("--strict", action="store_true", help="Warnings als Fehler behandeln")
    args = parser.parse_args()

    sections = {
        "1. Struktur": check_paths(),
        "2. Umgebung": check_environment(),
        "3. XML-Korpus": check_xml_corpus(),
        "4. Chunks": check_chunks(),
        "5. Vektor-DB": check_vector_db(),
    }

    all_results = [entry for entries in sections.values() for entry in entries]
    summary = summarize(all_results)

    if args.json:
        print(json.dumps({"summary": summary, "sections": sections}, ensure_ascii=False, indent=2))
    else:
        print(f"{BOLD}macro-vRAG-fedlex – Local Health Check{RESET}")
        print(f"Pfad: {APP_ROOT}")
        for title, entries in sections.items():
            print_results(title, entries)

        print_header("Zusammenfassung")
        print(f"  {GREEN}OK{RESET}:        {summary['ok']}")
        print(f"  {YELLOW}Warnings{RESET}:  {summary['warnings']}")
        print(f"  {RED}Fehler{RESET}:    {summary['errors']}")

    if summary["errors"] > 0:
        return 1
    if args.strict and summary["warnings"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())