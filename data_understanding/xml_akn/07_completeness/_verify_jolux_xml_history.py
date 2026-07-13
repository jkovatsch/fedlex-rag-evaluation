#!/usr/bin/env python3
"""Rekonstruiert, wann wie viele XML-Dateien auf JOLux/Fedlex vorhanden waren.

Die Rekonstruktion basiert auf dem oeffentlichen SPARQL-Endpoint und den dort
sichtbaren `dct:created`-Zeitstempeln der aktuell live verfuegbaren XML-
Ressourcen. Das beantwortet die Frage, ab wann die heute sichtbaren XMLs im
oeffentlichen JOLux/Fedlex-System vorhanden waren.

Wichtige Einschraenkung:
- Die Auswertung rekonstruiert die Historie des *heute live sichtbaren* XML-
  Korpus.
- Wenn Fedlex alte Manifestationen entfernt, umbenennt oder ersetzt hat, sind
  fruehere Gesamtzahlen nur eine bestmoegliche Rekonstruktion, kein perfekter
  Archivbeweis.

Nutzung:
  python _verify_jolux_xml_history.py
  python _verify_jolux_xml_history.py --as-of 2026-04-06
  python _verify_jolux_xml_history.py --timeline --since 2026-04-01
    python _verify_jolux_xml_history.py --inventory-list --granularity month --since 2024
  python _verify_jolux_xml_history.py --timeline --granularity month --report
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

import requests
from rich.console import Console
from rich.table import Table


SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
REPORT_FILE = Path(__file__).parent / "jolux_xml_history_report.json"
COLLECTIONS = ["cc", "oc", "fga"]

QUERY_CC = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX dct: <http://purl.org/dc/terms/>
SELECT DISTINCT ?eli ?url ?date ?created WHERE {
  ?eli a jolux:ConsolidationAbstract ;
       jolux:isRealizedBy ?workExpr .
  ?workExpr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
  ?cons jolux:isMemberOf ?eli ;
        jolux:dateApplicability ?date ;
        jolux:isRealizedBy ?consExpr ;
        dct:created ?created .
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
PREFIX dct: <http://purl.org/dc/terms/>
SELECT DISTINCT ?eli ?url ?date ?created WHERE {
  ?eli a jolux:Act ;
       jolux:publicationDate ?date ;
       jolux:isRealizedBy ?expr ;
       dct:created ?created .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:isEmbodiedBy ?man .
  ?man jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> ;
       jolux:isExemplifiedBy ?url .
  FILTER(CONTAINS(STR(?eli), "/eli/oc/"))
}
"""

