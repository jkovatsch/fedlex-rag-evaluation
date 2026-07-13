"""
Orchestrator – Steuert den sequenziellen Multi-Agent-Ablauf
=============================================================
Python-Steuerlogik (kein LLM). Ruft die Agenten in der richtigen
Reihenfolge auf und baut die Prompts aus den Ergebnissen zusammen.

Ablauf:
  Planner → Norm-Finder → Rule Extractor → Context Agent → Scope Agent → Synthesizer → Evaluator

Jeder Agent erhält einen zusammengebauten Prompt mit:
- Der ursprünglichen Rechtsfrage
- Den Ergebnissen der vorherigen Agenten (akkumulierter Kontext)
"""

import concurrent.futures
import json
import sys
import time
from pathlib import Path
from dataclasses import dataclass, field

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

from google import genai
from src.agents.tool_definitions import get_verified_sources, get_tool_log
from src.agents import (
    planner,
    norm_finder,
    rule_extractor,
    context_agent,
    scope_agent,
    synthesizer,
    evaluator,
)


@dataclass
class StepResult:
    """Ergebnis eines einzelnen Agent-Schritts."""
    agent: str
    output: str | dict
    interaction_id: str
    tool_calls: int
    duration_s: float
    usage: dict = field(default_factory=lambda: {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0})
    tool_log: list[dict] = field(default_factory=list)


@dataclass
class OrchestratorResult:
    """Gesamtergebnis eines Orchestrator-Durchlaufs."""
    frage: str
    plan: dict
    steps: list[StepResult] = field(default_factory=list)
    syllogismus: dict | None = None
    evaluation: dict | None = None
    total_tool_calls: int = 0
    total_duration_s: float = 0.0

    @property
    def passed(self) -> bool:
        return self.evaluation is not None and self.evaluation.get("passed", False)


STEP_TIMEOUT_S = 120  # Max 2 Minuten pro Agent-Schritt


class StepTimeoutError(Exception):
    """Timeout bei einem Agent-Schritt (Gemini-API hängt)."""
    pass


def _step(name: str, fn, prompt: str, client: genai.Client, on_event=None) -> StepResult:
    """Führt einen Agent-Schritt aus und misst die Zeit."""
    if on_event:
        # Prompt-Summary: erste 300 Zeichen pro Sektion
        lines = prompt.strip().split('\n')
        prompt_preview = prompt[:500] if len(prompt) <= 500 else prompt[:500] + '…'
        on_event({"type": "step_start", "agent": name, "prompt_preview": prompt_preview, "prompt_chars": len(prompt)})
    t0 = time.time()
    log_before = len(get_tool_log())

    # Agent-Aufruf mit Timeout
    executor = concurrent.futures.ThreadPoolExecutor(max_workers=1)
    if 'on_event' not in fn.__code__.co_varnames:
        future = executor.submit(fn, prompt, client=client)
    else:
        future = executor.submit(fn, prompt, client=client, on_event=on_event)
    try:
        result = future.result(timeout=STEP_TIMEOUT_S)
    except concurrent.futures.TimeoutError:
        executor.shutdown(wait=False, cancel_futures=True)
        duration = round(time.time() - t0, 1)
        if on_event:
            on_event({
                "type": "step_done", "agent": name,
                "duration_s": duration, "tool_calls": 0,
                "output_preview": f"⏱️ TIMEOUT nach {duration}s",
                "output_chars": 0,
            })
        raise StepTimeoutError(f"{name}: Gemini-API hat nach {STEP_TIMEOUT_S}s nicht geantwortet")
    finally:
        executor.shutdown(wait=False)

    duration = time.time() - t0
    step_tool_log = get_tool_log()[log_before:]
    sr = StepResult(
        agent=name,
        output=result["output"],
        interaction_id=result["interaction_id"],
        tool_calls=result.get("tool_calls", 0),
        duration_s=round(duration, 1),
        usage=result.get("usage", {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}),
        tool_log=step_tool_log,
    )
    if on_event:
        # Output-Zusammenfassung
        output_raw = result["output"]
        if isinstance(output_raw, dict):
            output_preview = json.dumps(output_raw, ensure_ascii=False)[:600]
        else:
            output_preview = str(output_raw)[:600]
        on_event({
            "type": "step_done", "agent": name,
            "duration_s": sr.duration_s, "tool_calls": sr.tool_calls,
            "output_preview": output_preview, "output_chars": len(str(output_raw)),
        })
    return sr


