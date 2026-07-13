"""
auditor.py – Auditor: Orchestrator-Output → {sr_number, eid}
==============================================================
Ruft den LLM-Orchestrator auf und extrahiert strukturierte Felder
aus dem Freitext-Output für die Evaluation.

Verwendung:
    python -m src.auditor "Was ist der Zweck des Energiegesetzes?"
"""

import json
import os
import re
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")
# Fallback: .env im Workspace-Root
load_dotenv(PROJECT_ROOT.parent / ".env")

from google import genai
from src import orchestrator
from src.tools_macro import get_law_by_sr


def _extract_field(text: str, field: str) -> str:
    """Extrahiert ein Feld wie 'SR-Nummer: ...' aus dem Orchestrator-Output."""
    pattern = rf'{field}:\s*(.+)'
    m = re.search(pattern, text, re.IGNORECASE)
    return m.group(1).strip() if m else ""


def _normalize_eid(eid: str) -> str:
    """Normalisiert eId-Format: art_27a → art_27_a, art_45a → art_45_a."""
    # art_27a → art_27_a (Zahl direkt gefolgt von Buchstabe ohne Unterstrich)
    return re.sub(r'(art_\d+)([a-z])', r'\1_\2', eid)


def _extract_eid(text: str) -> str:
    """Extrahiert eId aus dem Orchestrator-Output und normalisiert auf Artikel-Ebene."""
    # Versuche "eId: art_14" oder "eId: art_14_a" oder "eId: art_35/para_3"
    m = re.search(r'eId:\s*(art_\S+)', text, re.IGNORECASE)
    if m:
        eid = m.group(1).strip().rstrip(",").rstrip("`").rstrip("*")
        # Normalisiere auf Artikel-Ebene: art_35/para_3 → art_35
        if "/" in eid:
            eid = eid.split("/")[0]
        return _normalize_eid(eid)
    # Fallback: "Artikel: Art. 14" → art_14
    m = re.search(r'Artikel:\s*Art\.\s*(\d+)\s*([a-z])?', text, re.IGNORECASE)
    if m:
        num = m.group(1)
        letter = m.group(2) or ""
        return f"art_{num}_{letter}".rstrip("_") if letter else f"art_{num}"
    # Fallback: "**Art. 9**" oder "Art. 9 " im Fliesstext (letztes Vorkommen)
    matches = list(re.finditer(r'\bArt\.\s*(\d+)\s*([a-z])?\b', text))
    if matches:
        m = matches[-1]
        num = m.group(1)
        letter = m.group(2) or ""
        return f"art_{num}_{letter}".rstrip("_") if letter else f"art_{num}"
    return ""


def _check_in_force(sr_number: str) -> bool:
    """Prüft ob ein Gesetz aktuell in Kraft ist via SPARQL."""
    if not sr_number:
        return True  # kein Check möglich
    meta = get_law_by_sr(sr_number)
    if not meta:
        return True  # nicht gefunden ≠ nicht in Kraft
    status = meta.get("status", "")
    return "nicht in Kraft" not in status.lower()


