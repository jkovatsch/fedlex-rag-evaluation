"""Quick validation of all 6 Phase 2 agents."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import inspect
from src.agents.norm_finder import run as nf_run, SYSTEM_INSTRUCTION as nf_si, NORM_FINDER_TOOLS
from src.agents.rule_extractor import run as re_run, SYSTEM_INSTRUCTION as re_si, RULE_EXTRACTOR_TOOLS, _MIDDLEWARE
from src.agents.context_agent import run as ca_run, SYSTEM_INSTRUCTION as ca_si, CONTEXT_AGENT_TOOLS
from src.agents.scope_agent import run as sa_run, SYSTEM_INSTRUCTION as sa_si, SCOPE_AGENT_TOOLS
from src.agents.synthesizer import run as sy_run, SYSTEM_INSTRUCTION as sy_si, SCHEMA as sy_schema
from src.agents.evaluator import run as ev_run, SYSTEM_INSTRUCTION as ev_si, SCHEMA as ev_schema

print("=== Agent Imports OK ===")
print(f"Norm-Finder:    tools={len(NORM_FINDER_TOOLS):>2}, instruction={len(nf_si):>5} chars")
print(f"Rule Extractor: tools={len(RULE_EXTRACTOR_TOOLS):>2}, instruction={len(re_si):>5} chars, middleware={len(_MIDDLEWARE)} fns")
print(f"Context Agent:  tools={len(CONTEXT_AGENT_TOOLS):>2}, instruction={len(ca_si):>5} chars")
print(f"Scope Agent:    tools={len(SCOPE_AGENT_TOOLS):>2}, instruction={len(sa_si):>5} chars")
print(f"Synthesizer:    schema keys={list(sy_schema['properties'].keys())}")
print(f"Evaluator:      schema keys={list(ev_schema['properties'].keys())}")
print()

for name, fn in [("norm_finder", nf_run), ("rule_extractor", re_run), ("context_agent", ca_run),
                 ("scope_agent", sa_run), ("synthesizer", sy_run), ("evaluator", ev_run)]:
    sig = inspect.signature(fn)
    params = list(sig.parameters.keys())
    print(f"  {name:.<20} run({', '.join(params)})")

print("\n=== ALL 6 AGENTS VALID ===")
