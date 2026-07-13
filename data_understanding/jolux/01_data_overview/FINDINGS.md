# Phase 01: Data Overview – Findings

**Testobjekt:** Energiegesetz (SR 730.0), URI `eli/cc/2017/762`
**Datum:** 2026-04-04

---

## 1. Triples-Exploration (`_explore_triples.py`)

### Ergebnis

| Richtung | Praedikat | Anzahl | Beispiel |
|----------|-----------|--------|----------|
| Ausgehend | `jolux:dateDocument` | 1 | `2016-09-30` |
| Ausgehend | `jolux:historicalLegalId` | 1 | `730.0` |
| Ausgehend | `jolux:isRealizedBy` | 4 | DE, FR, IT, RM (4 Sprachen) |
| Ausgehend | `jolux:inForceStatus` | 1 | Vocabulary-Link |
| Ausgehend | `jolux:historicalTypeDocument` | 1 | Vocabulary-Link |
| Ausgehend | `jolux:classifiedByTaxonomyEntry` | 1 | Taxonomy 8495 |
| Ausgehend | `jolux:basicAct` | 1 | `eli/oc/2017/762` |
| Ausgehend | `jolux:dateEntryInForce` | 1 | `2018-01-01` |
| Ausgehend | `jolux:typeDocument` | 1 | Vocabulary-Link |
| Eingehend | `jolux:isMemberOf` | 13 | Consolidations (zeitliche Fassungen) |
| Eingehend | `jolux:foreseenImpactToLegalResource` | 8 | Vernehmlassungsprojekte |
| Eingehend | `jolux:publicationProcessForConsolidationAbstract` | 10 | Publikationsprozesse |
| Eingehend | `jolux:legalResourceSubdivisionIsPartOf` | 55 | Artikel + Kapitel |

### Schlussfolgerung

- Ein einzelnes CC-Gesetz hat **~90 direkte JOLux-Kanten** (12 ausgehend, ~86 eingehend).
- Die ausgehenden Kanten sind ueberschaubar: Identifikation (SR-Nr, Datum, Typ), FRBR-Links (4 Sprachen), Klassifikation (Taxonomie, Status).
- Die eingehenden Kanten dominieren: **13 Consolidations** = 13 verschiedene Zeitstaende seit Inkrafttreten 2018.
- **55 Subdivisions** sind als `legalResourceSubdivisionIsPartOf` erfasst – aber das EnG hat >75 Artikel. Die Differenz = ungeaenderte Artikel (nicht in JOLux).
- **8 Vernehmlassungs-Links** zeigen: das EnG ist legislativ aktiv (viele geplante Aenderungen).

---

## 2. Metadaten-Exploration (`_explore_metadata.py`)

### Ergebnis

```
SR-Nummer   : 730.0
Titel (DE)  : Energiegesetz vom 30. September 2016 (EnG)
Abkürzung   : Keine Abkürzung
```

### Schlussfolgerung

- SR-Nummer und Titel sind zuverlaessig abrufbar via Expression-Layer (`jolux:isRealizedBy` + Sprachfilter).
- **Abkuerzung ist leer** – obwohl "EnG" allgemein bekannt ist. `jolux:titleShort` ist nicht immer befuellt.
- Implikation: Die Abkuerzung muss ggf. aus dem AKN-XML-Titel extrahiert werden (Muster: "... (EnG)").

---

## 3. FRBR-Ketten-Traversierung (`_macro_context_rules.py`)

### Ergebnis

```
sr_number       : 730.0
title           : Energiegesetz vom 30. September 2016 (EnG)
basic_act       : eli/oc/2017/762
xml_download_url: .../eli/cc/2017/762/20260401/de/xml/...xml
is_stub         : False
```

### Schlussfolgerung

- Die FRBR-Kette (`ConsolidationAbstract → Consolidation → Expression → Manifestation → URL`) funktioniert zuverlaessig.
- Die **aktuellste Fassung** wird automatisch gewaehlt (`ORDER BY DESC(dateApplicability) LIMIT 1`), hier `20260401` (1. April 2026).
- Die `xml_download_url` zeigt direkt auf die herunterladbare AKN-XML-Datei.
- `is_stub = False` bestaetigt: Das Ergebnis ist vollstaendig (kein leerer Rueckgabewert).
- **Kritischer Pfad fuer RAG:** Diese Funktion ist die Bruecke von JOLux-Metadaten zum eigentlichen Gesetzestext.

---

## 4. Bundesblatt / Federal Gazette (`_explore_fga.py`)

### Ergebnis

**Dokumenttypen im Bundesblatt:**

| Genre | Anzahl | Anteil |
|-------|--------|--------|
| Andere | 93'680 | 95.2% |
| Aenderungserlass | 3'595 | 3.7% |
| Grunderlass | 3'223 | 3.3% |
| Mantelerlass | 855 | 0.9% |

**Volumen pro Jahr (2016-2026):** 3'274 – 6'228 Eintraege/Jahr, Trend sinkend seit 2019.

**Praedikate auf FGA-Eintraegen:** Identisch mit OC-Eintraegen (`jolux:Act`): `dateDocument`, `publicationDate`, `isPartOf` (Memorial), `legalResourceGenre`, `responsibilityOf`, `typeDocument`, `sequenceInTheYearOfPublication`.

### Schlussfolgerungen

1. **95% der FGA-Eintraege sind "Andere"** – Botschaften, Berichte, Bekanntmachungen. Die meisten sind keine Gesetzestexte im engeren Sinne.
2. **FGA-Eintraege verwenden dasselbe Schema wie OC** (beide `jolux:Act`), aber mit `legalResourceFamilyType = fga` statt `oc`.
3. **Fuer RAG begrenzt relevant:** FGA-Texte enthalten kontextuelle Informationen (Botschaften), aber nicht den geltenden Gesetzestext. Sie sind nuetzlich fuer "Warum wurde dieses Gesetz erlassen?"-Fragen.

---

## Gesamtfazit Phase 01

1. **JOLux-Metadaten sind zuverlaessig** fuer SR-Nummer, Titel, Datum, FRBR-Hierarchie.
2. **JOLux ist unvollstaendig** bei optionalen Feldern (z.B. `titleShort`) und bei Subdivisions (nur geaenderte Artikel).
3. **Die FRBR-Kette ist der zentrale Mechanismus** um vom abstrakten Gesetz zum konkreten XML zu gelangen.
4. **13 Zeitstaende** fuer ein einzelnes Gesetz zeigen die temporale Tiefe der Daten.
5. **55 von ~75+ Artikeln** sind als Subdivisions erfasst → ~27% der Artikel fehlen in JOLux.
6. **FGA ist volumenstark** (3'000-6'000/Jahr) aber zu 95% nicht-legislativ ("Andere").
