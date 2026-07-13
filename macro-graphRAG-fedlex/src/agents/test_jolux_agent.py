"""
Test JOLux Agent – Gemini + Function Calling über die Interactions API
======================================================================
Gemini bekommt die JOLux-Tools als Functions und kann sie autonom aufrufen,
um Fragen über Schweizer Bundesrecht zu beantworten.

Usage:
    python -m src.agents.test_jolux_agent
    # oder direkt:
    python src/agents/test_jolux_agent.py
"""

import json
import sys
import os
from pathlib import Path

# Projekt-Root zum Path hinzufügen
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

from google import genai
import src.backend.jolux_tools as jolux

# ==========================================
# Tool-Definitionen (Function Declarations)
# ==========================================

JOLUX_TOOLS = [
    {
        "type": "function",
        "name": "search_law",
        "description": "Sucht Schweizer Gesetze nach Titel, Kurzbezeichnung (z.B. EnG, OR, ZGB) oder SR-Nummer. Immer zuerst verwenden, um die ELI-URI eines Gesetzes zu finden.",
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
        "description": "Holt die Kern-Metadaten eines Gesetzes: SR-Nummer, Titel, Inkrafttretungsdatum, Status, Rechtsgebiet, Dokumenttyp, Verantwortlichkeit, XML-URL.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes (z.B. https://fedlex.data.admin.ch/eli/cc/2017/762)"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_impacts",
        "description": "Holt alle Änderungs-Impacts (Historie) für ein Gesetz: Wer hat wann welchen Artikel wie geändert.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_article_history",
        "description": "Holt die komplette Änderungshistorie eines einzelnen Artikels.",
        "parameters": {
            "type": "object",
            "properties": {
                "article_uri": {"type": "string", "description": "URI des Artikels (z.B. https://fedlex.data.admin.ch/eli/cc/2017/762/art_14a)"},
            },
            "required": ["article_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_citations",
        "description": "Holt alle formellen Zitationen die ein Gesetz betreffen (ein- und ausgehend).",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_subdivisions",
        "description": "Holt alle bekannten Subdivisions (Artikel, Absätze, etc.) eines Gesetzes aus JOLux.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "explore_triples",
        "description": "Generischer Triple-Explorer: zeigt alle JOLux-Relationen (ein- und ausgehend) einer URI. Nützlich zum Debugging und Entdecken.",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {"type": "string", "description": "Beliebige Fedlex-URI"},
            },
            "required": ["uri"],
        },
    },
    {
        "type": "function",
        "name": "get_relations_tree",
        "description": "Baut einen Beziehungsbaum: Grundakt, ändernde Erlasse, zitierte/zitierende Gesetze, Entwürfe, Vernehmlassungen.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_consultations",
        "description": "Holt Vernehmlassungsinformationen (Consultation) zu einem Gesetz: Status, Phasen, Aufgaben, Stellungnahmen, Institutionen.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_drafts",
        "description": "Holt parlamentarische Entwürfe (Drafts) und legislative Aufgaben: Draft-IDs, Parlamentsgeschäft-Nummern, Prozesstyp.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_oc_details",
        "description": "Holt Details zur Amtlichen Sammlung (AS/OC): Publikationsdatum, Jahresnummer, Vollständigkeit, Format.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Gesetzes oder eines OC-Acts"},
            },
            "required": ["eli_uri"],
        },
    },
    {
        "type": "function",
        "name": "get_treaty_info",
        "description": "Holt Informationen zu Staatsverträgen (Treaties): Unterzeichnung, beteiligte Länder, Genehmigungsakt, Vertragstyp.",
        "parameters": {
            "type": "object",
            "properties": {
                "eli_uri": {"type": "string", "description": "ELI-URI des Treaty-Dokuments oder Gesetzes"},
            },
            "required": ["eli_uri"],
        },
    },
]

# ==========================================
# Tool-Dispatcher
# ==========================================

