"""
_download_missing.py - Laedt fehlende XML-Dateien nach
=====================================================
Fragt den SPARQL-Endpoint ab, vergleicht mit macro-vRAG-fedlex/data/xml/
und laedt nur die fehlenden Dateien herunter. Aktualisiert bei Bedarf
auch macro-vRAG-fedlex/data/metadata.jsonl.

Nutzung:
  python _download_missing.py              # Alle Sammlungen (cc, oc, fga)
  python _download_missing.py cc           # Nur CC
  python _download_missing.py --dry-run    # Nur anzeigen, nichts herunterladen
"""

import argparse
import json
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

import requests
from tqdm import tqdm

# -- Pfade --------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[3]
APP_ROOT = PROJECT_ROOT / "macro-vRAG-fedlex"
DATA_DIR = APP_ROOT / "data" / "xml"
META_FILE = APP_ROOT / "data" / "metadata.jsonl"

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
HEADERS = {
    "Accept": "application/sparql-results+json",
    "User-Agent": "fedlex-completeness-download/1.0",
}

COLLECTIONS = ["cc", "oc", "fga"]

# ── Gleiche SPARQL-Queries wie 1_download.py ───────────────────────────

QUERY_CC = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?eli ?title ?url ?sr WHERE {
  ?eli a jolux:ConsolidationAbstract ;
       jolux:isRealizedBy ?workExpr .
  ?workExpr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
            jolux:title ?title .
  ?consolidation jolux:isMemberOf ?eli ;
                 jolux:dateApplicability ?date ;
                 jolux:isRealizedBy ?consExpr .
  ?consExpr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
            jolux:isEmbodiedBy ?man .
  ?man jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> ;
       jolux:isExemplifiedBy ?url .
  OPTIONAL { ?eli jolux:historicalLegalId ?sr . }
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
SELECT DISTINCT ?eli ?title ?url ?date WHERE {
  ?eli a jolux:Act ;
       jolux:publicationDate ?date ;
       jolux:isRealizedBy ?expr .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:title ?title ;
        jolux:isEmbodiedBy ?man .
  ?man jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> ;
       jolux:isExemplifiedBy ?url .
  FILTER(CONTAINS(STR(?eli), "/eli/oc/"))
}
"""

QUERY_FGA = """
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?eli ?title ?url ?date WHERE {
  ?eli a jolux:Act ;
       jolux:publicationDate ?date ;
       jolux:isRealizedBy ?expr .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
        jolux:title ?title ;
        jolux:isEmbodiedBy ?man .
  ?man jolux:format <http://publications.europa.eu/resource/authority/file-type/XML> ;
       jolux:isExemplifiedBy ?url .
  FILTER(CONTAINS(STR(?eli), "/eli/fga/"))
}
"""

QUERIES = {"cc": QUERY_CC, "oc": QUERY_OC, "fga": QUERY_FGA}


# ── Hilfsfunktionen ───────────────────────────────────────────────────

def sparql_query(query: str, timeout: int = 300) -> list[dict]:
    resp = requests.post(
        SPARQL_ENDPOINT,
        data={"query": query},
        headers=HEADERS,
        timeout=timeout,
    )
    resp.raise_for_status()
    return resp.json().get("results", {}).get("bindings", [])


def val(b: dict, key: str) -> str:
    return b.get(key, {}).get("value", "")


def url_to_filename(url: str) -> str:
    """Gleiche Logik wie 1_download.py."""
    path_parts = urlparse(url).path.strip("/").split("/")
    fname = "_".join(path_parts[2:]).replace("/", "_")
    if not fname.endswith(".xml"):
        fname += ".xml"
    return fname


def url_to_document_eli(url: str) -> str:
    """Leitet die dokumentgenaue ELI direkt aus der XML-URL ab."""
    parsed = urlparse(url)
    path_parts = [part for part in parsed.path.strip("/").split("/") if part]
    if "eli" not in path_parts:
        return ""

    start_idx = path_parts.index("eli")
    eli_parts = []
    stop_parts = {"de", "fr", "it", "rm", "xml", "html", "pdf"}
    for part in path_parts[start_idx:]:
        if part in stop_parts:
            break
        eli_parts.append(part)

    if not eli_parts:
        return ""
    return f"{parsed.scheme}://{parsed.netloc}/" + "/".join(eli_parts)


def load_existing_meta_urls() -> set[str]:
    """Laedt alle bereits bekannten XML-URLs aus metadata.jsonl."""
    urls = set()
    if META_FILE.exists():
        with open(META_FILE) as f:
            for line in f:
                raw = line.strip()
                if not raw:
                    continue
                entry = json.loads(raw)
                urls.add(entry["xml_url"])
    return urls


def scan_disk(collection: str) -> set[str]:
    """Gibt alle Dateinamen auf Disk für eine Sammlung zurück."""
    col_dir = DATA_DIR / collection
    if col_dir.exists():
        return {f.name for f in col_dir.iterdir() if f.suffix == ".xml"}
    return set()


def fetch_entries(collection: str) -> list[dict]:
    """Holt alle Einträge vom SPARQL-Endpoint für eine Sammlung."""
    print(f"  SPARQL-Abfrage {collection.upper()}...", end=" ", flush=True)
    bindings = sparql_query(QUERIES[collection])
    entries = []
    seen = set()
    for b in bindings:
        url = val(b, "url")
        if not url or url in seen:
            continue
        seen.add(url)
        entry = {
            "collection": collection,
            "eli": url_to_document_eli(url) or val(b, "eli"),
            "title": val(b, "title"),
            "xml_url": url,
        }
        if collection == "cc":
            entry["sr_number"] = val(b, "sr")
        else:
            entry["date"] = val(b, "date")
        entries.append(entry)
    print(f"{len(entries)} URLs")
    return entries


def download_xml(url: str, collection: str) -> bool:
    """Lädt eine XML-Datei herunter."""
    col_dir = DATA_DIR / collection
    col_dir.mkdir(parents=True, exist_ok=True)
    fname = url_to_filename(url)
    filepath = col_dir / fname

    if filepath.exists() and filepath.stat().st_size > 0:
        return True

    try:
        resp = requests.get(url, timeout=30, headers={"User-Agent": "fedlex-completeness-download/1.0"})
        resp.raise_for_status()
        filepath.write_bytes(resp.content)
        return True
    except Exception as e:
        print(f"  FEHLER: {url}: {e}")
        return False


# ── Main ───────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Fehlende XML-Dateien nachladen")
    parser.add_argument("collections", nargs="*", default=COLLECTIONS,
                        help="Sammlungen zum Prüfen (default: cc oc fga)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Nur anzeigen, nichts herunterladen")
    args = parser.parse_args()

    print(f"Daten-Ordner:  {DATA_DIR}")
    print(f"Metadata:      {META_FILE}")
    print()

    existing_meta_urls = load_existing_meta_urls()
    new_meta_entries = []
    total_missing = 0
    total_downloaded = 0

    for col in args.collections:
        if col not in COLLECTIONS:
            print(f"  ✗ Unbekannte Sammlung: {col}")
            continue

        # 1. Aktuelle URLs vom SPARQL-Endpoint holen
        entries = fetch_entries(col)

        # 2. Vergleich mit Dateien auf Disk
        disk_files = scan_disk(col)
        missing_entries = []
        for entry in entries:
            fname = url_to_filename(entry["xml_url"])
            if fname not in disk_files:
                missing_entries.append(entry)

        print(f"  {col.upper()}: {len(entries)} auf Server, {len(disk_files)} auf Disk, "
              f"{len(missing_entries)} fehlend")

        if not missing_entries:
            print(f"  ✓ Nichts zu tun.\n")
            continue

        total_missing += len(missing_entries)

        if args.dry_run:
            print(f"  [DRY-RUN] Würde {len(missing_entries)} Dateien herunterladen:")
            for e in missing_entries[:10]:
                print(f"    → {url_to_filename(e['xml_url'])}")
            if len(missing_entries) > 10:
                print(f"    ... und {len(missing_entries) - 10} weitere")
            print()
            continue

        # 3. Download
        success = 0
        for entry in tqdm(missing_entries, desc=f"  {col.upper()} download"):
            if download_xml(entry["xml_url"], col):
                success += 1
                # Neue Metadata merken
                if entry["xml_url"] not in existing_meta_urls:
                    new_meta_entries.append(entry)
                    existing_meta_urls.add(entry["xml_url"])
            time.sleep(0.05)  # Rate limiting

        total_downloaded += success
        print(f"  ✓ {success}/{len(missing_entries)} heruntergeladen\n")

    # 4. Metadata aktualisieren
    if new_meta_entries and not args.dry_run:
        META_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(META_FILE, "a") as f:
            for entry in new_meta_entries:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        print(f"Metadata erweitert: +{len(new_meta_entries)} Einträge → {META_FILE}")

    # Zusammenfassung
    print(f"\n{'=' * 50}")
    if args.dry_run:
        print(f"DRY-RUN: {total_missing} Dateien würden heruntergeladen.")
    elif total_missing == 0:
        print(f"✓ Alles vollständig — nichts zu tun.")
    else:
        print(f"✓ {total_downloaded}/{total_missing} fehlende Dateien heruntergeladen.")
    print(f"{'=' * 50}")


if __name__ == "__main__":
    main()
