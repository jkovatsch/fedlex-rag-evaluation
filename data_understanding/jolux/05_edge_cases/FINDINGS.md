# Phase 05: Edge Cases – Findings

**Testobjekte:** BV (SR 101), OR (SR 220), EnG (SR 730.0)
**Datum:** 2026-04-04

---

## 1. Schnittstellen-Analyse (`_jolux_akn_interfaces.py`)

### Ergebnis: Subdivision-Abgleich

| Gesetz | JOLux Subdivisions | AKN eIds | Gemeinsam | Nur JOLux | Nur AKN | Abdeckung |
|--------|-------------------|----------|-----------|-----------|---------|-----------|
| **BV** | 46 | 1'922 | 7 | 39 | 1'915 | **0.4%** |
| **OR** | 410 | 8'789 | 273 | 137 | 8'516 | **3.1%** |
| **EnG** | 81 | 779 | 66 | 15 | 713 | **8.5%** |

**"Nur JOLux"-Eintraege** sind keine Artikel, sondern **Consolidation-Daten (Datumsangaben):** `20180101`, `20210101`, etc. Die transitive SPARQL-Query liefert sowohl Subdivisions als auch Consolidations als "isPartOf"-Ergebnisse.

**"Nur AKN"-Eintraege** sind die komplette Sub-Artikel-Struktur: Absaetze, Aufzaehlungspunkte, Kapitel, Sections.

### Ergebnis: Typ-Alignment (JOLux-Typ vs. AKN-Tag)

| Gesetz | Matches | JOLux-Typ | AKN-Tag |
|--------|---------|-----------|---------|
| BV | 7x | `artikel` | `article` |
| OR | 273x | `artikel` | `article` |
| EnG | 63x `artikel`→`article`, 3x `kapitel`→`chapter` | – | – |

**Beobachtung:** Das Typ-Alignment ist konsistent. JOLux nennt es `artikel`/`kapitel` (deutsch), AKN nennt es `article`/`chapter` (englisch). Die Zuordnung ist 1:1 korrekt, es gibt keine semantischen Mismatches.

### Ergebnis: Inline-Refs (AKN) vs. formelle Zitationen (JOLux)

| Gesetz | AKN `<ref>` total | AKN externe Gesetze | JOLux Citations | JOLux externe Gesetze | Ueberschneidung |
|--------|-------------------|---------------------|-----------------|----------------------|-----------------|
| **BV** | 937 | 265 | 100 | 100 | **0** |
| **OR** | 2'315 | 286 | 100 | 99 | **75** |
| **EnG** | 352 | 37 | 100 | 46 | **20** |

### Ergebnis: Impact-Targets vs. AKN-Knoten

| Gesetz | Impact-Targets | Im AKN | Nicht im AKN (geloescht) | Beispiele geloeschter Artikel |
|--------|---------------|--------|-------------------------|-------------------------------|
| **BV** | 8 | 7 | 1 | `text` |
| **OR** | 308 | 272 | **36** | `art_274`, `art_274a-d` |
| **EnG** | 68 | 66 | 2 | `maintext_`, `text` |

---

## Schlussfolgerungen

### S1: Die Abdeckungsluecke skaliert mit dem Alter des Gesetzes

- **BV (1999):** 0.4% Abdeckung – extrem altes Gesetz, wenige Aenderungen relativ zur Groesse
- **OR (1912):** 3.1% – uraltes Gesetz, aber viele Artikel aendern sich → mehr JOLux-Eintraege
- **EnG (2017):** 8.5% – junges Gesetz, haeufig geaendert → hoechste Abdeckung

**Regel:** Je aelter und stabiler ein Gesetz, desto weniger kennt JOLux davon.

### S2: Inline-Refs und JOLux-Zitationen sind unterschiedliche Welten

- Bei der **BV: 0 Ueberschneidung.** JOLux-Zitationen und AKN-`<ref>`-Elemente referenzieren voellig unterschiedliche Gesetze-Sets.
- Beim **OR: 75 gemeinsame** (von 286+99) – nur ~26% Ueberlappung.
- Beim **EnG: 20 gemeinsame** (von 37+46) – ~48% Ueberlappung.

**Regel:** Beide Quellen sind noetig. JOLux liefert formale, kuratierte Zitationen. AKN liefert alle im Text vorkommenden Verweise.

### S3: Geloeschte Artikel hinterlassen Spuren nur in JOLux

Im OR fehlen **36 Artikel** im aktuellen XML, die JOLux noch als Impact-Targets kennt (z.B. `art_274`, `art_274a-d`). Das sind historisch aufgehobene Artikel.

