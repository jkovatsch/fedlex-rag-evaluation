"""
tools_orchestrator.py – Orchestrator Toolkit (Meta-Tools)
==========================================================
Die 2 Meta-Tools des Orchestrators:
- ask_macro_finder: Delegiert an den Macro-Finder (SPARQL)
- ask_micro_group: Delegiert an die Micro-Agent Group (XML + Hierarchie)

Kein Dispatcher nötig – der Orchestrator ruft die Sub-Agents
direkt über macro_finder.run() / micro_group.run() auf.
"""

ORCHESTRATOR_TOOLS = [
    {
        "type": "function",
        "name": "ask_macro_finder",
        "description": (
            "Frage den Macro-Finder (JOLux/SPARQL). Er sucht nach Schweizer Gesetzen "
            "und liefert: ELI-URI, SR-Nummer, Titel, XML-URL, Status. "
            "Kann auch verwandte Gesetze, Versionen und Gültigkeitsstatus finden. "
            "Gib ihm eine klare Frage oder Anweisung."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "question": {
                    "type": "string",
                    "description": "Die Frage oder Anweisung an den Macro-Finder.",
                },
            },
            "required": ["question"],
        },
    },
    {
        "type": "function",
        "name": "ask_micro_group",
        "description": (
            "Durchsucht ein Gesetz UND automatisch alle übergeordneten Gesetze parallel. "
            "Baut die Hierarchie über den Ingress auf "
            "(z.B. Verordnung → Bundesgesetz → Bundesverfassung). "
            "Gibt Ergebnisse aus allen Ebenen zurück."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "question": {
                    "type": "string",
                    "description": "Die rechtliche Frage, die beantwortet werden soll.",
                },
                "eli_uri": {
                    "type": "string",
                    "description": "ELI-URI des Gesetzes (vom Macro-Finder).",
                },
                "xml_url": {
                    "type": "string",
                    "description": "URL zum XML-Dokument (vom Macro-Finder).",
                },
                "sr_number": {
                    "type": "string",
                    "description": "SR-Nummer des Gesetzes (vom Macro-Finder, z.B. '730.0').",
                },
            },
            "required": ["question", "eli_uri", "xml_url", "sr_number"],
        },
    },
    {
        "type": "function",
        "name": "ask_judge",
        "description": (
            "Lässt einen kritischen Prüfer deinen vorgeschlagenen Artikel verifizieren. "
            "Der Judge liest den Artikel im XML, prüft ob er die Frage beantwortet, "
            "und kann einen besseren Artikel vorschlagen. "
            "Nutze ihn NACH der Micro-Agent Group, bevor du deine finale Antwort gibst."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "question": {
                    "type": "string",
                    "description": "Die ursprüngliche rechtliche Frage.",
                },
                "sr_number": {
                    "type": "string",
                    "description": "SR-Nummer des Gesetzes (z.B. '730.0').",
                },
                "eid": {
                    "type": "string",
                    "description": "Die vorgeschlagene eId (z.B. 'art_29').",
                },
                "eli_uri": {
                    "type": "string",
                    "description": "ELI-URI des Gesetzes.",
                },
                "xml_url": {
                    "type": "string",
                    "description": "URL zum XML-Dokument.",
                },
            },
            "required": ["question", "sr_number", "eid", "eli_uri", "xml_url"],
        },
    },
]
