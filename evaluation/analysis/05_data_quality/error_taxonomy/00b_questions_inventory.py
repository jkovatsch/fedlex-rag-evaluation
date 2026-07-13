"""00b — Fragen-Inventur (read-only, wertungsfrei).

Liest alle Fragenkataloge unter evaluation/question/ und listet jede Frage
mit Datei, Bezeichnung gemäss Arbeit (Q1..Q4·A/B/C bzw. D1/D2/D3),
ID, Text und Ground Truth.
"""
from pathlib import Path
import json
import re

from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[4]
QDIR = ROOT / "evaluation" / "question"

console = Console()

# Mapping cross_law stufen → Bezeichnung in der Arbeit
# DS 2, aufsteigende Zahl der Zielbausteine: 2 → D1, 4 → D2, 6 → D3
CROSS_LAW_LABEL = {
    "stufe_2": "D1",
    "stufe_4": "D2",
    "stufe_6": "D3",
}


def eng_variant(path: Path) -> str:
    """questions_1.json → Q1, questions_2.json → Q2, …"""
    m = re.search(r"questions_(\d+)\.json$", path.name)
    return f"Q{m.group(1)}" if m else "Q?"


def format_gt_normen(gt_list: list) -> str:
    """Cross-Law-Schema: Liste {gesetz, sr, artikel, absatz, eId}."""
    if not gt_list:
        return "—"
    return "\n".join(
        (
            f"{g.get('gesetz','?')} {g.get('artikel','')} {g.get('absatz','')}".strip()
            + f"  ({g.get('sr','?')}/{g.get('eId') or g.get('eid','?')})"
        )
        for g in gt_list
    )


def main() -> None:
    console.rule(f"[bold]Fragen-Inventur[/bold]  {QDIR.relative_to(ROOT)}")
    console.print(
        "Bezeichnungen folgen der Arbeit: DS\u00a01 = EnG mit Level\u00a0A/B/C "
        "und Sprachvarianten Q1\u2013Q4; DS\u00a02 = Cross-Law mit D1/D2/D3 "
        "(2/4/6 Zielbausteine).\n"
    )

    files = [p for p in sorted(QDIR.rglob("*.json")) if "old" not in p.parts]
    console.print(f"Katalog-Dateien: [bold]{len(files)}[/bold]\n")

    t = Table(title="Alle Fragen pro Katalog-Datei", show_lines=True)
    t.add_column("Datei", overflow="fold")
    t.add_column("Bezeichnung")
    t.add_column("question_id")
    t.add_column("Frage", overflow="fold")
    t.add_column("Ground Truth", overflow="fold")

    total = 0
    for qfile in files:
        rel = qfile.relative_to(ROOT)
        try:
            d = json.load(open(qfile))
        except Exception:
            continue

        if isinstance(d, list):
            # Listenschema: enG (questions_N.json) ODER test/questions_*.json
            is_test = "test" in qfile.parts
            variant = None if is_test else eng_variant(qfile)
            for q in d:
                level = str(q.get("level", ""))
                # Bezeichnung
                if level in CROSS_LAW_LABEL:
                    bez = CROSS_LAW_LABEL[level]
                elif is_test:
                    bez = level or "?"
                else:
                    bez = f"{variant}\u00b7{level}" if level else variant
                # Ground Truth: Test- und Cross-Law-Items nutzen `ground_truth_normen`,
                # enG-Items haben `expected_sr` / `expected_eid`.
                if q.get("ground_truth_normen"):
                    gt = format_gt_normen(q["ground_truth_normen"])
                else:
                    gt = f"{q.get('expected_sr','?')}/{q.get('expected_eid','?')}"
                t.add_row(
                    str(rel),
                    bez,
                    str(q.get("id", "")),
                    str(q.get("question", "")),
                    gt,
                )
                total += 1
        elif isinstance(d, dict) and "fragen" in d:
            # cross_law-Schema (dict mit `fragen`-Liste)
            for q in d["fragen"]:
                stufe = str(q.get("stufe", ""))
                bez = CROSS_LAW_LABEL.get(stufe, stufe or "?")
                gt = format_gt_normen(
                    q.get("ground_truth_normen") or q.get("ground_truth") or []
                )
                question_text = q.get("frage") or q.get("fallbeispiel") or ""
                t.add_row(
                    str(rel),
                    bez,
                    str(q.get("id", "")),
                    str(question_text),
                    gt,
                )
                total += 1
    console.print(t)
    console.print(f"\nFragen insgesamt: [bold]{total}[/bold]")


if __name__ == "__main__":
    main()
