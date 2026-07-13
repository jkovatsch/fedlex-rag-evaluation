"""
Rule Extractor Agent – Extrahiert Tatbestand und Rechtsfolge
=============================================================
Liest Gesetzestexte via AKN-Tools + Extended Bridge und extrahiert
den juristischen Kern: Tatbestand (Voraussetzungen) und Rechtsfolge.

AKN-Ergebnisse werden via Middleware als Markdown geliefert (Token-Reduktion).

Input:  Normen-Liste (vom Norm-Finder) + Rechtsfrage
Output: Tatbestand, Rechtsfolge, Quellenangaben, Querverweise
Tools:  RULE_EXTRACTOR_TOOLS (5 AKN + 5 Bridge)
"""

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

from google import genai
from src.agents.tool_definitions import RULE_EXTRACTOR_TOOLS, execute_tool, was_cached, cache_get, cache_put, record_source
import src.backend.akn_middleware as mw


def _extract_usage(interaction) -> dict:
    """Extrahiert Token-Verbrauch aus einem Interaction-Objekt."""
    u = interaction.usage
    if u is None:
        return {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
    return {
        "input_tokens": u.total_input_tokens or 0,
        "output_tokens": u.total_output_tokens or 0,
        "total_tokens": u.total_tokens or 0,
    }


def _add_usage(acc: dict, new: dict):
    """Akkumuliert Token-Verbrauch."""
    for k in ("input_tokens", "output_tokens", "total_tokens"):
        acc[k] = acc.get(k, 0) + new.get(k, 0)


SYSTEM_INSTRUCTION = (Path(__file__).parent / "instructions" / "rule_extractor.md").read_text()
from config import LLM_MODEL as MODEL

# AKN Tools → Middleware (Markdown statt JSON für Token-Reduktion)
_MIDDLEWARE = {
    "get_document_structure": lambda **kw: mw.structure_to_markdown(kw["eli_uri"], kw["xml_url"]),
    "get_article_text": lambda **kw: mw.article_to_markdown(kw["eli_uri"], kw["xml_url"], kw["article_eid"]),
    "get_all_references": lambda **kw: mw.references_to_markdown(kw["eli_uri"], kw["xml_url"]),
    "search_text": lambda **kw: mw.search_to_markdown(kw["eli_uri"], kw["xml_url"], kw["query"]),
    "get_readable_document": lambda **kw: mw.readable_to_markdown(kw["eli_uri"], kw["xml_url"]),
}


def _execute(name: str, arguments: dict) -> str:
    """Führt Tool aus: AKN via Middleware, Bridge via Dispatcher. Nutzt Arbeitsmappe."""
    if name in _MIDDLEWARE:
        hit = cache_get(name, arguments)
        if hit is not None:
            return hit
        try:
            result = _MIDDLEWARE[name](**arguments)
            if len(result) > 30000:
                result = result[:30000] + "... [truncated]"
            cache_put(name, arguments, result)
            record_source(name, arguments, result)
            return result
        except Exception as e:
            return json.dumps({"error": str(e)})
    return execute_tool(name, arguments)


def run(prompt: str, client: genai.Client | None = None, max_turns: int = 20, on_event=None) -> dict:
    """Führt den Rule Extractor Agent aus.

    Returns: {"interaction_id": str, "output": str, "tool_calls": int}
    """
    if client is None:
        client = genai.Client(http_options={"timeout": 120_000})

    interaction = client.interactions.create(
        model=MODEL,
        input=prompt,
        tools=RULE_EXTRACTOR_TOOLS,
        system_instruction=SYSTEM_INSTRUCTION,
    )

    tool_calls = 0
    usage_acc = _extract_usage(interaction)
    for turn in range(max_turns):
        function_calls = [o for o in interaction.outputs if o.type == "function_call"]

        if not function_calls:
            text = "\n".join(o.text for o in interaction.outputs if o.type == "text")
            return {"interaction_id": interaction.id, "output": text, "tool_calls": tool_calls, "usage": usage_acc}

        function_results = []
        for fc in function_calls:
            tool_calls += 1
            if on_event:
                args_preview = json.dumps(fc.arguments, ensure_ascii=False)[:200] if fc.arguments else '{}'
                on_event({"type": "tool_call", "agent": "rule_extractor", "tool": fc.name, "args_preview": args_preview, "call_number": tool_calls})
            result = _execute(fc.name, fc.arguments)
            cached = was_cached()
            if on_event:
                result_preview = result[:300] if isinstance(result, str) else json.dumps(result, ensure_ascii=False)[:300]
                on_event({"type": "tool_result", "agent": "rule_extractor", "tool": fc.name, "result_preview": result_preview, "result_chars": len(str(result)), "cached": cached})
            function_results.append({
                "type": "function_result",
                "name": fc.name,
                "call_id": fc.id,
                "result": result,
            })

        interaction = client.interactions.create(
            model=MODEL,
            previous_interaction_id=interaction.id,
            tools=RULE_EXTRACTOR_TOOLS,
            system_instruction=SYSTEM_INSTRUCTION,
            input=function_results,
        )
        _add_usage(usage_acc, _extract_usage(interaction))

    return {"interaction_id": interaction.id, "output": "⚠️ Max turns erreicht.", "tool_calls": tool_calls, "usage": usage_acc}


if __name__ == "__main__":
    print("=== Rule Extractor Agent Test ===\n")
    result = run(
        "Rechtsfrage: Welche Voraussetzungen gelten für die Einspeisevergütung nach dem Energiegesetz?\n\n"
        "Relevante Normen:\n"
        "- EnG (SR 730.0): ELI https://fedlex.data.admin.ch/eli/cc/2017/762\n"
        "  XML-URL: https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2017/762/20250101/de/xml/fedlex-data-admin-ch-eli-cc-2017-762-20250101-de-xml-1.xml\n\n"
        "Suche nach den relevanten Artikeln zu 'Einspeisevergütung' und extrahiere Tatbestand und Rechtsfolge."
    )
    print(f"Tool-Calls: {result['tool_calls']}")
    print(f"\n{result['output']}")
