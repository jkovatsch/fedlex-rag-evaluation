"""00f — Embedding-Konfiguration kartieren (read-only).

Findet jedes embed_content()-Aufruf-Paar in den vier RAG-Systemen und in den
question_analyse-Skripten. Listet Datei, Zeile, model, output_dimensionality
und task_type. Vergleicht je System Index- gegen Query-Konfiguration.

Ergebnisbasis sind ausschliesslich die Quelltexte; keine API-Calls,
keine DB-Zugriffe.
"""
from __future__ import annotations

import re
from pathlib import Path

from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[4]  # Fedlex-RAG-Evaluation/

# Dateien, die wirklich Embeddings erzeugen — vier RAG-Systeme + Analyse-Skripte
TARGETS: list[tuple[str, str, Path]] = [
    # (System, Rolle, Pfad)
    ("macro-vRAG", "Index",
     ROOT / "macro-vRAG-fedlex/data/chunks/chunk_strategie/2_embed.py"),
    ("macro-vRAG", "Query (Pipeline)",
     ROOT / "macro-vRAG-fedlex/4_query.py"),
    ("macro-vRAG", "Query (query_pipeline)",
     ROOT / "macro-vRAG-fedlex/query_pipeline.py"),
    ("macro-vRAG", "Query (server)",
     ROOT / "macro-vRAG-fedlex/server.py"),
    ("micro-vRAG", "Index",
     ROOT / "micro-vRAG-fedlex/1_chunk_and_index.py"),
    ("micro-vRAG", "Query (Pipeline)",
     ROOT / "micro-vRAG-fedlex/2_query.py"),
    ("micro-vRAG", "Query (server)",
     ROOT / "micro-vRAG-fedlex/server.py"),
    ("Analyse·macro-vRAG", "Query (enG)",
     ROOT / "evaluation/question_analyse/vRAG/macro/analyse_retrieval.py"),
    ("Analyse·macro-vRAG", "Query (cross_law)",
     ROOT / "evaluation/question_analyse/vRAG/macro/cross_law/analyse_retrieval.py"),
    ("Analyse·micro-vRAG", "Query",
     ROOT / "evaluation/question_analyse/vRAG/micro/analyse_retrieval.py"),
    ("Analyse·macro-graphRAG", "Query (enG)",
     ROOT / "evaluation/question_analyse/graphRag/macro/enG/analyse_retrieval.py"),
    ("Analyse·Retrieval-Effectiveness", "Query",
     ROOT / "evaluation/analysis/01_retrieval_effectiveness/chunk_rank_finder.py"),
    ("Analyse·Plots", "Query",
     ROOT / "evaluation/analysis/plots/chunk_score_distribution.py"),
]

CALL_RX = re.compile(r"embed_content\s*\(", re.MULTILINE)


def parse_call(text: str, start: int) -> tuple[dict[str, str], int, int]:
    """Liefert {param: value}, (start_line, end_line) für den Aufruf ab Pos start."""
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
    # Direkte kwargs auf oberster Ebene (z. B. task_type=..., output_dimensionality=...)
    for key in ("model", "task_type", "output_dimensionality", "contents"):
        m = re.search(rf"\b{key}\s*=\s*([^,\n)]+)", body)
        if m:
            params[key] = m.group(1).strip()

    # config={...}- oder types.EmbedContentConfig(...)-Block extrahieren
    cfg_body = ""
    cfg_dict = re.search(r"\bconfig\s*=\s*\{(.*?)\}", body, re.DOTALL)
    cfg_call = re.search(
        r"(?:types\.)?EmbedContentConfig\s*\((.*?)\)", body, re.DOTALL
    )
    if cfg_dict:
        cfg_body = cfg_dict.group(1)
    elif cfg_call:
        cfg_body = cfg_call.group(1)

    if cfg_body:
        for key in ("task_type", "output_dimensionality"):
            if key in params:
                continue
            # dict-Syntax: "key": value     |     kwarg-Syntax: key=value
            m = re.search(
                rf"['\"]?{key}['\"]?\s*[:=]\s*([^,\n}})]+)", cfg_body
            )
            if m:
                params[key] = m.group(1).strip()

    line_start = text.count("\n", 0, start) + 1
    line_end = text.count("\n", 0, end) + 1
    return params, line_start, line_end


