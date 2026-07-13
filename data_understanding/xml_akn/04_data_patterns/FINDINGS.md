# Phase 04: Data Patterns — FINDINGS

> Script: `_akn_deep_structure.py` (Stub → vollstaendig in Phase 06)
> Datenbasis: `data/xml/{cc,oc,fga}/*.xml` — 15'807 Dateien

---

## F1: 5 empirische Dokumentmuster

| Muster | Dateien | Anteil | Beschreibung |
|--------|---------|--------|-------------|
| LEVEL_BASED | 5'514 | 34.9% | Generische `<level>`-Hierarchie |
| NO_BODY | 5'376 | 34.0% | Metadaten-Stubs ohne Body |
| FLAT_ARTICLES | 3'712 | 23.5% | Artikel direkt in `<body>` |
| AMENDMENT | 544 | 3.4% | `<mod>`/`<quotedStructure>` |
| STRUCTURED | 435 | 2.8% | chapter > section > article |
| OTHER | 226 | 1.4% | Sonstige |

### Verteilung pro Sammlung

- **CC**: 74.0% FLAT_ARTICLES, 9.1% STRUCTURED, 11.5% NO_BODY
- **OC**: 68.3% LEVEL_BASED, 13.3% FLAT_ART, 10.0% NO_BODY
- **FGA**: 50.7% NO_BODY, 34.7% LEVEL_BASED, 8.3% FLAT_ART

**Cross-Tabulation body_type × pattern:**

| body_type | STRUCTURED | FLAT_ART | LEVEL | AMENDMENT | OTHER | NO_BODY |
|-----------|-----------|----------|-------|-----------|-------|---------|
| `<body>` | 434 | 3'712 | 5'512 | 544 | 226 | 0 |
| keiner | 0 | 0 | 0 | 0 | 0 | 5'378 |

## F2: Component-interne Muster

- **5'195 Component-Docs** (`<component>/<doc>`) — alle mit `<mainBody>` (nie `<body>`)
- Textlaenge: Median 2'212 Zeichen, Mean 8'279, Max 1'177'298
- 267 Components mit < 100 Zeichen (Leer-Stubs)
- Elemente pro Component: Median 136, Max 59'217

### Haeufigste mainBody-Patterns

| Pattern | Anzahl |
|---------|--------|
| `[p, level]` | 2'024 |
| `[level]` | 1'479 |
| `[table]` | 392 |
| `[p, p, p]` | 275 |

### Components pro Datei

- 1'774 Dateien mit 1 Component
- 437 mit 2 Components
- Max: 35 Components in einer Datei

## F3: Inline-Formatierung

- **14'142 `<inline>`-Elemente** total
- Primaer **Formatierungs-Overrides** (Word→AKN-Konvertierung):
  - `man-font-style-normal` (4'726) — Override von Kursivschrift
  - `man-font-weight-normal` (4'709) — Override von Fettschrift
  - `(missing)` (2'301) — kein `name`-Attribut
  - `man-color-*` (1'406) — 44 Farb-Hex-Codes
- Parent-Kontext: `<p>` (8'612), `<heading>` (2'781), `<num>` (692)
- **Fuer RAG semantisch irrelevant** — kann ignoriert werden

## F4: Temporale Muster (FRBRdate)

| Date-Name | Anzahl | Abdeckung | Bedeutung |
|-----------|--------|-----------|-----------|
| `jolux:dateDocument` | 21'001 | 100% | Erstellungsdatum |
| `jolux:publicationDate` | 15'189 | 72.3% | Publikationsdatum |
| `jolux:dateEntryInForce` | 11'094 | 52.8% | Inkrafttreten |
| `jolux:dateApplicability` | 5'812 | 27.7% | Anwendbarkeit (nur CC) |

- CC: 1852–2033 (170+ Jahre)
- OC: 1990–2028
- FGA: 2005–2204 (Zukunftsdaten = geplantes Inkrafttreten)

> Konsolidierte Details: `06_complete_analysis/FINDINGS.md` → F3, F4, F13.1, F13.5
> Rulebook: X4, X16, X18.1, X18.5, X19.4

---

## F5: Hollowing-Konzept (`_verify_hollowing.py`)

**Testobjekt:** Energiegesetz (SR 730.0), `eli/cc/2017/762`, Fassung 2026-04-01

### Ergebnis: Redundanz ohne Hollowing

| Metrik | Wert |
|--------|------|
| Artikel total | **105** |
| Text OHNE Hollowing (alle Artikel) | **117'647** Zeichen |
| Text MIT Hollowing (nur eigener Text) | **15'156** Zeichen |
| **Redundanz** | **102'491 Zeichen (87.1%)** |
| Artikel mit Kindern | 105 von 105 (100%) |

### Ergebnis: Auswirkung auf Chunking

| Element-Typ | Anzahl | Anteil |
|-------------|--------|--------|
| Elemente mit eId total | **779** |
| Blatt-Elemente (KEIN Hollowing noetig) | **655** | 84.1% |
| Eltern-Elemente (Hollowing noetig) | **124** | **15.9%** |

### Detailansicht (erste 10 Artikel)

| eId | Roh (Zeichen) | Hollowed (Zeichen) | Kinder | Redundanz |
|-----|----------:|----------:|-------:|----------:|
| art_1 | 482 | 101 | 4 | 79.0% |
| art_2 | 1'062 | 159 | 6 | 85.0% |
| art_2_a | 677 | 72 | 3 | 89.4% |
| art_3 | 552 | 101 | 4 | 81.7% |
| art_4 | 539 | 130 | 5 | 75.9% |
| art_5 | 727 | 101 | 4 | 86.1% |
| art_6 | 489 | 101 | 4 | 79.3% |
| art_7 | 912 | 130 | 5 | 85.7% |
| art_8 | 875 | 159 | 6 | 81.8% |
| art_8_a | 1'158 | 136 | 5 | 88.3% |

### Schlussfolgerungen

1. **Hollowing eliminiert 87.1% der Textredundanz bei Artikeln.** Ohne Hollowing enthaelt ein Artikel-Chunk den gesamten Text aller Absaetze — derselbe Text erscheint dann doppelt (einmal im Artikel-Chunk, einmal im Absatz-Chunk).

2. **15.9% aller eId-Elemente sind Eltern** und brauchen Hollowing fuer redundanzfreie Chunks. 84.1% sind Blatt-Elemente und koennen direkt als Chunks verwendet werden.

3. **Die Hollowing-Methode:** Kinder-Elemente werden durch Platzhalter (`<!-- CHILD: {eId} -->`) ersetzt. Das Eltern-Element behaelt nur seinen eigenen Lauftext (z.B. Artikel-Nummer, Ueberschrift), der Inhalt der Absaetze wird separiert.

4. **Fuer RAG essentiell:** Ohne Hollowing wuerde die Embedding-Suche denselben Textinhalt in mehreren Chunks mit unterschiedlicher Granularitaet finden, was die Retrieval-Qualitaet verwischt.

> Rulebook: X20.1
