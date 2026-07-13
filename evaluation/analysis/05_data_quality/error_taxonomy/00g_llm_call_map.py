"""00g — LLM-Call-Map: jeder generate_content()-Aufruf der vier Systeme.

Pro Aufruf: Datei, Zeile, model-Ausdruck, system_instruction-Ausdruck,
temperature, max_output_tokens, tools-Variable. Zusätzlich: Inventar
aller SYSTEM_INSTRUCTION/SYSTEM_PROMPT-Konstanten (inline oder aus .md
geladen) — Pfad, Zeichenzahl, erste 80 Zeichen.

Read-only. Keine API-Calls.
"""
from __future__ import annotations

import re
from pathlib import Path

from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[4]

# Code-Bäume, die echten Produktionscode enthalten (kein venv, kein draft)
SYSTEM_ROOTS = [
    ("macro-vRAG", ROOT / "macro-vRAG-fedlex"),
    ("micro-vRAG", ROOT / "micro-vRAG-fedlex"),
    ("macro-graphRAG", ROOT / "macro-graphRAG-fedlex/src"),
    ("micro-graphRAG", ROOT / "micro-graphRAG-fedlex"),
]

# Pfad-Filter: Test-/Validierungs-/draft-/venv-Dateien NICHT zur
# Produktionspipeline zählen, aber separat anzeigen.
EXCLUDE_DIRS = {"venv", ".venv", "node_modules", "__pycache__",
                "draft-graphRAG-fedlex", "frontend", "data",
                "tests", "test"}

# zwei API-Stile: google.genai client.models.generate_content(...)
# und client.interactions.create(...) (verwendet von macro-graphRAG)
CALL_RX = re.compile(
    r"\.(?:generate_content|interactions\.create)\s*\("
)


def is_excluded(p: Path) -> bool:
    return any(part in EXCLUDE_DIRS for part in p.parts)


def parse_call(text: str, start: int) -> tuple[dict[str, str], int, int]:
    """Walk paren depth from `start` (positioned at the `(` after .generate_content).
    Return params dict, line_start, line_end."""
    depth = 0
    i = start
    while i < len(text):
        c = text[i]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                end = i
                break
        i += 1
    else:
        end = len(text) - 1
    body = text[start:end + 1]

    params: dict[str, str] = {}
    # Top-level kwargs
    for key in ("model", "contents", "config", "tools",
                "system_instruction", "temperature", "max_output_tokens"):
        m = re.search(rf"\b{key}\s*=\s*([^,\n)]+)", body)
        if m:
            params[key] = m.group(1).strip()

    # config kann GenerateContentConfig(...) oder dict sein → suche darin
    cfg_call = re.search(
        r"(?:types\.)?GenerateContentConfig\s*\((.*?)\)", body, re.DOTALL
    )
    cfg_dict = re.search(r"\bconfig\s*=\s*\{(.*?)\}", body, re.DOTALL)
    cfg_body = cfg_call.group(1) if cfg_call else (
        cfg_dict.group(1) if cfg_dict else "")
    if cfg_body:
        for key in ("system_instruction", "temperature",
                    "max_output_tokens", "tools", "response_mime_type"):
            if key in params:
                continue
            m = re.search(
                rf"['\"]?{key}['\"]?\s*[:=]\s*([^,\n}})]+)", cfg_body
            )
            if m:
                params[key] = m.group(1).strip()

    line_start = text.count("\n", 0, start) + 1
    line_end = text.count("\n", 0, end) + 1
    return params, line_start, line_end


def find_str_constant(text: str, name: str) -> str | None:
    """Find module-level NAME = "..." (single or triple quoted)."""
    m = re.search(
        rf"^{name}\s*=\s*(?:r|f|rf|fr)?(\"\"\"|'''|\"|')(.*?)\1",
        text, re.DOTALL | re.MULTILINE,
    )
    return m.group(2) if m else None