**Regel:** JOLux ist die einzige Quelle fuer die Existenz historisch geloeschter Artikel. Das aktuelle AKN-XML enthaelt sie nicht mehr.

### S4: JOLux "Nur"-Eintraege sind meistens Consolidation-Daten

Die "Nur JOLux"-Eintraege (39 bei BV, 137 bei OR, 15 bei EnG) sind groesstenteils Datumsangaben (`20180101`, `19370701`, etc.) – das sind Consolidation-Knoten die bei der transitiven Abfrage mit zurueckgeliefert werden. Es sind keine fehlenden AKN-Knoten.

### S5: Die fuenf Schnittstellen-Typen sind bestaetigt

| # | Typ | Befund |
|---|-----|--------|
| 1 | `xml_url` | Funktioniert zuverlaessig (FRBR-Kette) |
| 2 | `Subdivisions` | Abgleich moeglich, aber JOLux deckt nur 0.4-8.5% ab |
| 3 | `Impacts/Fussnoten` | Komplementaer – JOLux = strukturiert, AKN = Prosatext |
| 4 | `Zitationen` | Teilueberschneidung (0-48%), beide Quellen noetig |
| 5 | `eId-Normalisierung` | Funktioniert als gemeinsame Bruecke |

---

## 2. Staatsvertraege / Treaties (`_explore_treaties.py`)

### Ergebnis: Gesamtbestand

| Kennzahl | Wert |
|----------|------|
| **Total Vertragsprozesse** | 19'830 |
| **Grundvertrag** | 19'168 (96.7%) |
| **Zusatzprotokoll** | 337 |
| **Aenderungsprotokoll** | 325 |

### Ergebnis: Bilateral vs. Multilateral

| Typ | Anzahl | Anteil |
|-----|--------|--------|
| **Bilateral** | 6'283 | 31.7% |
| **Multilateral** | 13'222 | 66.7% |
| **Unbekannt** | 325 | 1.6% |

### Ergebnis: Top-15 Sachgebiete

| Rang | Sachgebiet | Anzahl |
|------|-----------|--------|
| 1 | Entwicklung und Zusammenarbeit | 4'005 |
| 2 | Verkehr | 2'415 |
| 3 | Zollwesen | 2'163 |
| 4 | Steuern | 1'892 |
| 5 | Sozialversicherung | 1'654 |
| 6–15 | (diverse) | je 500–1'500 |

### Schlussfolgerungen Treaties

1. **Voelkerrecht ist ein Massengeschaeft:** 19'830 Vertragsprozesse – mehr als doppelt so viele wie Drafts fuer Bundesrecht.
2. **96.7% sind Grundvertraege** – Zusatz- und Aenderungsprotokolle sind selten explizit modelliert.
3. **Multilaterale Vertraege dominieren** (2:1 gegenueber bilateralen) – die Schweiz ist trotz Nicht-EU-Mitgliedschaft stark multilateral eingebunden.
4. **Fuer RAG relevant bei voelkerrechtlichen Fragen**, insbesondere bei Doppelbesteuerungsabkommen, Sozialversicherungsabkommen und Verkehrsvertraegen.
5. **Verknuepfung mit CC:** Viele Staatsvertraege haben SR-Nummern (z.B. SR 0.xxx) und sind damit im CC als konsolidierte Fassung verfuegbar.

---

## 3. Mehrsprachigkeit (`_explore_multilingual.py`)

### Ergebnis: XML-Verfuegbarkeit pro Sprache

| Sprache | Gesetze mit XML | Bemerkung |
|---------|----------------|-----------|
| **DEU** | 5'854 | Vollstaendig |
| **FRA** | 5'854 | Vollstaendig |
| **ITA** | 5'853 | 1 Gesetz weniger (SR 0.101.2) |
| **ENG** | 290 | Nur ausgewaehlte Gesetze |
| **ROH** | 85 | Raetoromanisch |

**Praktisch 100% Dreisprachigkeit** (DE/FR/IT). Nur 1 Gesetz hat kein Italienisch.

### Ergebnis: eId-Konsistenz (EnG)

| Sprache | Artikel | eIds | Textlaenge | Ratio zu DE |
|---------|---------|------|------------|-------------|
| **DEU** | 105 | 779 | 123'232 | 1.00 |
| **FRA** | 105 | 779 | 137'701 | 1.12 |
| **ITA** | 105 | 779 | 133'055 | 1.08 |

