"""
orchestrator.py – LLM Orchestrator Agent
==========================================
Koordiniert Macro-Finder und Micro-Agent Group zur Beantwortung von Rechtsfragen.

Der Macro-Finder hat seine eigene Memory-Chain (previous_interaction_id).
Die Micro-Agent Group erstellt pro Aufruf unabhängige Micro-Finder.

Input:  Rechtliche Frage
Output: {"interaction_id", "output", "tool_calls", "sub_agent_calls"}
"""

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from google import genai
from src.tools_orchestrator import ORCHESTRATOR_TOOLS
from src import macro_finder, micro_group, judge
from src.config import MODEL

SYSTEM_INSTRUCTION = (Path(__file__).parent / "instructions" / "orchestrator.md").read_text()


def run(prompt: str, client: genai.Client, verbose: bool = False, max_turns: int = 20, label: str = "") -> dict:
    """
    Führt den LLM-Orchestrator aus.

    Der Orchestrator hat 2 Meta-Tools:
    - ask_macro_finder: ruft den Macro-Finder auf (JOLux/SPARQL)
    - ask_micro_group: ruft die Micro-Agent Group auf (Hierarchie + AKN XML)

    Der Macro-Finder behält seine Memory-Chain.
    Die Micro-Agent Group erstellt pro Aufruf unabhängige Agents.

    Returns:
        {
            "interaction_id": str,
            "output": str,          # finale Orchestrator-Antwort
            "tool_calls": int,      # total innere Tool-Calls (SPARQL + XML)
            "sub_agent_calls": [    # Log aller Sub-Agent-Aufrufe
                {"agent": "jolux"|"xml", "input": str, "output": str, "tool_calls": int},
            ],
        }
    """
    # Memory-Chain für den Macro-Finder
    jolux_interaction_id = None

    sub_agent_calls = []
    total_tool_calls = 0
    total_input_tokens = 0
    total_output_tokens = 0

    # Per-Agent Token-Tracking
    agent_tokens = {
        "orchestrator": {"input": 0, "output": 0},
        "macro_finder": {"input": 0, "output": 0},
        "micro_group": {"input": 0, "output": 0},
        "judge": {"input": 0, "output": 0},
    }

    def _acc_usage(ix):
        nonlocal total_input_tokens, total_output_tokens
        if ix.usage:
            inp = ix.usage.total_input_tokens or 0
            out = ix.usage.total_output_tokens or 0
            total_input_tokens += inp
            total_output_tokens += out
            agent_tokens["orchestrator"]["input"] += inp
            agent_tokens["orchestrator"]["output"] += out

    def _acc_sub_usage(result, agent_key: str):
        nonlocal total_input_tokens, total_output_tokens
        u = result.get("usage", {})
        inp = u.get("input_tokens", 0)
        out = u.get("output_tokens", 0)
        total_input_tokens += inp
        total_output_tokens += out
        agent_tokens[agent_key]["input"] += inp
        agent_tokens[agent_key]["output"] += out

    def _build_usage():
        return {
            "input_tokens": total_input_tokens,
            "output_tokens": total_output_tokens,
            "total_tokens": total_input_tokens + total_output_tokens,
            "by_agent": {
                k: {"input_tokens": v["input"], "output_tokens": v["output"], "total_tokens": v["input"] + v["output"]}
                for k, v in agent_tokens.items()
                if v["input"] + v["output"] > 0
            },
        }

    # Orchestrator-Interaction starten
    interaction = client.interactions.create(
        model=MODEL,
        input=prompt,
        tools=ORCHESTRATOR_TOOLS,
        system_instruction=SYSTEM_INSTRUCTION,
    )
    _acc_usage(interaction)

    if verbose:
        _lbl = f"\033[2m{label}\033[0m " if label else ""
        print(f"  {_lbl}\033[1m⬦ Orchestrator\033[0m Turn 0")

    for turn in range(max_turns):
        # Prüfe ob Outputs vorhanden
        if not interaction.outputs:
            return {
                "interaction_id": interaction.id,
                "output": "⚠️ Keine Antwort vom Modell.",
                "tool_calls": total_tool_calls,
                "sub_agent_calls": sub_agent_calls,
                "usage": _build_usage(),
            }

        # Prüfe ob Function Calls vorliegen
        function_calls = [o for o in interaction.outputs if o.type == "function_call"]

        if not function_calls:
            # Finale Text-Antwort vom Orchestrator
            text = "\n".join(o.text for o in interaction.outputs if o.type == "text")
            if verbose:
                _lbl = f"\033[2m{label}\033[0m " if label else ""
                u = _build_usage()
                tok_k = u['total_tokens'] / 1000
                print(f"  {_lbl}\033[1m⬦ Orchestrator\033[0m \033[32m→ Fertig\033[0m \033[2m({total_tool_calls}t, {tok_k:.0f}k total)\033[0m")
            return {
                "interaction_id": interaction.id,
                "output": text,
                "tool_calls": total_tool_calls,
                "sub_agent_calls": sub_agent_calls,
                "usage": _build_usage(),
            }

        # Function Calls ausführen (Sub-Agenten aufrufen)
        function_results = []
        for fc in function_calls:

            if fc.name == "ask_macro_finder":
                q = fc.arguments.get("question", "")
                if verbose:
                    _lbl = f"\033[2m{label}\033[0m " if label else ""
                    print(f"    {_lbl}\033[36m⬦ Macro-Finder\033[0m {q[:90]}")

                result = macro_finder.run(
                    q,
                    client,
                    previous_interaction_id=jolux_interaction_id,
                )
                jolux_interaction_id = result["interaction_id"]
                total_tool_calls += result["tool_calls"]
                _acc_sub_usage(result, "macro_finder")

                sub_agent_calls.append({
                    "agent": "macro",
                    "input": q,
                    "output": result["output"],
                    "tool_calls": result["tool_calls"],
                })

                if verbose:
                    _lbl = f"\033[2m{label}\033[0m " if label else ""
                    u = result.get('usage', {})
                    tok_k = u.get('total_tokens', 0) / 1000
                    print(f"      {_lbl}\033[2m→ {result['output'][:100]} ({result['tool_calls']}t, {tok_k:.0f}k)\033[0m")

                function_results.append({
                    "type": "function_result",
                    "name": fc.name,
                    "call_id": fc.id,
                    "result": result["output"],
                })

            elif fc.name == "ask_micro_group":
                q = fc.arguments.get("question", "")
                eli = fc.arguments.get("eli_uri", "")
                xml = fc.arguments.get("xml_url", "")
                sr = fc.arguments.get("sr_number", "?")
                if verbose:
                    _lbl = f"\033[2m{label}\033[0m " if label else ""
                    print(f"    {_lbl}\033[33m⬦ Micro-Group\033[0m SR {sr} ({eli[-40:]})")

                result = micro_group.run(
                    question=q,
                    eli_uri=eli,
                    xml_url=xml,
                    client=client,
                    sr_number=sr,
                    verbose=verbose,
                    label=label,
                )
                total_tool_calls += result["tool_calls"]
                _acc_sub_usage(result, "micro_group")

                for sa in result.get("sub_agent_calls", []):
                    sub_agent_calls.append(sa)

                if verbose:
                    _lbl = f"\033[2m{label}\033[0m " if label else ""
                    depth = result.get("hierarchy_depth", 1)
                    sibs = len([s for s in result.get('sub_agent_calls', []) if s.get('law', '').startswith('SR')])
                    u = result.get('usage', {})
                    tok_k = u.get('total_tokens', 0) / 1000
                    print(f"      {_lbl}\033[2m→ {depth} Ebene(n), {sibs} Gesetze, {result['tool_calls']}t, {tok_k:.0f}k\033[0m")

                function_results.append({
                    "type": "function_result",
                    "name": fc.name,
                    "call_id": fc.id,
                    "result": result["output"],
                })

            elif fc.name == "ask_judge":
                q = fc.arguments.get("question", "")
                sr = fc.arguments.get("sr_number", "")
                eid = fc.arguments.get("eid", "")
                eli = fc.arguments.get("eli_uri", "")
                xml = fc.arguments.get("xml_url", "")
                if verbose:
                    _lbl = f"\033[2m{label}\033[0m " if label else ""
                    print(f"    {_lbl}\033[35m⬦ Judge\033[0m {eid} ({sr})")

                result = judge.run(
                    question=q,
                    sr_number=sr,
                    eid=eid,
                    eli_uri=eli,
                    xml_url=xml,
                    client=client,
                )
                total_tool_calls += result["tool_calls"]
                _acc_sub_usage(result, "judge")

                sub_agent_calls.append({
                    "agent": "judge",
                    "input": f"{eid} ({sr})",
                    "output": result["output"],
                    "tool_calls": result["tool_calls"],
                    "verdict": result["verdict"],
                    "verified_eid": result["verified_eid"],
                    "tool_log": result.get("tool_log", []),
                })

                if verbose:
                    _lbl = f"\033[2m{label}\033[0m " if label else ""
                    v = result['verdict']
                    vc = '\033[32m' if v == 'BESTÄTIGT' else ('\033[36m' if v == 'KORRIGIERT' else '\033[31m')
                    u = result.get('usage', {})
                    tok_k = u.get('total_tokens', 0) / 1000
                    print(f"      {_lbl}{vc}→ {v}: {result['verified_eid']}\033[0m \033[2m({result['tool_calls']}t, {tok_k:.0f}k)\033[0m")

                function_results.append({
                    "type": "function_result",
                    "name": fc.name,
                    "call_id": fc.id,
                    "result": result["output"],
                })

            else:
                function_results.append({
                    "type": "function_result",
                    "name": fc.name,
                    "call_id": fc.id,
                    "result": json.dumps({"error": f"Unknown tool: {fc.name}"}),
                })

        # Nächste Orchestrator-Interaction mit Ergebnissen
        interaction = client.interactions.create(
            model=MODEL,
            previous_interaction_id=interaction.id,
            tools=ORCHESTRATOR_TOOLS,
            system_instruction=SYSTEM_INSTRUCTION,
            input=function_results,
        )
        _acc_usage(interaction)

        if verbose:
            _lbl = f"\033[2m{label}\033[0m " if label else ""
            fc_names = [fc.name.replace('ask_', '') for fc in function_calls]
            print(f"  {_lbl}\033[1m⬦ Orchestrator\033[0m Turn {turn + 1} \033[2m(nach {', '.join(fc_names)})\033[0m")

    return {
        "interaction_id": interaction.id,
        "output": "⚠️ Max turns erreicht.",
        "tool_calls": total_tool_calls,
        "sub_agent_calls": sub_agent_calls,
        "usage": _build_usage(),
    }


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / ".env")
    load_dotenv(PROJECT_ROOT.parent / ".env")

    client = genai.Client()
    question = sys.argv[1] if len(sys.argv) > 1 else "Was ist der Zweck des Energiegesetzes gemäss Art. 1 Abs. 1?"
    print(f"Frage: {question}\n")
    result = run(question, client, verbose=True)
    print(f"\n{'='*60}")
    print(f"Output:\n{result['output']}")
    print(f"\nTool-Calls: {result['tool_calls']}")
    print(f"Sub-Agent-Aufrufe: {len(result['sub_agent_calls'])}")
    for i, c in enumerate(result['sub_agent_calls']):
        print(f"  [{i+1}] {c['agent']}: {c['tool_calls']} calls")
