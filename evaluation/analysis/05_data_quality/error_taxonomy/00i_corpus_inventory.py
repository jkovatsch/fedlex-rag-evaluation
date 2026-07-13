"""00i — Korpus-Inventar je System (read-only).

Quantifiziert die Datenbasis, auf die jedes System zur Beantwortung greift.
- vRAG: lokale XML-Korpora + Chunks (jsonl) + ChromaDB-Vektor-Index.
- graphRAG: keine lokalen Embedding-Stores; Quellen sind entweder
  AKN-XML-Dateien (micro: 1 XML; macro: live + 2 Test-XMLs) oder die
  Fedlex-JOLUX SPARQL-Endpoint (kein lokaler Cache).

Die Tabelle ist ausdrücklich nicht-vergleichend: macro-vRAG durchsucht
18 255 Erlasse, micro-vRAG einen einzigen, micro-graphRAG einen einzigen,
und macro-graphRAG erstellt seine Antworten on-the-fly via Tool-Calls
gegen JOLUX und AKN-Quellen — die Korpus-Größe ist deshalb nicht
mit den anderen Systemen kommensurabel.
"""
from __future__ import annotations

from pathlib import Path

import chromadb
from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[4]


def count_xml(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(1 for _ in path.rglob("*.xml"))


def count_lines(path: Path) -> int:
    if not path.exists():
        return 0
    n = 0
    with path.open("rb") as f:
        for _ in f:
            n += 1
    return n


def chroma_info(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    try:
        c = chromadb.PersistentClient(path=str(path))
        for col in c.list_collections():
            cnt = col.count()
            dim = None
            try:
                peek = col.peek(limit=1)
                embs = peek.get("embeddings")
                if embs is not None and len(embs) > 0 and embs[0] is not None:
                    dim = len(embs[0])
            except Exception:
                pass
            out.append({
                "name": col.name,
                "count": cnt,
                "dim": dim,
                "metadata": dict(col.metadata or {}),
            })
    except Exception as e:
        out.append({"name": f"<error: {e}>", "count": 0, "dim": None,
                    "metadata": {}})
    return out


def main() -> None:
    console = Console()

    # ── XML-Korpora ───────────────────────────────────────────────────
    console.rule("[bold]XML-Korpora")
    t = Table()
    t.add_column("System")
    t.add_column("Pfad", overflow="fold")
    t.add_column("XML-Dateien", justify="right")

    xml_paths = [
        ("macro-vRAG", "macro-vRAG-fedlex/data/xml"),
        ("macro-vRAG/fga", "macro-vRAG-fedlex/data/xml/fga"),
        ("macro-vRAG/oc", "macro-vRAG-fedlex/data/xml/oc"),
        ("macro-vRAG/cc", "macro-vRAG-fedlex/data/xml/cc"),
        ("micro-vRAG", "micro-vRAG-fedlex/data/xml"),
        ("macro-graphRAG (raw test)", "macro-graphRAG-fedlex/data/raw"),
        ("micro-graphRAG", "micro-graphRAG-fedlex/data/xml"),
    ]
    for label, rel in xml_paths:
        p = ROOT / rel
        n = count_xml(p)
        t.add_row(label, rel, f"{n:,}")
    console.print(t)

    # ── Chunks ────────────────────────────────────────────────────────
    console.rule("[bold]Chunk-Dateien")
    t2 = Table()
    t2.add_column("System")
    t2.add_column("Pfad", overflow="fold")
    t2.add_column("Zeilen (=Chunks)", justify="right")
    t2.add_column("Größe (MB)", justify="right")
    chunk_paths = [
        ("macro-vRAG", "macro-vRAG-fedlex/data/chunks/chunks.jsonl"),
        ("micro-vRAG", "micro-vRAG-fedlex/data/chunks.jsonl"),
    ]
    for label, rel in chunk_paths:
        p = ROOT / rel
        size = p.stat().st_size / 1024 / 1024 if p.exists() else 0
        t2.add_row(label, rel, f"{count_lines(p):,}", f"{size:,.1f}")
    console.print(t2)

    # ── Vektor-Indizes ────────────────────────────────────────────────
    console.rule("[bold]ChromaDB-Indizes")
    t3 = Table()
    t3.add_column("System")
    t3.add_column("Pfad", overflow="fold")
    t3.add_column("Collection")
    t3.add_column("Vektoren", justify="right")
    t3.add_column("Dim", justify="right")
    t3.add_column("Distanzmass")
    chroma_paths = [
        ("macro-vRAG", "macro-vRAG-fedlex/data/vector_db"),
        ("micro-vRAG", "micro-vRAG-fedlex/data/chroma_db"),
    ]
    for label, rel in chroma_paths:
        p = ROOT / rel
        infos = chroma_info(p)
        if not infos:
            t3.add_row(label, rel, "—", "0", "—", "—")
            continue
        for info in infos:
            t3.add_row(
                label, rel, info["name"], f"{info['count']:,}",
                str(info["dim"]) if info["dim"] is not None else "—",
                str(info["metadata"].get("hnsw:space", "—")),
            )
    console.print(t3)

    # ── graphRAG: Wissensquellen ohne lokalen Store ───────────────────
    console.rule("[bold]graphRAG-Quellen (kein lokaler Embedding-Store)")
    t4 = Table()
    t4.add_column("System")
    t4.add_column("Quelle")
    t4.add_column("Zugriff")
    t4.add_column("Bemerkung", overflow="fold")
    t4.add_row(
        "macro-graphRAG", "Fedlex JOLUX SPARQL",
        "live HTTP via Tool-Aufrufe",
        "12 JOLUX-Tools (search_law, get_law_metadata, ...) + AKN-Tools "
        "rufen extern ab; nichts persistent gespeichert.",
    )
    t4.add_row(
        "macro-graphRAG", "AKN-XML on demand",
        "über JOLUX-Referenz geladen",
        "search_text/get_article_text/... laden Akoma-Ntoso-XML zur "
        "Laufzeit; Cache nur prozesslokal.",
    )
    t4.add_row(
        "micro-graphRAG",
        "sr730_0_energiegesetz.xml (1 Datei)",
        "lokales ElementTree-Parsing",
        "Alle 5 Tools (search_text, get_article_text, "
        "list_articles_by_prefix, get_section_articles, "
        "get_document_structure) lesen genau diese eine XML-Datei.",
    )
    console.print(t4)

    # ── Neo4j / Graph-Dumps ───────────────────────────────────────────
    console.rule("[bold]Graph-Datenbank-Dumps")
    found = []
    for pat in ("*.cypher", "*.dump", "*.graphml", "*.ttl"):
        for p in ROOT.rglob(pat):
            if any(part in {"venv", ".venv", "node_modules"} for part
                   in p.parts):
                continue
            found.append(p.relative_to(ROOT))
    if not found:
        console.print(
            "[yellow]Keine .cypher/.dump/.graphml/.ttl gefunden — "
            "graphRAG nutzt keinen persistenten Property-Graph.[/yellow]"
        )
    else:
        for f in found:
            console.print(f"  {f}")

    # ── Lesehinweis ───────────────────────────────────────────────────
    console.rule("[bold]Lesehinweis")
    console.print(
        "[dim]"
        "Korpus-Grössen sind systemspezifisch und nicht direkt vergleichbar:\n"
        " • macro-vRAG durchsucht 18 255 Erlasse → 222 783 Chunks → 768-D "
        "Embeddings.\n"
        " • micro-vRAG durchsucht 1 Erlass (EnG, SR 730.0) → 124 Chunks → "
        "3072-D Embeddings.\n"
        " • macro-graphRAG hat keine lokale Indexierung; Antworten entstehen "
        "durch Tool-Aufrufe gegen die Fedlex-JOLUX SPARQL-Endpoint und ad "
        "hoc geladene AKN-XML.\n"
        " • micro-graphRAG operiert direkt auf einer einzigen XML-Datei "
        "(EnG) ohne Vektor- oder Graph-Index.\n"
        "Die unterschiedlichen Embedding-Dimensionen (768 vs. 3072) und die "
        "verschiedenen Zugriffsmodi sind in 00c und 00f schon dokumentiert; "
        "00i quantifiziert die Eingangs-Datenmenge."
        "[/dim]"
    )


if __name__ == "__main__":
    main()
