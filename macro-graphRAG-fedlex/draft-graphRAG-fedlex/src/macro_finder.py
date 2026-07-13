"""
macro_finder.py – Macro-Finder: Identifiziert das relevante Gesetz
===================================================================
Verwendet JOLux/SPARQL (search_law, get_law_metadata, get_law_versions, ...)
um aus einer Frage das passende Gesetz zu finden.

Input:  Rechtliche Frage
Output: {"interaction_id", "output", "tool_calls"}
"""

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from google import genai
from src.tools_macro import MACRO_FINDER_TOOLS, execute_tool
from src.config import MODEL

SYSTEM_INSTRUCTION = (Path(__file__).parent / "instructions" / "macro_finder.md").read_text()


def run(prompt: str, client: genai.Client, previous_interaction_id: str | None = None, max_turns: int = 10) -> dict:
    kwargs = {
        "model": MODEL,
        "input": prompt,
        "tools": MACRO_FINDER_TOOLS,
        "system_instruction": SYSTEM_INSTRUCTION,
    }
    if previous_interaction_id:
        kwargs["previous_interaction_id"] = previous_interaction_id

    interaction = client.interactions.create(**kwargs)

    tool_calls = 0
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
            return {"interaction_id": interaction.id, "output": "⚠️ Keine Antwort vom Modell.", "tool_calls": tool_calls, "usage": usage}

        function_calls = [o for o in interaction.outputs if o.type == "function_call"]

        if not function_calls:
            text = "\n".join(o.text for o in interaction.outputs if o.type == "text")
            usage = {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": input_tokens + output_tokens}
            return {"interaction_id": interaction.id, "output": text, "tool_calls": tool_calls, "usage": usage}

        function_results = []
        for fc in function_calls:
            tool_calls += 1
            result = execute_tool(fc.name, fc.arguments)
            function_results.append({
                "type": "function_result",
                "name": fc.name,
                "call_id": fc.id,
                "result": result,
            })

        interaction = client.interactions.create(
            model=MODEL,
            previous_interaction_id=interaction.id,
            tools=MACRO_FINDER_TOOLS,
            system_instruction=SYSTEM_INSTRUCTION,
            input=function_results,
        )
        _acc_usage(interaction)

    usage = {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": input_tokens + output_tokens}
    return {"interaction_id": interaction.id, "output": "⚠️ Max turns erreicht.", "tool_calls": tool_calls, "usage": usage}


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / ".env")
    client = genai.Client()
    result = run("Welches Gesetz regelt die Energieversorgung in der Schweiz?", client)
    print(f"Tool-Calls: {result['tool_calls']}")
    print(f"\n{result['output']}")
