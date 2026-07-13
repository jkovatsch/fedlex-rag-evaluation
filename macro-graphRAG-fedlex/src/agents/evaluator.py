"""
Evaluator Agent – Qualitätsprüfung des Syllogismus
====================================================
Prüft die Vollständigkeit und Korrektheit des juristischen Syllogismus
anhand von 4 Kriterien. Gibt passed=true oder strukturierte Critique zurück.

Kein Tool-Zugriff. Bewertet nur.
Output als strukturiertes JSON (response_format).

Input:  Syllogismus-JSON (vom Synthesizer)
Output: JSON gemäss evaluator_output.json Schema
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


SYSTEM_INSTRUCTION = (Path(__file__).parent / "instructions" / "evaluator.md").read_text()
SCHEMA = json.loads((Path(__file__).parent / "schemas" / "evaluator_output.json").read_text())
from config import LLM_MODEL as MODEL


def run(prompt: str, client: genai.Client | None = None) -> dict:
    """Führt den Evaluator Agent aus.

    Returns: {"interaction_id": str, "output": dict (parsed JSON), "tool_calls": 0}
    """
    if client is None:
        client = genai.Client(http_options={"timeout": 120_000})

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
    print("=== Evaluator Agent Test ===\n")
    syllogism = {
        "obersatz": "Gemäss Art. 19 Abs. 1 EnG haben Betreiber von Anlagen zur Erzeugung "
                    "von Elektrizität aus erneuerbaren Energien Anspruch auf Einspeisevergütung.",
        "untersatz": "Die Anlage muss die Mindestgrösse erreichen und Elektrizität aus "
                     "erneuerbaren Energien erzeugen.",
        "rechtsfolge": "Es besteht Anspruch auf Einspeisevergütung nach Art. 19 EnG.",
        "schranken": [
            {"norm": "Art. 38 EnG", "beschreibung": "Übergangsbestimmungen", "geltung": "in_kraft"}
        ],
        "quellen": [
            {"eli": "https://fedlex.data.admin.ch/eli/cc/2017/762", "eid": "art_19", "text": "Einspeisevergütung"}
        ],
        "geltungsstatus": "in_kraft",
    }
    result = run(
        "Bewerte den folgenden juristischen Syllogismus:\n\n"
        f"```json\n{json.dumps(syllogism, indent=2, ensure_ascii=False)}\n```\n\n"
        "Prüfe: Tatbestand vollständig? Schranken geprüft? Quellen verifizierbar? Geltung aktuell?"
    )
    print(json.dumps(result["output"], indent=2, ensure_ascii=False))
