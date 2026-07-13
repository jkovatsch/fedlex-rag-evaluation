"""00n — Error-Message-Katalog (read-only).

Listet jede unique `error_message` und kreuztabuliert nach
(variant, system, agent, level).  Reine Inventur: was steht drin,
wie oft, wo.  Keine Bewertung.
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


def classify(msg: str) -> tuple[str, str | None]:
    """(category, agent)."""
    m = re.match(r"^(\w+):\s*Gemini-API hat nach (\d+)s", msg)
    if m:
        return ("Agent-Timeout", m.group(1))
    if msg.startswith("TIMEOUT nach "):
        return ("Run-Timeout", None)
    if "DEADLINE_EXCEEDED" in msg or "504" in msg:
        return ("API-DeadlineExceeded", None)
    return ("sonstiges", None)


def main() -> None:
    console = Console()

    # Sammeln
    msg_counter: Counter = Counter()
    by_msg: dict[str, list[dict]] = defaultdict(list)

    for fp in RUNS.rglob("*.json"):
        if not fp.name.startswith(("Q-", "CL-")):
            continue
        try:
            d = json.loads(fp.read_text())
        except Exception:
            continue
        em = d.get("error_message")
        if not (isinstance(em, str) and em.strip()):
            continue
        em = em.strip()
        msg_counter[em] += 1
        # Kontext
        rel = fp.relative_to(RUNS).parts
        variant = rel[0]
        run = rel[1]
        sysdir = rel[2].replace("_enG", "").replace("_cross_law", "")
        suite = "enG" if "_enG" in rel[2] else (
            "cross_law" if "_cross_law" in rel[2] else "?")
        by_msg[em].append({
            "variant": variant,
            "run": run,
            "system": sysdir,
            "suite": suite,
            "qid": d.get("question_id") or fp.stem,
            "level": d.get("level"),
            "model": d.get("model_name") or d.get("model"),
        })

    total_err = sum(msg_counter.values())
    console.print(f"[dim]Files mit error_message ≠ leer: {total_err} | "
                  f"unique Strings: {len(msg_counter)}[/dim]")

    # ── T1 Unique-Katalog ────────────────────────────────────────────
    console.rule("[bold]T1 · Unique error_message-Strings")
    t1 = Table()
    t1.add_column("#", justify="right")
    t1.add_column("n", justify="right")
    t1.add_column("Kategorie")
    t1.add_column("Agent")
    t1.add_column("Message", overflow="fold")
    for i, (msg, n) in enumerate(msg_counter.most_common(), 1):
        cat, agent = classify(msg)
        t1.add_row(str(i), str(n), cat, agent or "—", msg)
    console.print(t1)

    # ── T2 Kategorie × System × Variante ─────────────────────────────
    console.rule("[bold]T2 · Kategorie × Variante × System")
    cell: dict[tuple[str, str, str], int] = defaultdict(int)
    for msg, ctxs in by_msg.items():
        cat, _agent = classify(msg)
        for c in ctxs:
            cell[(cat, c["variant"], c["system"])] += 1
    t2 = Table()
    t2.add_column("Kategorie")
    t2.add_column("Variante")
    t2.add_column("System")
    t2.add_column("n", justify="right")
    for k in sorted(cell):
        t2.add_row(*k, str(cell[k]))
    console.print(t2)

    # ── T3 Verteilung pro Run und Stufenebene ────────────────────────
    console.rule("[bold]T3 · Fehler pro Run × Variante × System")
    cell2: dict[tuple[str, str, str], int] = defaultdict(int)
    for msg, ctxs in by_msg.items():
        for c in ctxs:
            cell2[(c["variant"], c["run"], c["system"])] += 1
    t3 = Table()
    t3.add_column("Variante")
    t3.add_column("Run")
    t3.add_column("System")
    t3.add_column("Fehler", justify="right")
    for k in sorted(cell2):
        t3.add_row(*k, str(cell2[k]))
    console.print(t3)

    # ── T4 Fehler pro Stufenebene (level) ───────────────────────────
    console.rule("[bold]T4 · Fehler pro Stufe (level)")
    cell3: dict[tuple[str, str, object], int] = defaultdict(int)
    for msg, ctxs in by_msg.items():
        for c in ctxs:
            cell3[(c["variant"], c["system"], c.get("level"))] += 1
    t4 = Table()
    t4.add_column("Variante")
    t4.add_column("System")
    t4.add_column("level")
    t4.add_column("n", justify="right")
    for k in sorted(cell3, key=lambda x: (x[0], x[1], str(x[2]))):
        t4.add_row(k[0], k[1], str(k[2]), str(cell3[k]))
    console.print(t4)

    # ── Lesehinweis ──────────────────────────────────────────────────
    console.rule("[bold]Lesehinweis")
    console.print(
        "[dim]"
        "• Reine Inventur — kein Vergleich, keine Wertung.\n"
        "• Kategorien werden anhand des Strings gebildet:\n"
        "    Run-Timeout       → 'TIMEOUT nach Ns' (globaler Run-Timeout)\n"
        "    Agent-Timeout     → '<agent>: Gemini-API hat nach Ns ...'\n"
        "    API-DeadlineExceeded → '504 DEADLINE_EXCEEDED ...'\n"
        "• T2/T3/T4 sind nur Aggregationen derselben Datenbasis nach "
        "verschiedenen Achsen."
        "[/dim]"
    )


if __name__ == "__main__":
    main()
