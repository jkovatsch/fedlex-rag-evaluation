"""
Pipeline Runner – Critique-Loop mit max. 3 Durchläufen
========================================================
Führt den Orchestrator aus und wiederholt bei Evaluator-Critique
den gesamten Durchlauf mit angepasster Strategie (max. 3×).

Entry Point für das Multi-Agent-System.

Usage:
    python -m src.agents.pipeline "Welche Voraussetzungen gelten für die Einspeisevergütung?"
    # oder direkt:
    python src/agents/pipeline.py
"""

import json
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

from google import genai
from src.agents.orchestrator import run as orchestrator_run, OrchestratorResult
from src.agents.tool_definitions import reset_tool_cache, cache_stats, get_verified_sources, get_tool_log
import src.backend.jolux_tools as jolux

MAX_CRITIQUE_LOOPS = 3


def run(frage: str, client: genai.Client | None = None, verbose: bool = True, on_event=None) -> dict:
    """Führt die gesamte Pipeline mit Critique-Loop aus.

    Args:
        frage: Die Rechtsfrage.
        client: Gemini-Client.
        verbose: Konsolen-Ausgabe.
        on_event: Optional callback(dict) für Fortschritts-Events (SSE).

    Returns: {
        "frage": str,
        "syllogismus": dict,
        "evaluation": dict,
        "passed": bool,
        "loops": int,
        "total_tool_calls": int,
        "total_duration_s": float,
        "history": list[OrchestratorResult],
    }
    """
    if client is None:
        client = genai.Client(http_options={"timeout": 120_000})

    # Arbeitsmappe: Cache leeren für neuen Pipeline-Run
    reset_tool_cache()

    t0 = time.time()
    history: list[OrchestratorResult] = []
    critique = None

    for loop in range(1, MAX_CRITIQUE_LOOPS + 1):
        if verbose:
            label = "Initial" if loop == 1 else f"Re-Loop {loop-1}"
            print(f"\n{'='*60}")
            print(f"  🔄 {label} – Durchlauf {loop}/{MAX_CRITIQUE_LOOPS}")
            print(f"{'='*60}")
            if critique:
                print(f"  Critique: {critique[:120]}...")

        if on_event:
            on_event({"type": "loop_start", "loop": loop, "max_loops": MAX_CRITIQUE_LOOPS, "has_critique": critique is not None})

        result = orchestrator_run(frage, client=client, critique=critique, on_event=on_event)
        history.append(result)

        if verbose:
            for s in result.steps:
                print(f"    {s.agent:.<20} {s.duration_s:>5.1f}s  tools={s.tool_calls}")
            print(f"  → Evaluator passed: {result.passed}")

        if result.passed:
            if verbose:
                print(f"\n  ✅ Syllogismus akzeptiert in Durchlauf {loop}.")
            break

        # Bei Evaluator-Timeout: Syllogismus ist vorhanden, nicht nochmal versuchen
        ev = result.evaluation or {}
        if "Timeout" in ev.get("critique", ""):
            if verbose:
                print(f"\n  ⏱️  Evaluator-Timeout – Syllogismus wird ohne Prüfung zurückgegeben.")
            break

        # Critique für nächsten Durchlauf aufbauen
        ev = result.evaluation or {}
        critique_parts = []
        if ev.get("critique"):
            critique_parts.append(f"Kritik: {ev['critique']}")
        if ev.get("handlungsanweisung"):
            critique_parts.append(f"Handlungsanweisung: {ev['handlungsanweisung']}")
        if ev.get("fehlende_aspekte"):
            critique_parts.append(f"Fehlende Aspekte: {', '.join(ev['fehlende_aspekte'])}")

        critique = "\n".join(critique_parts) if critique_parts else "Qualität ungenügend, bitte nachbessern."

        if loop == MAX_CRITIQUE_LOOPS and verbose:
            print(f"\n  ⚠️  Max {MAX_CRITIQUE_LOOPS} Durchläufe erreicht. Letztes Ergebnis wird zurückgegeben.")

    total_duration = round(time.time() - t0, 1)
    total_tool_calls = sum(r.total_tool_calls for r in history)
    final = history[-1]
    cs = cache_stats()

    if verbose:
        print(f"  📦 Arbeitsmappe: {cs['entries']} Einträge im Cache")

    verified = get_verified_sources()

    # Geltungsstatus für verifizierte Quellen enrichen
    _eli_status_cache: dict[str, str] = {}
    for s in verified:
        eli = s.get("eli", "")
        if eli and eli not in _eli_status_cache:
            try:
                meta = jolux.get_law_metadata(eli)
                _eli_status_cache[eli] = meta.get("in_force_status", "") if meta else ""
            except Exception:
                _eli_status_cache[eli] = ""
        s["in_force"] = _eli_status_cache.get(eli, "")

    if verbose and verified:
        print(f"  ✅ Verifizierte Quellen: {len(verified)}")
        for s in verified:
            status = f" [{s['in_force']}]" if s.get("in_force") else ""
            if s["eid"]:
                print(f"     {s['eli']} / {s['eid']}{status}")

    # Usage pro Agent über alle Durchläufe aggregieren
    usage_by_agent: dict[str, dict] = {}
    for r in history:
        for step in r.steps:
            if step.agent not in usage_by_agent:
                usage_by_agent[step.agent] = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
            for k in ("input_tokens", "output_tokens", "total_tokens"):
                usage_by_agent[step.agent][k] += step.usage.get(k, 0)

    total_input = sum(u["input_tokens"] for u in usage_by_agent.values())
    total_output = sum(u["output_tokens"] for u in usage_by_agent.values())
    total_tokens = sum(u["total_tokens"] for u in usage_by_agent.values())

    if verbose:
        print(f"\n  📊 Token-Verbrauch: {total_tokens:,} total ({total_input:,} in / {total_output:,} out)")
        for agent, u in sorted(usage_by_agent.items(), key=lambda x: -x[1]["total_tokens"]):
            pct = 100 * u["total_tokens"] / total_tokens if total_tokens else 0
            print(f"     {agent:<20} {u['total_tokens']:>8,} ({pct:.0f}%)")

    # Tool-Log vom gesamten Pipeline-Run
    tool_log = get_tool_log()

    return {
        "frage": frage,
        "syllogismus": final.syllogismus,
        "evaluation": final.evaluation,
        "passed": final.passed,
        "loops": len(history),
        "total_tool_calls": total_tool_calls,
        "total_duration_s": total_duration,
        "cache_entries": cs["entries"],
        "verified_sources": verified,
        "history": history,
        "usage_by_agent": usage_by_agent,
        "total_tokens": total_tokens,
        "input_tokens": total_input,
        "output_tokens": total_output,
        "tool_log": tool_log,
    }