def run(frage: str, client: genai.Client | None = None, critique: str | None = None, on_event=None) -> OrchestratorResult:
    """Führt einen vollständigen Orchestrator-Durchlauf aus.

    Args:
        frage: Die Rechtsfrage des Users.
        client: Gemini-Client (wird erstellt falls None).
        critique: Evaluator-Critique aus dem vorherigen Durchlauf (für Re-Loop).
        on_event: Optional callback(dict) für Fortschritts-Events.

    Returns:
        OrchestratorResult mit allen Schritt-Ergebnissen.
    """
    if client is None:
        client = genai.Client()

    result = OrchestratorResult(frage=frage, plan={})
    t0 = time.time()

    # ─── Schritt 1: Planner ───
    planner_prompt = f"Rechtsfrage: {frage}"
    if critique:
        planner_prompt += f"\n\n--- Evaluator-Critique (vorheriger Durchlauf) ---\n{critique}"

    step = _step("planner", planner.run, planner_prompt, client, on_event)
    result.steps.append(step)
    result.plan = step.output
    plan = step.output

    # ─── Schritt 2: Norm-Finder ───
    nf_prompt = (
        f"Rechtsfrage: {frage}\n\n"
        f"Rechtsgebiet: {plan.get('rechtsgebiet', '?')}\n"
        f"Suchbegriffe: {', '.join(plan.get('suchbegriffe', []))}\n"
        f"Strategie: {plan.get('strategie', '?')}\n"
    )
    if plan.get("eli_hints"):
        nf_prompt += f"Bekannte ELI-URIs: {', '.join(plan['eli_hints'])}\n"
    if plan.get("fokus_artikel"):
        nf_prompt += f"Fokus-Artikel: {', '.join(plan['fokus_artikel'])}\n"

    step = _step("norm_finder", norm_finder.run, nf_prompt, client, on_event)
    result.steps.append(step)
    norm_output = step.output

    # ─── Schritt 3: Rule Extractor ───
    re_prompt = (
        f"Rechtsfrage: {frage}\n\n"
        f"--- Norm-Finder Ergebnisse ---\n{norm_output}\n\n"
        "Suche die relevanten Artikel, lies den Normtext und extrahiere Tatbestand und Rechtsfolge."
    )

    step = _step("rule_extractor", rule_extractor.run, re_prompt, client, on_event)
    result.steps.append(step)
    rule_output = step.output

    # ─── Schritt 4: Context Agent ───
    ca_prompt = (
        f"Rechtsfrage: {frage}\n\n"
        f"--- Norm-Finder Ergebnisse ---\n{norm_output}\n\n"
        f"--- Rule Extractor Ergebnisse ---\n{rule_output}\n\n"
        "Prüfe den historischen Kontext: Geltungsstatus, Änderungshistorie, Zitierungen."
    )

    step = _step("context_agent", context_agent.run, ca_prompt, client, on_event)
    result.steps.append(step)
    context_output = step.output

    # ─── Schritt 5: Scope Agent ───
    sa_prompt = (
        f"Rechtsfrage: {frage}\n\n"
        f"--- Norm-Finder Ergebnisse ---\n{norm_output}\n\n"
        f"--- Rule Extractor Ergebnisse ---\n{rule_output}\n\n"
        "Suche nach Schranken, Ausnahmen, Vorbehalten und Geltungsbeschränkungen."
    )

    step = _step("scope_agent", scope_agent.run, sa_prompt, client, on_event)
    result.steps.append(step)
    scope_output = step.output

    # ─── Schritt 6: Synthesizer ───
    # Collect verified sources from actual tool calls
    verified = get_verified_sources()
    verified_block = ""
    if verified:
        lines = []
        for s in verified:
            if s["eid"]:
                lines.append(f"  - ELI: {s['eli']}, eId: {s['eid']}" + (f" ({s['heading']})" if s['heading'] else ""))
            else:
                lines.append(f"  - ELI: {s['eli']}" + (f" ({s['heading']})" if s['heading'] else ""))
        verified_block = (
            "\n\n--- Verifizierte Quellen (aus Tool-Aufrufen) ---\n"
            "WICHTIG: Verwende NUR Quellen aus dieser Liste. "
            "Erfinde keine Artikel-Nummern, die hier nicht aufgeführt sind.\n"
            + "\n".join(lines) + "\n"
        )

    sy_prompt = (
        f"Rechtsfrage: {frage}\n\n"
        f"--- Tatbestand & Rechtsfolge (Rule Extractor) ---\n{rule_output}\n\n"
        f"--- Historischer Kontext (Context Agent) ---\n{context_output}\n\n"
        f"--- Schranken & Ausnahmen (Scope Agent) ---\n{scope_output}\n"
        f"{verified_block}\n"
        "Erstelle den juristischen Syllogismus (Obersatz, Untersatz, Rechtsfolge) "
        "mit vollständigen Quellenangaben. Verwende nur Quellen aus den verifizierten Tool-Aufrufen."
    )

    step = _step("synthesizer", synthesizer.run, sy_prompt, client, on_event)
    result.steps.append(step)
    result.syllogismus = step.output

    # Post-processing: filter quellen against verified sources
    if result.syllogismus and verified:
        verified_eids = {s["eid"] for s in verified if s["eid"]}
        verified_elis = {s["eli"] for s in verified}
        raw_quellen = result.syllogismus.get("quellen", [])
        filtered = []
        for q in raw_quellen:
            q_eli = q.get("eli", "")
            q_eid = q.get("eid", "")
            # Accept if the eid was verified OR the ELI matches a verified source
            if q_eid in verified_eids:
                filtered.append(q)
            elif any(q_eli.rstrip("/").endswith(v_eli.rstrip("/").split("/eli/")[-1]) for v_eli in verified_elis if v_eli):
                # ELI matches — keep but check eid
                if q_eid and q_eid not in verified_eids:
                    # Try article-level match (art_11_para_2 → art_11)
                    import re
                    art_base = re.match(r'(art_\d+[a-z]?)', q_eid)
                    if art_base and art_base.group(1) in verified_eids:
                        q["eid"] = art_base.group(1)  # Correct to verified eid
                        filtered.append(q)
                    else:
                        print(f"  ⚠ Quelle entfernt (eId nicht verifiziert): {q_eli} / {q_eid}")
                else:
                    filtered.append(q)
            else:
                print(f"  ⚠ Quelle entfernt (nicht verifiziert): {q_eli} / {q_eid}")
        result.syllogismus["quellen"] = filtered

    # ─── Schritt 7: Evaluator ───
    ev_prompt = (
        f"Rechtsfrage: {frage}\n\n"
        f"--- Juristischer Syllogismus ---\n"
        f"```json\n{json.dumps(result.syllogismus, indent=2, ensure_ascii=False)}\n```\n\n"
        "Bewerte: Tatbestand vollständig? Schranken geprüft? Quellen verifizierbar? Geltung aktuell?"
    )

    try:
        step = _step("evaluator", evaluator.run, ev_prompt, client, on_event)
        result.steps.append(step)
        result.evaluation = step.output
    except StepTimeoutError:
        # Evaluator hängt → Syllogismus dennoch zurückgeben, Evaluator "nicht bestanden"
        result.evaluation = {
            "passed": False,
            "critique": "Evaluator-Timeout: Gemini-API hat nicht rechtzeitig geantwortet.",
            "handlungsanweisung": "Ergebnis basiert auf dem Syllogismus ohne Qualitätsprüfung.",
            "fehlende_aspekte": [],
        }

    # ─── Statistik ───
    result.total_tool_calls = sum(s.tool_calls for s in result.steps)
    result.total_duration_s = round(time.time() - t0, 1)

    return result


if __name__ == "__main__":
    print("=== Orchestrator Single-Pass Test ===\n")
    res = run("Welche Voraussetzungen gelten für die Einspeisevergütung nach Schweizer Energierecht?")

    for s in res.steps:
        tok = s.usage.get('total_tokens', 0)
        print(f"  {s.agent:.<20} {s.duration_s:>5.1f}s  tools={s.tool_calls}  tokens={tok:,}")

    total_tok = sum(s.usage.get('total_tokens', 0) for s in res.steps)
    print(f"\nTotal: {res.total_duration_s}s, {res.total_tool_calls} tool calls, {total_tok:,} tokens")
    print(f"Evaluator passed: {res.passed}")

    if res.syllogismus:
        print(f"\n--- Syllogismus ---")
        print(json.dumps(res.syllogismus, indent=2, ensure_ascii=False))

    if not res.passed and res.evaluation:
        print(f"\n--- Critique ---")
        print(res.evaluation.get("critique", ""))
        print(res.evaluation.get("handlungsanweisung", ""))
