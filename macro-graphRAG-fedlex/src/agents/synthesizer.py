"""
Synthesizer Agent – Baut juristischen Syllogismus
===================================================
Nimmt die Ergebnisse der Recherche-Agenten und baut einen
strukturierten juristischen Syllogismus (Obersatz, Untersatz, Rechtsfolge).

Kein Tool-Zugriff. Arbeitet nur mit dem gelieferten Kontext.
Output als strukturiertes JSON (response_format).

Input:  Ergebnisse von Rule Extractor, Context Agent, Scope Agent
Output: JSON gemäss synthesizer_output.json Schema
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


SYSTEM_INSTRUCTION = (Path(__file__).parent / "instructions" / "synthesizer.md").read_text()
SCHEMA = json.loads((Path(__file__).parent / "schemas" / "synthesizer_output.json").read_text())
from config import LLM_MODEL as MODEL


def run(prompt: str, client: genai.Client | None = None) -> dict:
    """Führt den Synthesizer Agent aus.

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
    print("=== Synthesizer Agent Test ===\n")
    result = run(
        "Erstelle den juristischen Syllogismus für folgende Rechtsfrage:\n\n"
        "**Frage:** Welche Voraussetzungen gelten für die Einspeisevergütung?\n\n"
        "**Tatbestand (Rule Extractor):**\n"
        "Art. 19 EnG: Betreiber von Anlagen zur Erzeugung von Elektrizität aus erneuerbaren "
        "Energien haben Anspruch auf Einspeisevergütung, sofern die Anlage die Mindestgrösse "
        "erreicht (Abs. 1). Die Vergütung orientiert sich an den Gestehungskosten von "
        "Referenzanlagen (Abs. 2).\n"
        "Quellen: eli/cc/2017/762, eId art_19\n\n"
        "**Kontext (Context Agent):**\n"
        "Art. 19 EnG ist in Kraft seit 1.1.2018, letzte Änderung 1.1.2023.\n"
        "Zitiert von: EnV Art. 36-40.\n\n"
        "**Schranken (Scope Agent):**\n"
        "Art. 38 EnG: Übergangsbestimmungen. Einspeisevergütungsystem wird durch "
        "Einspeisevergütung mit Direktvermarktung ersetzt (Art. 21 EnG)."
    )
    print(json.dumps(result["output"], indent=2, ensure_ascii=False))
