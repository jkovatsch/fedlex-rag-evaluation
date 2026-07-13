"""Quick validation of all Phase 3 artefacts."""
import sys
import inspect
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

# Phase 3 imports
from src.agents.planner import run as pl_run, SCHEMA as pl_schema, SYSTEM_INSTRUCTION as pl_si
from src.agents.orchestrator import run as orch_run, OrchestratorResult, StepResult
from src.agents.pipeline import run as pipe_run, MAX_CRITIQUE_LOOPS

# Verify planner
assert list(pl_schema["properties"].keys()) == ["rechtsgebiet", "suchbegriffe", "eli_hints", "strategie", "fokus_artikel"]
assert pl_schema["required"] == ["rechtsgebiet", "suchbegriffe", "strategie"]
print(f"Planner:      schema OK, instruction={len(pl_si)} chars")

# Verify orchestrator
sig = inspect.signature(orch_run)
params = list(sig.parameters.keys())
assert params == ["frage", "client", "critique"], f"Unexpected params: {params}"
# Verify OrchestratorResult fields
fields = [f.name for f in OrchestratorResult.__dataclass_fields__.values()]
assert "frage" in fields and "syllogismus" in fields and "evaluation" in fields
print(f"Orchestrator: run({', '.join(params)}), result fields={fields}")

# Verify pipeline
sig = inspect.signature(pipe_run)
params = list(sig.parameters.keys())
assert params == ["frage", "client", "verbose"], f"Unexpected params: {params}"
assert MAX_CRITIQUE_LOOPS == 3
print(f"Pipeline:     run({', '.join(params)}), max_loops={MAX_CRITIQUE_LOOPS}")

# Verify orchestrator imports all 7 agents
import src.agents.orchestrator as orch_mod
agent_imports = ["planner", "norm_finder", "rule_extractor", "context_agent", "scope_agent", "synthesizer", "evaluator"]
for name in agent_imports:
    assert hasattr(orch_mod, name), f"Missing import: {name}"
print(f"Orchestrator imports: {', '.join(agent_imports)}")

print("\n=== ALL PHASE 3 ARTEFACTS VALID ===")
