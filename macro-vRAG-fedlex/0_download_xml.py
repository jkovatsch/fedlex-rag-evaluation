"""
0_download_xml.py – Fedlex AKN-3.0 XML-Korpus herunterladen
============================================================
Laedt alle aktuellen deutschsprachigen XML-Manifestationen der drei
Sammlungen (CC, OC, FGA) via SPARQL und HTTP von fedlex.data.admin.ch.

Fuer jede Sammlung wird zunaechst eine SPARQL-Abfrage gestellt, die alle
XML-Download-URLs der jeweils neusten Konsolidierung (CC) bzw. aller
publizierten Erlasse (OC, FGA) liefert.  Anschliessend werden die XML-
Dateien parallel heruntergeladen.

Features:
  - Idempotent: bereits vorhandene Dateien werden uebersprungen
  - Fortschrittsanzeige (tqdm)
  - Paralleler Download (ThreadPoolExecutor)
  - Sanitized Dateinamen (aus URL abgeleitet)

Ergebnis: macro-vRAG-fedlex/data/xml/{cc,oc,fga}/*.xml
          Erwartet ~18'000 Dateien, ~3.5 GB

Nutzung:
  python 0_download_xml.py                  # Alles herunterladen
  python 0_download_xml.py --collection cc  # Nur CC
  python 0_download_xml.py --dry-run        # Nur URLs auflisten
  python 0_download_xml.py --workers 4      # Parallelitaet anpassen
"""

from __future__ import annotations

import argparse
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlparse

import requests
from tqdm import tqdm

# ── Pfade ──────────────────────────────────────────────────────────────
APP_ROOT = Path(__file__).resolve().parent
DATA_DIR = APP_ROOT / "data" / "xml"

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
SPARQL_HEADERS = {"Accept": "application/sparql-results+json"}
TIMEOUT = 120  # Sekunden pro HTTP-Request

# ── SPARQL-Abfragen ──────────────────────────────────────────────────
# CC: Aktuellste Konsolidierung je Erlass (FILTER NOT EXISTS fuer neuer)
QUERY_CC = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?url WHERE {
  ?eli a jolux:ConsolidationAbstract ;
       jolux:isRealizedBy ?workExpr .
  ?workExpr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
  ?cons jolux:isMemberOf ?eli ;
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

# OC: Alle Amtliche Sammlung (Originaltext)
QUERY_OC = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?url WHERE {
  ?eli a jolux:Act ;
       jolux:isRealizedBy ?expr .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:isEmbodiedBy ?man .
  ?man jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> ;
       jolux:isExemplifiedBy ?url .
  FILTER(CONTAINS(STR(?eli), "/eli/oc/"))
}
"""

# FGA: Bundesblatt (Botschaften, Berichte)
QUERY_FGA = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?url WHERE {
  ?eli a jolux:Act ;
       jolux:isRealizedBy ?expr .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:isEmbodiedBy ?man .
  ?man jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> ;
       jolux:isExemplifiedBy ?url .
  FILTER(CONTAINS(STR(?eli), "/eli/fga/"))
}
"""

QUERIES = {"cc": QUERY_CC, "oc": QUERY_OC, "fga": QUERY_FGA}


def url_to_filename(url: str) -> str:
    """Leitet einen sicheren Dateinamen aus der Fedlex-URL ab."""
    path = urlparse(url).path
    # /filestore/fedlex.data.admin.ch/eli/cc/.../de/xml/filename.xml
    # Nimm den gesamten eli-Pfad als Dateiname (Slashes -> Underscores)
    eli_start = path.find("/eli/")
    if eli_start >= 0:
        name = path[eli_start + 1:].replace("/", "_")
        if not name.endswith(".xml"):
            name += ".xml"
        return name
    # Fallback: letztes Segment
    return path.rsplit("/", 1)[-1] or "unknown.xml"


def fetch_urls(collection: str) -> list[str]:
    """Fuehrt die SPARQL-Abfrage aus und gibt die Download-URLs zurueck."""
    print(f"  SPARQL-Abfrage fuer {collection.upper()}...", end=" ", flush=True)
    resp = requests.post(
        SPARQL_ENDPOINT,
        data={"query": QUERIES[collection]},
        headers=SPARQL_HEADERS,
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    urls = [b["url"]["value"] for b in resp.json()["results"]["bindings"]]
    print(f"{len(urls)} URLs gefunden")
    return urls


def download_one(url: str, out_dir: Path) -> tuple[str, bool, str]:
    """Laedt eine einzelne XML-Datei herunter. Gibt (url, success, msg) zurueck."""
    fname = url_to_filename(url)
    dest = out_dir / fname
    if dest.exists() and dest.stat().st_size > 0:
        return url, True, "skip"
    try:
        r = requests.get(url, timeout=TIMEOUT)
        r.raise_for_status()
        dest.write_bytes(r.content)
        return url, True, "ok"
    except Exception as e:
        return url, False, str(e)


def download_collection(collection: str, workers: int, dry_run: bool) -> dict:
    """Laedt alle XMLs einer Sammlung herunter."""
    urls = fetch_urls(collection)
    out_dir = DATA_DIR / collection
    out_dir.mkdir(parents=True, exist_ok=True)

    if dry_run:
        for u in urls[:5]:
            print(f"    {u}")
        if len(urls) > 5:
            print(f"    ... und {len(urls) - 5} weitere")
        return {"total": len(urls), "downloaded": 0, "skipped": 0, "failed": 0}

    stats = {"total": len(urls), "downloaded": 0, "skipped": 0, "failed": 0}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(download_one, u, out_dir): u for u in urls}
        with tqdm(total=len(urls), desc=f"  {collection.upper()}", unit="file") as bar:
            for future in as_completed(futures):
                _url, ok, msg = future.result()
                if not ok:
                    stats["failed"] += 1
                    tqdm.write(f"  FEHLER: {_url}: {msg}")
                elif msg == "skip":
                    stats["skipped"] += 1
                else:
                    stats["downloaded"] += 1
                bar.update(1)
    return stats


def main():
    parser = argparse.ArgumentParser(description="Fedlex AKN-XML Korpus herunterladen")
    parser.add_argument("--collection", choices=["cc", "oc", "fga"],
                        help="Nur eine Sammlung herunterladen")
    parser.add_argument("--workers", type=int, default=8,
                        help="Parallele Downloads (Standard: 8)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Nur URLs auflisten, nichts herunterladen")
    args = parser.parse_args()

    collections = [args.collection] if args.collection else ["cc", "oc", "fga"]

    print("=" * 60)
    print("Fedlex AKN-XML Korpus Download")
    print("=" * 60)
    if args.dry_run:
        print("  (Dry-Run — kein Download)")

    total_stats = {"total": 0, "downloaded": 0, "skipped": 0, "failed": 0}
    for coll in collections:
        stats = download_collection(coll, args.workers, args.dry_run)
        for k in total_stats:
            total_stats[k] += stats[k]

    print("\n" + "=" * 60)
    print(f"Gesamt: {total_stats['total']} URLs")
    print(f"  Heruntergeladen: {total_stats['downloaded']}")
    print(f"  Uebersprungen:   {total_stats['skipped']} (bereits vorhanden)")
    if total_stats["failed"]:
        print(f"  Fehlgeschlagen:  {total_stats['failed']}")
        sys.exit(1)
    print("=" * 60)


if __name__ == "__main__":
    main()
