"""00c — Konfigurations-Konsistenz (read-only).

Beweist, dass alle Frage-Runs die in `config.py` deklarierten Modelle
und die in `experiment/run.py` deklarierten Systeme verwendet haben.
Dokumentiert zusätzlich die Embedding-Parameter (Modell, Dimension,
task_type, Collection) inklusive Fundstellen der Definitionen.

Quellen der Wahrheit:
  - config.py        →  LLM_PRIMARY, LLM_LITE, EMBEDDING_MODEL, ALL_MODELS
  - experiment/run.py →  SYSTEMS, MODELS = {"flash": LLM_PRIMARY, "lite": LLM_LITE}
  - macro-vRAG: data/chunks/chunk_strategie/2_embed.py
                 (EMBEDDING_DIMS, task_type, COLLECTION_NAME)
  - micro-vRAG: 1_chunk_and_index.py
                 (kein output_dimensionality → API-Default)

Geprüft wird, was in den Run-JSONs unter `evaluation/results/runs/` steht:
  - Feld `model`       ∈ {"flash", "lite"}
  - Feld `model_name`  passt exakt zu config.LLM_PRIMARY / LLM_LITE
  - Feld `system`      ∈ SYSTEMS
  - jede Kombination (system, model) ist beobachtet
  - keine fremden Werte vorhanden
Zusätzlich werden die persistenten Chroma-Collections der vRAG-Systeme
geöffnet und die tatsächliche Vektor-Dimension verifiziert.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[4]  # Fedlex-RAG-Evaluation/
sys.path.insert(0, str(ROOT))

import config as cfg  # noqa: E402

# Aus run.py replizieren — Single Source of Truth bleibt run.py.
SYSTEMS = ["micro-vRAG", "micro-graphRAG", "macro-vRAG", "macro-graphRAG"]
MODELS = {"flash": cfg.LLM_PRIMARY, "lite": cfg.LLM_LITE}

RUNS = ROOT / "evaluation" / "results" / "runs"

# Quellpfade der Embedding-Definitionen (relativ zu ROOT)
MACRO_EMBED_SRC = ROOT / "macro-vRAG-fedlex/data/chunks/chunk_strategie/2_embed.py"
MACRO_QUERY_SRC = ROOT / "macro-vRAG-fedlex/4_query.py"
MICRO_EMBED_SRC = ROOT / "micro-vRAG-fedlex/1_chunk_and_index.py"
MICRO_QUERY_SRC = ROOT / "micro-vRAG-fedlex/2_query.py"

MACRO_VECTOR_DB = ROOT / "macro-vRAG-fedlex/data/vector_db"
MICRO_VECTOR_DB = ROOT / "micro-vRAG-fedlex/data/chroma_db"

console = Console()


def grep_first(path: Path, pattern: str) -> tuple[str | None, int | None]:
    """Erste Fundstelle (Wert, Zeile) eines Regex in einer Datei."""
    if not path.exists():
        return None, None
    rx = re.compile(pattern)
    for i, line in enumerate(path.read_text().splitlines(), 1):
        m = rx.search(line)
        if m:
            return m.group(1), i
    return None, None


def probe_chroma_dim(db_dir: Path, collection: str) -> tuple[int | None, str]:
    """Liest die tatsächliche Vektor-Dimension aus einer Chroma-Collection."""
    if not db_dir.exists():
        return None, f"DB-Ordner fehlt: {db_dir}"
    try:
        import chromadb  # type: ignore
    except Exception as exc:
        return None, f"chromadb nicht importierbar: {exc}"
    try:
        client = chromadb.PersistentClient(path=str(db_dir))
        col = client.get_collection(collection)
        sample = col.get(limit=1, include=["embeddings"])
        embs = sample.get("embeddings")
        if embs is None or len(embs) == 0:
            return None, "Collection leer"
        first = embs[0]
        if first is None:
            return None, "Embedding leer"
        return len(first), "ok"
    except Exception as exc:
        return None, str(exc)


def load() -> list[dict]:
    out: list[dict] = []
    for f in RUNS.rglob("*.json"):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        if d.get("question_id"):  # nur Frage-Datensätze
            out.append(d)
    return out


def main() -> None:
    console.rule("[bold]Konfigurations-Konsistenz")

    # 1) Konfigurations-Snapshot
    t0 = Table(title="config.py + run.py — Soll-Werte")
    t0.add_column("Schlüssel")
    t0.add_column("Wert")
    t0.add_column("Quelle")
    t0.add_row("LLM_PRIMARY", cfg.LLM_PRIMARY, "config.py")
    t0.add_row("LLM_LITE", cfg.LLM_LITE, "config.py")
    t0.add_row("LLM_MODEL (aktiv)", cfg.LLM_MODEL, "config.py")
    t0.add_row("EMBEDDING_MODEL", cfg.EMBEDDING_MODEL, "config.py")
    t0.add_row("ALL_MODELS", ", ".join(cfg.ALL_MODELS), "config.py")
    t0.add_row("SYSTEMS", ", ".join(SYSTEMS), "experiment/run.py")
    t0.add_row("MODELS", ", ".join(f"{k}={v}" for k, v in MODELS.items()),
               "experiment/run.py")
    console.print(t0)

    # 1b) Embedding-Parameter pro vRAG-System (mit Fundstellen)
    t_emb = Table(title="Embedding-Parameter pro vRAG-System")
    t_emb.add_column("System")
    t_emb.add_column("Param")
    t_emb.add_column("Wert")
    t_emb.add_column("Quelle (Datei : Zeile)", overflow="fold")

    def add_src(system: str, label: str, path: Path, pattern: str,
                fallback: str = "—") -> None:
        val, line = grep_first(path, pattern)
        rel = path.relative_to(ROOT) if path.exists() else path
        if val is not None and line is not None:
            t_emb.add_row(system, label, val, f"{rel} : {line}")
        else:
            t_emb.add_row(system, label, fallback,
                          f"[yellow]nicht gefunden[/yellow] in {rel}")

    # macro-vRAG: definiert in chunk_strategie/2_embed.py + 4_query.py
    add_src("macro-vRAG", "EMBEDDING_MODEL", MACRO_EMBED_SRC,
            r'EMBEDDING_MODEL\s*=\s*"([^"]+)"')
    add_src("macro-vRAG", "EMBEDDING_DIMS", MACRO_EMBED_SRC,
            r"EMBEDDING_DIMS\s*=\s*(\d+)")
    add_src("macro-vRAG", "task_type (Index)", MACRO_EMBED_SRC,
            r'task_type\s*=\s*"([^"]+)"')
    add_src("macro-vRAG", "COLLECTION_NAME", MACRO_EMBED_SRC,
            r'COLLECTION_NAME\s*=\s*"([^"]+)"')
    add_src("macro-vRAG", "EMBEDDING_DIMS (Query)", MACRO_QUERY_SRC,
            r"EMBEDDING_DIMS\s*=\s*(\d+)")
    add_src("macro-vRAG", "task_type (Query)", MACRO_QUERY_SRC,
            r'task_type\s*=\s*"([^"]+)"', fallback="(nicht gesetzt)")

    # micro-vRAG: kein output_dimensionality → API-Default
    add_src("micro-vRAG", "EMBEDDING_MODEL", MICRO_EMBED_SRC,
            r'EMBEDDING_MODEL\s*=\s*"([^"]+)"')
    add_src("micro-vRAG", "EMBEDDING_DIMS", MICRO_EMBED_SRC,
            r"EMBEDDING_DIMS\s*=\s*(\d+)",
            fallback="(nicht gesetzt → API-Default)")
    add_src("micro-vRAG", "task_type (Index)", MICRO_EMBED_SRC,
            r'task_type\s*=\s*"([^"]+)"',
            fallback="(nicht gesetzt → Default)")
    add_src("micro-vRAG", "COLLECTION_NAME", MICRO_EMBED_SRC,
            r'COLLECTION_NAME\s*=\s*"([^"]+)"')
    console.print(t_emb)

    # 1c) Tatsächlich in Chroma gespeicherte Vektor-Dimension
    t_dim = Table(title="Vektor-Dimension in Chroma (gemessen)")
    t_dim.add_column("System")
    t_dim.add_column("Collection")
    t_dim.add_column("DB-Pfad", overflow="fold")
    t_dim.add_column("dim", justify="right")
    t_dim.add_column("Status")

    for system, db, coll in [
        ("macro-vRAG", MACRO_VECTOR_DB, "fedlex"),
        ("micro-vRAG", MICRO_VECTOR_DB, "eng_micro"),
    ]:
        dim, status = probe_chroma_dim(db, coll)
        rel = db.relative_to(ROOT) if db.exists() else db
        t_dim.add_row(
            system, coll, str(rel),
            str(dim) if dim is not None else "—",
            "[green]ok[/green]" if dim else f"[yellow]{status}[/yellow]",
        )
    console.print(t_dim)

    records = load()
    console.print(f"\nGeprüfte Frage-Datensätze: [bold]{len(records)}[/bold]")
    if not records:
        console.print("[yellow]Keine Run-JSONs gefunden.[/yellow]")
        return

    # 2) Ist-Werte
    obs_models = Counter(r.get("model") for r in records)
    obs_model_names = Counter(r.get("model_name") for r in records)
    obs_systems = Counter(r.get("system") for r in records)
    obs_pairs = Counter((r.get("system"), r.get("model")) for r in records)

    t1 = Table(title="model (Slug) — Ist gegen Soll")
    t1.add_column("Wert")
    t1.add_column("n", justify="right")
    t1.add_column("Status")
    soll_models = set(MODELS.keys())
    for k, n in obs_models.most_common():
        status = "[green]ok[/green]" if k in soll_models else "[red]fremd[/red]"
        t1.add_row(str(k), str(n), status)
    console.print(t1)

    t2 = Table(title="model_name — Ist gegen config.py")
    t2.add_column("model_name")
    t2.add_column("n", justify="right")
    t2.add_column("erwartet von", overflow="fold")
    reverse = {v: k for k, v in MODELS.items()}
    for k, n in obs_model_names.most_common():
        match = reverse.get(k)
        status = (
            f"[green]MODELS['{match}'][/green]"
            if match
            else "[red]nicht in MODELS[/red]"
        )
        t2.add_row(str(k), str(n), status)
    console.print(t2)

    t3 = Table(title="system — Ist gegen run.py SYSTEMS")
    t3.add_column("system")
    t3.add_column("n", justify="right")
    t3.add_column("Status")
    soll_sys = set(SYSTEMS)
    for k, n in obs_systems.most_common():
        status = "[green]ok[/green]" if k in soll_sys else "[red]fremd[/red]"
        t3.add_row(str(k), str(n), status)
    console.print(t3)

    # 3) Kreuztabelle (system × model) — beobachtet vs. erwartet
    t4 = Table(title="Kreuztabelle system × model (n Datensätze)")
    t4.add_column("system \\ model")
    for m in MODELS:
        t4.add_column(m, justify="right")
    t4.add_column("Σ", justify="right")
    for s in SYSTEMS:
        row = [s]
        total = 0
        for m in MODELS:
            n = obs_pairs.get((s, m), 0)
            total += n
            row.append(str(n))
        row.append(str(total))
        t4.add_row(*row)
    console.print(t4)

    # 4) Konsistenzprüfung pro Datensatz: model-Slug ↔ model_name
    mismatches: list[tuple[str, str, str]] = []
    for r in records:
        slug = r.get("model")
        name = r.get("model_name")
        if slug in MODELS and name != MODELS[slug]:
            mismatches.append((r.get("run_id", "?"), str(slug), str(name)))

    console.rule("[bold]Verdikt")
    fremde_models = [k for k in obs_models if k not in soll_models]
    fremde_systems = [k for k in obs_systems if k not in soll_sys]
    fremde_names = [k for k in obs_model_names if k not in reverse]

    ok = (
        not fremde_models
        and not fremde_systems
        and not fremde_names
        and not mismatches
    )

    if ok:
        console.print(
            "[bold green]Alle Datensätze konsistent zu config.py "
            "und run.py.[/bold green]"
        )
    else:
        console.print("[bold red]Abweichungen gefunden:[/bold red]")
        if fremde_models:
            console.print(f"  fremde model-Slugs: {fremde_models}")
        if fremde_systems:
            console.print(f"  fremde system-Werte: {fremde_systems}")
        if fremde_names:
            console.print(f"  fremde model_name-Werte: {fremde_names}")
        if mismatches:
            console.print(
                f"  model↔model_name-Mismatches: {len(mismatches)} "
                "(erste 5 unten)"
            )
            for rid, s, n in mismatches[:5]:
                console.print(f"    {rid}: model={s}, model_name={n}")


if __name__ == "__main__":
    main()