def find_load_md(text: str, name: str) -> str | None:
    """Detects pattern NAME = (... read_text() of a .md file)."""
    block = re.search(rf"^{name}\s*=\s*([^\n]+(?:\n\s+[^\n]+)*)",
                      text, re.MULTILINE)
    if not block:
        return None
    expr = block.group(1)
    md = re.search(r"['\"]([^'\"]+\.md)['\"]", expr)
    if md:
        return md.group(1)
    return None


def main() -> None:
    console = Console()

    # ── Aufruf-Inventar ────────────────────────────────────────────────
    rows: list[dict] = []
    for system, root in SYSTEM_ROOTS:
        if not root.exists():
            continue
        for fp in sorted(root.rglob("*.py")):
            if is_excluded(fp):
                continue
            try:
                text = fp.read_text()
            except Exception:
                continue
            for m in CALL_RX.finditer(text):
                params, line_start, _ = parse_call(text, m.end() - 1)
                rows.append({
                    "system": system,
                    "path": str(fp.relative_to(ROOT)),
                    "line": line_start,
                    "model": params.get("model", "—"),
                    "system_instruction":
                        params.get("system_instruction", "—"),
                    "tools": params.get("tools", "—"),
                    "temperature": params.get("temperature", "—"),
                    "max_output_tokens":
                        params.get("max_output_tokens", "—"),
                })

    console.rule("[bold]generate_content()-Aufrufe (Produktion)")
    t = Table(title=f"insg. {len(rows)} Aufrufe in 4 Systemen")
    t.add_column("System")
    t.add_column("Datei : Zeile", overflow="fold")
    t.add_column("model")
    t.add_column("system_instruction")
    t.add_column("tools")
    t.add_column("temp")
    t.add_column("max_tok")
    for r in rows:
        t.add_row(
            r["system"], f"{r['path']} : {r['line']}",
            r["model"], r["system_instruction"], r["tools"],
            r["temperature"], r["max_output_tokens"],
        )
    console.print(t)

    # ── Prompt-Inventar (inline + .md-Datei) ──────────────────────────
    console.rule("[bold]System-Prompt-Inventar "
                 "(SYSTEM_INSTRUCTION / SYSTEM_PROMPT)")
    t2 = Table()
    t2.add_column("System")
    t2.add_column("Datei : Zeile", overflow="fold")
    t2.add_column("Variable")
    t2.add_column("Quelle")
    t2.add_column("chars", justify="right")
    t2.add_column("Vorschau", overflow="fold")

    for system, root in SYSTEM_ROOTS:
        if not root.exists():
            continue
        for fp in sorted(root.rglob("*.py")):
            if is_excluded(fp):
                continue
            try:
                text = fp.read_text()
            except Exception:
                continue
            for varname in ("SYSTEM_INSTRUCTION", "SYSTEM_PROMPT"):
                # Inline-Konstante?
                inline = find_str_constant(text, varname)
                # .md-Datei?
                md = find_load_md(text, varname) if not inline else None
                if not inline and not md:
                    continue
                line_no = text.find(f"{varname} =")
                line_no = text.count("\n", 0, line_no) + 1 if line_no >= 0 else 0

                if inline is not None:
                    chars = len(inline)
                    preview = inline.replace("\n", " ⏎ ")[:80]
                    src = "inline"
                else:
                    # Suche in mehreren Verzeichnissen (Agent-Folder, instructions/)
                    candidates = [
                        fp.parent / md,
                        fp.parent / "instructions" / md,
                        fp.parent.parent / "instructions" / md,
                    ]
                    md_path = next(
                        (c.resolve() for c in candidates if c.exists()),
                        None,
                    )
                    if md_path and md_path.exists():
                        content = md_path.read_text()
                        chars = len(content)
                        preview = content.replace("\n", " ⏎ ")[:80]
                        try:
                            src = str(md_path.relative_to(ROOT))
                        except ValueError:
                            src = str(md_path)
                    else:
                        chars = 0
                        preview = "[red]Datei nicht auflösbar[/red]"
                        src = md or "?"
                t2.add_row(
                    system,
                    f"{fp.relative_to(ROOT)} : {line_no}",
                    varname, src, str(chars), preview,
                )
    console.print(t2)


if __name__ == "__main__":
    main()
