"""
Phase 4 – E2E Validation: Pipeline Import + Struktur-Check
=============================================================
Prüft, dass alle Multi-Agent-Komponenten korrekt importierbar sind,
die Pipeline-Funktion aufrufbar ist und der FastAPI-Endpoint registriert ist.

Kein Live-API-Call (dauert 30–120 s, braucht GOOGLE_API_KEY).
Stattdessen: Import-Validierung + Ausgabe-Schema-Check.

Usage:
    python -m src.agents.validate_pipeline
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))


def main():
    passed = 0
    failed = 0

    def check(label: str, fn):
        nonlocal passed, failed
        try:
            fn()
            print(f"  ✅ {label}")
            passed += 1
        except Exception as e:
            print(f"  ❌ {label}: {e}")
            failed += 1

    print("\n" + "=" * 60)
    print("  Phase 4 – E2E Validation")
    print("=" * 60)

    # 1. Pipeline importierbar
    print("\n--- Pipeline ---")
    check("import pipeline", lambda: __import__("src.agents.pipeline", fromlist=["run"]))

    from src.agents.pipeline import run as pipeline_run, MAX_CRITIQUE_LOOPS

    check("pipeline.run ist callable", lambda: assert_(callable(pipeline_run)))
    check("MAX_CRITIQUE_LOOPS == 3", lambda: assert_(MAX_CRITIQUE_LOOPS == 3))

    # 2. Orchestrator importierbar
    print("\n--- Orchestrator ---")
    check("import orchestrator", lambda: __import__("src.agents.orchestrator", fromlist=["run"]))

    from src.agents.orchestrator import run as orch_run, OrchestratorResult, StepResult

    check("orchestrator.run ist callable", lambda: assert_(callable(orch_run)))
    check("OrchestratorResult hat frage", lambda: assert_(hasattr(OrchestratorResult, "__dataclass_fields__") and "frage" in OrchestratorResult.__dataclass_fields__))
    check("StepResult hat agent", lambda: assert_(hasattr(StepResult, "__dataclass_fields__") and "agent" in StepResult.__dataclass_fields__))

    # 3. Planner importierbar
    print("\n--- Planner ---")
    check("import planner", lambda: __import__("src.agents.planner", fromlist=["run"]))

    # 4. Alle 6 Agenten importierbar
    print("\n--- Agenten ---")
    agent_modules = [
        "src.agents.norm_finder",
        "src.agents.rule_extractor",
        "src.agents.context_agent",
        "src.agents.scope_agent",
        "src.agents.synthesizer",
        "src.agents.evaluator",
    ]
    for mod in agent_modules:
        name = mod.split(".")[-1]
        check(f"import {name}", lambda m=mod: __import__(m, fromlist=["run"]))

    # 5. Tool-Definitionen
    print("\n--- Tool-Definitionen ---")
    check("import tool_definitions", lambda: __import__("src.agents.tool_definitions", fromlist=["TOOL_DISPATCHER"]))

    from src.agents.tool_definitions import (
        JOLUX_TOOLS, AKN_TOOLS, EXTENDED_BRIDGE,
        NORM_FINDER_TOOLS, RULE_EXTRACTOR_TOOLS,
        CONTEXT_AGENT_TOOLS, SCOPE_AGENT_TOOLS,
        TOOL_DISPATCHER, execute_tool,
    )

    check(f"JOLUX_TOOLS: {len(JOLUX_TOOLS)} tools", lambda: assert_(len(JOLUX_TOOLS) >= 10))
    check(f"AKN_TOOLS: {len(AKN_TOOLS)} tools", lambda: assert_(len(AKN_TOOLS) >= 5))
    check(f"TOOL_DISPATCHER: {len(TOOL_DISPATCHER)} entries", lambda: assert_(len(TOOL_DISPATCHER) >= 15))
    check("execute_tool ist callable", lambda: assert_(callable(execute_tool)))

    # 6. AKN Middleware
    print("\n--- AKN Middleware ---")
    check("import akn_middleware", lambda: __import__("src.backend.akn_middleware", fromlist=["reduce_structure"]))

    # 7. JSON-Schemas vorhanden
    print("\n--- JSON-Schemas ---")
    schema_dir = PROJECT_ROOT / "src" / "agents" / "schemas"
    for name in ["planner_output.json", "synthesizer_output.json", "evaluator_output.json"]:
        check(f"Schema {name} existiert", lambda n=name: assert_((schema_dir / n).is_file()))

    # 8. Instruktionen vorhanden
    print("\n--- Instruktionen ---")
    instr_dir = PROJECT_ROOT / "src" / "agents" / "instructions"
    for name in ["norm_finder.md", "rule_extractor.md", "context_agent.md", "scope_agent.md", "synthesizer.md", "evaluator.md"]:
        check(f"Instruktion {name} existiert", lambda n=name: assert_((instr_dir / n).is_file()))

    # 9. FastAPI Endpoint registriert
    print("\n--- FastAPI ---")
    from src.backend.main import app

    routes = {r.path for r in app.routes}
    check("/api/agent/query registriert", lambda: assert_("/api/agent/query" in routes))
    check("/api/health registriert", lambda: assert_("/api/health" in routes))
    check("/api/jolux/search registriert", lambda: assert_("/api/jolux/search" in routes))

    # Zusammenfassung
    total = passed + failed
    print(f"\n{'=' * 60}")
    print(f"  Ergebnis: {passed}/{total} checks bestanden", end="")
    if failed:
        print(f"  ({failed} fehlgeschlagen)")
    else:
        print("  — ALLES OK ✅")
    print("=" * 60 + "\n")

    return failed == 0


def assert_(condition):
    if not condition:
        raise AssertionError("Assertion failed")


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
