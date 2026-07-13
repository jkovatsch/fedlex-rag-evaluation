# Phase 06: Complete Analysis — FINDINGS

> Scripts: `_comprehensive_akn_analysis.py` + `_close_gaps.py`
> Datenbasis: **15'807 XML-Dateien** (3'409 CC + 3'204 OC + 9'193 FGA + 1 Micro)
> Parse-Fehler: **0**
> Gaps geschlossen: **4 CRITICAL + 7 IMPORTANT + 5 MINOR = 16 total**

---

## F1: Datenbasis und Grundzahlen

| Kennzahl | CC | OC | FGA | Micro | Total |
|----------|----|----|-----|-------|-------|
| Dateien | 3'409 | 3'204 | 9'193 | 1 | **15'807** |
| Grösse (MB) | 116.2 | 79.2 | 127.8 | 0.2 | **323.5** |
| Elemente | 2'346'569 | 1'789'121 | 1'602'498 | 3'826 | **5'742'014** |
| Textzeichen | 59'585'940 | 26'667'297 | 72'365'701 | 117'498 | **158'736'436** |
| eIds | 299'447 | 134'659 | 162'393 | 779 | **597'278** |
| Parse-Fehler | 0 | 0 | 0 | 0 | **0** |

## F2: Einheitlicher Dokumenttyp

- **100%** aller Dateien: `<act name="publicLaw">`
- Kein `<doc>`, `<bill>`, `<amendment>`, `<judgment>` als Root-Dokumenttyp
- `<doc>` existiert 5'195× — aber **ausschliesslich** innerhalb `<component>` (GAP C2: 0 ausserhalb)
- Kein Sonderfall-Handling noetig

## F3: Body-Typen und Dokumentmuster

### Body-Typ-Verteilung (KORRIGIERT durch GAP I1)

| Typ | CC | OC | FGA |
|-----|----|----|-----|
| `<body>` (einziger Body-Typ auf act-Ebene) | 88.5% | 90.0% | 49.3% |
| Kein Body (Metadaten-Stubs) | 11.5% | 10.0% | **50.7%** |

**KORREKTUR:** `<mainBody>` erscheint **NIEMALS** auf act-Ebene. Die urspruenglichen 35.7%/33.8%/4.3% Zahlen waren ein Messfehler: der Walker zaeehlte `<mainBody>` innerhalb `<component>/<doc>` faelschlich als act-level body.

**Cross-Tabulation body_type × pattern (GAP I1):**

| body_type | STRUCTURED | FLAT_ART | LEVEL | AMENDMENT | OTHER | NO_BODY |
|-----------|-----------|----------|-------|-----------|-------|---------| 
| `<body>` | 434 | 3'712 | 5'512 | 544 | 226 | 0 |
| keiner | 0 | 0 | 0 | 0 | 0 | 5'378 |

### 5 Dokumentmuster (empirisch klassifiziert)

| Muster | Total | CC | OC | FGA |
|--------|-------|----|----|-----|
| LEVEL_BASED | 5'514 (34.9%) | 135 (4.0%) | 2'189 (68.3%) | 3'190 (34.7%) |
| NO_BODY | 5'376 (34.0%) | 392 (11.5%) | 322 (10.0%) | 4'662 (50.7%) |
| FLAT_ARTICLES | 3'712 (23.5%) | 2'524 (74.0%) | 426 (13.3%) | 762 (8.3%) |
| AMENDMENT | 544 (3.4%) | 0 | 152 (4.7%) | 392 (4.3%) |
| STRUCTURED | 435 (2.8%) | 309 (9.1%) | 73 (2.3%) | 52 (0.6%) |
| OTHER | 226 (1.4%) | 49 (1.4%) | 42 (1.3%) | 135 (1.5%) |

**Erkenntnis:** Es gibt 5 Dokumentmuster. CC = primaer FLAT_ARTICLES. OC = primaer LEVEL_BASED. FGA = primaer NO_BODY.

## F4: Hierarchie-Elemente

