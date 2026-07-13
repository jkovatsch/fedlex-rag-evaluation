# Phase 02: Data Quality – Findings

**Testobjekte:** EnG (SR 730.0), ZGB (SR 210), OR (SR 220)
**Datum:** 2026-04-04

---

## 1. Ontologie-Audit (`_audit_jolux_coverage.py`)

### Ontologie-Umfang (Soll)

| Domaene | Praedikate | Klassen | Total |
|---------|-----------|---------|-------|
| CC-Kern | 20 (18 empirisch befuellt) | 5 | 25 |
| Aenderungen (Impacts) | 8 | 1 | 9 |
| Subdivisions | 3 | 1 | 4 |
| Zitationen | 3 | 1 | 4 |
| Vernehmlassungen | 8 | 6 | 14 |
| Entwuerfe | 7 | 1 | 8 |
| Amtliche Sammlung | 6 | 1 | 7 |
| Staatsvertraege | 10 | 3 | 13 |
| **Total** | **65** | **19** | **84** |

### Live-Sampling (Ist)

| Gesetz | Praedikate gefunden | Dokumentiert | Undokumentiert |
|--------|-------------------|-------------|----------------|
| EnG (SR 730.0) | 14 | 14 | 0 |
| ZGB (SR 210) | 14 | 14 | 0 |
| OR (SR 220) | 14 | 14 | 0 |

**Gefundene 14 Praedikate auf ConsolidationAbstract-Ebene:**
- `basicAct`, `classifiedByTaxonomyEntry`, `dateDocument`, `dateEntryInForce`
- `historicalLegalId`, `historicalTypeDocument`, `inForceStatus`
- `isRealizedBy`, `legalResourceGenre` ⚠️, `responsibilityOf` ⚠️, `typeDocument`
- `title`, `titleShort` (via Expression), `language` (via Expression)

