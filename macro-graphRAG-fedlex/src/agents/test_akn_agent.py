"""
Test AKN Agent – Gemini + Function Calling über die Interactions API
=====================================================================
Gemini bekommt die AKN-Tools (Akoma Ntoso XML-Parser) als Functions und
kann autonom Gesetzestexte analysieren, durchsuchen und strukturiert ausgeben.

Braucht zuerst eine XML-URL (via JOLux Metadaten oder direktem Input).

Usage:
    python -m src.agents.test_akn_agent
    # oder direkt:
    python src/agents/test_akn_agent.py
"""

import json
import sys
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

from google import genai
import src.backend.akn_tools as akn
import src.backend.jolux_tools as jolux  # für XML-URL-Auflösung

# ==========================================
# Tool-Definitionen (Function Declarations)
# ==========================================

AKN_TOOLS = [
    # JOLux-Bridge: um XML-URL zu finden
    {
        "type": "function",
        "name": "search_law",
        "description": "Sucht Schweizer Gesetze nach Titel, Abkürzung oder SR-Nummer. Liefert ELI-URIs. Erster Schritt um ein Gesetz zu finden.",
        "parameters": {
            "type": "object",
            "properties": {
                "query_text": {"type": "string", "description": "Suchbegriff: Gesetzesname, Abkürzung oder SR-Nummer"},
                "limit": {"type": "integer", "description": "Max. Anzahl Resultate (default: 10)"},
            },
            "required": ["query_text"],
        },
    },
    {
        "type": "function",
        "name": "get_law_metadata",
        "description": "Holt Metadaten inkl. xml_url eines Gesetzes. Brauchst du, um die XML-URL für die AKN-Tools zu erhalten.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
    # AKN-Tools
    {
        "type": "function",
        "name": "get_document_structure",
        "description": "Gibt die komplette Dokumentstruktur als Baum zurück (Bücher, Teile, Kapitel, Abschnitte, Artikel, Absätze) mit eId und Typ.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
                "xml_url": {"type": "string", "description": "URL zum XML-Dokument"},
            },
            "required": ["eli_uri", "xml_url"],
        },
    },
    {
        "type": "function",
        "name": "get_article_text",
        "description": "Holt den vollständigen Text eines bestimmten Artikels inkl. Fussnoten und Referenzen.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
                "xml_url": {"type": "string", "description": "URL zum XML-Dokument"},
                "article_eid": {"type": "string", "description": "eId des Artikels (z.B. 'art_14' oder 'art_14a')"},
            },
            "required": ["eli_uri", "xml_url", "article_eid"],
        },
    },
    {
        "type": "function",
        "name": "get_all_references",
        "description": "Extrahiert alle Inline-Referenzen (akn:ref) aus dem Dokument mit Quelle, Zieltext und URI.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
                "xml_url": {"type": "string", "description": "URL zum XML-Dokument"},
            },
            "required": ["eli_uri", "xml_url"],
        },
    },
    {
        "type": "function",
        "name": "search_text",
        "description": "Volltextsuche im Gesetzestext. Findet Artikel die den Suchbegriff enthalten.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
                "xml_url": {"type": "string", "description": "URL zum XML-Dokument"},
                "query": {"type": "string", "description": "Suchbegriff"},
            },
            "required": ["eli_uri", "xml_url", "query"],
        },
    },
    {
        "type": "function",
        "name": "get_readable_document",
        "description": "Gibt das gesamte Gesetz als lesbaren, hierarchisch strukturierten Textauszug zurück. ACHTUNG: Kann sehr lang sein bei grossen Gesetzen.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
                "xml_url": {"type": "string", "description": "URL zum XML-Dokument"},
            },
            "required": ["eli_uri", "xml_url"],
        },
    },
]

# ==========================================
# Tool-Dispatcher
# ==========================================

TOOL_FUNCTIONS = {
    # JOLux-Bridge
    "search_law": lambda **kw: jolux.search_law(kw["query_text"], kw.get("limit", 10)),
    "get_law_metadata": lambda **kw: jolux.get_law_metadata(kw["eli_uri"]),
    # AKN-Tools
    "get_document_structure": lambda **kw: akn.get_document_structure(kw["eli_uri"], kw["xml_url"]),
    "get_article_text": lambda **kw: akn.get_article_text(kw["eli_uri"], kw["xml_url"], kw["article_eid"]),
    "get_all_references": lambda **kw: akn.get_all_references(kw["eli_uri"], kw["xml_url"]),
    "search_text": lambda **kw: akn.search_text(kw["eli_uri"], kw["xml_url"], kw["query"]),
    "get_readable_document": lambda **kw: akn.get_readable_document(kw["eli_uri"], kw["xml_url"]),
}

