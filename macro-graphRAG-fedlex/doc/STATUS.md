# ansV Fedlex – Projektstatus

> Letzte Aktualisierung: 31. März 2026

## Übersicht

| Phase | Status | Fortschritt |
|-------|--------|-------------|
| Phase 0 – Fundament | ✅ Erledigt | 6/6 |
| Phase 1 – Agent-Infrastruktur | ✅ Erledigt | 4/4 |
| Phase 2 – Agenten | ✅ Erledigt | 6/6 |
| Phase 3 – Orchestrator + Pipeline | ✅ Erledigt | 3/3 |
| Phase 4 – Integration & API | ✅ Erledigt | 3/3 |

**Aktueller Meilenstein: M4 ✅ — alle Phasen abgeschlossen**

---

## Phase 0 – Fundament ✅

| Artefakt | Status | Datei | Anmerkungen |
|----------|--------|-------|-------------|
| JOLux Tools (12) | ✅ | `src/backend/jolux_tools.py` | 42 Validierungstests grün |
| AKN Tools (5) | ✅ | `src/backend/akn_tools.py` | 24 Validierungstests grün |
| FastAPI Backend | ✅ | `src/backend/main.py` | 17 REST-Endpunkte |
| React Frontend | ✅ | `src/frontend/src/App.jsx` | Suche + 3 Tabs + Terminal |
| Test-Agenten | ✅ | `src/agents/test_jolux_agent.py`, `test_akn_agent.py` | Interactions API + Function Calling verifiziert |
| Architektur v4 | ✅ | `doc/agent_architecture.dot` | Juristischer Syllogismus + Extended Bridge |
| Realisierungsplan | ✅ | `doc/realization_plan.dot` | 5 Phasen, 5 Meilensteine |
| Validierung JOLux | ✅ | `src/agents/validate_jolux.py` | 42/42 grün (Energiegesetz SR 730.0) |
| Validierung AKN | ✅ | `src/agents/validate_akn.py` | 24/24 grün (Energiegesetz SR 730.0) |

---

## Phase 1 – Agent-Infrastruktur ✅

| Artefakt | Status | Datei | Abhängig von |
|----------|--------|-------|-------------|
| AKN Middleware | ✅ | `src/backend/akn_middleware.py` | akn_tools.py |
| JSON Schemas | ✅ | `src/agents/schemas/` | agent_architecture.dot |
| System Instructions | ✅ | `src/agents/instructions/` | agent_architecture.dot |
| Tool Declarations | ✅ | `src/agents/tool_definitions.py` | test_*_agent.py |

### Notizen Phase 1
- **AKN Middleware**: XML → strukturiertes Markdown, Token-Budget-Logik, eId beibehalten
- **Extended Bridge**: 5 JOLux Tools (search_law, get_law_metadata, get_citations, get_subdivisions, get_article_history) für AKN-Agenten
- **Tool Declarations**: Refactored aus test_jolux_agent.py / test_akn_agent.py (DRY)

---

## Phase 2 – Agenten ✅

| Agent | Status | Datei | Tools | Besonderheit |
|-------|--------|-------|-------|--------------|
| Norm-Finder | ✅ | `src/agents/norm_finder.py` | JOLux × 12 | Tool-Calling Loop |
| Rule Extractor | ✅ | `src/agents/rule_extractor.py` | AKN × 5 + Bridge × 5 | AKN Middleware |
| Context Agent | ✅ | `src/agents/context_agent.py` | JOLux × 12 | Tool-Calling Loop |
| Scope Agent | ✅ | `src/agents/scope_agent.py` | AKN × 5 + Bridge × 5 | AKN Middleware |
| Synthesizer | ✅ | `src/agents/synthesizer.py` | Keine | response_format JSON |
| Evaluator | ✅ | `src/agents/evaluator.py` | Keine | response_format JSON |
| Validierung | ✅ | `src/agents/validate_agents.py` | — | Import + Interface-Check |

### Notizen Phase 2
- **Einheitliches Interface**: Alle Agenten: `run(prompt, client=None, ...) → {interaction_id, output, tool_calls}`
- **AKN Middleware**: Rule Extractor + Scope Agent nutzen Markdown statt JSON (Token-Reduktion)
- **response_format**: Synthesizer + Evaluator erzwingen JSON-Schema via `response_format` + `response_mime_type`
- **Standalone-testbar**: Jeder Agent hat `if __name__ == "__main__"` Block

---

## Phase 3 – Orchestrator + Pipeline ✅

| Artefakt | Status | Datei | Abhängig von |
|----------|--------|-------|-------------|
| Query Planner | ✅ | `src/agents/planner.py` | Schemas |
| Orchestrator | ✅ | `src/agents/orchestrator.py` | Alle Agenten |
| Pipeline Runner | ✅ | `src/agents/pipeline.py` | Orchestrator |
| Validierung | ✅ | `src/agents/validate_phase3.py` | — |

### Notizen Phase 3
- **Pipeline-Ablauf**: Planner → Norm-Finder → Rule Extractor → Context Agent → Scope Agent → Synthesizer → Evaluator
- **Critique-Loop**: Max 3 Durchläufe. Evaluator-Critique wird an Planner zurückgeführt
- **Orchestrator**: Python-Steuerlogik (kein LLM), baut Prompts akkumulativ aus Agent-Ergebnissen
- **Einheitliche Rückgabe**: `pipeline.run(frage) → {syllogismus, evaluation, passed, loops, total_tool_calls}`

---

## Phase 4 – Integration & API ✅

| Artefakt | Status | Datei | Abhängig von |
|----------|--------|-------|--------------|
| FastAPI Endpunkt | ✅ | `src/backend/main.py` (POST /api/agent/query) | Pipeline |
| Frontend Tab | ✅ | `src/frontend/src/App.jsx` (⚖️ Agent Tab) | API-Endpunkt |
| E2E-Tests | ✅ | `src/agents/validate_pipeline.py` (32/32 grün) | Pipeline |

### Notizen Phase 4
- **POST /api/agent/query**: Nimmt `{frage: str}`, gibt `{syllogismus, evaluation, passed, loops, tool_calls, duration}` zurück
- **Agent Tab**: Textarea + Analysieren-Button, Syllogismus-Darstellung (Obersatz/Untersatz/Rechtsfolge/Schranken/Quellen), Evaluations-Badges
- **E2E-Validierung**: Import-Check aller Module + Schema-/Instruktions-Existenz + FastAPI-Route-Registrierung

---

## Entscheidungslog

| Datum | Entscheidung | Begründung |
|-------|-------------|------------|
| 31.03.2026 | Juristischer Syllogismus statt PRO/CONTRA | Kontinentaleuropäisches Recht: Tatbestand → Rechtsfolge → Schranken |
| 31.03.2026 | Extended Bridge (5 JOLux Tools) für AKN-Agenten | Autonomes Reference-Following: Querverweis → search_law → get_article_text |
| 31.03.2026 | Gemini Interactions API mit prev_id-Kette | Server-seitiger Kontext, implicit caching, interaction-scoped tools |
| 31.03.2026 | AKN Middleware (XML → Markdown) | Token-Reduktion, eId beibehalten |
| 31.03.2026 | Critique-Loop max 3× | Evaluator → Planner mit strukturierter Handlungsanweisung |
