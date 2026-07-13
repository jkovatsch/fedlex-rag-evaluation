"""
agent.py – Micro-GraphRAG Agent (Function Calling)
====================================================
Einzelner Agent mit Gemini Function Calling auf dem
Energiegesetz (SR 730.0). Findet den relevanten Artikel
mittels AKN-XML-Tools.

Verwendet generate_content mit multi-turn function calling.

Input:  Eine rechtliche Frage zum Energiegesetz
Output: {"output", "tool_calls", "tool_log", "usage", "eid"}
"""

import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
from pathlib import Path

from google import genai
from google.genai import types
from tools import AGENT_TOOLS, execute_tool
from config import LLM_MODEL as MODEL

# Timeout pro einzelnem API-Call (Sekunden)
API_CALL_TIMEOUT = 120
MAX_RETRIES = 2

SYSTEM_INSTRUCTION = """\
Du bist ein spezialisierter Agent für das Schweizer Energiegesetz (EnG, SR 730.0).

## Aufgabe

Gegeben eine rechtliche Frage: Finde den spezifischen Artikel im Energiegesetz,
der die Frage beantwortet.

## Vorgehen

1. **Schlüsselwörter aus der Frage extrahieren**: Identifiziere die inhaltlichen Kernbegriffe.
2. **`search_text` aufrufen**: Durchsuche den Gesetzestext nach diesen Begriffen.
3. **Treffer prüfen**: Verwende `get_article_text` um die vielversprechendsten Treffer zu lesen.
4. **Bis-Artikel prüfen (PFLICHT)**: Rufe IMMER `list_articles_by_prefix` auf, wenn der \
gefundene Artikel Buchstaben-Varianten haben könnte (z.B. art_7 → art_7a, art_7b). \
Viele Artikel haben bis/ter/quater-Varianten mit spezifischeren Regelungen.
5. **Kapitel/Abschnitt durchsuchen**: Verwende `get_section_articles` um alle Artikel \
eines Kapitels zu sehen, wenn die Frage sich auf ein Themengebiet bezieht.
6. **Falls nötig**: Verwende `get_document_structure` für die vollständige Artikelstruktur.

## Wichtig

- Beginne IMMER mit `search_text` – das ist effizienter als die ganze Struktur zu laden.
- Wenn der erste Suchbegriff nichts findet, probiere Synonyme oder verwandte Begriffe.
- Die eId eines Artikels folgt dem Muster: `art_5`, `art_14`, `art_14_a` (mit Buchstaben).
- Gib am Ende genau EINEN Artikel zurück (den relevantesten).
- Gib die eId IMMER auf Artikel-Ebene zurück (z.B. `art_5`, NICHT `art_5/para_3`).

## Ausgabeformat

```
Artikel: Art. N
eId: art_N
Begründung: [Kurze Erklärung warum dieser Artikel die Frage beantwortet]
```
"""


def _build_tools() -> list[types.Tool]:
    """Konvertiert die Tool-Deklarationen in Gemini types."""
    declarations = []
    for tool_def in AGENT_TOOLS:
        params = tool_def.get("parameters", {})
        properties = {}
        for pname, pdef in params.get("properties", {}).items():
            properties[pname] = types.Schema(
                type=pdef["type"].upper(),
                description=pdef.get("description", ""),
            )
        schema = types.Schema(
            type="OBJECT",
            properties=properties,
            required=params.get("required", []),
        ) if properties else None
        declarations.append(types.FunctionDeclaration(
            name=tool_def["name"],
            description=tool_def["description"],
            parameters=schema,
        ))
    return [types.Tool(function_declarations=declarations)]


GEMINI_TOOLS = _build_tools()


def _summarize_tool_result(name: str, arguments: dict, result_str: str) -> dict:
    """Erstellt einen kompakten Log-Eintrag für einen Tool-Call."""
    entry = {"tool": name}
    try:
        data = json.loads(result_str)
    except (json.JSONDecodeError, TypeError):
        data = None

    if name == "get_article_text":
        entry["article_eid"] = arguments.get("article_eid", "?")
        entry["found"] = data is not None and (not isinstance(data, dict) or "error" not in data)
    elif name == "search_text":
        entry["query"] = arguments.get("query", "?")
        entry["hits"] = len(data) if isinstance(data, list) else 0
    elif name == "list_articles_by_prefix":
        entry["prefix"] = arguments.get("article_prefix", "?")
        entry["articles"] = [a.get("eId", "?") for a in data] if isinstance(data, list) else []
    elif name == "get_section_articles":
        entry["section_eid"] = arguments.get("section_eid", "?")
        entry["articles"] = [a.get("eId", "?") for a in (data.get("articles", []) if isinstance(data, dict) else [])]
    elif name == "get_document_structure":
        entry["total_nodes"] = data.get("total_nodes", 0) if isinstance(data, dict) else 0

    return entry


