# 07 - Vollstaendigkeits-Nachweis (Completeness Verification)

> Ziel: Den aktuellen Fedlex-API-Stand gegen den lokalen Korpus und optional gegen die lokale ChromaDB von `macro-vRAG-fedlex` pruefen sowie ausweisen, wie viele Dateien seit dem letzten 1. April neu dazugekommen sind.

## Inhalt

| Datei | Beschreibung |
|-------|-------------|
| `_verify_completeness.py` | Verifikations-Script fuer lokalen Korpus, Fedlex live und optionale DB-Pruefung |
| `_verify_jolux_xml_history.py` | Rekonstruiert, wann wie viele aktuell live XML-Dateien auf JOLux vorhanden waren |
| `_download_missing.py` | Laedt fehlende XML-Dateien nach `macro-vRAG-fedlex/data/xml/` nach |
| `FINDINGS.md` | Historische Ergebnisse und Interpretation |
| `completeness_report.json` | Maschinenlesbarer Report |

## Pfade

- XML-Korpus: `macro-vRAG-fedlex/data/xml/`
- Optionale Metadaten: `macro-vRAG-fedlex/data/metadata.jsonl`
- Chunks: `macro-vRAG-fedlex/data/chunks/chunks.jsonl`
- Vektor-DB: `macro-vRAG-fedlex/data/vector_db/`

## Nutzung

```bash
# Standard: Fedlex-API vs. lokaler XML-Korpus + neue Dateien seit letztem 1. April
python _verify_completeness.py

# Rekonstruiere, wie viele XML-Dateien bis zu einem Stichtag auf JOLux vorhanden waren
python _verify_jolux_xml_history.py --as-of 2026-04-06

# Zeitachse der live sichtbaren XML-Ressourcen ab einem Datum
python _verify_jolux_xml_history.py --timeline --since 2026-04-01

# Explizite Monatsliste: wie viele XML-Dateien ab 2024 jeweils im System waren
python _verify_jolux_xml_history.py --inventory-list --granularity month --since 2024

# Nur lokale Checks ohne Fedlex-API
python _verify_completeness.py --offline-only

# Fedlex-API mit explizitem Stichtag
python _verify_completeness.py --since 2026-04-01

# Fedlex live vs. lokale Datenbank (Chroma, mit Fallback auf chunks.jsonl)
python _verify_completeness.py --against-db

# Nur eine Sammlung pruefen, JSON-Report schreiben
python _verify_completeness.py cc --online --against-db --report

# Fehlende XML-Dateien nur anzeigen
python _download_missing.py --dry-run

# Report als JSON speichern
python _verify_completeness.py --report
```

## Methodik

1. Das Script inventarisiert den lokalen XML-Korpus unter `macro-vRAG-fedlex/data/xml/`.
2. Falls vorhanden, wird `metadata.jsonl` weiterhin gegen die Dateien auf Disk geprueft.
3. Standardmaessig wird die Fedlex-API ueber den offiziellen SPARQL-Endpoint abgefragt und direkt gegen die lokalen XML-Dateien verglichen.
4. Zusaetzlich wird standardmaessig ausgewiesen, wie viele API-Dateien seit dem letzten 1. April neu dazugekommen sind.
5. Mit `--against-db` werden die live gelisteten Fedlex-Dokumente gegen die lokale Datenbank geprueft.
6. Die DB-Pruefung liest bevorzugt Chroma und faellt nur bei Bedarf auf `chunks.jsonl` zurueck.
7. Zusaetzlich werden leere XML-Dateien und Groessenanomalien gemeldet.

`FINDINGS.md` dokumentiert einen aelteren Auswertungsstand; fuer den aktuellen Zustand ist der Script-Output bzw. `completeness_report.json` massgeblich.
