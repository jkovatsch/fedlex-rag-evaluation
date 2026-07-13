# Phase 02: Data Quality — FINDINGS

> Script: `_analyze_sizes.py`
> Datenbasis: `data/xml/{cc,oc,fga}/*.xml` — 15'807 Dateien

---

## F1: Parse-Qualitaet

- **0 Parse-Fehler** ueber alle 15'807 Dateien (xml.etree.ElementTree)
- Jede Datei ist wohlgeformtes XML
- Namespace konsistent: `http://docs.oasis-open.org/legaldocml/ns/akn/3.0`

## F2: Encoding

- **0 Unicode-Replacement-Zeichen** (U+FFFD) — keine Encoding-Korruption
- Haeufigste Non-ASCII-Zeichen:
  - `ue` (717'679), `NBSP` (662'695), `ae` (648'814), `oe` (268'016)
  - 3'131 Soft-Hyphens (`\xad`) — unsichtbar, relevant fuer Text-Matching
- 63 Dateien mit FR/IT-Text trotz `FRBRlanguage="de"` (bilinguale Vertraege)

## F3: Textlaengen

### Datei-Ebene

| Sammlung | Median (Zeichen/Datei) | Max |
|----------|----------------------|-----|
| CC | 9'681 | 2.3 MB |
| OC | 1'636 | — |
| FGA | 850 | — |

### Artikel-Ebene (korrigiert durch Gap-Closure)

| Sammlung | Median (Zeichen/Artikel) | Max |
|----------|------------------------|-----|
| CC | **551** | >10'000 |
| OC | **600** | — |
| FGA | **598** | — |

Artikel-Laengenverteilung (CC, 51'329 Artikel):

| Bereich | Anteil |
|---------|--------|
| < 200 Zeichen | 12.1% |
| 200–500 | 33.6% |
| 500–1'000 | 29.0% |
| 1'000–2'000 | 18.1% |
| 2'000–5'000 | 6.8% |
| 5'000+ | 0.5% |

**Erkenntnis:** Artikel-Median ~550 Zeichen ≈ ~140 Tokens → kompakte Chunks.

## F4: eId-Duplikate

- **842 Dateien** (5.3%) mit duplizierten eIds innerhalb derselben Datei
- 9'304 doppelte Eintraege total
- Typisch bei alten Dateien mit Anhang-Strukturen
- eId-Eindeutigkeit ist **nicht garantiert**

## F5: XSD-Violations

| Violation | Anzahl | Beschreibung |
|-----------|--------|-------------|
| V1 | 12'490 | `<ref>` ohne `href` (XSD: required) |
| V2 | 77'190 | `<authorialNote>` ohne `placement` (XSD: required enum) |
| V3 | 98 | Ungueltige `@status`-Werte (`annex`=92, `signature`=6) |
| V4 | 10'917 | Nicht-AKN-Elemente (SVG, MathML, SKOS, OOXML, `<h1>`) |
| V5 | 27 | `<td>`/`<th>` mit direktem Text (XSD: nur Bloecke) |
| V6 | 4'178 | Body-Kinder nicht XSD-konform (`<p>`, `<signature>`, `<table>` direkt in `<body>`) |

## F6: Ref-Aufloesung

- **15'264 unique ELI-URIs** in `<ref href="...">`
- Aufloesbar im Dataset: **3'061 (20.1%)**
- Nicht aufloesbar: **12'203 (79.9%)** — Ziele existieren nicht im heruntergeladenen Corpus
- Ursache: Dataset enthaelt nur eine Fassung pro Gesetz (aktuellste DE-XML), Refs zeigen auf den gesamten Bestand

> Konsolidierte Details: `06_complete_analysis/FINDINGS.md` → F10, F12, F13.2, F13.3
> Rulebook: X10, X15, X17, X18.2, X18.3