QUERY_FGA = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX dct: <http://purl.org/dc/terms/>
SELECT DISTINCT ?eli ?url ?date ?created WHERE {
  ?eli a jolux:Act ;
       jolux:publicationDate ?date ;
       jolux:isRealizedBy ?expr ;
       dct:created ?created .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:isEmbodiedBy ?man .
  ?man jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> ;
       jolux:isExemplifiedBy ?url .
  FILTER(CONTAINS(STR(?eli), "/eli/fga/"))
}
"""

QUERIES = {"cc": QUERY_CC, "oc": QUERY_OC, "fga": QUERY_FGA}


def print_section(title: str):
    print(f"\n{'=' * 72}")
    print(title)
    print("=" * 72)


def parse_iso_date(raw: str | None) -> date | None:
    if not raw:
        return None
    try:
        return date.fromisoformat(raw.strip()[:10])
    except ValueError:
        return None


def parse_since_date(raw: str | None) -> date | None:
    if not raw:
        return None
    normalized = raw.strip()
    try:
        if len(normalized) == 4:
            return date(int(normalized), 1, 1)
        if len(normalized) == 7:
            year_str, month_str = normalized.split("-", maxsplit=1)
            return date(int(year_str), int(month_str), 1)
        return date.fromisoformat(normalized[:10])
    except ValueError:
        return None


def parse_iso_datetime(raw: str | None) -> datetime | None:
    if not raw:
        return None
    try:
        return datetime.fromisoformat(raw.strip())
    except ValueError:
        return None


def sparql_query(query: str, timeout: int = 300) -> list[dict]:
    response = requests.post(
        SPARQL_ENDPOINT,
        data={"query": query},
        headers={
            "Accept": "application/sparql-results+json",
            "User-Agent": "fedlex-jolux-xml-history/1.0",
        },
        timeout=timeout,
    )
    response.raise_for_status()
    return response.json().get("results", {}).get("bindings", [])


def value(binding: dict, key: str) -> str:
    return binding.get(key, {}).get("value", "")


def bucket_key(created_at: datetime, granularity: str) -> str:
    if granularity == "month":
        return created_at.strftime("%Y-%m")
    return created_at.date().isoformat()


def fetch_live_entries(collections: list[str]) -> dict[str, list[dict]]:
    print_section("LIVE-CHECK: JOLux XML-Historie via Fedlex API")
    entries_by_collection: dict[str, list[dict]] = {}
    for collection in collections:
        print(f"  Fedlex-API-Abfrage {collection.upper()}...", end=" ", flush=True)
        bindings = sparql_query(QUERIES[collection])
        seen_urls: set[str] = set()
        entries: list[dict] = []
        for binding in bindings:
            url = value(binding, "url")
            if not url or url in seen_urls:
                continue
            seen_urls.add(url)
            entries.append(
                {
                    "collection": collection,
                    "eli": value(binding, "eli"),
                    "xml_url": url,
                    "api_date": value(binding, "date"),
                    "created": value(binding, "created"),
                }
            )
        entries_by_collection[collection] = entries
        print(f"{len(entries)} XML-Ressourcen")
    return entries_by_collection


def build_history(entries: list[dict], granularity: str) -> dict:
    bucket_counts: dict[str, int] = defaultdict(int)
    dated_entries: list[dict] = []
    undated_entries = 0

    for entry in entries:
        created_at = parse_iso_datetime(entry.get("created"))
        if created_at is None:
            undated_entries += 1
            continue
        dated_entries.append(entry)
        bucket_counts[bucket_key(created_at, granularity)] += 1

    dated_entries.sort(key=lambda entry: entry["created"])

    cumulative = 0
    timeline = []
    for key in sorted(bucket_counts):
        cumulative += bucket_counts[key]
        timeline.append(
            {
                "bucket": key,
                "new_on_jolux": bucket_counts[key],
                "cumulative_live_total": cumulative,
            }
        )

    first_created = dated_entries[0]["created"] if dated_entries else None
    last_created = dated_entries[-1]["created"] if dated_entries else None
    return {
        "current_live_total": len(entries),
        "dated_entries": len(dated_entries),
        "undated_entries": undated_entries,
        "first_created": first_created,
        "last_created": last_created,
        "timeline": timeline,
    }


def count_as_of(entries: list[dict], as_of: date) -> dict:
    count = 0
    undated_entries = 0
    for entry in entries:
        created_at = parse_iso_datetime(entry.get("created"))
        if created_at is None:
            undated_entries += 1
            continue
        if created_at.date() <= as_of:
            count += 1
    return {
        "as_of": as_of.isoformat(),
        "count": count,
        "undated_entries_excluded": undated_entries,
    }


def merge_total_history(histories: dict[str, dict], granularity: str) -> dict:
    bucket_counts: dict[str, int] = defaultdict(int)
    current_live_total = 0
    undated_entries = 0
    first_created: str | None = None
    last_created: str | None = None

    for history in histories.values():
        current_live_total += history["current_live_total"]
        undated_entries += history["undated_entries"]
        if history["first_created"] and (first_created is None or history["first_created"] < first_created):
            first_created = history["first_created"]
        if history["last_created"] and (last_created is None or history["last_created"] > last_created):
            last_created = history["last_created"]
        for row in history["timeline"]:
            bucket_counts[row["bucket"]] += row["new_on_jolux"]

    cumulative = 0
    timeline = []
    for key in sorted(bucket_counts):
        cumulative += bucket_counts[key]
        timeline.append(
            {
                "bucket": key,
                "new_on_jolux": bucket_counts[key],
                "cumulative_live_total": cumulative,
            }
        )

    return {
        "current_live_total": current_live_total,
        "dated_entries": current_live_total - undated_entries,
        "undated_entries": undated_entries,
        "first_created": first_created,
        "last_created": last_created,
        "timeline": timeline,
        "granularity": granularity,
    }


def print_summary(collections: list[str], histories: dict[str, dict], total_history: dict):
    print_section("AKTUELLER LIVE-KORPUS AUF JOLux")
    for collection in collections:
        history = histories[collection]
        print(
            f"  {collection.upper():5s}  Aktuell live: {history['current_live_total']:>6,}  "
            f"Erste Anlage: {history['first_created'] or '-'}  "
            f"Letzte Anlage: {history['last_created'] or '-'}"
        )
    print(
        f"\n  {'TOTAL':5s}  Aktuell live: {total_history['current_live_total']:>6,}  "
        f"Erste Anlage: {total_history['first_created'] or '-'}  "
        f"Letzte Anlage: {total_history['last_created'] or '-'}"
    )


def print_as_of(collections: list[str], as_of_counts: dict[str, dict], total_count: int, as_of: date):
    print_section(f"REKONSTRUIERTER BESTAND BIS {as_of.isoformat()}")
    for collection in collections:
        summary = as_of_counts[collection]
        print(
            f"  {collection.upper():5s}  Auf JOLux vorhanden: {summary['count']:>6,}  "
            f"(undated ausgeschlossen: {summary['undated_entries_excluded']})"
        )
    print(f"\n  {'TOTAL':5s}  Auf JOLux vorhanden: {total_count:>6,}")


def filter_timeline_rows(timeline: list[dict], since: date | None) -> list[dict]:
    if since is None:
        return timeline
    since_str = since.isoformat() if len(timeline) and len(timeline[0]["bucket"]) == 10 else since.strftime("%Y-%m")
    return [row for row in timeline if row["bucket"] >= since_str]


def print_timeline(title: str, timeline: list[dict], since: date | None):
    print_section(title)
    rows = filter_timeline_rows(timeline, since)
    if not rows:
        print("  Keine Zeitpunkte im gewaehlten Bereich.")
        return
    for row in rows:
        print(
            f"  {row['bucket']}: +{row['new_on_jolux']:>4}  "
            f"=> {row['cumulative_live_total']:>6,} live XMLs"
        )


def print_inventory_table(
    collections: list[str],
    histories: dict[str, dict],
    total_history: dict,
    since: date | None,
) -> None:
    """Gibt eine kombinierte Bestandsliste als Rich-Tabelle aus."""
    console = Console()

    # Alle Buckets sammeln (Union ueber alle Collections + Total)
    all_buckets: set[str] = set()
    for hist in list(histories.values()) + [total_history]:
        for row in hist["timeline"]:
            all_buckets.add(row["bucket"])

    # Lookup: collection -> bucket -> cumulative
    lookup: dict[str, dict[str, int]] = {}
    for col, hist in histories.items():
        cum = 0
        col_map: dict[str, int] = {}
        for row in hist["timeline"]:
            cum = row["cumulative_live_total"]
            col_map[row["bucket"]] = cum
        # Vorherigen Wert fuer Luecken vorwaerts fuellen
        prev = 0
        for b in sorted(all_buckets):
            if b in col_map:
                prev = col_map[b]
            else:
                col_map[b] = prev
        lookup[col] = col_map

    total_map: dict[str, int] = {}
    for row in total_history["timeline"]:
        total_map[row["bucket"]] = row["cumulative_live_total"]
    prev = 0
    for b in sorted(all_buckets):
        if b in total_map:
            prev = total_map[b]
        else:
            total_map[b] = prev

    # Nach --since filtern
    sorted_buckets = sorted(all_buckets)
    if since is not None:
        since_str = since.strftime("%Y-%m") if len(sorted_buckets[0]) == 7 else since.isoformat()
        sorted_buckets = [b for b in sorted_buckets if b >= since_str]

    if not sorted_buckets:
        console.print("[yellow]Keine Zeitpunkte im gewaehlten Bereich.[/yellow]")
        return

    table = Table(title="Bestandsliste XML-Dateien auf JOLux", show_lines=False)
    table.add_column("Monat", style="bold")
    for col in collections:
        table.add_column(col.upper(), justify="right")
    table.add_column("Total", justify="right", style="bold")

    for bucket in sorted_buckets:
        row_values = [f"{lookup[col].get(bucket, 0):,}" for col in collections]
        row_values.append(f"{total_map.get(bucket, 0):,}")
        table.add_row(bucket, *row_values)

    console.print()
    console.print(table)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rekonstruiert, wann wie viele XML-Dateien auf JOLux vorhanden waren")
    parser.add_argument(
        "collections",
        nargs="*",
        choices=COLLECTIONS,
        help="Sammlungen zum Pruefen (default: cc oc fga)",
    )
    parser.add_argument(
        "--as-of",
        help="Zaehlt, wie viele aktuell live XML-Dateien bis zu diesem Datum bereits vorhanden waren (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--since",
        help="Filtert die ausgegebene Zeitachse ab diesem Datum (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--granularity",
        choices=["day", "month"],
        default="month",
        help="Granularitaet der Zeitachse (default: month)",
    )
    parser.add_argument(
        "--timeline",
        action="store_true",
        help="Zeitachse fuer den Gesamtbestand ausgeben",
    )
    parser.add_argument(
        "--inventory-list",
        action="store_true",
        help="Explizite Bestandsliste ausgeben: wie viele XML-Dateien pro Zeitpunkt bereits im System waren",
    )
    parser.add_argument(
        "--per-collection",
        action="store_true",
        help="Bei --timeline oder --inventory-list auch Ausgaben pro Collection erzeugen",
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help=f"JSON-Report nach {REPORT_FILE.name} schreiben",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    collections = args.collections or COLLECTIONS

    try:
        as_of = parse_iso_date(args.as_of) if args.as_of else None
        since = parse_since_date(args.since) if args.since else None
    except ValueError:
        print("FEHLER: Ungueltiges Datum", file=sys.stderr)
        return 2

    if args.as_of and as_of is None:
        print(f"FEHLER: Ungueltiges --as-of Datum: {args.as_of}", file=sys.stderr)
        return 2
    if args.since and since is None:
        print(f"FEHLER: Ungueltiges --since Datum: {args.since} (erlaubt: YYYY, YYYY-MM, YYYY-MM-DD)", file=sys.stderr)
        return 2

    print(f"\nFedlex-API:    {SPARQL_ENDPOINT}")
    print(f"Collections:   {', '.join(collections)}")
    print(f"Granularitaet: {args.granularity}")
    if as_of is not None:
        print(f"As-of-Datum:   {as_of.isoformat()}")
    if since is not None:
        print(f"Timeline ab:   {since.isoformat()}")

    entries_by_collection = fetch_live_entries(collections)
    histories = {
        collection: build_history(entries_by_collection[collection], args.granularity)
        for collection in collections
    }
    total_history = merge_total_history(histories, args.granularity)

    report = {
        "source": {
            "endpoint": SPARQL_ENDPOINT,
            "granularity": args.granularity,
            "collections": collections,
            "reconstruction_note": (
                "Counts reconstruct the history of XML resources that are currently live on JOLux. "
                "Removed or replaced manifestions cannot be recovered from the public endpoint."
            ),
        },
        "collections": histories,
        "total": total_history,
    }

    print_summary(collections, histories, total_history)

    if as_of is not None:
        as_of_counts = {
            collection: count_as_of(entries_by_collection[collection], as_of)
            for collection in collections
        }
        total_count = sum(item["count"] for item in as_of_counts.values())
        report["as_of"] = {
            "date": as_of.isoformat(),
            "collections": as_of_counts,
            "total": total_count,
        }
        print_as_of(collections, as_of_counts, total_count, as_of)

    if args.timeline:
        print_timeline("ZEITACHSE TOTAL", total_history["timeline"], since)
        if args.per_collection:
            for collection in collections:
                print_timeline(f"ZEITACHSE {collection.upper()}", histories[collection]["timeline"], since)

    show_inventory = args.inventory_list or not (args.timeline or args.as_of)
    if show_inventory:
        print_inventory_table(collections, histories, total_history, since)

    if args.report:
        with REPORT_FILE.open("w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2, ensure_ascii=False)
        print(f"\nReport gespeichert: {REPORT_FILE}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())