| Element | CC | OC | FGA | Total |
|---------|----|----|-----|-------|
| paragraph | 107'220 | 35'667 | 27'327 | 170'565 |
| article | 51'329 | 9'971 | 8'709 | 70'114 |
| level | 8'977 | 11'389 | 23'821 | 44'188 |
| section | 3'323 | 1'755 | 719 | 5'803 |
| container | 2'405 | 1'991 | 605 | 5'002 |
| chapter | 1'950 | 599 | 411 | 2'975 |
| title | 693 | 75 | 89 | 857 |
| subdivision | 527 | 65 | 67 | 659 |
| part | 285 | 74 | 14 | 373 |
| book | 1 | 0 | 0 | 1 |

## F5: Artikel-Statistik (KORRIGIERT durch GAP I4)

| Sammlung | Dateien OHNE Artikel | Median Art/Datei | Max Art/Datei | Zeichen/Artikel (Median, tatsaechlich gemessen) |
|----------|---------------------|-----------------|--------------|------------------------|
| CC | 576 (16.9%) | 11 | 228 | **551** |
| OC | 2'705 (84.4%) | 0 | 157 | **600** |
| FGA | 8'379 (91.1%) | 0 | 296 | **598** |

**KORREKTUR:** Die Zeichen/Artikel-Mediane waren fehlerhaft (849/823/693). Die tatsaechliche Messung an 70'009 Artikeln ergibt Mediane von **551/600/598** Zeichen — deutlich weniger als zuvor berichtet.

**Artikel-Laengenverteilung (CC, 51'329 Artikel):**

| Bereich | Anzahl | Anteil |
|---------|--------|--------|
| <200 Zeichen | 6'198 | 12.1% |
| 200–500 | 17'224 | 33.6% |
| 500–1'000 | 14'868 | 29.0% |
| 1'000–2'000 | 9'300 | 18.1% |
| 2'000–5'000 | 3'483 | 6.8% |
| 5'000+ | 256 | 0.5% |

**Erkenntnis:** Mehrheit der OC/FGA-Dateien hat keine Artikel. Artikel-Chunking allein ist unzureichend.

## F6: Tabellen, Refs, Fussnoten

| Element | CC | OC | FGA | Total |
|---------|----|----|-----|-------|
| `<table>` | 2'515 (73.8%) | 2'911 (90.9%) | 4'761 (51.8%) | **21'836** |
| `<ref>` | 29'447 | 23'229 | 30'682 | **83'710** |
| `<authorialNote>` | 27'104 | 13'722 | 36'364 | **77'349** |
| `<mod>` | 31 (0.9%) | 916 (28.6%) | 694 (7.5%) | **12'481** |

## F7: Textlaengen (Chunking-Relevanz)

| Sammlung | Zeichen/Datei (Median) | Zeichen/Artikel (Median, korrigiert) |
|----------|----------------------|------------------------|
| CC | 9'681 | **551** |
| OC | 1'636 | **600** |
| FGA | 850 | **598** |

Artikel im Median: ~550 Zeichen ≈ ~140 Tokens → kompaktere Chunks als erwartet.

## F8: Edge Cases (KORRIGIERT durch Gap-Closure)

- **5'378 body-lose Dateien** (34%): Fast alle sind **Metadaten-Stubs** — nur 2 haben `<components>`, nicht 5'376!
- **392 CC-NO_BODY**: 22.7% Staatsvertraege, 7.9% Reglemente, meist vor 1960, oft FR/IT-Titel trotz DE-Markup
- **5'514 Level-only** (keine Artikel, nur `<level>`): OC/FGA-dominiert
- **770 Dateien** ohne Artikel UND Level (nur body mit `<p>`)
- **1'641 Amendment-Dateien** mit `<mod>/<quotedStructure>` — 1:1-Verhaeltnis 100% bestaetigt (12'481 mods)
- `<quotedStructure>` enthaelt zu **95.6% `<paragraph>`**, nicht `<article>` wie zuvor angenommen
- Groesste Datei: 2.3 MB (FGA 2025/515, Botschaft)
- Kleinste Datei: 2.8 KB (FGA Anhaenge)

## F9: Proprietaere Tags

81 nicht-AKN-Tags gefunden:
- 11 SVG-Tags (Grafiken in Dokumenten)
- 10 MathML-Tags (Formeln)
- ~18 eingebettete JOLux-Metadaten (isMemberOf, typeDocument, etc.)
- ~15 Fedlex-spezifische Tags (signature, placeholder, block)
- 5 Office/Word-Artefakte

