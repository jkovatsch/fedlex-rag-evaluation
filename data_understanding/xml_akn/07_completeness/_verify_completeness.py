"""
_verify_completeness.py - Verifiziert XML- und DB-Vollstaendigkeit
=================================================================
Vergleicht bis zu vier Datenquellen:
    1. Fedlex API via SPARQL-Endpoint (aktueller Stand)
  2. Lokaler XML-Korpus unter macro-vRAG-fedlex/data/xml
  3. Optionale metadata.jsonl unter macro-vRAG-fedlex/data/metadata.jsonl
  4. Lokale Vektor-DB bzw. chunks.jsonl unter macro-vRAG-fedlex/data/

Standardverhalten:
    - Live-Vollstaendigkeitscheck gegen die Fedlex API
    - Zaehlt zusaetzlich, wie viele Dateien seit dem letzten 1. April neu dazugekommen sind

Ausgabe: Zusammenfassung + optionaler JSON-Report.

Nutzung:
  python _verify_completeness.py
    python _verify_completeness.py --offline-only
    python _verify_completeness.py --since 2026-04-01
  python _verify_completeness.py --against-db
  python _verify_completeness.py cc --online --against-db --report
"""

from __future__ import annotations

import argparse
import importlib
import importlib.util
import json
import subprocess
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlparse


PROJECT_ROOT = Path(__file__).resolve().parents[3]
APP_ROOT = PROJECT_ROOT / "macro-vRAG-fedlex"
XML_DIR = APP_ROOT / "data" / "xml"
META_FILE = APP_ROOT / "data" / "metadata.jsonl"
CHUNKS_FILE = APP_ROOT / "data" / "chunks" / "chunks.jsonl"
EMBED_STATE_FILE = APP_ROOT / "data" / "chunks" / "embed_state.json"
VECTOR_DB_DIR = APP_ROOT / "data" / "vector_db"
REPORT_FILE = Path(__file__).parent / "completeness_report.json"

COLLECTION_NAME = "fedlex"
COLLECTIONS = ["cc", "oc", "fga"]
CURRENT_PYTHON = Path(sys.executable).absolute()


def _candidate_pythons() -> list[Path]:
    candidates = [
        CURRENT_PYTHON,
        PROJECT_ROOT / "venv" / "bin" / "python",
        PROJECT_ROOT / ".venv" / "bin" / "python",
        APP_ROOT / "venv" / "bin" / "python",
        APP_ROOT / ".venv" / "bin" / "python",
    ]
    unique: list[Path] = []
    seen: set[Path] = set()
    for candidate in candidates:
        absolute = candidate.absolute()
        if candidate.exists() and absolute not in seen:
            seen.add(absolute)
            unique.append(absolute)
    return unique


PROJECT_PYTHONS = _candidate_pythons()


SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

QUERY_CC = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?eli ?url ?date WHERE {
  ?eli a jolux:ConsolidationAbstract ;
       jolux:isRealizedBy ?workExpr .
  ?workExpr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
  ?consolidation jolux:isMemberOf ?eli ;
                 jolux:dateApplicability ?date ;
                 jolux:isRealizedBy ?consExpr .
  ?consExpr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
            jolux:isEmbodiedBy ?man .
  ?man jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> ;
       jolux:isExemplifiedBy ?url .
  FILTER NOT EXISTS {
    ?newer jolux:isMemberOf ?eli ;
           jolux:dateApplicability ?newerDate ;
           jolux:isRealizedBy ?newerExpr .
    ?newerExpr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
              jolux:isEmbodiedBy ?newerMan .
    ?newerMan jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> .
    FILTER(?newerDate > ?date)
  }
}
"""

QUERY_OC = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?eli ?url ?date WHERE {
  ?eli a jolux:Act ;
      jolux:publicationDate ?date ;
       jolux:isRealizedBy ?expr .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:isEmbodiedBy ?man .
  ?man jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> ;
       jolux:isExemplifiedBy ?url .
  FILTER(CONTAINS(STR(?eli), "/eli/oc/"))
}
"""

