"""
Norm-Finder Agent – Identifiziert relevante Schweizer Bundesgesetze
====================================================================
Verwendet JOLux-Tools (SPARQL) um Gesetze nach Suchbegriffen aus der
Recherche-Strategie zu finden und deren Metadaten zu sammeln.

Input:  Recherche-Prompt mit Suchbegriffen (vom Orchestrator/Planner)
Output: Liste relevanter Erlasse mit ELI-URI, SR-Nr., Titel, XML-URL, Status
Tools:  NORM_FINDER_TOOLS (12 JOLux)
"""

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

from google import genai
from src.agents.tool_definitions import NORM_FINDER_TOOLS, execute_tool, was_cached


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


SYSTEM_INSTRUCTION = (Path(__file__).parent / "instructions" / "norm_finder.md").read_text()
from config import LLM_MODEL as MODEL


def run(prompt: str, client: genai.Client | None = None, max_turns: int = 15, on_event=None) -> dict:
    """Führt den Norm-Finder Agent aus.

    Returns: {"interaction_id": str, "output": str, "tool_calls": int}
    """
    if client is None:
        client = genai.Client(http_options={"timeout": 120_000})

    interaction = client.interactions.create(
        model=MODEL,
        input=prompt,
        tools=NORM_FINDER_TOOLS,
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
                on_event({"type": "tool_call", "agent": "norm_finder", "tool": fc.name, "args_preview": args_preview, "call_number": tool_calls})
            result = execute_tool(fc.name, fc.arguments)
            cached = was_cached()
            if on_event:
                result_preview = result[:300] if isinstance(result, str) else json.dumps(result, ensure_ascii=False)[:300]
                on_event({"type": "tool_result", "agent": "norm_finder", "tool": fc.name, "result_preview": result_preview, "result_chars": len(str(result)), "cached": cached})
            function_results.append({
                "type": "function_result",
                "name": fc.name,
                "call_id": fc.id,
                "result": result,
            })

        interaction = client.interactions.create(
            model=MODEL,
            previous_interaction_id=interaction.id,
            tools=NORM_FINDER_TOOLS,
            system_instruction=SYSTEM_INSTRUCTION,
            input=function_results,
        )
        _add_usage(usage_acc, _extract_usage(interaction))

    return {"interaction_id": interaction.id, "output": "⚠️ Max turns erreicht.", "tool_calls": tool_calls, "usage": usage_acc}


if __name__ == "__main__":
    print("=== Norm-Finder Agent Test ===\n")
    result = run(
        "Suche nach dem Energiegesetz (EnG) und der Energieverordnung (EnV). "
        "Finde deren Metadaten inkl. XML-URLs und prüfe ob sie in Kraft sind."
    )
    print(f"Tool-Calls: {result['tool_calls']}")
    print(f"\n{result['output']}")