SYSTEM_INSTRUCTION = """Du bist ein Schweizer Rechtsexperte mit Zugang zu Gesetzestexten im Akoma Ntoso Format.
Du kannst Gesetzestexte analysieren, durchsuchen, die Struktur anzeigen und einzelne Artikel lesen.

Workflow:
1. Wenn der User ein Gesetz nennt, verwende search_law um die ELI-URI zu finden.
2. Verwende get_law_metadata um die xml_url zu erhalten (brauchst du für alle AKN-Tools).
3. Dann verwende die passenden AKN-Tools um die Frage zu beantworten.

Tipps:
- Verwende get_document_structure um einen Überblick über den Aufbau zu bekommen.
- Verwende search_text um bestimmte Begriffe zu finden.
- Verwende get_article_text um einen spezifischen Artikel zu lesen.
- Verwende get_readable_document nur wenn der User das ganze Gesetz braucht (kann lang sein!).

Antworte auf Deutsch, klar strukturiert. Gib Artikel-eIds und ELI-URIs an."""


def run_agent_loop(user_input: str, max_turns: int = 15):
    """Führt den Agent mit Function-Calling-Loop aus."""
    client = genai.Client()

    print(f"\n{'='*60}")
    print(f"🧑 User: {user_input}")
    print(f"{'='*60}\n")

    interaction = client.interactions.create(
        model="gemini-3-flash-preview",
        input=user_input,
        tools=AKN_TOOLS,
        system_instruction=SYSTEM_INSTRUCTION,
    )

    for turn in range(max_turns):
        function_calls = [o for o in interaction.outputs if o.type == "function_call"]

        if not function_calls:
            for output in interaction.outputs:
                if output.type == "text":
                    print(f"🤖 Agent:\n{output.text}\n")
            break

        function_results = []
        for fc in function_calls:
            print(f"  🔧 Tool: {fc.name}({json.dumps(fc.arguments, ensure_ascii=False)})")

            func = TOOL_FUNCTIONS.get(fc.name)
            if func:
                try:
                    result = func(**fc.arguments)
                    result_str = json.dumps(result, ensure_ascii=False, default=str)
                    if len(result_str) > 30000:
                        result_str = result_str[:30000] + "... [truncated]"
                    print(f"  ✅ → {len(result_str)} Zeichen")
                except Exception as e:
                    result_str = json.dumps({"error": str(e)})
                    print(f"  ❌ → Error: {e}")
            else:
                result_str = json.dumps({"error": f"Unknown tool: {fc.name}"})
                print(f"  ❌ → Unknown tool: {fc.name}")

            function_results.append({
                "type": "function_result",
                "name": fc.name,
                "call_id": fc.id,
                "result": result_str,
            })

        interaction = client.interactions.create(
            model="gemini-3-flash-preview",
            previous_interaction_id=interaction.id,
            tools=AKN_TOOLS,
            system_instruction=SYSTEM_INSTRUCTION,
            input=function_results,
        )
    else:
        print("⚠️  Max turns erreicht.")

    print(f"{'='*60}\n")


# ==========================================
# Test-Cases
# ==========================================

TEST_QUERIES = [
    # Tool 1: get_document_structure (via search_law + get_law_metadata)
    "Zeig mir die Struktur des Energiegesetzes (EnG, SR 730.0). Welche Kapitel und Abschnitte gibt es?",
    # Tool 2: get_article_text
    "Was steht in Artikel 2 des EnG? Gib mir den vollen Text mit Fussnoten.",
    # Tool 3: get_all_references
    "Welche Gesetze werden im Energiegesetz referenziert? Liste alle Inline-Referenzen auf.",
    # Tool 4: search_text
    "Suche im Energiegesetz nach dem Begriff 'erneuerbare Energien'. In welchen Artikeln kommt er vor?",
    # Tool 5: get_readable_document
    "Gib mir den lesbaren Text von Kapitel 1 des Energiegesetzes.",
    # Multi-Tool: Struktur → Artikel → Suche
    "Zeig mir zuerst die Struktur des Energiegesetzes, dann den Text von Artikel 10, und suche nach 'Subventionen'.",
    # Edge case: Artikel mit Buchstabe
    "Was steht in Artikel 14a des Energiegesetzes?",
    # Verschiedenes Gesetz
    "Zeig mir die Struktur des Obligationenrechts (OR, SR 220).",
]


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "--all":
            print("\n🚀 AKN Agent – Vollständiger Testlauf")
            print("=" * 60)
            for i, q in enumerate(TEST_QUERIES):
                print(f"\n📋 Test {i+1}/{len(TEST_QUERIES)}")
                run_agent_loop(q)
        elif sys.argv[1].isdigit():
            idx = int(sys.argv[1])
            if 0 <= idx < len(TEST_QUERIES):
                run_agent_loop(TEST_QUERIES[idx])
            else:
                print(f"❌ Index {idx} ungültig. 0-{len(TEST_QUERIES)-1} verfügbar.")
        else:
            run_agent_loop(" ".join(sys.argv[1:]))
    else:
        print("\n🚀 AKN Agent Test")
        print("=" * 60)
        run_agent_loop(TEST_QUERIES[0])

        print("\n💡 Verfügbare Test-Queries:")
        for i, q in enumerate(TEST_QUERIES):
            print(f"  [{i}] {q}")
        print(f"\n  python src/agents/test_akn_agent.py <nr>      → einzelner Test")
        print(f"  python src/agents/test_akn_agent.py --all     → alle Tests")
        print(f"  python src/agents/test_akn_agent.py 'Frage'   → freie Frage")
