# 01 Data Overview

> Script: `_analyze_akn.py`

Ueberblick ueber die Fedlex-XML-Datenbasis (AKN 3.0).

## Datenbasis

| Sammlung | Dateien | Groesse |
|----------|---------|--------|
| CC (Classified Compilation) | 3'409 | 116.2 MB |
| OC (Official Compilation) | 3'204 | 79.2 MB |
| FGA (Federal Gazette) | 9'193 | 127.8 MB |
| Micro (EnG) | 1 | 0.2 MB |
| **Total** | **15'807** | **323.5 MB** |

## Findings

- **100%** aller Dateien: `<act name="publicLaw">` — kein anderer Dokumenttyp
- **0 Parse-Fehler** in der gesamten Datenbasis
- **100% Deutsch** (`FRBRlanguage/@language="de"`)
- Namespace: `http://docs.oasis-open.org/legaldocml/ns/akn/3.0` (ausschliesslich)
- Top-Level-Struktur pro Datei: `<akomaNtoso>/<act>/{meta, preface?, preamble?, body?, components?}`
- Hierarchie-Elemente pro Sammlung: `article` dominiert in CC, `level` in OC/FGA

> Details: rulebook X0, X1 + FINDINGS F1, F2 (06_complete_analysis)
