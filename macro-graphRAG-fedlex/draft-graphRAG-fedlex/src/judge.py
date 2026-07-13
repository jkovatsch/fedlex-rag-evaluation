"""
judge.py – Judge: Verifiziert die Antwort des Orchestrators
==============================================================
Erhält die Frage + den vorgeschlagenen Artikel und prüft kritisch,
ob der Artikel die Frage wirklich beantwortet.

Input:  Frage + SR + eId + ELI-URI + XML-URL
Output: {"interaction_id", "output", "tool_calls", "tool_log", "verdict", "verified_eid"}
"""

import json
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from google import genai
from src.tools_micro import MICRO_FINDER_TOOLS, execute_tool
from src.config import MODEL

SYSTEM_INSTRUCTION = (Path(__file__).parent / "instructions" / "judge.md").read_text()


def run(question: str, sr_number: str, eid: str, eli_uri: str, xml_url: str,
        client: genai.Client, max_turns: int = 10) -> dict:
    """
    Führt den Judge aus: prüft ob der vorgeschlagene Artikel korrekt ist.

    Returns:
        {
            "interaction_id": str,
            "output": str,
            "tool_calls": int,
            "tool_log": list,
            "verdict": "BESTÄTIGT" | "KORRIGIERT" | "UNBEKANNT",
            "verified_eid": str,   # bestätigte oder korrigierte eId
            "usage": dict,
        }
    """
    prompt = (
        f"Frage: {question}\n\n"
        f"Vorgeschlagener Artikel: {eid} (SR {sr_number})\n"
        f"ELI-URI: {eli_uri}\n"
        f"XML-URL: {xml_url}\n\n"
        f"Prüfe ob dieser Artikel die Frage wirklich beantwortet."
    )

    interaction = client.interactions.create(
        model=MODEL,
        input=prompt,
        tools=MICRO_FINDER_TOOLS,
        system_instruction=SYSTEM_INSTRUCTION,
    )

    tool_calls = 0
    tool_log = []
    input_tokens = 0
    output_tokens = 0

    def _acc_usage(ix):
        nonlocal input_tokens, output_tokens
        if ix.usage:
            input_tokens += ix.usage.total_input_tokens or 0
            output_tokens += ix.usage.total_output_tokens or 0

    def _log_tool(name, arguments, result_str):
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
        tool_log.append(entry)

    _acc_usage(interaction)

    for _ in range(max_turns):
        if not interaction.outputs:
            break

        function_calls = [o for o in interaction.outputs if o.type == "function_call"]

        if not function_calls:
            text = "\n".join(o.text for o in interaction.outputs if o.type == "text")
            verdict, verified_eid = _parse_verdict(text, eid)
            usage = {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": input_tokens + output_tokens}
            return {
                "interaction_id": interaction.id,
                "output": text,
                "tool_calls": tool_calls,
                "tool_log": tool_log,
                "verdict": verdict,
                "verified_eid": verified_eid,
                "usage": usage,
            }

        function_results = []
        for fc in function_calls:
            tool_calls += 1
            result = execute_tool(fc.name, fc.arguments)
            _log_tool(fc.name, fc.arguments, result)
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
    return {
        "interaction_id": interaction.id,
        "output": "⚠️ Max turns erreicht.",
        "tool_calls": tool_calls,
        "tool_log": tool_log,
        "verdict": "UNBEKANNT",
        "verified_eid": eid,
        "usage": usage,
    }


def _parse_verdict(text: str, fallback_eid: str) -> tuple[str, str]:
    """Parst Urteil und geprüfte eId aus dem Judge-Output."""
    # Urteil
    m = re.search(r'Urteil:\s*(BESTÄTIGT|KORRIGIERT|NICHT\s*GEFUNDEN)', text, re.IGNORECASE)
    verdict = m.group(1).upper().replace(" ", " ") if m else "UNBEKANNT"
    if "NICHT" in verdict:
        verdict = "NICHT GEFUNDEN"

    # Geprüfte eId
    m = re.search(r'Geprüft:\s*(art_\S+)', text, re.IGNORECASE)
    if m:
        verified_eid = m.group(1).strip().rstrip(",").rstrip("`")
        if "/" in verified_eid:
            verified_eid = verified_eid.split("/")[0]
    else:
        verified_eid = fallback_eid if verdict != "NICHT GEFUNDEN" else ""

    return verdict, verified_eid


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / ".env")
    load_dotenv(PROJECT_ROOT.parent / ".env")

    client = genai.Client()
    result = run(
        question="Unter welchen Bedingungen erhalten Grosswasserkraftanlagen eine Marktprämie?",
        sr_number="730.0",
        eid="art_29",
        eli_uri="https://fedlex.data.admin.ch/eli/cc/2017/762",
        xml_url="https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2017/762/20250101/de/xml/fedlex-data-admin-ch-eli-cc-2017-762-20250101-de-xml-1.xml",
        client=client,
    )
    print(f"Verdict: {result['verdict']}")
    print(f"Verified eId: {result['verified_eid']}")
    print(f"Tool-Calls: {result['tool_calls']}")
    print(f"Tool-Log: {json.dumps(result['tool_log'], ensure_ascii=False, indent=2)}")
    print(f"\n{result['output']}")
