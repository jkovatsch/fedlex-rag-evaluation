"""
micro_finder.py – Micro-Finder: Findet den relevanten Artikel
===============================================================
Verwendet AKN/XML-Tools (search_text, get_article_text,
get_document_structure) um den passenden Artikel zu finden.

Input:  Frage + ELI-URI + XML-URL (vom Macro-Finder)
Output: {"interaction_id", "output", "tool_calls"}
"""

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from google import genai
from src.tools_micro import MICRO_FINDER_TOOLS, execute_tool
from src.config import MODEL

SYSTEM_INSTRUCTION = (Path(__file__).parent / "instructions" / "micro_finder.md").read_text()


def _summarize_tool_result(name: str, arguments: dict, result_str: str) -> dict:
    """Erstellt einen kompakten Log-Eintrag für einen Tool-Call."""
    entry = {"tool": name}
    try:
        data = json.loads(result_str)
    except (json.JSONDecodeError, TypeError):
        data = None

    if name == "get_article_text":
        entry["article_eid"] = arguments.get("article_eid", "?")
        entry["found"] = data is not None and not isinstance(data, dict) or (isinstance(data, dict) and "error" not in data)
    elif name == "search_text":
        entry["query"] = arguments.get("query", "?")
        entry["hits"] = len(data) if isinstance(data, list) else 0
    elif name == "list_articles_by_prefix":
        entry["prefix"] = arguments.get("article_prefix", "?")
        entry["articles"] = [a.get("eId", "?") for a in data] if isinstance(data, list) else []
    elif name == "get_section_articles":
        entry["section_eid"] = arguments.get("section_eid", "?")
        entry["articles"] = [a.get("eId", "?") for a in data] if isinstance(data, list) else []
    elif name == "get_document_structure":
        entry["total_nodes"] = data.get("total_nodes", 0) if isinstance(data, dict) else 0
    elif name == "get_all_references":
        entry["count"] = len(data) if isinstance(data, list) else 0

    return entry


def run(prompt: str, client: genai.Client, previous_interaction_id: str | None = None, max_turns: int = 15) -> dict:
    kwargs = {
        "model": MODEL,
        "input": prompt,
        "tools": MICRO_FINDER_TOOLS,
        "system_instruction": SYSTEM_INSTRUCTION,
    }
    if previous_interaction_id:
        kwargs["previous_interaction_id"] = previous_interaction_id

    interaction = client.interactions.create(**kwargs)

    tool_calls = 0
    tool_log = []
    input_tokens = 0
    output_tokens = 0

    def _acc_usage(ix):
        nonlocal input_tokens, output_tokens
        if ix.usage:
            input_tokens += ix.usage.total_input_tokens or 0
            output_tokens += ix.usage.total_output_tokens or 0

    _acc_usage(interaction)

    for _ in range(max_turns):
        if not interaction.outputs:
            usage = {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": input_tokens + output_tokens}
            return {"interaction_id": interaction.id, "output": "⚠️ Keine Antwort vom Modell.", "tool_calls": tool_calls, "tool_log": tool_log, "usage": usage}

        function_calls = [o for o in interaction.outputs if o.type == "function_call"]

        if not function_calls:
            text = "\n".join(o.text for o in interaction.outputs if o.type == "text")
            usage = {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": input_tokens + output_tokens}
            return {"interaction_id": interaction.id, "output": text, "tool_calls": tool_calls, "tool_log": tool_log, "usage": usage}

        function_results = []
        for fc in function_calls:
            tool_calls += 1
            result = execute_tool(fc.name, fc.arguments)
            tool_log.append(_summarize_tool_result(fc.name, fc.arguments, result))
            function_results.append({
                "type": "function_result",
                "name": fc.name,
                "call_id": fc.id,
                "result": result,
            })

        interaction = client.interactions.create(
            model=MODEL,
            previous_interaction_id=interaction.id,
            tools=MICRO_FINDER_TOOLS,
            system_instruction=SYSTEM_INSTRUCTION,
            input=function_results,
        )
        _acc_usage(interaction)

    usage = {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": input_tokens + output_tokens}
    return {"interaction_id": interaction.id, "output": "⚠️ Max turns erreicht.", "tool_calls": tool_calls, "tool_log": tool_log, "usage": usage}


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / ".env")
    client = genai.Client()
    result = run(
        "Frage: Was ist der Zweck des Energiegesetzes?\n\n"
        "Gesetz: Energiegesetz (SR 730.0)\n"
        "ELI-URI: https://fedlex.data.admin.ch/eli/cc/2017/762\n"
        "XML-URL: https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2017/762/20250101/de/xml/fedlex-data-admin-ch-eli-cc-2017-762-20250101-de-xml-1.xml",
        client,
    )
    print(f"Tool-Calls: {result['tool_calls']}")
    print(f"\n{result['output']}")