TOOL_FUNCTIONS = {
    "search_law": lambda **kw: jolux.search_law(kw["query_text"], kw.get("limit", 10)),
    "get_law_metadata": lambda **kw: jolux.get_law_metadata(kw["eli_uri"]),
    "get_impacts": lambda **kw: jolux.get_impacts(kw["eli_uri"]),
    "get_article_history": lambda **kw: jolux.get_article_history(kw["article_uri"]),
    "get_citations": lambda **kw: jolux.get_citations(kw["eli_uri"]),
    "get_subdivisions": lambda **kw: jolux.get_subdivisions(kw["eli_uri"]),
    "explore_triples": lambda **kw: jolux.explore_triples(kw["uri"]),
    "get_relations_tree": lambda **kw: jolux.get_relations_tree(kw["eli_uri"]),
    "get_consultations": lambda **kw: jolux.get_consultations(kw["eli_uri"]),
    "get_drafts": lambda **kw: jolux.get_drafts(kw["eli_uri"]),
    "get_oc_details": lambda **kw: jolux.get_oc_details(kw["eli_uri"]),
    "get_treaty_info": lambda **kw: jolux.get_treaty_info(kw["eli_uri"]),
}

SYSTEM_INSTRUCTION = """Du bist ein Schweizer Rechtsexperte mit Zugang zu den Fedlex JOLux-Tools.
Du kannst über die SPARQL-API Metadaten, Änderungshistorien, Zitationen, Beziehungsbäume,
Subdivisions, Vernehmlassungen, parlamentarische Entwürfe, Amtliche-Sammlung-Details
und Staatsvertrags-Informationen zu Schweizer Bundesgesetzen abfragen.

Verfügbare Tools:
- search_law: Gesetz finden (Name, Abkürzung, SR-Nr.)
- get_law_metadata: Kern-Metadaten (SR-Nr., Titel, Status, XML-URL, Datum)
- get_impacts: Änderungshistorie (wer hat wann was geändert)
- get_article_history: Historie eines einzelnen Artikels
- get_citations: Formelle Zitationen (ein-/ausgehend)
- get_subdivisions: Alle Subdivisions (Artikel, Absätze)
- explore_triples: Generischer Triple-Explorer (Debugging)
- get_relations_tree: Beziehungsbaum (Grundakt, Modifier, Zitationen, Entwürfe)
- get_consultations: Vernehmlassungen (Status, Phasen, Stellungnahmen)
- get_drafts: Parlamentarische Entwürfe (Draft-IDs, Geschäftsnummern)
- get_oc_details: Amtliche Sammlung Details (Publikation, Format)
- get_treaty_info: Staatsvertrags-Details (Unterzeichnung, Länder, Typ)

Workflow:
1. Wenn der User ein Gesetz nennt (Name, Abkürzung oder SR-Nr.), verwende zuerst search_law.
2. Dann verwende die passenden Tools um die Frage zu beantworten.
3. Antworte auf Deutsch, klar strukturiert.

Wichtig: Gib immer die ELI-URI und SR-Nummer an wenn möglich."""


