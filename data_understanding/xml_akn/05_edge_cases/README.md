# 05 Edge Cases

> Scripts: `_check_subdiv.py`, `_edge_cases.py`

Analyse von Sonderfaellen und Randszenarien.

## Scripts

| Script | Zweck |
|--------|-------|
| `_edge_cases.py` | Identifikation: Dateien ohne body, nur levels, nur components — mit Beispielstrukturen |
| `_check_subdiv.py` | `<subdivision>`-Elemente: Vorkommen, Kinder, Baumstruktur |

## Findings

### Dokumente ohne Body (NO_BODY)
- **5'378 Dateien** (34.0%) haben weder `<body>` noch `<mainBody>`
- CC: 11.5%, OC: 10.0%, FGA: **50.7%**
- Enthalten nur `<meta>` (+ ggf. `<preface>`) — reine Metadaten-Stubs
- Kein Gesetzestext, kein Chunking moeglich

### Level-Only (ohne article)
- Dateien die `<level>` nutzen aber keine `<article>` haben
- Typisch fuer FGA-Berichte und OC-Aenderungserlasse
- Chunking-Einheit: `<level>` statt `<article>`

### Components-Only
- Dateien mit `<components>` aber ohne body-Hierarchie
- Component-Docs (`<doc>`) haben eigene `<mainBody>`-Struktur

### Subdivisions (B6)
- **659 `<subdivision>`-Elemente** total — nie verschachtelt
- Kinder: `<paragraph>` (999), `<heading>` (538)
- Typisch fuer Uebergangsbestimmungen
- Median-Textlaenge: 423 Zeichen

### Signatures (B7)
- **1'289 `<signature>` direkt in `<body>`** — XSD-Violation
- Enthalten Unterzeichner/Datum am Body-Ende
- Median 364 Zeichen

### Foreign-Inhalte (B4)
- **24 Dateien** mit `<foreign>` (SVG, MathML, SKOS/OOXML)
- MathML ohne eigenen Namespace (unter AKN-NS eingebettet)

> Details: rulebook X8, X18.4, X18.6, X18.7 + FINDINGS F8, F13.4, F13.6, F13.7
