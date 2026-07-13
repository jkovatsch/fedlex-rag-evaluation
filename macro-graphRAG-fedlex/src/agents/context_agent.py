"""
Context Agent – Historischer und systematischer Kontext
========================================================
Prüft Änderungshistorien, Zitierungen und Geltungsstatus der
identifizierten Normen via JOLux-Tools (SPARQL).

Input:  Normen-Liste (vom Norm-Finder) mit relevanten Artikeln
Output: Geltungsstatus, Änderungshistorie, Zitierungen, Revisionen
Tools:  CONTEXT_AGENT_TOOLS (12 JOLux)
"""

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

from google import genai
from src.agents.tool_definitions import CONTEXT_AGENT_TOOLS, execute_tool, was_cached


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


SYSTEM_INSTRUCTION = (Path(__file__).parent / "instructions" / "context_agent.md").read_text()
from config import LLM_MODEL as MODEL


def run(prompt: str, client: genai.Client | None = None, max_turns: int = 15, on_event=None) -> dict:
    """Führt den Context Agent aus.

    Returns: {"interaction_id": str, "output": str, "tool_calls": int}
    """
    if client is None:
        client = genai.Client()

    interaction = client.interactions.create(
        model=MODEL,
        input=prompt,
        tools=CONTEXT_AGENT_TOOLS,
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
                on_event({"type": "tool_call", "agent": "context_agent", "tool": fc.name, "args_preview": args_preview, "call_number": tool_calls})
            result = execute_tool(fc.name, fc.arguments)
            cached = was_cached()
            if on_event:
                result_preview = result[:300] if isinstance(result, str) else json.dumps(result, ensure_ascii=False)[:300]
                on_event({"type": "tool_result", "agent": "context_agent", "tool": fc.name, "result_preview": result_preview, "result_chars": len(str(result)), "cached": cached})
            function_results.append({
                "type": "function_result",
                "name": fc.name,
                "call_id": fc.id,
                "result": result,
            })

        interaction = client.interactions.create(
            model=MODEL,
            previous_interaction_id=interaction.id,
            tools=CONTEXT_AGENT_TOOLS,
            system_instruction=SYSTEM_INSTRUCTION,
            input=function_results,
        )
        _add_usage(usage_acc, _extract_usage(interaction))

    return {"interaction_id": interaction.id, "output": "⚠️ Max turns erreicht.", "tool_calls": tool_calls, "usage": usage_acc}


if __name__ == "__main__":
    print("=== Context Agent Test ===\n")
    result = run(
        "Prüfe den historischen Kontext für folgende Normen:\n\n"
        "- EnG (SR 730.0): ELI https://fedlex.data.admin.ch/eli/cc/2017/762\n"
        "  Relevante Artikel: Art. 19 (Einspeisevergütung)\n\n"
        "Prüfe: Geltungsstatus, letzte Änderungen, Zitierungen."
    )
    print(f"Tool-Calls: {result['tool_calls']}")
    print(f"\n{result['output']}")