def run_agent_loop(user_input: str, max_turns: int = 10):
    """Führt den Agent mit Function-Calling-Loop aus."""
    client = genai.Client()
    
    print(f"\n{'='*60}")
    print(f"🧑 User: {user_input}")
    print(f"{'='*60}\n")

    interaction = client.interactions.create(
        model="gemini-3-flash-preview",
        input=user_input,
        tools=JOLUX_TOOLS,
        system_instruction=SYSTEM_INSTRUCTION,
    )

    for turn in range(max_turns):
        # Prüfe ob Function Calls vorhanden sind
        function_calls = [o for o in interaction.outputs if o.type == "function_call"]
        
        if not function_calls:
            # Keine Tool-Calls mehr → finale Antwort
            for output in interaction.outputs:
                if output.type == "text":
                    print(f"🤖 Agent:\n{output.text}\n")
            break

        # Function Calls ausführen
        function_results = []
        for fc in function_calls:
            print(f"  🔧 Tool: {fc.name}({json.dumps(fc.arguments, ensure_ascii=False)})")
            
            func = TOOL_FUNCTIONS.get(fc.name)
            if func:
                try:
                    result = func(**fc.arguments)
                    result_str = json.dumps(result, ensure_ascii=False, default=str)
                    # Truncate bei sehr langen Ergebnissen
                    if len(result_str) > 15000:
                        result_str = result_str[:15000] + "... [truncated]"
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

        # Ergebnisse zurückschicken
        interaction = client.interactions.create(
            model="gemini-3-flash-preview",
            previous_interaction_id=interaction.id,
            tools=JOLUX_TOOLS,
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
    # Tool 1+2: search_law → get_law_metadata
    "Was ist das Energiegesetz (EnG)? Gib mir die Metadaten.",
    # Tool 3: get_impacts
    "Welche Änderungen (Impacts) gab es am Energiegesetz? Zeig die letzten 5.",
    # Tool 4: get_article_history
    "Zeig mir die Änderungshistorie von Artikel 14a des Energiegesetzes.",
    # Tool 5: get_citations
    "Welche Gesetze werden vom Energiegesetz zitiert und welche zitieren es?",
    # Tool 6: get_subdivisions
    "Welche Artikel und Subdivisions hat das Obligationenrecht (OR)?",
    # Tool 7: explore_triples
    "Erkunde die Triples der URI https://fedlex.data.admin.ch/eli/cc/2017/762. Was ist alles verknüpft?",
    # Tool 8: get_relations_tree
    "Zeig mir den kompletten Beziehungsbaum des Energiegesetzes.",
    # Tool 9: get_consultations
    "Gab es Vernehmlassungen zum Energiegesetz? Zeig mir Status und Details.",
    # Tool 10: get_drafts
    "Welche parlamentarischen Entwürfe gibt es zum Energiegesetz?",
    # Tool 11: get_oc_details
    "Zeig mir die Amtliche-Sammlung-Details des Energiegesetzes.",
    # Tool 12: get_treaty_info
    "Suche nach dem Lugano-Übereinkommen und zeig mir die Staatsvertrags-Informationen.",
    # Multi-Tool: Kombination
    "Vergleiche die Metadaten und Zitationen des Energiegesetzes mit dem CO2-Gesetz.",
]


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "--all":
            # Alle Test-Queries durchlaufen
            print("\n🚀 JOLux Agent – Vollständiger Testlauf")
            print("=" * 60)
            for i, q in enumerate(TEST_QUERIES):
                print(f"\n📋 Test {i+1}/{len(TEST_QUERIES)}")
                run_agent_loop(q)
        elif sys.argv[1].isdigit():
            # Bestimmten Test-Case laufen lassen
            idx = int(sys.argv[1])
            if 0 <= idx < len(TEST_QUERIES):
                run_agent_loop(TEST_QUERIES[idx])
            else:
                print(f"❌ Index {idx} ungültig. 0-{len(TEST_QUERIES)-1} verfügbar.")
        else:
            # Freie Eingabe
            run_agent_loop(" ".join(sys.argv[1:]))
    else:
        # Default: ersten Test laufen lassen
        print("\n🚀 JOLux Agent Test")
        print("=" * 60)
        run_agent_loop(TEST_QUERIES[0])
        
        print("\n💡 Verfügbare Test-Queries:")
        for i, q in enumerate(TEST_QUERIES):
            print(f"  [{i}] {q}")
        print(f"\n  python src/agents/test_jolux_agent.py <nr>      → einzelner Test")
        print(f"  python src/agents/test_jolux_agent.py --all     → alle Tests")
        print(f"  python src/agents/test_jolux_agent.py 'Frage'   → freie Frage")