def main() -> None:
    console = Console()
    console.rule("[bold]Embedding-Konfiguration je Aufruf")

    rows: list[dict] = []
    for system, role, path in TARGETS:
        if not path.exists():
            rows.append({
                "system": system,
                "role": role,
                "path": str(path.relative_to(ROOT)),
                "line": "—",
                "model": "[red]Datei fehlt[/red]",
                "output_dim": "—",
                "task_type": "—",
            })
            continue
        text = path.read_text()
        for m in CALL_RX.finditer(text):
            params, line_start, _ = parse_call(text, m.end() - 1)
            rows.append({
                "system": system,
                "role": role,
                "path": str(path.relative_to(ROOT)),
                "line": str(line_start),
                "model": params.get("model", "—"),
                "output_dim": params.get("output_dimensionality", "—"),
                "task_type": params.get("task_type", "—"),
            })

    t = Table(title="embed_content(...)-Aufrufe in der Codebase")
    t.add_column("System")
    t.add_column("Rolle")
    t.add_column("Datei : Zeile", overflow="fold")
    t.add_column("model")
    t.add_column("output_dim")
    t.add_column("task_type")
    for r in rows:
        t.add_row(
            r["system"], r["role"],
            f"{r['path']} : {r['line']}",
            r["model"], r["output_dim"], r["task_type"],
        )
    console.print(t)

    # Paarvergleich Index ↔ Query je System
    console.rule("[bold]Index ↔ Query Konsistenz pro System")
    by_system: dict[str, dict[str, list[dict]]] = {}
    for r in rows:
        if not r["system"].startswith(("macro-vRAG", "micro-vRAG")):
            continue
        bucket = "Index" if r["role"] == "Index" else "Query"
        by_system.setdefault(r["system"], {}).setdefault(bucket, []).append(r)

    t2 = Table(title="Soll: gleicher model + output_dim, "
               "task_type asymmetrisch (DOC/QUERY)")
    t2.add_column("System")
    t2.add_column("Index task_type")
    t2.add_column("Query task_type")
    t2.add_column("Index dim")
    t2.add_column("Query dim")
    t2.add_column("Verdikt")
    for sysname in ("macro-vRAG", "micro-vRAG"):
        idx = by_system.get(sysname, {}).get("Index", [])
        qry = by_system.get(sysname, {}).get("Query", [])
        idx_tt = {r["task_type"] for r in idx} or {"—"}
        qry_tt = {r["task_type"] for r in qry} or {"—"}
        idx_d = {r["output_dim"] for r in idx} or {"—"}
        qry_d = {r["output_dim"] for r in qry} or {"—"}

        verdict = []
        # Asymmetrie task_type
        if idx_tt == qry_tt:
            if idx_tt == {"—"}:
                verdict.append("[yellow]task_type fehlt beidseitig[/yellow]")
            else:
                verdict.append("[yellow]task_type identisch[/yellow]")
        elif "—" in idx_tt or "—" in qry_tt:
            verdict.append("[red]task_type asymmetrisch (eine Seite leer)[/red]")
        else:
            verdict.append("[green]task_type asymmetrisch[/green]")
        # Dim
        if idx_d != qry_d and not (idx_d == {"—"} or qry_d == {"—"}):
            verdict.append("[red]output_dim Mismatch[/red]")
        elif idx_d == {"—"} and qry_d == {"—"}:
            verdict.append("[yellow]output_dim beidseitig leer (API-Default)[/yellow]")

        t2.add_row(
            sysname,
            ", ".join(sorted(idx_tt)),
            ", ".join(sorted(qry_tt)),
            ", ".join(sorted(idx_d)),
            ", ".join(sorted(qry_d)),
            "; ".join(verdict) or "[green]ok[/green]",
        )
    console.print(t2)


if __name__ == "__main__":
    main()
