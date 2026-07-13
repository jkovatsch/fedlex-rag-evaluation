"""
Query Planner – Analysiert Rechtsfrage und erstellt Recherche-Strategie
========================================================================
Kein Tool-Zugriff. Identifiziert Rechtsgebiet, Suchbegriffe und Strategie.
Im Critique-Loop: empfängt Evaluator-Feedback und passt Strategie an.

Input:  Rechtsfrage (erster Durchlauf) oder Rechtsfrage + Critique (Re-Loop)
Output: JSON gemäss planner_output.json Schema
Tools:  Keine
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


SCHEMA = json.loads((Path(__file__).parent / "schemas" / "planner_output.json").read_text())
from config import LLM_MODEL as MODEL

SYSTEM_INSTRUCTION = """Du bist der **Query Planner** im ansV Fedlex Multi-Agent-System.

## Rolle
Du analysierst eine Rechtsfrage und erstellst eine Recherche-Strategie für die nachfolgenden Agenten.

## Aufgabe
1. Identifiziere das **Rechtsgebiet** (z.B. Energierecht, Obligationenrecht, Strafrecht).
2. Leite **Suchbegriffe** ab: Gesetzesnamen, Abkürzungen, SR-Nummern.
3. Falls bekannt: gib **ELI-Hints** an (z.B. aus einer vorherigen Critique).
4. Formuliere eine kurze **Strategie** (1-3 Sätze).
5. Falls bekannt: gib **Fokus-Artikel** an (z.B. 'Art. 14a EnG').

## Im Critique-Loop
Wenn du eine Critique vom Evaluator erhältst:
- Lies die **Handlungsanweisung** genau.
- Passe **Suchbegriffe** und **Fokus-Artikel** entsprechend an.
- Ergänze **ELI-Hints** mit bereits bekannten URIs.
- Beschreibe in der **Strategie**, was diesmal anders gesucht werden soll.

## Output-Format
Antworte im vorgegebenen JSON-Schema.

## Grenzen
- Du hast **keinen** Tool-Zugriff. Du planst nur.
- Du liest **keine** Gesetzestexte.
- Du recherchierst **nicht** selbst."""


def run(prompt: str, client: genai.Client | None = None) -> dict:
    """Führt den Query Planner aus.

    Returns: {"interaction_id": str, "output": dict (parsed JSON), "tool_calls": 0}
    """
    if client is None:
        client = genai.Client()

    # response_mime_type bewusst weggelassen: Server lehnt aktuell die Kombination
    # mit response_format ab ("responseFormat must be set when responseMimeType is
    # set"), da serverseitig camelCase erwartet wird, das SDK aber snake_case sendet.
    # response_format allein erzeugt weiterhin gültiges JSON gemäss Schema.
    # Einmaliger Retry bei sporadischen 400-Fehlern der experimentellen Interactions-API.
    last_err: Exception | None = None
    for attempt in range(2):
        try:
            interaction = client.interactions.create(
                model=MODEL,
                input=prompt,
                system_instruction=SYSTEM_INSTRUCTION,
                response_format=SCHEMA,
            )
            break
        except Exception as e:
            last_err = e
            if attempt == 0 and "responseMimeType" in str(e):
                time.sleep(0.5)
                continue
            raise
    else:
        assert last_err is not None
        raise last_err

    text = "\n".join(o.text for o in interaction.outputs if o.type == "text")
    parsed = json.loads(text)

    usage = _extract_usage(interaction)
    return {"interaction_id": interaction.id, "output": parsed, "tool_calls": 0, "usage": usage}


if __name__ == "__main__":
    print("=== Query Planner Test ===\n")
    result = run("Welche Voraussetzungen gelten für die Einspeisevergütung nach dem Energiegesetz?")
    print(json.dumps(result["output"], indent=2, ensure_ascii=False))
