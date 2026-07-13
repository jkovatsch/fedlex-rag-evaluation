# XML/AKN Data Understanding — Fedlex AKN 3.0

> CRISP-DM Phase: Data Understanding
> Datenbasis: **15'807 XML-Dateien** (CC: 3'409, OC: 3'204, FGA: 9'193, Micro: 1) = 323.5 MB
> Format: Akoma Ntoso 3.0 (OASIS Standard)
> Sprache: 100% Deutsch
> Parse-Fehler: 0

## Zentrale Ergebnisse

- **Rulebook**: `rulebook_xml_akn.md` — 20 Kapitel (X0–X19), vollstaendig empirisch verifiziert
- **FINDINGS**: `06_complete_analysis/FINDINGS.md` — F1–F14 (14 Finding-Bloecke)
- **Verification**: 32/32 Tests PASS (`06_complete_analysis/_verify_100pct.py`)

## Ordnerstruktur (CRISP-DM)

| Ordner | Inhalt | Scripts |
|--------|--------|---------|
| `01_data_overview/` | Datenbasis-Ueberblick, Dokumenttypen | `_analyze_akn.py` |
| `02_data_quality/` | Parse-Qualitaet, Textlaengen, Encoding | `_analyze_sizes.py` |
| `03_data_structure/` | Element-Inventar, Hierarchie, eId, Muster | `_akn_structure_analysis.py`, `_tree_akn.py`, `_tree_akn2.py` |
| `04_data_patterns/` | Dokumentmuster, Component-Tiefe, Inline | (konsolidiert in 06) |
| `05_edge_cases/` | No-Body, Subdivisions, Signatures, Foreign | `_check_subdiv.py`, `_edge_cases.py` |
| `06_complete_analysis/` | Gesamtanalyse, Gap-Closure, XSD, FRBR, Verification | 6 Scripts + FINDINGS |
| `07_completeness/` | Vollstaendigkeits-Nachweis: metadata ↔ disk ↔ SPARQL | `_verify_completeness.py` |
| `99_supplementary/` | Reorganisations-Hinweis | — |

## Key Facts

- 100% `<act name="publicLaw">` — kein anderer Dokumenttyp
- 5 Dokumentmuster: LEVEL (5'514, 34.9%), NO_BODY (5'376, 34.0%), FLAT_ART (3'712, 23.5%), AMENDMENT (544, 3.4%), STRUCTURED (435, 2.8%)
- 5'378 Body-lose Dateien (davon 5'376 Metadaten-Stubs, 2 mit Components; FGA: 50.7%)
- 5'195 Component-Docs mit `<mainBody>` (nie `<body>`)
- 82'937 `<ref>` — davon 70.2% ELI-URIs, nur 20.1% lokal aufloesbar
- 6 XSD-Violations dokumentiert (V1–V6)
- 0 Encoding-Fehler, 63 Dateien mit FR/IT-Text
- FRBR: 3/4 WEMI-Stufen (kein Item), 1:1:1 Work:Expr:Manif pro Block, Refs 99%+ Work-Level
