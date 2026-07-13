# FINDINGS – Vollständigkeit der XML-Daten

> Letzte Prüfung: 6. April 2026  
> Script: `_verify_completeness.py`

---

## F1: Offline-Vollständigkeit – 100% BESTÄTIGT

Alle in `metadata.jsonl` erwarteten Dateien sind in `data/xml/` vorhanden.

| Sammlung | Erwartet | Vorhanden | Fehlend | Extra |
|----------|----------|-----------|---------|-------|
| CC       |    3'409 |     3'409 |       0 |     0 |
| OC       |    3'204 |     3'204 |       0 |     0 |
| FGA      |    9'193 |     9'193 |       0 |     0 |
| **Total**| **15'806** | **15'806** | **0** | **0** |

**Beweis**: Jede XML-URL aus `metadata.jsonl` wurde in den erwarteten Dateinamen
umgerechnet (gleiche Logik wie `1_download.py`) und gegen den Inhalt von
`data/xml/{cc,oc,fga}/` abgeglichen. Kein einziger Fehlschlag.

---

## F2: Integritäts-Check – BESTANDEN

- **Geprüfte Dateien**: 15'806
- **Gesamtgrösse**: 323.3 MB
- **Leere Dateien**: 0
- **Ergebnis**: Keine leere oder beschädigte Datei gefunden.

---

## F3: Frische-Check gegen SPARQL-Endpoint

Der SPARQL-Endpoint liefert aktuell andere Zahlen als beim Download-Zeitpunkt:

| Sammlung | SPARQL (aktuell) | Metadata (Download) | Neue   | Entfernte |
|----------|------------------|---------------------|--------|-----------|
| CC       |            5'854 |               3'409 |  2'447 |         2 |
| OC       |            3'205 |               3'204 |      2 |         1 |
| FGA      |            9'185 |               9'193 |      0 |         8 |
| **Total**|       **18'244** |          **15'806** |**2'449** |    **11** |

### Interpretation

- **CC (+2'447)**: Konsolidierungen werden laufend aktualisiert. Die SPARQL-Query holt
  jeweils die *neueste* Konsolidierung pro Gesetz. Wenn ein Gesetz seit dem Download
  eine neue Konsolidierung erhalten hat, erscheint eine neue URL. Die starke Zunahme
  (3'409 → 5'854) deutet darauf hin, dass viele Gesetze aktuellere Fassungen haben.
- **OC (+2/−1)**: Kaum Veränderung. 2 neue OC-Einträge (eli/oc/2026/*), 1 entfernt.
- **FGA (−8)**: 8 FGA-Einträge wurden vom Server entfernt (wahrscheinlich Korrekturen).

### Bewertung

Der Datensatz ist **vollständig relativ zum Download-Zeitpunkt**. Für eine
aktuelle Analyse müssten insbesondere die CC-Dateien neu heruntergeladen werden,
da ca. 2'450 Konsolidierungen veraltet sind.

---

## F4: Methodik der Verifikation

Drei unabhängige Prüfungen:

1. **Offline-Check** (`metadata.jsonl` ↔ `data/xml/`):
   - Lädt `metadata.jsonl` (15'806 Einträge)
   - Rekonstruiert erwartete Dateinamen aus `xml_url` (gleiche Logik wie Download-Script)
   - Vergleicht mit tatsächlich vorhandenen Dateien
   - Prüft auf fehlende UND überzählige Dateien

2. **Integritäts-Check**:
   - Prüft jede XML-Datei auf Dateigrösse > 0 Bytes
   - Berechnet die Gesamtgrösse des Datensatzes

3. **Online-Check** (`SPARQL-Endpoint` ↔ `metadata.jsonl`):
   - Führt die gleichen 3 SPARQL-Queries aus wie `1_download.py`
   - Vergleicht aktuelle URLs mit gespeicherter Metadata
   - Identifiziert neue und entfernte Einträge

---

## F5: Dateinamen-Konvention

Dateinamen werden aus der XML-URL abgeleitet:

```
URL:  https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/1964/727_730_739/19820201/de/xml/fedlex-data-admin-ch-...-xml-2.xml
                                                                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                                                                   path_parts[2:] → join mit "_"
Datei: eli_cc_1964_727_730_739_19820201_de_xml_fedlex-data-admin-ch-...-xml-2.xml
```

Ablage: `data/xml/{collection}/{dateiname}`

---

## Zusammenfassung

| Prüfung           | Ergebnis        |
|-------------------|-----------------|
| Offline-Check     | ✓ 15'806/15'806 |
| Integritäts-Check | ✓ 0 leere       |
| Frische-Check     | ⚠ 2'449 neue CC |

**Fazit**: Der Datensatz ist **vollständig und integer** relativ zum Download-Zeitpunkt.
Die CC-Sammlung ist am stärksten veraltet (Konsolidierungen ändern sich laufend).