QUERY_FGA = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?eli ?url ?date WHERE {
  ?eli a jolux:Act ;
      jolux:publicationDate ?date ;
       jolux:isRealizedBy ?expr .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:isEmbodiedBy ?man .
  ?man jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> ;
       jolux:isExemplifiedBy ?url .
  FILTER(CONTAINS(STR(?eli), "/eli/fga/"))
}
"""

QUERIES = {"cc": QUERY_CC, "oc": QUERY_OC, "fga": QUERY_FGA}


def print_section(title: str):
    print(f"\n{'=' * 60}")
    print(title)
    print("=" * 60)


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(path)


def doc_key(collection: str, eli: str) -> tuple[str, str]:
    return (collection, eli)


def sample_doc_keys(values: set[tuple[str, str]], limit: int = 20) -> list[dict[str, str]]:
    return [
        {"collection": collection, "eli": eli}
        for collection, eli in sorted(values)[:limit]
    ]


def preview_doc_keys(values: set[tuple[str, str]], limit: int = 3) -> list[str]:
    return [f"{collection} | {eli}" for collection, eli in sorted(values)[:limit]]


def url_to_filename(url: str) -> str:
    path_parts = urlparse(url).path.strip("/").split("/")
    filename = "_".join(path_parts[2:]).replace("/", "_")
    if not filename.endswith(".xml"):
        filename += ".xml"
    return filename


def url_to_document_eli(url: str) -> str:
    parsed = urlparse(url)
    path_parts = [part for part in parsed.path.strip("/").split("/") if part]
    if "eli" not in path_parts:
        return ""

    start_idx = path_parts.index("eli")
    eli_parts: list[str] = []
    stop_parts = {"de", "fr", "it", "rm", "xml", "html", "pdf"}

    for part in path_parts[start_idx:]:
        if part in stop_parts:
            break
        eli_parts.append(part)

    if not eli_parts:
        return ""
    return f"{parsed.scheme}://{parsed.netloc}/" + "/".join(eli_parts)


def default_since_date() -> date:
    today = date.today()
    april_first = date(today.year, 4, 1)
    if today < april_first:
        return date(today.year - 1, 4, 1)
    return april_first


def parse_iso_date(raw: str) -> date | None:
    if not raw:
        return None
    try:
        return date.fromisoformat(raw.strip()[:10])
    except ValueError:
        return None


def resolve_since_date(raw: str | None) -> date:
    if raw is None:
        return default_since_date()
    parsed = parse_iso_date(raw)
    if parsed is None:
        raise ValueError(f"ungueltiges Datum fuer --since: {raw}")
    return parsed


def load_metadata(collections: list[str]) -> dict[str, list[dict]] | None:
    if not META_FILE.exists():
        return None

    by_collection = {collection: [] for collection in collections}
    with META_FILE.open("r", encoding="utf-8") as handle:
        for line in handle:
            raw = line.strip()
            if not raw:
                continue
            entry = json.loads(raw)
            collection = entry.get("collection")
            if collection in by_collection:
                by_collection[collection].append(entry)
    return by_collection


def scan_disk(collections: list[str]) -> dict[str, set[str]]:
    on_disk: dict[str, set[str]] = {}
    for collection in collections:
        collection_dir = XML_DIR / collection
        if collection_dir.exists():
            on_disk[collection] = {
                file.name
                for file in collection_dir.iterdir()
                if file.is_file() and file.suffix == ".xml"
            }
        else:
            on_disk[collection] = set()
    return on_disk


def sparql_query(query: str, timeout: int = 300) -> list[dict]:
    import requests

    response = requests.post(
        SPARQL_ENDPOINT,
        data={"query": query},
        headers={
            "Accept": "application/sparql-results+json",
            "User-Agent": "fedlex-completeness-check/2.0",
        },
        timeout=timeout,
    )
    response.raise_for_status()
    return response.json().get("results", {}).get("bindings", [])


def fetch_live_entries(collections: list[str]) -> dict[str, list[dict]]:
    print_section("LIVE-CHECK: Fedlex API (SPARQL)")
    live_entries: dict[str, list[dict]] = {}
    for collection in collections:
        print(f"  Fedlex-API-Abfrage {collection.upper()}...", end=" ", flush=True)
        bindings = sparql_query(QUERIES[collection])
        seen_urls: set[str] = set()
        entries: list[dict] = []
        for binding in bindings:
            url = binding.get("url", {}).get("value", "")
            source_eli = binding.get("eli", {}).get("value", "")
            eli = url_to_document_eli(url) or source_eli
            if not url or not eli or url in seen_urls:
                continue
            seen_urls.add(url)
            entries.append({
                "collection": collection,
                "eli": eli,
                "source_eli": source_eli,
                "api_date": binding.get("date", {}).get("value", ""),
                "xml_url": url,
            })
        live_entries[collection] = entries
        print(f"{len(entries)} Dokumente")
    return live_entries


def report_new_since_date(
    collections: list[str],
    live_entries: dict[str, list[dict]],
    on_disk: dict[str, set[str]],
    since_date: date,
) -> dict:
    print_section(f"FEDLEX-API: Neue Dateien seit {since_date.isoformat()}")
    report = {
        "since": since_date.isoformat(),
        "collections": {},
        "total": {},
    }

    total_new = 0
    total_on_disk = 0
    total_missing = 0
    total_undated = 0

    for collection in collections:
        dated_entries = []
        undated_entries = []
        for entry in live_entries[collection]:
            entry_date = parse_iso_date(entry.get("api_date", ""))
            if entry_date is None:
                undated_entries.append(entry)
                continue
            if entry_date >= since_date:
                dated_entries.append(entry)

        new_files = {
            url_to_filename(entry["xml_url"])
            for entry in dated_entries
            if entry.get("xml_url")
        }
        disk_files = on_disk[collection]
        present_on_disk = new_files & disk_files
        missing_on_disk = new_files - disk_files

        date_field = "dateApplicability" if collection == "cc" else "publicationDate"
        report["collections"][collection] = {
            "date_field": date_field,
            "new_on_api": len(new_files),
            "already_on_disk": len(present_on_disk),
            "missing_on_disk": len(missing_on_disk),
            "undated_live_entries": len(undated_entries),
            "missing_files": sorted(missing_on_disk)[:20],
        }

        print(
            f"  {collection.upper():5s}  Neu laut API ({date_field}): {len(new_files):>4}  "
            f"Lokal vorhanden: {len(present_on_disk):>4}  Fehlend: {len(missing_on_disk):>4}"
        )
        if missing_on_disk:
            for value in sorted(missing_on_disk)[:3]:
                print(f"           - {value}")
        if undated_entries:
            print(f"           ! {len(undated_entries)} Live-Eintraege ohne Datum")

        total_new += len(new_files)
        total_on_disk += len(present_on_disk)
        total_missing += len(missing_on_disk)
        total_undated += len(undated_entries)

    report["total"] = {
        "new_on_api": total_new,
        "already_on_disk": total_on_disk,
        "missing_on_disk": total_missing,
        "undated_live_entries": total_undated,
    }

    print(
        f"\n  TOTAL  Neu laut API: {total_new:>4}  "
        f"Lokal vorhanden: {total_on_disk:>4}  Fehlend: {total_missing:>4}"
    )

    return report


def report_new_by_date(
    collections: list[str],
    live_entries: dict[str, list[dict]],
    on_disk: dict[str, set[str]],
    since_date: date,
) -> dict:
    print_section(f"FEDLEX-API: Neue Dateien pro Datum seit {since_date.isoformat()}")

    totals_by_date: dict[str, set[str]] = defaultdict(set)
    totals_present_by_date: dict[str, set[str]] = defaultdict(set)
    totals_missing_by_date: dict[str, set[str]] = defaultdict(set)
    report = {
        "since": since_date.isoformat(),
        "collections": {},
        "total": {},
    }

    for collection in collections:
        rows: dict[str, dict[str, object]] = {}
        disk_files = on_disk[collection]

        for entry in live_entries[collection]:
            entry_date = parse_iso_date(entry.get("api_date", ""))
            if entry_date is None or entry_date < since_date:
                continue

            date_key = entry_date.isoformat()
            filename = url_to_filename(entry["xml_url"])
            row = rows.setdefault(
                date_key,
                {
                    "date": date_key,
                    "new_on_api": set(),
                    "already_on_disk": set(),
                    "missing_on_disk": set(),
                },
            )
            row["new_on_api"].add(filename)
            totals_by_date[date_key].add(f"{collection}:{filename}")

            if filename in disk_files:
                row["already_on_disk"].add(filename)
                totals_present_by_date[date_key].add(f"{collection}:{filename}")
            else:
                row["missing_on_disk"].add(filename)
                totals_missing_by_date[date_key].add(f"{collection}:{filename}")

        serialized_rows = []
        date_field = "dateApplicability" if collection == "cc" else "publicationDate"
        print(f"  {collection.upper()} ({date_field}):")
        if not rows:
            print("    - keine neuen API-Dateien im Zeitraum")
            report["collections"][collection] = {
                "date_field": date_field,
                "timeline": [],
            }
            continue

        for date_key in sorted(rows):
            row = rows[date_key]
            new_on_api = sorted(row["new_on_api"])
            already_on_disk = sorted(row["already_on_disk"])
            missing_on_disk = sorted(row["missing_on_disk"])
            serialized_rows.append(
                {
                    "date": date_key,
                    "new_on_api": len(new_on_api),
                    "already_on_disk": len(already_on_disk),
                    "missing_on_disk": len(missing_on_disk),
                    "missing_files": missing_on_disk[:20],
                }
            )
            print(
                f"    {date_key}: neu={len(new_on_api):>3}  vorhanden={len(already_on_disk):>3}  fehlend={len(missing_on_disk):>3}"
            )

        report["collections"][collection] = {
            "date_field": date_field,
            "timeline": serialized_rows,
        }

    total_timeline = []
    print("  TOTAL:")
    for date_key in sorted(totals_by_date):
        total_new = len(totals_by_date[date_key])
        total_present = len(totals_present_by_date[date_key])
        total_missing = len(totals_missing_by_date[date_key])
        total_timeline.append(
            {
                "date": date_key,
                "new_on_api": total_new,
                "already_on_disk": total_present,
                "missing_on_disk": total_missing,
            }
        )
        print(
            f"    {date_key}: neu={total_new:>3}  vorhanden={total_present:>3}  fehlend={total_missing:>3}"
        )

    report["total"] = {
        "timeline": total_timeline,
    }
    return report


def report_disk_inventory(collections: list[str], on_disk: dict[str, set[str]]) -> dict:
    print_section("LOKALE INVENTUR: macro-vRAG-fedlex/data/xml")
    report = {"collections": {}, "total": 0}
    for collection in collections:
        count = len(on_disk[collection])
        report["collections"][collection] = {"on_disk": count}
        report["total"] += count
        print(f"  {collection.upper():5s}  XML-Dateien: {count:>6,}")
    print(f"\n  {'TOTAL':5s}  XML-Dateien: {report['total']:>6,}")
    return report


def verify_metadata_against_disk(collections: list[str], on_disk: dict[str, set[str]]) -> dict:
    print_section("OFFLINE-CHECK: metadata.jsonl vs. lokaler XML-Korpus")
    metadata = load_metadata(collections)
    if metadata is None:
        print("  metadata.jsonl fehlt - Metadatenvergleich wird uebersprungen.")
        return {
            "available": False,
            "collections": {},
            "total": {
                "expected": 0,
                "on_disk": sum(len(on_disk[collection]) for collection in collections),
                "missing": 0,
                "extra": 0,
                "complete": True,
            },
        }

    report = {"available": True, "collections": {}, "total": {}}
    total_expected = 0
    total_on_disk = 0
    total_missing = 0
    total_extra = 0
    all_complete = True

    for collection in collections:
        expected_files = {
            url_to_filename(entry["xml_url"])
            for entry in metadata[collection]
            if entry.get("xml_url")
        }
        disk_files = on_disk[collection]
        missing = expected_files - disk_files
        extra = disk_files - expected_files
        complete = not missing
        all_complete &= complete

        report["collections"][collection] = {
            "expected": len(expected_files),
            "on_disk": len(disk_files),
            "missing": len(missing),
            "extra": len(extra),
            "missing_files": sorted(missing)[:20],
            "extra_files": sorted(extra)[:20],
            "complete": complete,
        }

        status = "VOLLSTAENDIG" if complete else f"{len(missing)} FEHLEND"
        print(
            f"  {collection.upper():5s}  Erwartet: {len(expected_files):>6,}  "
            f"Vorhanden: {len(disk_files):>6,}  Extra: {len(extra):>4}  -> {status}"
        )

        total_expected += len(expected_files)
        total_on_disk += len(disk_files)
        total_missing += len(missing)
        total_extra += len(extra)

    report["total"] = {
        "expected": total_expected,
        "on_disk": total_on_disk,
        "missing": total_missing,
        "extra": total_extra,
        "complete": all_complete,
    }

    if all_complete:
        print(f"\n  Beweis: Alle {total_expected:,} Metadaten-Dateien sind lokal vorhanden.")
    else:
        print(f"\n  Unvollstaendig: {total_missing:,} Dateien fehlen gegenueber metadata.jsonl.")

    return report


def verify_live_against_disk(
    collections: list[str],
    live_entries: dict[str, list[dict]],
    on_disk: dict[str, set[str]],
) -> dict:
    print_section("ONLINE-CHECK: Fedlex live vs. lokaler XML-Korpus")
    report = {"collections": {}, "total": {}}
    total_live = 0
    total_on_disk = 0
    total_missing = 0
    total_extra = 0
    all_complete = True

    for collection in collections:
        live_files = {
            url_to_filename(entry["xml_url"])
            for entry in live_entries[collection]
            if entry.get("xml_url")
        }
        disk_files = on_disk[collection]
        missing = live_files - disk_files
        extra = disk_files - live_files
        complete = not missing
        all_complete &= complete

        report["collections"][collection] = {
            "live_documents": len(live_files),
            "on_disk": len(disk_files),
            "missing_on_disk": len(missing),
            "extra_on_disk": len(extra),
            "missing_files": sorted(missing)[:20],
            "extra_files": sorted(extra)[:20],
            "complete": complete,
        }

        print(
            f"  {collection.upper():5s}  Live: {len(live_files):>6,}  "
            f"Disk: {len(disk_files):>6,}  Fehlend: {len(missing):>4}  Extra: {len(extra):>4}"
        )
        if missing:
            for value in sorted(missing)[:3]:
                print(f"           - {value}")

        total_live += len(live_files)
        total_on_disk += len(disk_files)
        total_missing += len(missing)
        total_extra += len(extra)

    report["total"] = {
        "live_documents": total_live,
        "on_disk": total_on_disk,
        "missing_on_disk": total_missing,
        "extra_on_disk": total_extra,
        "complete": all_complete,
    }

    if all_complete:
        print(f"\n  Beweis: Alle {total_live:,} aktuell live gelisteten XML-Dateien liegen lokal vor.")
    else:
        print(f"\n  Unvollstaendig: {total_missing:,} live gelistete XML-Dateien fehlen lokal.")

    return report


def module_available(module_name: str) -> bool:
    return importlib.util.find_spec(module_name) is not None


def module_available_in_python(module_name: str, python_executable: Path) -> bool:
    code = (
        "import importlib.util, sys; "
        f"sys.exit(0 if importlib.util.find_spec({module_name!r}) else 1)"
    )
    try:
        completed = subprocess.run(
            [str(python_executable), "-c", code],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except Exception:
        return False
    return completed.returncode == 0


def find_python_with_module(module_name: str) -> Path | None:
    for python_executable in PROJECT_PYTHONS:
        if python_executable == CURRENT_PYTHON:
            continue
        if module_available_in_python(module_name, python_executable):
            return python_executable
    return None


def load_embed_state() -> dict | None:
    if not EMBED_STATE_FILE.exists():
        return None
    try:
        return json.loads(EMBED_STATE_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def load_chunks_doc_inventory() -> dict:
    if not CHUNKS_FILE.exists():
        raise RuntimeError(f"Chunks-Datei nicht gefunden: {CHUNKS_FILE}")

    document_keys: set[tuple[str, str]] = set()
    invalid_entries = 0
    chunk_count = 0

    with CHUNKS_FILE.open("r", encoding="utf-8") as handle:
        for line in handle:
            raw = line.strip()
            if not raw:
                continue
            chunk = json.loads(raw)
            chunk_count += 1
            collection = str(chunk.get("collection", "")).strip()
            eli = str(chunk.get("eli", "")).strip()
            if collection and eli:
                document_keys.add(doc_key(collection, eli))
            else:
                invalid_entries += 1

    return {
        "source": "chunks",
        "python": None,
        "chunk_count": chunk_count,
        "document_keys": document_keys,
        "invalid_entries": invalid_entries,
        "embed_state": load_embed_state(),
    }


def load_chroma_doc_inventory_current(batch_size: int = 5000) -> dict:
    chromadb = importlib.import_module("chromadb")
    client = chromadb.PersistentClient(path=str(VECTOR_DB_DIR))
    collection = client.get_collection(COLLECTION_NAME)
    chunk_count = collection.count()
    document_keys: set[tuple[str, str]] = set()
    invalid_entries = 0

    for offset in range(0, chunk_count, batch_size):
        batch = collection.get(
            offset=offset,
            limit=min(batch_size, chunk_count - offset),
            include=["metadatas"],
        )
        for metadata in batch.get("metadatas") or []:
            if not metadata:
                invalid_entries += 1
                continue
            collection_name = str(metadata.get("collection", "")).strip()
            eli = str(metadata.get("eli", "")).strip()
            if collection_name and eli:
                document_keys.add(doc_key(collection_name, eli))
            else:
                invalid_entries += 1

    return {
        "source": "chroma",
        "python": str(CURRENT_PYTHON),
        "chunk_count": chunk_count,
        "document_keys": document_keys,
        "invalid_entries": invalid_entries,
        "embed_state": load_embed_state(),
    }


def load_chroma_doc_inventory_via_python(python_executable: Path, batch_size: int = 5000) -> dict:
    code = """
