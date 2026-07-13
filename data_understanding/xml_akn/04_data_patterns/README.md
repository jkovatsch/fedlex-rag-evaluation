# 04 Data Patterns

> Script: `_akn_deep_structure.py` (Stub — vollstaendig in Phase 06 abgedeckt)

Muster-Identifikation und Tiefenstruktur-Analyse.

## Findings

### 5 empirische Dokumentmuster

| Muster | Dateien | Anteil | Beschreibung |
|--------|---------|--------|-------------|
| LEVEL_BASED | 5'514 | 34.9% | Generische `<level>`-Hierarchie |
| NO_BODY | 5'378 | 34.0% | Metadaten-Stubs ohne Body |
| FLAT_ART | 3'712 | 23.5% | Artikel direkt in `<body>` |
| AMENDMENT | 544 | 3.4% | `<mod>`/`<quotedStructure>` |
| STRUCTURED | 434 | 2.7% | chapter > section > article |
| OTHER | 226 | 1.4% | Sonstige |

### Component-interne Muster (B1)
- 5'195 Component-Docs mit `<mainBody>`
- Haeufigste Patterns: `[p,level]` (2'024), `[level]` (1'479), `[table]` (392)
- Components pro Datei: 1-35 (Median: 1)

### Inline-Formatierung (B5)
- 14'142 `<inline>` = Formatierungs-Overrides aus Word-Konvertierung
- `man-font-style-normal`, `man-font-weight-normal`, `man-color-*`
- Fuer RAG semantisch irrelevant

> Details: rulebook X4, X18.1, X18.5 + FINDINGS F4, F13.1, F13.5
>
> **Hinweis:** Alle Tiefenstruktur-Analysen wurden in `06_complete_analysis/` durchgefuehrt. Das Skript in diesem Ordner ist ein Stub-Verweis.