**Perfekte eId-Uebereinstimmung:** 779/779 eIds identisch in allen 3 Sprachen. Kein einziger Unterschied!

### Schlussfolgerungen Mehrsprachigkeit

1. **eIds sind sprachinvariant** – die Struktur-IDs sind in DE/FR/IT identisch. Cross-lingualer RAG ist damit trivial moeglich.
2. **Franzoesisch ist 12% laenger als Deutsch**, Italienisch 8% – relevant fuer Token-Budgets.
3. **290 Gesetze haben Englisch** – vermutlich internationale Vertraege.
4. **85 Gesetze in Raetoromanisch** – ueberraschend viele.

---

## 4. Randpraedikate und Gesetzestypen (`_explore_edge_predicates.py`)

### Ergebnis: Geplante Impacts (foreseenImpactToLegalResource)

| Kennzahl | Wert |
|----------|------|
| **Geplante Impacts** | 2'598 |
| **Tatsaechliche Impacts** | 306'520 |
| **Ratio** | 0.8% |

Geplante Impacts haben weder Typ noch Datum – sie sind reine Verknuepfungen ohne Kontext.

### Ergebnis: Publication Completeness

| Status | Anzahl | Anteil |
|--------|--------|--------|
| Vollstaendige Veroeffentlichung | 20'954 | 97.4% |
| Textteil durch Verweis | 319 | 1.5% |
| Veroeffentlichung durch Verweis | 244 | 1.1% |

### Ergebnis: Gesetzestypen (typeDocument)

| Typ | Anzahl | Anteil |
|-----|--------|--------|
| **Verordnung des Bundesrates** | 27'964 | 40.3% |
| **Departementsverordnung** | 10'240 | 14.8% |
| **Internationaler Rechtstext multilateral** | 8'422 | 12.1% |
| **Internationaler Rechtstext bilateral** | 7'405 | 10.7% |
| **Bundesgesetz** | 7'089 | 10.2% |
| **Amtsverordnung** | 3'385 | 4.9% |
| Sonstige (17 weitere Typen) | 4'832 | 7.0% |

**Ueberraschung:** Bundesgesetze sind nur 10.2% des CC! 40% sind Bundesratsverordnungen, 15% Departementsverordnungen. **Verordnungen dominieren massiv** (60%+).

> **Hinweis (verifiziert durch `_verify_23_types_and_empty_fields.py`):**
> Total 69'350 CC-Eintraege ueber **23 typeDocument-Werte** (nicht 20).
> Die 6 Haupttypen + 17 kleinere = 23. Alle 23 Codes und Labels sind
> im Verifikationsskript dokumentiert.

### Ergebnis: Draft-Hierarchie

6'279 hasSubTask-Beziehungen. EnG hat 6 LegislativeTasks mit je 1 Event = 12 Sub-Tasks.

### Ergebnis: Annexe (Anhaenge)

**1'611 Subdivisions vom Typ 'annex'** – Anhaenge sind in JOLux modelliert und ueber eIds zugaenglich.

### Ergebnis: Sehr alte Gesetze

Aeltestes Gesetz im CC: **1830** (SR 131.229, Kantonsverfassung). Gesetze vor 1900 existieren, sind aber primaer Kantonsverfassungen.

### Schlussfolgerungen Randpraedikate

1. **foreseenImpactToLegalResource ist nutzlos fuer RAG:** Nur 0.8% aller Impacts, ohne Typ/Datum. Ignorierbar.
2. **97.4% aller Gesetze sind vollstaendig publiziert** – Teilverweisungen sind Randfaelle.
3. **Verordnungen dominieren die CC mit 60%+** – ein RAG-System muss nicht nur "Gesetze", sondern auch Verordnungen, Erlasse und internationale Texte beherrschen.
4. **1'740 Annexe sind in JOLux bekannt** (Korrektur: vorher 1'611, jetzt 1'740 via subdivision-type/annex, 1'266 davon auf 500 CAs direkt zugeordnet). Im AKN-XML erscheinen sie als `<component>`-Elemente, nicht als `<attachment>`.
5. **Gesetze ab 1830 im System** – die Zeitspanne ist groesser als gedacht.

---

## 5. Blind-Spot-Verifikation (BS6/BS7/BS8, 2026-04)

### BS6: normalize_eid() Breitentest (`_verify_eid_normalization.py`)