def _load_env():
    """Lädt .env Datei falls vorhanden."""
    for env_path in [Path(__file__).parent / ".env", Path(__file__).parent.parent / ".env"]:
        if env_path.exists():
            for line in env_path.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    os.environ.setdefault(key.strip(), val.strip())


def _extract_eid(text: str) -> str | None:
    """Extrahiert die eId aus der Agent-Antwort."""
    m = re.search(r"eId:\s*(art_\S+)", text)
    return m.group(1) if m else None


def retrieve(question: str, client: genai.Client | None = None, max_turns: int = 15) -> dict:
    """Hauptfunktion: Frage → Agent → eId + Begründung."""
    if client is None:
        _load_env()
        client = genai.Client(
            api_key=os.environ.get("GOOGLE_API_KEY"),
            http_options={"timeout": 120_000},
        )

    t_start = time.time()
    tool_calls = 0
    tool_log = []
    input_tokens = 0
    output_tokens = 0

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        tools=GEMINI_TOOLS,
        temperature=0.0,
    )

    # Conversation history
    contents = [types.Content(role="user", parts=[types.Part.from_text(text=question)])]

    for turn in range(max_turns):
        # API-Call mit Timeout und Retry
        response = None
        for attempt in range(MAX_RETRIES + 1):
            try:
                with ThreadPoolExecutor(max_workers=1) as pool:
                    future = pool.submit(
                        client.models.generate_content,
                        model=MODEL,
                        contents=contents,
                        config=config,
                    )
                    response = future.result(timeout=API_CALL_TIMEOUT)
                break
            except FuturesTimeoutError:
                print(f"    ⏱️ API-Timeout (Versuch {attempt + 1}/{MAX_RETRIES + 1})", flush=True)
                if attempt == MAX_RETRIES:
                    raise TimeoutError(f"Gemini API timed out after {MAX_RETRIES + 1} attempts")
            except Exception as e:
                if attempt == MAX_RETRIES:
                    raise
                print(f"    ⚠️ API-Fehler (Versuch {attempt + 1}): {e}", flush=True)
                time.sleep(2 ** attempt)

        if response is None:
            raise RuntimeError("generate_content returned None after retries")

        if response.usage_metadata:
            input_tokens += response.usage_metadata.prompt_token_count or 0
            output_tokens += response.usage_metadata.candidates_token_count or 0

        if not response.candidates:
            print(f"    ⚠️ Leere Kandidaten in Turn {turn}, breche ab.", flush=True)
            return {
                "output": "⚠️ Leere API-Antwort (keine Kandidaten).",
                "eid": None,
                "tool_calls": tool_calls,
                "tool_log": tool_log,
                "timing_s": round(time.time() - t_start, 3),
                "usage": {
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "total_tokens": input_tokens + output_tokens,
                },
            }

        candidate = response.candidates[0]
        parts = candidate.content.parts

        # Check for function calls
        fc_parts = [p for p in parts if p.function_call]

        if not fc_parts:
            # Text response — done
            text = "\n".join(p.text for p in parts if p.text)
            eid = _extract_eid(text)
            return {
                "output": text,
                "eid": eid,
                "tool_calls": tool_calls,
                "tool_log": tool_log,
                "timing_s": round(time.time() - t_start, 3),
                "usage": {
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "total_tokens": input_tokens + output_tokens,
                },
            }

        # Add model's function call response to history
        contents.append(candidate.content)

        # Execute all function calls and build response parts
        response_parts = []
        for p in fc_parts:
            fc = p.function_call
            tool_calls += 1
            args = dict(fc.args) if fc.args else {}
            result_str = execute_tool(fc.name, args)
            tool_log.append(_summarize_tool_result(fc.name, args, result_str))
            try:
                parsed = json.loads(result_str)
                result_data = parsed if isinstance(parsed, dict) else {"results": parsed}
            except json.JSONDecodeError:
                result_data = {"result": result_str}
            response_parts.append(types.Part.from_function_response(
                name=fc.name,
                response=result_data,
            ))

        contents.append(types.Content(role="user", parts=response_parts))

    # Max turns erreicht
    return {
        "output": "⚠️ Max turns erreicht.",
        "eid": None,
        "tool_calls": tool_calls,
        "tool_log": tool_log,
        "timing_s": round(time.time() - t_start, 3),
        "usage": {
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
        },
    }


if __name__ == "__main__":
    _load_env()
    question = sys.argv[1] if len(sys.argv) > 1 else "Was ist der Zweck des Energiegesetzes?"
    print(f"Frage: {question}\n")

    result = retrieve(question)
    print(f"eId: {result['eid']}")
    print(f"Tool-Calls: {result['tool_calls']}")
    print(f"Zeit: {result['timing_s']}s")
    print(f"Tokens: {result['usage']['total_tokens']}")
    print(f"\n{result['output']}")
