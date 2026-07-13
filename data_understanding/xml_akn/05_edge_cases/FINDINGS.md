# Phase 05: Edge Cases — FINDINGS

> Scripts: `_edge_cases.py`, `_check_subdiv.py`
> Datenbasis: `data/xml/{cc,oc,fga}/*.xml` — 15'807 Dateien

---

## F1: Dokumente ohne Body (NO_BODY)

- **5'378 Dateien** (34.0%) haben weder `<body>` noch `<mainBody>` auf act-Ebene
- Verteilung: CC 11.5%, OC 10.0%, **FGA 50.7%**
- Enthalten nur `<meta>` (+ ggf. `<preface>`) — reine Metadaten-Stubs
- Kein Gesetzestext vorhanden → kein Chunking moeglich
- Fast alle (5'376) haben **keine** `<components>` — nur 2 Dateien sind Ausnahmen

### CC NO_BODY Identitaet (392 Dateien)

| Typ | Anteil |
|-----|--------|
| Andere | 62.2% |
| Staatsvertraege | 22.7% |
| Reglemente | 7.9% |
| Restliche | 7.2% |

- Meist vor 1960, oft FR/IT-Titel trotz DE-Markup

## F2: Level-Only (ohne article)

- **5'514 Dateien** nutzen nur `<level>` ohne `<article>`
- OC/FGA-dominiert (68.3% OC, 34.7% FGA)
- Chunking-Einheit: `<level>` statt `<article>`
- 770 Dateien ohne Artikel UND Level (nur `<body>` mit `<p>`)

## F3: Subdivisions

- **659 `<subdivision>`-Elemente** total
- Alle auf Tiefe 0 — **nie verschachtelt**
- Kinder: `<paragraph>` (999), `<heading>` (538)
- Textlaenge: Median 423, Max 30'651
- Typisch fuer **Uebergangsbestimmungen**
- Behandelbar wie `<article>` fuer Chunking

## F4: Signatures

- **1'289 `<signature>`-Elemente** — alle **direkt in `<body>`** (100%)
- XSD-Violation: `<signature>` ist ANheaderInline, nicht bodyType-Kind
- Textlaenge: Median 364, Max 15'168
- Stehen am Ende des `<body>` — enthalten Unterzeichner und Datum
- Fuer Chunking: als eigene Einheit oder mit letztem Artikel zusammenfassen

## F5: Foreign-Inhalte

- **24 Dateien** mit `<foreign>`-Elementen
- AKN-Namespace (falsch eingebettet): 460 Elemente — tatsaechlich **MathML** (`<mo>`, `<mi>`, `<mn>`, `<mrow>`) ohne eigenen Namespace (13 Dateien)
- SVG: 78 Elemente mit korrektem `http://www.w3.org/2000/svg` Namespace
- SKOS-Elemente fallen unter den AKN-Namespace (durch Fedlex-Konvertierung)

## F6: blockList-Verschachtelung

- Max Verschachtelungstiefe: **4 Ebenen**
- 2'492 Dateien mit verschachtelten blockLists (Tiefe > 1)
- Relevant fuer rekursive Chunking-Strategien

## F7: Groesste/Kleinste Dateien

- **Groesste Datei**: 2.3 MB (FGA 2025/515, Botschaft)
- **Kleinste Datei**: 2.8 KB (FGA Anhaenge)
- Spread: Faktor ~800x zwischen kleinster und groesster Datei

## F8: Multilinguale Artefakte

- 63 Dateien mit signifikantem FR/IT-Text im Body
- Verteilung: CC 32, OC 19, FGA 12
- Trotz `FRBRlanguage="de"` — bilinguale Vertraege, Kantonsvereinbarungen
- Soft-Hyphens: 3'131 Vorkommen (unsichtbar, relevant fuer Text-Matching)

> Konsolidierte Details: `06_complete_analysis/FINDINGS.md` → F8, F13.3, F13.4, F13.6, F13.7
> Rulebook: X8, X18.3, X18.4, X18.6, X18.7