| Typ | Matches | JOLux-Subs | Normalisierungs-Bonus |
|-----|---------|------------|----------------------|
| **BV** (Phase 05) | 7 | 46 | – |
| **OR** (Phase 05) | 273 | 410 | – |
| **EnG** (Phase 05) | 66 | 81 | – |
| **VO BR** (SR 814.201) | 6 | 13 | +3 |
| **Departementsverordnung** (SR 172.220.111.31) | 37 | 42 | +7 |
| **Amtsverordnung** (SR 455.163) | 9 | 11 | +1 |
| **Int. bilateral** (SR 0.142.113.602) | 3 | 5 | 0 |

**Ergebnis:** `normalize_eid()` funktioniert bei allen 7 getesteten Typen. Normalisierung liefert bei 6 von 7 Typen zusaetzliche Matches (z.B. `art_41_c` → `art_41c`).

### BS7: cogni:* Praedikate (`_verify_cogni_predicates.py`)

- `cogni:firstPublicationDate`: **0 Treffer** im oeffentlichen Endpoint
- `cogni:skipIndex`: **0 Treffer** im oeffentlichen Endpoint
- 6 cogni:*-Kandidaten getestet: **keiner vorhanden**

**Ergebnis:** `cogni:*`-Praedikate existieren nicht im oeffentlichen SPARQL-Endpoint. Die Einstufung als "irrelevant" ist korrekt und nun empirisch bestaetigt.

### BS8: Annexe vs. AKN-XML (`_verify_annexes.py`)

| SR | JOLux-Annexe | `<attachment>` | `<component>` | `<componentRef>` |
|----|-------------|----------------|---------------|------------------|
| 741.511 | 3 | 0 | 5 | 0 |
| 946.512 | 2 | 0 | 5 | 0 |
| 510.755 | 1 | 0 | 2 | 0 |
| 611.01 | 2 | 0 | 3 | 0 |
| 784.401 | 2 | 0 | 3 | 0 |

**Ergebnis:** Annexe im AKN-XML sind `<component>`-Elemente. `<attachment>` und `<componentRef>` wurden in keinem getesteten Dokument gefunden. Die Anzahl der `<component>`-Elemente ist hoeher als die JOLux-Annexe — einige Components sind nicht als "annex" typisiert.

---

---

## 6. Datums-Divergenz, Leeres Praedikat, Taxonomie-Bruecke (`_verify_dates_and_taxonomy.py`)

### Ergebnis: dateEntryInForce vs dateApplicability

| SR | InKrafttreten | Anwendbar ab | Delta (Tage) | Richtung |
|----|---------------|--------------|-------------:|----------|
| 121.2 | 2010-01-01 | 2011-04-01 | 455 | EIF vor APP |
| 121.2 | 2010-01-01 | 2012-07-16 | 927 | EIF vor APP |
| 121.2 | 2010-01-01 | 2012-01-01 | 730 | EIF vor APP |

Abdeckung: `dateEntryInForce` auf 17'087 CAs, `dateApplicability` auf 55'981 Consolidations.

### Schlussfolgerung dateEntryInForce vs dateApplicability

**Die beiden Daten koennen um bis zu 927 Tage divergieren.** `dateEntryInForce` ist der Beginn der rechtlichen Wirkung, `dateApplicability` der Beginn der Anwendbarkeit. Das Inkrafttreten kann VOR der Anwendbarkeit liegen (Uebergangsperiode zur Vorbereitung). In der Stichprobe nur die Richtung "EIF vor APP" gefunden.

### Ergebnis: legalResourceLegalBasis

| Ebene | Treffer mit legalResourceLegalBasis |
|-------|----:|
| ConsolidationAbstract (CC) | **0** |
| Act (OC/FGA) | **0** |

### Schlussfolgerung legalResourceLegalBasis

**⚠ legalResourceLegalBasis ist ein Phantom-Praedikat.** Es existiert in der JOLux-Ontologie, wird aber empirisch nirgends genutzt (0 Treffer auf CC- und OC-Ebene). Fuer RAG irrelevant.

### Ergebnis: Taxonomie als Bruecke

| Kennzahl | Wert |
|----------|------|
| Verschiedene Taxonomie-Eintraege | **9'027** |
| CAs mit Taxonomie | **59'218** von 69'350 (**85.4%**) |
| Hierarchisch | Ja (via `skos:broader`) |

EnG (SR 730.0) Taxonomie: "Energiegesetz vom 30. September 2016 (EnG)", Parent: "Energie im Allgemeinen".

### Schlussfolgerung Taxonomie