> ⚠️ **Phase-06-Korrektur (verifiziert durch `_verify_empty_predicates.py`):**
> `legalResourceGenre` und `responsibilityOf` sind zwar im Schema vorhanden
> und werden von SPARQL zurueckgeliefert, sind aber bei **keinem einzigen
> CC-Dokument befuellt** — weder In-Kraft (0/28'022) noch ueber alle Status
> (0/69'350). Sie sind Schema-only-Praedikate ohne empirischen Inhalt auf
> ConsolidationAbstract-Ebene.
>
> **Aber:** Auf OC-Act-Ebene (`jolux:Act`) ist `legalResourceGenre` zu 99.6%
> und `responsibilityOf` zu 47.4% befuellt. Die Praedikate sind also nicht
> generell kaputt, sondern werden nur auf CC-Ebene nicht verwendet.

### Schlussfolgerungen

1. **Keine undokumentierten Praedikate gefunden.** Die frueheren Beobachtungen aus dem macro-graphRAG-Projekt (undokumentierte Praedikate) betrafen offenbar tiefere FRBR-Ebenen (Consolidation, Expression), nicht die ConsolidationAbstract-Ebene.

2. **Nur 14 von 65 Praedikaten** erscheinen auf der obersten Ebene (ConsolidationAbstract). Die restlichen 51 sind auf tieferen Ebenen verteilt:
   - Impact-Praedikate → auf `LegalResourceImpact`-Knoten
   - Subdivision-Praedikate → auf `LegalResourceSubdivision`-Knoten
   - Zitations-Praedikate → auf `Citation`-Knoten
   - OC/AS-Praedikate → auf `Act`-Knoten (via `basicAct`)
   - Vernehmlassungs-Praedikate → auf Consultation-Knoten
   - Draft-Praedikate → auf `Draft`-Knoten
   - Treaty-Praedikate → auf `TreatyProcess`-Knoten

3. **Konsistenz ueber alle 3 Gesetze:** Identische 14 Praedikate bei EnG, ZGB und OR. Das CC-Kern-Schema ist stabil.

4. **Die Ontologie ist thematisch breit** (8 Domaenen, 83 Eintraege), aber **pro Knotentyp schmal** (14 Praedikate direkt auf dem Hauptknoten).

---

## 2. Vocabularies / SKOS-Kataloge (`_explore_vocabularies.py`)

### Ergebnis

**46 SKOS-Vokabular-Kataloge** mit insgesamt **49'184 Eintraegen**.

**Top-10 Kataloge nach Groesse:**

| Katalog | Eintraege | Beschreibung |
|---------|-----------|-------------|
| `legal-taxonomy` | 12'227 | SR-Systematik (Rechtsgebiete) |
| `jurivoc` | 10'799 | Juristisches Vokabular (BGer) |
| `legal-subject-theme-it` | 8'788 | Themen IT |
| `legal-subject-theme-de` | 7'714 | Themen DE |
| `legal-subject-theme-fr` | 7'448 | Themen FR |
| `legal-institution` | 703 | Departemente/Aemter |
| `country` | 429 | Laender |
| `international-actor` | 290 | Internationale Organisationen |
| `language` | 126 | Sprachen |
| `resource-type` | 86 | Dokumenttypen |

**Enforcement-Status (6 Werte):**
- `0` = In Kraft | `1` = Nicht mehr in SR | `2` = Gegenstandslos | `3` = Nicht mehr in Kraft | `4` = Noch nicht in Kraft | `5` = Sistiert

**Subdivision-Typen (24 Werte):**
- `art` (Artikel), `chap` (Kapitel), `sec` (Abschnitt), `para` (Absatz), `tit` (Titel), `part` (Teil), `annex` (Anhang), `book` (Abteilung), `lvl` (Stufe), `preamb` (Ingress), `preface` (Vorspann), `maintext` (Textkoerper), `text` (Erlass), u.a.

**Resource-Types:** 86 verschiedene Dokumenttypen, z.B. `21` = Bundesgesetz, `29` = Verordnung BR, `23` = Botschaft BR, `31` = Internationaler Rechtstext bilateral.

### Schlussfolgerungen

1. **Die Vokabulare sind massiv:** 49'184 Eintraege in 46 Katalogen. Allein die `legal-taxonomy` hat 12'227 Eintraege (die gesamte SR-Systematik).
2. **Vocabulary-URIs sind opak:** `resource-type/21` sagt nichts ohne den SKOS-Katalog. Jede RAG-Pipeline die JOLux-Daten nutzt, braucht eine Vocabulary-Aufloesung.
3. **Subdivision-Typen sind reichhaltiger als erwartet:** 24 Typen vs. unsere bisherige Annahme von ~5. Es gibt `dfin` (Schlussbestimmungen), `dtrans` (Uebergangsbestimmungen), `scope` (Geltungsbereich) etc.
4. **Dreisprachige Themen-Kataloge** (DE/FR/IT) erlauben multilinguale Klassifikation.
5. **Fuer RAG kritisch:** `enforcement-status` (6 Werte) bestimmt ob ein Gesetz ueberhaupt noch gilt.

> **Phase-BS5-Nachtrag (`_verify_skos_vocabularies.py`, 2026-04):**
> 7 von 46 Katalogen empirisch gegen Live-Daten verifiziert:
> - `resource-type` (typeDocument): 23 Codes, Labels OK
> - `enforcement-status` (inForceStatus): 3 von 6 genutzt
> - `legal-taxonomy` (classifiedByTaxonomyEntry): Labels OK; 10'132 CAs OHNE Eintrag
> - `impact-of-a-legal-resource-type`: **28 Impact-Typen** (Aenderung 56.5%, Inkrafttreten 16.4%, Vollst.Aufhebung 8.7%)
> - `subdivision-type`: **18 Typen empirisch genutzt** (Erlass 91.5%, Artikel 5.4%, Anhang 0.5%)
> - `legal-institution` (responsibilityOf): Top: ESTV, SECO, BLW — Labels OK
> - `country` (treatyPartyCountry): Top: EU, Frankreich, Deutschland — Labels OK
>
> **informationSource re-verifiziert:** 190'454 geschaeftsstaende (63.9%), 80'206 mutation (26.9%),
> 27'527 legiconso (9.2%), **8'339 ohne Quelle** (2.7%). Total: 306'526 Impacts.

---

## 3. Datensemantik (`_explore_dates.py`)

### Ergebnis: dateEntryInForce vs. dateApplicability

| Kennzahl | Wert |
|----------|------|
| **Gesetze mit dateEntryInForce** | 69'186 |
| **Davon auch dateApplicability** | 3 (0.004%) |
| **EIF ≠ Applicability** | 1 von 3 |

**Ueberraschung:** `dateApplicability` wird praktisch nie benutzt! Nur 3 von 69'186 Gesetzen haben es ueberhaupt. Die dokumentierte Unterscheidung "in Kraft vs. anwendbar" ist theoretisch korrekt, aber in der Praxis irrelevant.

### Ergebnis: Ausserkraftsetzung

| Kennzahl | Stichprobe (100) |
|----------|------------------|
| **Nur dateNoLongerInForce** | 96 (96%) |
| **Beide vorhanden** | 4 (4%) |
| **Nur dateEndApplicability** | 0 |
| **Beide vorhanden UND verschieden** | 4 |

**Beispiel abweichender Ende-Daten:**
- SR 916.350.18: EndApp=1971-10-31, NoForce=1971-05-01 (NoForce 6 Monate VOR EndApp!)
- SR 432.41: EndApp=1997-12-31, NoForce=1998-01-01 (klassisch: letzter Gueltigkeitstag +1 Tag)

### Ergebnis: Aktuell in Kraft aber nicht anwendbar

Heute (2026-04-04): **0 Gesetze** in Kraft aber noch nicht anwendbar.

### Ergebnis: Impact-Daten

EnG hat **30 Impact-Daten** ueber 5 Stichtage: 2018-01-01, 2018-05-15, 2021-01-01, 2022-10-01, 2023+.

### Schlussfolgerungen Datensemantik

1. **dateApplicability ist ein Phantom-Praedikat:** 99.996% der Gesetze nutzen es nicht. Fuer RAG reicht `dateEntryInForce` als Gueltigkeitsdatum.
2. **dateNoLongerInForce ist das primaere Ende-Datum** (96% vs. 4%). `dateEndApplicability` kommt fast nie vor.
3. **In seltenen Faellen fallen die Ende-Daten auseinander** – NoForce kann sogar VOR EndApp liegen (SR 916.350.18). Eine korrekte "Gilt das Gesetz heute?"-Pruefung muss beide Felder beruecksichtigen.
4. **Fuer RAG-Praxis:** `FILTER(!BOUND(?dateNoLongerInForce) || ?dateNoLongerInForce > NOW())` ist die sichere Gueltigkeitspruefung.

---

## 4. Letzte 4 Praedikate (`_explore_last4_predicates.py`)

### 4.1 institutionInChargeOfTheEventLevel2

| Kennzahl | Wert |
|----------|------|
| **Verwendungen** | 6'245 |
| **Level1 (Vergleich)** | 6'279 |

Untergeordnete zustaendige Stelle bei Vernehmlassungen (z.B. "Staatssekretariat fuer internationale Finanzfragen" statt uebergeordnetes Departement). Fast 1:1 mit Level1. Genutzt auf ConsultationTask, LegislativeTask, PositionStatementPublication, Event.

### 4.2 legalResourceFamilyType

| Familie | Anzahl | Anteil |
|---------|--------|--------|
| **BBl (Bundesblatt)** | 211'539 | 50.0% |
| **AS (Amtliche Sammlung)** | 155'737 | 36.8% |
| **SR (Systematische Rechtssammlung)** | 55'962 | 13.2% |
| **Total** | 423'238 | 100% |

Zeigt, in welcher Sammlung ein Erlass publiziert wurde. Auf Act/Work/Consolidation-Ebene.

### 4.3 opinionHasDraftRelatedDocument

| Kennzahl | Wert |
|----------|------|
| **Verwendungen** | 11'645 |
| **opinionIsAboutDraftDocument (Vergleich)** | 3'143 |

Verknuepft Vernehmlassungsphasen/-stellungnahmen mit konkreten Dokumenten (`doc_2`, `doc_7`, etc.). 3.7× haeufiger als `opinionIsAboutDraftDocument`. Unterschied: "about" = Hauptentwurf, "hasDraftRelatedDocument" = alle zugehoerigen Dokumente (Berichte, Beilagen).

### 4.4 legalResourceWasPublishedByPublicationProcess

| Kennzahl | Wert |
|----------|------|
| **Verwendungen** | 23'032 |
| **EnG** | 0 (nicht auf CC-Ebene!) |

Verknuepft Act/Work mit dem Publikationsprozess (`pudo/YYYY/NNNN`). **Nur auf OC/FGA-Ebene, nicht auf CC.** Deshalb hat das EnG als CC-Eintrag keinen Publikationsprozess.

### Schlussfolgerungen Letzte 4 Praedikate

1. **Keines der 4 Praedikate ist RAG-kritisch.** Sie betreffen Vernehmlassungs-Details und Publikationsprozess-Metadaten.
2. **legalResourceFamilyType ist das nuetzlichste** der 4 – es erlaubt die Zuordnung eines Erlasses zu BBl/AS/SR ohne URI-Parsing.
3. **Level2-Institutionen** sind granular (Staatssekretariat statt Departement) – nützlich fuer "Wer war zustaendig?"-Fragen.
4. **Alle 65/65 JOLux-Praedikate sind damit empirisch getestet und dokumentiert.**

---

## Gesamtfazit Phase 02

1. **Die JOLux-Ontologie ist auf CC-Ebene konsistent** – alle 3 getesteten Gesetze zeigen dasselbe Praedikat-Set.
2. **Die Komplexitaet liegt in der Tiefe, nicht in der Breite** – die meisten Praedikate befinden sich auf verlinkten Knoten (Impacts, Citations, Subdivisions), nicht auf dem Gesetz selbst.
3. **Fuer RAG relevant:** Die 14 direkt verfuegbaren Praedikate liefern die Kernmetadaten (SR-Nr, Titel, Daten, Klassifikation). Tiefergehende Informationen (Aenderungshistorie, Zitationen) erfordern Folge-Queries auf verlinkte Knoten.
4. **49'184 Vocabulary-Eintraege** muessen aufloesbar sein – opake IDs wie `resource-type/21` sind ohne Lookup nutzlos.
5. **Datensemantik ist einfacher als dokumentiert:** `dateApplicability` und `dateEndApplicability` sind Phantom-Praedikate. In der Praxis genuegen `dateEntryInForce` und `dateNoLongerInForce`.
6. **Alle 65/65 JOLux-Praedikate empirisch getestet.** Die letzten 4 (institutionInChargeOfTheEventLevel2, legalResourceFamilyType, opinionHasDraftRelatedDocument, legalResourceWasPublishedByPublicationProcess) betreffen Vernehmlassungs-Details und Publikationsprozesse – nicht RAG-kritisch.