import chromadb
import json
import sys

vector_db_dir = sys.argv[1]
collection_name = sys.argv[2]
batch_size = int(sys.argv[3])

client = chromadb.PersistentClient(path=vector_db_dir)
collection = client.get_collection(collection_name)
chunk_count = collection.count()
document_keys = set()
invalid_entries = 0

for offset in range(0, chunk_count, batch_size):
    batch = collection.get(
        offset=offset,
        limit=min(batch_size, chunk_count - offset),
        include=["metadatas"],
    )
    for metadata in batch.get("metadatas") or []:
        if not metadata:
            invalid_entries += 1
            continue
        collection_value = str(metadata.get("collection", "")).strip()
        eli_value = str(metadata.get("eli", "")).strip()
        if collection_value and eli_value:
            document_keys.add((collection_value, eli_value))
        else:
            invalid_entries += 1

print(json.dumps({
    "chunk_count": chunk_count,
    "invalid_entries": invalid_entries,
    "document_keys": sorted([list(item) for item in document_keys]),
}))
"""
    completed = subprocess.run(
        [
            str(python_executable),
            "-c",
            code,
            str(VECTOR_DB_DIR),
            COLLECTION_NAME,
            str(batch_size),
        ],
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    if completed.returncode != 0:
        stderr = (completed.stderr or completed.stdout or "").strip()
        raise RuntimeError(stderr or "Chroma-Subprozess fehlgeschlagen")

    payload = json.loads(completed.stdout)
    return {
        "source": "chroma",
        "python": str(python_executable),
        "chunk_count": int(payload["chunk_count"]),
        "document_keys": {tuple(item) for item in payload["document_keys"]},
        "invalid_entries": int(payload["invalid_entries"]),
        "embed_state": load_embed_state(),
    }


def load_database_inventory(db_source: str) -> dict:
    if db_source == "chunks":
        return load_chunks_doc_inventory()

    if db_source in {"auto", "chroma"} and VECTOR_DB_DIR.exists():
        if module_available("chromadb"):
            return load_chroma_doc_inventory_current()

        fallback_python = find_python_with_module("chromadb")
        if fallback_python is not None:
            return load_chroma_doc_inventory_via_python(fallback_python)

        if db_source == "chroma":
            raise RuntimeError(
                "chromadb ist im aktuellen Interpreter nicht verfuegbar und es wurde kein Projekt-Interpreter mit chromadb gefunden."
            )

    if db_source == "chroma":
        raise RuntimeError(f"Vektor-DB nicht gefunden: {VECTOR_DB_DIR}")

    return load_chunks_doc_inventory()


def verify_live_against_database(
    collections: list[str],
    live_entries: dict[str, list[dict]],
    db_source: str,
) -> dict:
    print_section("DB-CHECK: Fedlex live vs. lokale Datenbank")
    inventory = load_database_inventory(db_source)
    document_keys = inventory["document_keys"]

    print(f"  Datenquelle:     {inventory['source']}")
    if inventory.get("python"):
        print(f"  Interpreter:     {display_path(Path(inventory['python']))}")
    print(f"  Chunk-Eintraege: {inventory['chunk_count']:,}")
    print(f"  Dokumente in DB: {len(document_keys):,}")
    print(f"  Ungueltige IDs:  {inventory['invalid_entries']:,}")
    if inventory.get("embed_state"):
        embed_state = inventory["embed_state"]
        print(
            "  Embed-State:     "
            f"processed={embed_state.get('processed', 0):,} / total={embed_state.get('total', 0):,}"
        )

    db_keys_by_collection = {collection: set() for collection in collections}
    for collection_name, eli in document_keys:
        if collection_name in db_keys_by_collection:
            db_keys_by_collection[collection_name].add(doc_key(collection_name, eli))

    report = {
        "database": {
            "source": inventory["source"],
            "python": inventory.get("python"),
            "chunk_count": inventory["chunk_count"],
            "document_count": len(document_keys),
            "invalid_entries": inventory["invalid_entries"],
            "embed_state": inventory.get("embed_state"),
        },
        "collections": {},
        "total": {},
    }

    total_live = 0
    total_in_db = 0
    total_missing = 0
    total_extra = 0
    all_complete = True

    for collection in collections:
        live_keys = {
            doc_key(collection, entry["eli"])
            for entry in live_entries[collection]
            if entry.get("eli")
        }
        in_db = db_keys_by_collection[collection]
        missing = live_keys - in_db
        extra = in_db - live_keys
        complete = not missing
        all_complete &= complete

        report["collections"][collection] = {
            "live_documents": len(live_keys),
            "in_db": len(in_db),
            "missing_in_db": len(missing),
            "extra_in_db": len(extra),
            "missing_documents": sample_doc_keys(missing),
            "extra_documents": sample_doc_keys(extra),
            "complete": complete,
        }

        print(
            f"  {collection.upper():5s}  Live: {len(live_keys):>6,}  "
            f"In DB: {len(in_db):>6,}  Fehlend: {len(missing):>4}  Extra: {len(extra):>4}"
        )
        if missing:
            for value in preview_doc_keys(missing):
                print(f"           - {value}")

        total_live += len(live_keys)
        total_in_db += len(in_db)
        total_missing += len(missing)
        total_extra += len(extra)

    report["total"] = {
        "live_documents": total_live,
        "in_db": total_in_db,
        "missing_in_db": total_missing,
        "extra_in_db": total_extra,
        "complete": all_complete,
    }

    if all_complete:
        print(f"\n  Beweis: Alle {total_live:,} live gelisteten Fedlex-Dokumente sind in der Datenbank vorhanden.")
    else:
        print(f"\n  Unvollstaendig: {total_missing:,} live gelistete Dokumente fehlen in der Datenbank.")

    return report


def check_file_integrity(collections: list[str]) -> dict:
    print_section("INTEGRITAETS-CHECK: Leere oder beschaedigte XML-Dateien")
    integrity = {"empty_files": [], "total_checked": 0, "total_size_mb": 0.0}

    for collection in collections:
        collection_dir = XML_DIR / collection
        if not collection_dir.exists():
            continue
        for file in collection_dir.iterdir():
            if not file.is_file() or file.suffix != ".xml":
                continue
            integrity["total_checked"] += 1
            size = file.stat().st_size
            integrity["total_size_mb"] += size
            if size == 0:
                integrity["empty_files"].append(str(file.relative_to(PROJECT_ROOT)))

    integrity["total_size_mb"] = round(integrity["total_size_mb"] / (1024 * 1024), 1)

    print(f"  Geprueft:       {integrity['total_checked']:>6,} Dateien")
    print(f"  Gesamtgroesse:  {integrity['total_size_mb']:>8.1f} MB")
    print(f"  Leere Dateien:  {len(integrity['empty_files']):>6}")

    if integrity["empty_files"]:
        for file in integrity["empty_files"][:10]:
            print(f"           - {file}")
    else:
        print("\n  Keine leeren Dateien gefunden.")

    return integrity


def main():
    parser = argparse.ArgumentParser(description="Vollstaendigkeits-Check fuer XML-Korpus und Datenbank")
    parser.add_argument(
        "collections",
        nargs="*",
        choices=COLLECTIONS,
        help="Sammlungen zum Pruefen (default: cc oc fga)",
    )
    parser.add_argument(
        "--online",
        action="store_true",
        help="Kompatibilitaetsflag; der Live-Check gegen die Fedlex API ist bereits Standard",
    )
    parser.add_argument(
        "--offline-only",
        action="store_true",
        help="Nur lokale Checks ohne Fedlex API ausfuehren",
    )
    parser.add_argument(
        "--against-db",
        action="store_true",
        help="Fedlex live gegen die lokale Datenbank pruefen",
    )
    parser.add_argument(
        "--db-source",
        choices=["auto", "chroma", "chunks"],
        default="auto",
        help="Quelle fuer den DB-Vergleich (default: auto)",
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help="Report als JSON speichern",
    )
    parser.add_argument(
        "--since",
        help="Stichtag fuer 'neu seit' im Format YYYY-MM-DD (default: letzter 1. April)",
    )
    args = parser.parse_args()

    collections = args.collections or COLLECTIONS
    if args.offline_only and args.against_db:
        parser.error("--offline-only kann nicht mit --against-db kombiniert werden")

    try:
        since_date = resolve_since_date(args.since)
    except ValueError as exc:
        parser.error(str(exc))

    use_live_api = not args.offline_only

    print(f"\nProjekt-Root:  {PROJECT_ROOT}")
    print(f"App-Root:      {APP_ROOT}")
    print(f"XML-Ordner:    {XML_DIR}")
    print(f"Metadata:      {META_FILE}")
    print(f"Chunks:        {CHUNKS_FILE}")
    print(f"Vector-DB:     {VECTOR_DB_DIR}")
    if use_live_api:
        print(f"Fedlex-API:    {SPARQL_ENDPOINT}")
        print(f"Seit-Datum:    {since_date.isoformat()}")

    report: dict = {
        "paths": {
            "project_root": str(PROJECT_ROOT),
            "app_root": str(APP_ROOT),
            "xml_dir": str(XML_DIR),
            "metadata_file": str(META_FILE),
            "chunks_file": str(CHUNKS_FILE),
            "vector_db_dir": str(VECTOR_DB_DIR),
        },
        "collections": collections,
        "since": since_date.isoformat(),
    }

    on_disk = scan_disk(collections)
    report["disk_inventory"] = report_disk_inventory(collections, on_disk)
    report["metadata_vs_disk"] = verify_metadata_against_disk(collections, on_disk)
    report["integrity"] = check_file_integrity(collections)

    live_entries: dict[str, list[dict]] | None = None
    if use_live_api:
        live_entries = fetch_live_entries(collections)

    if live_entries is not None:
        report["live_vs_disk"] = verify_live_against_disk(collections, live_entries, on_disk)
        report["new_since"] = report_new_since_date(collections, live_entries, on_disk, since_date)
        report["new_by_date"] = report_new_by_date(collections, live_entries, on_disk, since_date)

    if args.against_db and live_entries is not None:
        try:
            report["live_vs_db"] = verify_live_against_database(collections, live_entries, args.db_source)
        except RuntimeError as exc:
            print_section("DB-CHECK FEHLGESCHLAGEN")
            print(f"  {exc}")
            sys.exit(1)

    if args.report:
        with REPORT_FILE.open("w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2, ensure_ascii=False)
        print(f"\nReport gespeichert: {REPORT_FILE}")

    problems: list[str] = []
    metadata_report = report["metadata_vs_disk"]
    if metadata_report.get("available") and not metadata_report["total"]["complete"]:
        problems.append("metadata_vs_disk")
    if report["integrity"]["empty_files"]:
        problems.append("integrity")
    if live_entries is not None and report["live_vs_disk"]["total"]["missing_on_disk"] > 0:
        problems.append("live_vs_disk")
    if args.against_db and report["live_vs_db"]["total"]["missing_in_db"] > 0:
        problems.append("live_vs_db")

    print(f"\n{'=' * 60}")
    if problems:
        print(f"ERGEBNIS: PROBLEME GEFUNDEN ({', '.join(problems)})")
        print(f"{'=' * 60}\n")
        sys.exit(1)

    print("ERGEBNIS: VOLLSTAENDIG UND INTEGR")
    print(f"{'=' * 60}\n")
    sys.exit(0)


if __name__ == "__main__":
    main()