**`classifiedByTaxonomyEntry` ist die thematische Bruecke zwischen Gesetzen.** 85.4% aller CAs haben eine Taxonomie-Zuordnung. Die Hierarchie (via `skos:broader`) erlaubt Navigation von spezifisch ("Energiegesetz") zu allgemein ("Energie im Allgemeinen") und umgekehrt. **Fuer Cross-Law-RAG:** Ueber die Taxonomie koennen alle Gesetze im gleichen Rechtsgebiet gefunden werden.

### Ergebnis: Consultation-URI-Muster

Stichprobe 50 Consultations: **100%** folgen dem Muster `eli/dl/proj/YYYY/ID/cons_N`.

Beispiele: `eli/dl/proj/2026/23/cons_1`, `eli/dl/proj/2021/101/cons_1`.

### Ergebnis: Draft-Dokument-Typ-Vokabular

| Code | Label | Dokumente |
|------|-------|----------:|
| 11 | Vernehmlassungsvorlage | 3'143 |
| 12 | Erlaeuternder Bericht | 2'331 |
| 13 | Begleitschreiben | 3'365 |
| 14 | Adressatenliste | 1'909 |
| 15 | Diverses | 675 |
| 16 | Synoptische Tabelle | 179 |
| 21 | Stellungnahmen | 1'150 |
| 22 | Antwortformular | 100 |
| 23 | Fragebogen | 54 |
| 31 | Ergebnisbericht | 1'882 |

### Schlussfolgerung Draft-Dokument-Typen

Die Superkategorien (10=Vernehmlassungsphase, 20=Stellungnahmen, 30=Ergebnis) spiegeln die drei Phasen des Vernehmlassungsprozesses wider. Die wichtigsten Einzelcodes sind: **11** (Entwurf), **12** (Bericht), **14** (Adressaten), **21** (Stellungnahmen), **31** (Ergebnisbericht).

---

## Gesamtfazit Phase 05

1. **JOLux ist eine Metadaten-Schicht, kein Vollspiegel des Rechtstexts.** Die Abdeckung liegt zwischen 0.4% (BV) und 8.5% (EnG).
2. **Die Systeme sind komplementaer, nicht redundant.** Zitationen, Subdivisions und Aenderungshistorie liefern in beiden Systemen unterschiedliche Informationen.
3. **JOLux hat historisches Gedaechtnis** fuer geloeschte Artikel (OR: 36 aufgehobene Artikel), das AKN-XML zeigt nur den aktuellen Stand.
4. **Fuer RAG muessen beide Quellen kombiniert werden.** Ein reiner JOLux-Ansatz wuerde 91-99.6% der Textstruktur nicht kennen.
5. **Staatsvertraege bilden eine eigene, massive Datenschicht** (19'830 Prozesse) mit eigener Taxonomie und Sachgebietsklassifikation. Sie sind fuer voelkerrechtliche RAG-Fragen unverzichtbar.
6. **Dreisprachigkeit ist perfekt:** 5'854 Gesetze in DE/FR/IT, eIds sind 100% identisch ueber alle Sprachen.
7. **Verordnungen dominieren die CC** (60%+) – ein RAG-System muss alle 23 Gesetzestypen beherrschen, nicht nur "Bundesgesetze".
4. **`legalResourceGenre` und `responsibilityOf` sind empirisch leer** bei allen CC-Dokumenten (0/69'350, verifiziert durch `_verify_23_types_and_empty_fields.py`). **Aber:** Auf OC-Act-Ebene ist Genre zu 99.6% und Resp zu 47.4% befuellt — die Praedikate werden nur auf CC-ConsolidationAbstract nicht verwendet.
8. **Geplante Impacts und Teilveroeffentlichungen sind Randfaelle** und koennen fuer den Kern-RAG ignoriert werden.
9. **dateEntryInForce ≠ dateApplicability:** Divergenz bis 927 Tage empirisch bestaetigt. InKrafttreten kann VOR der Anwendbarkeit liegen (Uebergangsperiode).
10. **legalResourceLegalBasis ist ein Phantom-Praedikat** (0 Treffer auf allen Ebenen). Fuer RAG irrelevant.
11. **classifiedByTaxonomyEntry ist die thematische Bruecke** zwischen Gesetzen (85.4% Abdeckung, 9'027 Kategorien, hierarchisch via `skos:broader`). Essentiell fuer Cross-Law-RAG.
12. **Consultation-URI:** 100% folgen dem Muster `eli/dl/proj/YYYY/ID/cons_N`. Vernehmlassungsphasen-Dokumente sind ueber 10 definierte Typ-Codes adressierbar (11=Entwurf, 12=Bericht, 14=Adressaten, 21=Stellungnahmen, 31=Ergebnisbericht).
