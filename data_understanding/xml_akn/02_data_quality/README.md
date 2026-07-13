# 02 Data Quality

> Script: `_analyze_sizes.py`

Qualitaetsanalyse der XML-Daten (am Beispiel EnG, dann dataset-weit durch 06_complete_analysis).

## Findings

### Parse-Qualitaet
- **0 Parse-Fehler** ueber alle 15'807 Dateien
- 0 Unicode-Replacement-Zeichen (U+FFFD) — keine Encoding-Korruption

### Textlaengen (EnG Micro-Analyse)
- Paragraph: Median ~150 chars, bis > 500 chars
- Article: Median ~550 chars, Einzelne > 2'000 chars

### Datenqualitaet (dataset-weit, aus 06)
- 842 Dateien mit **duplizierten eIds** (5.3%) — identische IDs innerhalb einer Datei
- 3'131 Soft-Hyphens, 662'695 NBSP — unsichtbare Zeichen, relevant fuer Matching
- 63 Dateien mit FR/IT-Text trotz `FRBRlanguage="de"` (bilinguale Vertraege)
- 12'490 `<ref>` ohne `href` (15%) — XSD-Violation
- 77'190 `<authorialNote>` ohne `placement`-Attribut (100%) — XSD-Violation

### Ref-Aufloesung
- 15'264 unique ELI-URIs in `<ref>` — nur 20.1% im lokalen Dataset aufloesbar

> Details: rulebook X10, X17, X18.2, X18.3 + FINDINGS F10, F12, F13.2, F13.3