def retrieve(question: str, client: genai.Client | None = None, verbose: bool = False, label: str = "") -> dict:
    """
    Führt die LLM-Orchestrator Retrieval-Pipeline aus.

    Architektur:
        Frage → Orchestrator (LLM) → ask_macro_finder() → Macro-Finder (SPARQL)
                                   → ask_micro_finder() → Micro-Finder (AKN XML)
                                   → Finale Antwort

    Jeder Agent hat seine eigene Memory-Chain (previous_interaction_id).

    Returns:
        {
            "question": str,
            "sr_number": str,
            "eid": str,
            "orchestrator_output": str,
            "macro_finder_output": str,      # letzter Macro-Finder Output
            "micro_finder_output": str,    # letzter Micro-Finder Output
            "total_tool_calls": int,         # innere Tool-Calls (SPARQL + XML)
            "macro_calls": int,              # Anzahl Macro-Finder Aufrufe
            "micro_calls": int,              # Anzahl Micro-Finder Aufrufe
            "duration_s": float,
        }
    """
    if client is None:
        client = genai.Client()

    t0 = time.time()

    result = orchestrator.run(question, client, verbose=verbose, label=label)

    output = result["output"]
    sr_number = _extract_field(output, "SR-Nummer")
    # Modell gibt manchmal "SR 730.0" statt "730.0" zurück
    sr_number = sr_number.removeprefix("SR ").removeprefix("SR").strip()
    eid = _extract_eid(output)

    # Kandidaten sammeln: aus dem Orchestrator-Output (alle "SR ..., eId: ..." Zeilen)
    candidates = []
    # Hauptantwort als erster Kandidat
    if sr_number and eid:
        candidates.append({"sr": sr_number, "eid": eid})
    # "Weitere relevante Artikel" und "- SR 730.01, eId: art_17_e" Muster
    for m in re.finditer(r'SR\s+([\d.]+),?\s+eId:\s*(art_\S+)', output):
        c_sr = m.group(1).strip()
        c_eid = m.group(2).strip().rstrip(",").rstrip("`")
        if "/" in c_eid:
            c_eid = c_eid.split("/")[0]
        c_eid = _normalize_eid(c_eid)
        if not any(c["sr"] == c_sr and c["eid"] == c_eid for c in candidates):
            candidates.append({"sr": c_sr, "eid": c_eid})

    # Fallback: Kandidaten aus den Micro-Finder Sub-Agents
    for call in result["sub_agent_calls"]:
        if call["agent"] == "micro":
            c_eid = _extract_eid(call["output"])
            c_sr = call.get("law", "").replace("SR ", "")
            if c_eid and not any(c["sr"] == c_sr and c["eid"] == c_eid for c in candidates):
                candidates.append({"sr": c_sr, "eid": c_eid})

    # Kandidaten aus Judge Sub-Agents (BESTÄTIGT/KORRIGIERT = hochwertig)
    for call in result["sub_agent_calls"]:
        if call["agent"] == "judge" and call.get("verdict") in ("BESTÄTIGT", "KORRIGIERT"):
            c_eid = _normalize_eid(call.get("verified_eid", ""))
            j_input = call.get("input", "")
            m = re.search(r'\(([\d.]+)\)', j_input)
            c_sr = m.group(1) if m else ""
            if c_sr and c_eid and not any(c["sr"] == c_sr and c["eid"] == c_eid for c in candidates):
                candidates.insert(0, {"sr": c_sr, "eid": c_eid})

    # Fallback: eid nicht im primären Output → besten Kandidaten nutzen
    if sr_number and not eid and candidates:
        for c in candidates:
            if c["sr"] == sr_number and c.get("eid"):
                eid = c["eid"]
                break

    # ── In-Kraft-Prüfung ─────────────────────────────────────
    if sr_number and not _check_in_force(sr_number):
        # Primäre SR nicht in Kraft → suche in-Kraft-Kandidaten mit gleicher eId
        for c in candidates:
            if c["eid"] == eid and c["sr"] != sr_number and _check_in_force(c["sr"]):
                sr_number = c["sr"]
                break

    # In-Kraft-Status der gefundenen SR
    in_force = _check_in_force(sr_number) if sr_number else None

    # Token-Usage
    usage = result.get("usage", {})
    usage_by_agent = usage.get("by_agent", {})

    # Sub-Agent Outputs extrahieren (für backward compat mit analyse_retrieval.py)
    macro_outputs = [c for c in result["sub_agent_calls"] if c["agent"] == "macro"]
    micro_outputs = [c for c in result["sub_agent_calls"] if c["agent"] == "micro"]

    # ── Micro Tool-Logs sammeln ──────────────────────────────
    micro_tool_logs = []
    for call in micro_outputs:
        law = call.get("law", "?")
        for entry in call.get("tool_log", []):
            entry_with_law = {**entry, "law": law}
            micro_tool_logs.append(entry_with_law)

    # ── Judge (jetzt vom Orchestrator aufgerufen) ────────────
    judge_calls = [c for c in result["sub_agent_calls"] if c["agent"] == "judge"]
    judge_result = None
    if judge_calls:
        last_judge = judge_calls[-1]
        judge_result = {
            "verdict": last_judge.get("verdict", "UNBEKANNT"),
            "verified_eid": last_judge.get("verified_eid", ""),
            "output": last_judge.get("output", ""),
            "tool_calls": last_judge.get("tool_calls", 0),
            "tool_log": last_judge.get("tool_log", []),
        }

    duration = time.time() - t0

    return {
        "question": question,
        "sr_number": sr_number,
        "eid": eid,
        "in_force": in_force,
        "orchestrator_output": output,
        "macro_finder_output": macro_outputs[-1]["output"] if macro_outputs else "",
        "micro_finder_output": micro_outputs[-1]["output"] if micro_outputs else "",
        "total_tool_calls": result["tool_calls"],
        "macro_calls": len(macro_outputs),
        "micro_calls": len(micro_outputs),
        "duration_s": round(duration, 1),
        "candidates": candidates,
        "micro_tool_logs": micro_tool_logs,
        "judge": judge_result,
        "total_tokens": usage.get("total_tokens", 0),
        "input_tokens": usage.get("input_tokens", 0),
        "output_tokens": usage.get("output_tokens", 0),
        "usage_by_agent": usage_by_agent,
    }


if __name__ == "__main__":
    question = sys.argv[1] if len(sys.argv) > 1 else "Was ist der Zweck des Energiegesetzes?"
    print(f"Frage: {question}\n")
    result = retrieve(question, verbose=True)
    print(f"\n{'='*60}")
    print(f"SR-Nummer:     {result['sr_number']}")
    print(f"eId:           {result['eid']}")
    print(f"Tool-Calls:    {result['total_tool_calls']}")
    print(f"Macro-Calls:   {result['macro_calls']}")
    print(f"Micro-Calls:   {result['micro_calls']}")
    print(f"Dauer:         {result['duration_s']}s")
    print(f"\nOrchestrator Output:\n{result['orchestrator_output']}")