def _print_result(result: dict):
    """Gibt das Pipeline-Ergebnis formatiert aus."""
    print(f"\n{'='*60}")
    print(f"  📋 PIPELINE ERGEBNIS")
    print(f"{'='*60}")
    print(f"  Frage: {result['frage']}")
    print(f"  Passed: {'✅' if result['passed'] else '❌'} ({result['loops']} Durchläufe)")
    print(f"  Tool-Calls: {result['total_tool_calls']}")
    print(f"  Dauer: {result['total_duration_s']}s")

    if result["syllogismus"]:
        print(f"\n--- Juristischer Syllogismus ---")
        syl = result["syllogismus"]
        print(f"  Obersatz:     {syl.get('obersatz', '?')[:200]}")
        print(f"  Untersatz:    {syl.get('untersatz', '?')[:200]}")
        print(f"  Rechtsfolge:  {syl.get('rechtsfolge', '?')[:200]}")
        print(f"  Geltung:      {syl.get('geltungsstatus', '?')}")
        if syl.get("schranken"):
            print(f"  Schranken:    {len(syl['schranken'])}")
        if syl.get("quellen"):
            print(f"  Quellen:      {len(syl['quellen'])}")

    if not result["passed"] and result.get("evaluation"):
        ev = result["evaluation"]
        print(f"\n--- Letzte Critique ---")
        print(f"  {ev.get('critique', 'n/a')}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        frage = " ".join(sys.argv[1:])
    else:
        frage = "Welche Voraussetzungen gelten für die Einspeisevergütung nach Schweizer Energierecht?"

    result = run(frage)
    _print_result(result)
