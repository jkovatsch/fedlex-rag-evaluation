"""00h — Tool-Inventar der graphRAG-Systeme (read-only).

Drei Sichten:
  1. Definiert: was macro-graphRAG (tool_definitions.py) und micro-graphRAG
     (tools.py) deklarieren — Name + Beschreibungs-Vorschau.
  2. Genutzt: was tatsächlich in tool_log der Run-JSONs aufgerufen wird,
     aggregiert pro System × Modell und total.
  3. Konsistenz: definiert-aber-nie-aufgerufen / aufgerufen-aber-nicht-
     in-diesem-System-deklariert (Cross-Talk-Hinweis).
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[4]
RUNS = ROOT / "evaluation/results/runs"

MACRO_TOOLDEF = ROOT / "macro-graphRAG-fedlex/src/agents/tool_definitions.py"
MICRO_TOOLDEF = ROOT / "micro-graphRAG-fedlex/tools.py"


def parse_dict_tools(path: Path) -> list[tuple[str, str]]:
    """Extrahiert (name, beschreibung) aus dict-Stil FunctionDeclarations."""
    if not path.exists():
        return []
    text = path.read_text()
    out: list[tuple[str, str]] = []
    for m in re.finditer(
        r"['\"]name['\"]\s*:\s*['\"]([^'\"]+)['\"]"
        r"\s*,\s*"
        r"['\"]description['\"]\s*:\s*['\"]([^'\"]*)['\"]",
        text,
    ):
        out.append((m.group(1), m.group(2)))
    # Falls description nicht direkt nach name kommt: name allein erfassen
    found_names = {n for n, _ in out}
    for m in re.finditer(r"['\"]name['\"]\s*:\s*['\"]([^'\"]+)['\"]", text):
        if m.group(1) not in found_names:
            out.append((m.group(1), ""))
            found_names.add(m.group(1))
    return out


def main() -> None:
    console = Console()

    # ── Definierte Tools ──────────────────────────────────────────────
    macro_tools = parse_dict_tools(MACRO_TOOLDEF)
    micro_tools = parse_dict_tools(MICRO_TOOLDEF)

    macro_set = {n for n, _ in macro_tools}
    micro_set = {n for n, _ in micro_tools}

    console.rule("[bold]Definierte Tools (Quelltext)")
    t = Table(title=f"macro-graphRAG: {len(macro_tools)} | "
              f"micro-graphRAG: {len(micro_tools)}")
    t.add_column("System")
    t.add_column("Tool")
    t.add_column("Beschreibung (Vorschau)", overflow="fold")
    for n, d in sorted(macro_tools):
        t.add_row("macro-graphRAG", n, d[:80] if d else "—")
    for n, d in sorted(micro_tools):
        t.add_row("micro-graphRAG", n, d[:80] if d else "—")
    console.print(t)

    # ── Tatsächliche Nutzung aus tool_log ─────────────────────────────
    # Schlüssel: (system, model) → Counter[tool_name]
    usage: dict[tuple[str, str], Counter] = defaultdict(Counter)
    n_files = 0
    n_files_with_tool_log = 0
    n_total_calls = 0
    for fp in sorted(RUNS.rglob("*.json")):
        try:
            data = json.loads(fp.read_text())
        except Exception:
            continue
        n_files += 1
        system = data.get("system", "?")
        if "graph" not in system.lower():
            continue
        model = str(data.get("model_name") or data.get("model", "?"))
        tlog = data.get("tool_log") or []
        if tlog:
            n_files_with_tool_log += 1
        for entry in tlog:
            if isinstance(entry, dict):
                tname = entry.get("tool", "?")
                usage[(system, model)][tname] += 1
                n_total_calls += 1

    console.rule(
        f"[bold]Tool-Nutzung (tool_log)  · {n_total_calls} Calls in "
        f"{n_files_with_tool_log}/{n_files} Files"
    )
    # Aggregiere Total-Counter
    total_by_system: dict[str, Counter] = defaultdict(Counter)
    for (sysname, _model), c in usage.items():
        total_by_system[sysname] += c

    t2 = Table(title="Aufrufe je System × Tool")
    t2.add_column("System")
    t2.add_column("Tool")
    t2.add_column("Calls", justify="right")
    t2.add_column("Anteil", justify="right")
    t2.add_column("definiert hier?", justify="center")

    for sysname in sorted(total_by_system):
        total = sum(total_by_system[sysname].values())
        defs = macro_set if sysname == "macro-graphRAG" else \
            micro_set if sysname == "micro-graphRAG" else set()
        for tool, n in total_by_system[sysname].most_common():
            mark = "[green]✓[/green]" if tool in defs else "[red]✗[/red]"
            t2.add_row(sysname, tool, str(n),
                       f"{n/total*100:.1f}%", mark)
    console.print(t2)

    # ── Konsistenz ────────────────────────────────────────────────────
    console.rule("[bold]Konsistenz: definiert vs. genutzt")
    t3 = Table()
    t3.add_column("System")
    t3.add_column("Status")
    t3.add_column("Tools")
    for sysname, defs in (("macro-graphRAG", macro_set),
                          ("micro-graphRAG", micro_set)):
        used = set(total_by_system.get(sysname, Counter()).keys())
        dead = sorted(defs - used)
        ghost = sorted(used - defs)
        t3.add_row(sysname,
                   f"definiert={len(defs)}, genutzt={len(used)}, "
                   f"toter Code={len(dead)}, ungedeckt={len(ghost)}",
                   "")
        if dead:
            t3.add_row("", "[yellow]definiert, nie aufgerufen[/yellow]",
                       ", ".join(dead))
        if ghost:
            t3.add_row("", "[red]aufgerufen, aber NICHT in dieser "
                       "System-Definition[/red]",
                       ", ".join(ghost))
    console.print(t3)


if __name__ == "__main__":
    main()