Haeufigste: `placeholder` (6'524×), `block` (5'005×), `signature` (1'289×)

## F10: Tag-Inventar

147 unique Tags total. Top 10:
1. `<p>`: 1'481'735
2. `<td>`: 981'890
3. `<num>`: 478'503
4. `<item>`: 233'363
5. `<tr>`: 216'831
6. `<content>`: 186'697
7. `<FRBRauthor>`: 171'585
8. `<paragraph>`: 170'565
9. `<FRBRdate>`: 159'306
10. `<b>`: 155'792

---

## FAZIT

Die AKN-XML-Datenbasis ist **hervorragend strukturiert**: 0 Parse-Fehler, konsistente Tags,
einheitlicher Dokumenttyp. Die Haupterkenntnis fuer RAG ist die **5-Muster-Klassifikation**:
Nur 26.3% der Dateien (STRUCTURED + FLAT_ARTICLES) lassen sich direkt per Artikel chunken.
Die restlichen 73.7% brauchen Level-, Component- oder Amendment-basiertes Chunking.

**Wichtigste Korrekturen durch Gap-Closure:**

1. **`<mainBody>` existiert NICHT auf act-Ebene** — nur in `<component>/<doc>`
2. **Body-lose Dateien sind Metadaten-Stubs** — nicht inhaltsreiche Dokumente mit Components
3. **Artikel-Median ist 551 Zeichen** (nicht 850) — kompaktere Chunks als erwartet
4. **842 Dateien haben doppelte eIds** — eId-Eindeutigkeit ist nicht garantiert
5. **100% Deutsch** — monolinguales Dataset, keine FR/IT/RM-Versionen
6. **Ref-hrefs sind absolute URLs** (`fedlex.data.admin.ch/eli/...`), nicht relative `/eli/`-Pfade

---

## F11: Gap-Closure Detailergebnisse (aus `_close_gaps.py`)

### F11.1 Sprache (GAP C1)
- 100% Deutsch (15'806/15'806 Dateien)
- Keine andere Sprache im Dataset

### F11.2 `<doc>` Parent (GAP C2)
- 5'195 `<doc>`-Elemente, alle in `<component>`
- 0 ausserhalb

### F11.3 CC NO_BODY Identitaet (GAP C3)
- 392 Dateien: 62.2% andere, 22.7% Staatsvertraege, 7.9% Reglemente
- **0 haben `<components>`** — reine Metadaten-Stubs

### F11.4 Ref-Muster (GAP C4, VERIFIZIERT)
- 70.2% `https://fedlex.data.admin.ch/eli/...` (ELI-URIs)
- 15.0% leer (kein href)
- 7.6% `https://fedlex.data.admin.ch/...` (Vocabulary, SKOS-Kataloge)
- 6.5% externe HTTP-URLs
- 0.6% `https://www.fedlex.admin.ch/eli/...` (Frontend-ELI)
- Total ELI: 70.8% (data + www)

### F11.5 mod/quotedStructure (GAP I3)
- 12'481 mods, alle mit exakt 1 quotedStructure
- Root in quotedStructure: 95.6% paragraph, 0.4% subdivision

### F11.6 eId-Duplikate (GAP I5)
- 842 Dateien betroffen (~5.3%)
- 9'304 doppelte Eintraege total
- Typisch bei alten Dateien mit Anhang-Strukturen

### F11.7 AuthorialNote (GAP I6)
- 77'190 Notes total
- 71.3% mit `<ref>`, 28.7% ohne
- Median: 30 Zeichen, Max: 2'887
- placement="none" in 100% der Faelle

### F11.8 Temporale Verteilung (GAP I7)
- CC: 1852–2033 (170+ Jahre)
- OC: 1990–2028
- FGA: 2005–2204 (1 Ausreisser)
- FRBRdate-Typen: dateDocument (100%), publicationDate (78.5%), dateEntryInForce (41.5%)

### F11.9 Tabellen (GAP M4)
- 21'836 Tabellen
- Zeilen: Median=1, Max=5'308, 75.3% haben 1–5 Zeilen
- Spalten: Median=2, Max=36

### F11.10 blockList-Nesting (GAP M3)
- Max Tiefe: 4
- 2'492 Dateien mit verschachtelten blockLists (Tiefe>1)

### F11.11 container/proprietary (GAP M5, M6)
- container: 98.2% in preface
- placeholder: 96.5% in num
- block: 99.98% in container

---

## F12: XSD-Abgleich (akomantoso30.xsd vs Empirie)

> Quelle: `_xsd_vs_empirisch.py` — alle 15'806 Dateien gegen AKN 3.0 XSD.

### F12.1 Schema-Violations
- **V1**: 12'490 `<ref>` ohne `href` (15%) — XSD sagt required
- **V2**: 77'190 `authorialNote` ohne `placement` (100%) — XSD erlaubt nur `{side,left,right,bottom,inline}`
- **V3**: 98 ungueltige `@status`-Werte (`annex`=92, `signature`=6)
- **V4**: 10'917 Nicht-AKN-Elemente (74 Typen: SVG, MathML, SKOS, OOXML, `<h1>`)
- **V5**: 27 `td/th` mit direktem Text (XSD: nur Bloecke)
- **V6 (implizit)**: 4'178 Body-Kinder nicht XSD-konform (`<p>`, `<signature>`, `<table>`, `<blockList>` direkt in `<body>`)

### F12.2 Nutzungsprofil
- **Dokumenttypen**: 1/12 genutzt (nur `act`; `doc` nur in `<component>`)
- **Hierarchie**: 11/28 ANhier-Elemente genutzt
- **Meta**: 2/11 Sektionen genutzt (`identification`, `references`)
- **0 conclusions, 0 coverPage, 0 attachments** — alles via components
- **Inline**: 5/20 ANinline, 2/16 ANtitleInline, 6/8 HTMLinline genutzt
- **Block**: 1/4 ANblock (`blockList`), 2/4 HTMLblock (`p`, `table`), kein `ul/ol`

### F12.3 FRBRExpression-Multiplizitaet
- 82.9% der Dateien haben 1 FRBRExpression
- 17.1% haben 2+ (bis 36) — konsolidierte Fassungen mit Versionshistorie
- Darum 21'001 meta/identification-Bloecke bei 15'806 Dateien

### F12.4 Erweiterungen in `<foreign>`
- SVG (78), MathML (~2'312 in 13 Dateien), SKOS (~1'818 in 18 Dateien), OOXML (468 in 15 Dateien)
- `<h1>` (180 in 54 Dateien) direkt in `<mainBody>` (doc-Ebene)

### F12.5 Korrektur: placement
- **Bisherige Behauptung**: `placement="none"` (100%)
- **Tatsaechlich**: `placement` Attribut ist **absent** (Python: `None`). Nicht der String `"none"`.
- `"none"` ist auch nicht im XSD-Enum. Fedlex setzt das Attribut schlicht nicht.

---

## F13: Blinde Flecken — Restanalyse

> Quelle: `_blind_spots.py` — alle 15'806 Dateien, 7 Teilanalysen.

### F13.1 Component-interne Tiefenstruktur (B1)

- **5'195 Component-Docs** — alle mit `<mainBody>` (nie `<body>`)
- Textlaenge: Median 2'212 Zeichen, Mean 8'279, Max 1'177'298
- 267 Components mit < 100 Zeichen (Leer-Stubs), 776 mit > 10'000
- Elemente pro Component: Median 136, Max 59'217
- Hierarchie: `<level>` (15'410) dominiert, gefolgt von `<paragraph>` (11'077), `<article>` (3'139)
- Haeufigste mainBody-Patterns: `[p,level]` (2'024), `[level]` (1'479), `[table]` (392), `[p,p,p]` (275)
- Components pro Datei: 1'774 Dateien mit 1, 437 mit 2, bis zu 35 Components in einer Datei

### F13.2 Ref-Zielaufloesung (B2)

- **15'264 unique ELI-URIs** in `<ref href="...">`
  - CC-Ziele: 2'732 | OC-Ziele: 9'253 | FGA-Ziele: 2'917
- **Aufloesbar im Dataset: 3'061 (20.1%)**
- **Nicht aufloesbar: 12'203 (79.9%)** — Ziele existieren nicht als XML im heruntergeladenen Corpus
- FRBRuri-Werte im Dataset: 45'852
- **Implikation**: 4 von 5 Cross-References zeigen auf Dokumente ausserhalb des DE-XML-Corpus (andere Sprachen, historische Fassungen, nicht heruntergeladene Erlasse)

### F13.3 Text-Qualitaet / Encoding (B3)

- **0 Unicode-Replacement-Zeichen** (U+FFFD) — keine Encoding-Korruption
- Haeufigste Non-ASCII: `ü` (717'679), `NBSP` (662'695), `ä` (648'814), `ö` (268'016)
- 3'131 Soft-Hyphens (`\xad`) — unsichtbar, relevant fuer Text-Matching
- **63 Dateien mit signifikantem FR/IT-Text** im Body (CC: 32, OC: 19, FGA: 12)
- Trotz `FRBRlanguage="de"` enthalten diese Dateien fremdsprachige Textabschnitte (z.B. bilinguale Vertraege)

### F13.4 Foreign-Inhalte Detail (B4)

- **24 Dateien** mit `<foreign>`-Elementen
- AKN-Namespace (falsch eingebettet): 460 Elemente — tatsaechlich **MathML** (`<mo>`, `<mi>`, `<mn>`, `<mrow>`) ohne eigenen Namespace (13 Dateien)
- SVG: 78 Elemente mit korrektem `http://www.w3.org/2000/svg` Namespace
- **Kein SKOS-Namespace separat** sichtbar — SKOS-Elemente fallen unter den AKN-Namespace (durch Fedlex-Konvertierung)

### F13.5 Inline-Profil (B5)

- **14'142 `<inline>`-Elemente** total
- Top-Kategorien:
  - `man-font-style-normal` (4'726) — Override von Kursivschrift
  - `man-font-weight-normal` (4'709) — Override von Fettschrift
  - `(missing)` (2'301) — kein `name`-Attribut
  - `man-color-*` (1'406) — 44 verschiedene Farb-Hex-Codes
- Parent-Kontext: `<p>` (8'612), `<heading>` (2'781), `<num>` (692)
- **Implikation**: `<inline>` dient primaer als **Formatierungs-Override** (Word→AKN-Konvertierung), nicht als semantisches Element. Fuer RAG irrelevant — kann ignoriert werden.

### F13.6 Subdivision-Analyse (B6)

- **659 `<subdivision>`-Elemente** total
- Alle auf Tiefe 0 (nie verschachtelt)
- Kinder: `<paragraph>` (999), `<heading>` (538)
- Textlaenge: Median 423, Max 30'651
- **Implikation**: `<subdivision>` ist eine flache Gliederung (typisch fuer Uebergangsbestimmungen), behandelbar wie `<article>`

### F13.7 Signature-Kontext (B7)

- **1'289 `<signature>`-Elemente** — alle direkt in `<body>` (100%)
- Textlaenge: Median 364, Max 15'168
- **Kein anderer Parent** als `<body>` — XSD-Violation (signature ist ANheaderInline, nicht bodyType-Kind)
- **Implikation**: Signatures stehen am Ende des `<body>` und enthalten Unterzeichner/Datum. Fuer Chunking als eigene Einheit oder mit letztem Artikel zusammenfassen.

---

## F14: FRBR-Modell — Ontologie vs Empirie

> Quelle: `frbrer.xml` (IFLA FRBR-ER OWL-Ontologie) + `_frbr_cross_ref.py` — alle 15'806 Dateien.

### F14.1 FRBR-Implementierung in Fedlex

- IFLA definiert **10 Klassen** (Work, Expression, Manifestation, Item, Person, Corporate Body, Concept, Object, Event, Place) und **206 Properties**
- Fedlex nutzt **3 von 4 WEMI-Stufen**: Work → Expression → Manifestation
- **FRBRItem wird nie verwendet** — die XML-Datei selbst ist das Item
- Jeder `<identification>`-Block enthaelt exakt **1:1:1** (Work:Expression:Manifestation)
- **21'001 Identification-Bloecke** in 15'806 Dateien (Differenz = Component-Docs)
- **15'284 unique URIs** pro Ebene

### F14.2 ELI-URI-Struktur (FRBR-konform)

| FRBR-Ebene | URI-Muster | Beispiel |
|-------------|-----------|----------|
| Work | `/eli/{coll}/{year}/{nr}` | `/eli/cc/1998/246` |
| Expression | `{Work}/de` | `/eli/cc/1998/246/de` |
| Manifestation | `{Work}/de/xml` | `/eli/cc/1998/246/de/xml` |

- Work-URIs nach Sammlung: FGA 9'856 (64.5%), CC 5'812 (38.0%), OC 5'333 (34.9%)
- Expression = Work + Sprache; Manifestation = Work + Sprache + Format
- Die URI-Hierarchie bildet die FRBR-Relationen `isRealizedThrough` und `isEmbodiedIn` implizit ab

### F14.3 Korrektur F12.3 — FRBRExpression-Multiplizitaet erklaert

- F12.3 berichtete: "17.1% haben 2+ FRBRExpressions"
- **Klarstellung**: Pro `<identification>`-Block gibt es **immer exakt 1** FRBRExpression. Die 17.1% haben mehrere `<identification>`-Bloecke (= Component-Docs mit eigener FRBR-Identitaet)
- 0 Dateien mit >1 FRBRExpression innerhalb eines einzelnen identification-Blocks

### F14.4 Ref-Ziele sind 100% Work-Level

- **58'495 von 58'511** ELI-Referenzen (100.0%) zeigen auf Work-Level URIs
- Nur **16 Refs** (0.03%) zeigen auf Expression-Level (`/de`)
- **0 Refs** auf Manifestation-Level
- **FRBR-konform**: Verweise zeigen auf das abstrakte Gesetz, nicht auf eine Sprachfassung oder ein Format
- Die 79.9% nicht-aufloesbare Refs (F13.2) erklaeren sich dadurch, dass Work-URIs auf den gesamten Bestand zeigen, das Dataset aber nur einen Ausschnitt enthaelt

### F14.5 FRBR Sub-Elemente

15 verschiedene FRBR-Sub-Elemente im Einsatz:

| Element | Anzahl | Bemerkung |
|---------|--------|-----------|
| FRBRauthor | 171'573 | Gespiegelt auf Work + Expression |
| FRBRdate | 159'288 | Gespiegelt auf Work + Expression |
| FRBRthis | 63'003 | URI der eigenen Ebene |
| FRBRuri | 63'003 | Identisch mit FRBRthis |
| FRBRname | 53'253 | Titel/Kurzbezeichnung |
| FRBRnumber | 41'492 | Erlassnummer |
| FRBRcountry | 21'001 | 100% CH |
| FRBRauthoritative | 21'001 | Immer `true` |
| FRBRlanguage | 21'001 | Immer `de` (im DE-Corpus) |
| FRBRformat | 21'001 | Immer `xml` |

### F14.6 Temporale Erkenntnisse

- **jolux:dateDocument** in 100% der Bloecke (21'001) — einziger Date-Name mit voller Abdeckung
- **jolux:dateApplicability** nur in CC (5'812) — Datum der konsolidierten Fassung
- Expression-Datumsspanne: **1852–2204** (Zukunftsdaten = geplantes Inkrafttreten)
- Konzentration auf 2022-2025 (>60%) — spiegelt den aktuellen Rechtsstand

### F14.7 Component-FRBR

- Alle **5'195 Component-Docs** haben eigene vollstaendige `<identification>`
- Kein einziger Component ohne FRBR-Metadaten
- Components sind **eigenstaendige FRBR-Works** (eigene Work-URI)
- Dies modelliert Anhaenge/Anhangverordnungen als separate Werke (FRBR: `hasPartWork`)

### F14.8 Dominanter Autor

- **#ch.bk** (Bundeskanzlei): 42'866 Eintraege (>80%)
- Weitere: #ch.estv (4'159), #ch.seco (989), #ch.dv (660), #ch.blv (647)
- Autoren sind per `<FRBRauthor href="#ch.xxx">` referenziert und verweisen auf `<TLCOrganization>` in `<references>`
- FRBR-maessig sind dies **Corporate Bodies**, nicht Personen
