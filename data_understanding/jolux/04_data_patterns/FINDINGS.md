# Phase 04: Data Patterns – Findings

**Testobjekt:** Energiegesetz (SR 730.0), URI `eli/cc/2017/762`
**Datum:** 2026-04-04

---

## 1. Zitationen (`_explore_citations.py`)

### Ergebnis

- **20 JOLux-Citations** gefunden (LIMIT 20 erreicht, es koennten mehr sein).
- **Alle 20 Zitationen zeigen AUF das EnG** (eingehend), keine ausgehend.
- **Alle haben "[Keine Beschreibung]"** – das Feld `descriptionFrom` ist nicht befuellt.

**Zitierende Gesetze (eindeutige Quellen):**

| Quelle (ELI) | Anzahl Zitationen | Vermutetes Gesetz |
|--------------|-------------------|-------------------|
| `eli/cc/2005/478` | 6 (3 Fassungen) | Energieeffizienzgesetz / StromVG |
| `eli/cc/2022/310` | 3 | Neueres Energierecht (2022) |
| `eli/cc/2016/168` | 6 | Energierecht-Verordnung (2016) |
| `eli/cc/2012/855` | 4 | Energierecht (2012) |

### Schlussfolgerungen

1. **JOLux-Zitationen sind auf Gesamttext-Ebene** (`/text`), nicht auf Artikelebene. Sie zeigen dass "Gesetz X zitiert irgendwo das EnG", aber nicht wo genau.
2. **descriptionFrom ist systematisch leer** – die Beschreibung des Verweises fehlt. Fuer praezise Referenzen muss das AKN-XML (`<ref>`-Elemente) herangezogen werden.
3. **Duplikate pro Fassung:** Jedes Gesetz hat mehrere Fassungen, und jede Fassung erzeugt eigene Citation-Eintraege → Redundanz.
4. **Fuer RAG:** JOLux-Zitationen zeigen das Netzwerk verwandter Gesetze (Graph-Ebene), aber die praezisen Textstellen kommen nur aus dem XML.

> **Phase-06-Ergaenzung (verifiziert durch `_verify_oc_xml_and_variability.py`):**
> Die Zitationszahlen variieren enorm nach Dokumenttyp: StGB hat 11'496
> Zitationen, BV 5'909, EnG 1'069, DepartVO nur 6, Verordnung BR 0.
> Die EnG-Stichprobe (20 Zitationen, Limit) ist nicht repraesentativ.

---

## 2. Artikel-Historie (`_explore_article_history.py`)

### Ergebnis

Art. 19 EnG hat **1 Impact:**

```
Datum      : 2023-01-01
Art        : Änderung
Verursacher: eli:oc/2022/729
Titel      : Energiegesetz (EnG)
```

### Schlussfolgerungen

1. **Impacts sind granular:** Jede Aenderung an einem einzelnen Artikel ist als eigener `LegalResourceImpact`-Knoten erfasst.
2. **Der Verursacher ist ein OC-Erlass:** `eli:oc/2022/729` ist der Aenderungserlass in der Amtlichen Sammlung. Die Kette `OC-Erlass → Impact → CC-Artikel` ist die formale Aenderungshistorie.
3. **Typen der Aenderung:** Hier "Aenderung" (Modifikation). Andere moegliche Typen: Einfuegung, Aufhebung.
4. **Fuer RAG:** Impact-Daten liefern die Antwort auf "Wann und warum wurde Art. X geaendert?" – eine haeufige juristische Frage.

---

## 3. Subdivision-Mapping (`_map_subdivisions.py`) – **KERNBEFUND**

### Ergebnis

| Metrik | Wert |
|--------|------|
| XML eIds gesamt | **779** |
| In JOLux gemappt | **66** |
| Fehlen in JOLux | **713** |
| **Abdeckungsrate** | **8.5%** |

### Aufschluesselung nach XML-Tag

| XML-Tag | Im XML | In JOLux | Fehlend | Abdeckung |
|---------|--------|----------|---------|-----------|
| `<article>` | 105 | 63 | **42** | 60% |
| `<paragraph>` | 351 | 0 | 351 | **0%** |
| `<item>` (Aufzaehlung) | 237 | 0 | 237 | **0%** |
| `<listIntroduction>` | 61 | 0 | 61 | **0%** |
| `<chapter>` | 15 | 3 | 12 | 20% |
| `<section>` | 6 | 0 | 6 | 0% |
| `<level>` | 1 | 0 | 1 | 0% |
| `<TLCOrganization>` | 1 | 0 | 1 | – |
| `<TLCRole>` | 2 | 0 | 2 | – |

### Schlussfolgerungen

1. **JOLux kennt NUR Artikel und Kapitel** als Subdivisions – und auch davon nur die geaenderten. Absaetze, Aufzaehlungspunkte, Sections sind in JOLux komplett absent.

2. **42 von 105 Artikeln (40%) fehlen in JOLux.** Das sind Artikel die seit dem Inkrafttreten 2018 nie geaendert wurden. Beispiele fehlender Artikel:
   - Art. 1 (Zweck), Art. 4, Art. 11, Art. 14, Art. 20-23, Art. 31, Art. 39
   - Typisch: Grundlagenbestimmungen und wenig kontroverse Artikel.

3. **Absaetze (paragraphs) sind in JOLux zu 0% abgedeckt.** JOLux modelliert keine Sub-Artikel-Struktur. Die Granularitaet endet beim Artikel.

4. **Aufzaehlungspunkte (items) zu 0%.** Alle 237 `<item>`-Elemente existieren nur im XML.

5. **12 von 15 Kapiteln fehlen.** Nur 3 Kapitel (chap_1, chap_5, chap_5a) sind in JOLux als Subdivision erfasst – vermutlich weil sie als Ganzes von einem Impact betroffen waren.

6. **Kritische Implikation fuer RAG:**
   - Wer "alle Artikel des EnG" via JOLux sucht, findet nur **60%**.
   - Wer Absaetze oder Aufzaehlungspunkte braucht, findet **0%** via JOLux.
   - **Die vollstaendige Inhaltsstruktur ist ausschliesslich im AKN-XML verfuegbar.**

> **Phase-06-Ergaenzung (verifiziert durch `_verify_oc_xml_and_variability.py`):**
> Die 8.5% gelten fuer das EnG (Bundesgesetz, 2017). Die Subdivision-Tiefe
> variiert stark nach Dokumenttyp: StGB hat 296 Subdivisions, Covid-19 BG 43,
> Kantonsverfassung 23, EnG 68, BV 9, Verordnung BR nur 1.
> Faktor 296x zwischen Maximum und Minimum.

---

## 4. Amtliche Sammlung / Official Compilation (`_explore_oc.py`)

### Ergebnis: OC-Eintrag fuer EnG

Der OC-Eintrag `https://fedlex.data.admin.ch/eli/oc/2017/762` (Inkraftsetzung EnG) hat folgende Struktur:

| Aspekt | Befund |
|--------|--------|
| **Praedikate** | ~20 direkte Praedikate (jolux:dateDocument, jolux:dateEntryInForce, jolux:responsibilityOf, etc.) |
| **FRBR-Kette** | ConsolidationAbstract → Expression → Manifestation → **nur DOC + PDF** (kein XML!) |
| **Impacts** | OC-Eintrag beeinflusst ~6 weitere CC-Gesetze (Aenderungsgesetz-Muster) |
| **Sprachen** | DE, FR, IT – dreisprachig wie alle OC-Eintraege |

### Ergebnis: OC-Volumen pro Jahr

| Zeitraum | Acts/Jahr | Trend |
|----------|-----------|-------|
| 2016–2020 | 7'400–9'100 | Stabil hohes Niveau |
| 2021–2024 | Ruecklaeufig | Weniger Erlasse pro Jahr |

### Schlussfolgerungen OC

1. **~~OC-Eintraege haben kein XML~~ KORREKTUR (verifiziert durch `_verify_oc_xml_and_variability.py`):**
   **3'206 von 49'273 OC-Eintraegen (6.5%)** haben XML-Manifestationen (HTTP 200 bestaetigt).
   Die urspruengliche Aussage basierte auf dem EnG-OC-Eintrag von 2017, der nur DOC/PDF hat.
   **Aeltere OC-Eintraege haben oft kein XML, neuere schon.**
2. **OC dokumentiert die Einzelaenderung**, CC den aktuellen Gesamtstand. Beide ergaenzen sich.
3. **Ein Aenderungsgesetz beeinflusst mehrere CC-Gesetze** – die `jolux:legalResourceImpactHasType`-Kette ist die primaere Verbindung.

---

## 5. Vernehmlassungen / Consultations (`_explore_consultations.py`)

### Ergebnis: Vernehmlassungen zum EnG

Das EnG hat **8 Vernehmlassungsverfahren** in JOLux. Jede Vernehmlassung durchlaeuft ein **4-Phasen-Modell:**

| Phase | Klasse | Bedeutung |
|-------|--------|-----------|
| 1 | `ConsultationPhase` | Eroeffnung und Durchfuehrung |
| 2 | `PositionStatementPublication` | Eingereichte Stellungnahmen |
| 3 | `ResultOfAConsultationPublication` | Ergebnisbericht |
| 4 | Abschluss | Status `completed` |

### Ergebnis: Gesamtbestand Vernehmlassungen

| Kennzahl | Wert |
|----------|------|
| **Total** | 2'514 Vernehmlassungen |
| **Abgeschlossen** | 2'302 (91.6%) |
| **Laufend/Offen** | 212 (8.4%) |

### Schlussfolgerungen Consultations

1. **Vernehmlassungen sind vollstaendig modelliert** – vom Eroeffnungsdatum bis zum Ergebnisbericht.
2. **Fuer RAG weniger relevant:** Vernehmlassungsunterlagen sind politische Dokumente, keine geltenden Rechtsnormen. Nützlich fuer "Entstehungsgeschichte"-Fragen.
3. **Verknuepfung mit CC ist indirekt:** Vernehmlassung → Draft → OC → CC.

---

## 6. Entwuerfe / Drafts (`_explore_drafts.py`)

### Ergebnis: Draft zum EnG

| Attribut | Wert |
|----------|------|
| **URI** | `https://fedlex.data.admin.ch/eli/proj/2012/1295` |
| **Parlaments-ID** | `13.074` |
| **Geschaeftsart** | Bundesgesetz |
| **Legislative Events** | 6 Stufen (Botschaft, Beratung NR/SR, Schlussabstimmung, Referendum, Inkraftsetzung) |

### Ergebnis: Gesamtbestand Drafts

| Kennzahl | Wert |
|----------|------|
| **Total** | 85'996 Draft-Prozesse |
| **processType bekannt** | Minderheit – die meisten haben keinen expliziten Typ |
| **Zeitraum** | Ab ~1848 bis heute |

### Schlussfolgerungen Drafts

1. **Drafts sind die vollstaendigste Sammlung** – 85'996 Eintraege decken fast alle Gesetzgebungsprojekte seit Gruendung des Bundesstaats ab.
2. **Die `parliamentDraftId` ist der Schluessel** zur Verknuepfung mit Curia Vista (Parlamentsdatenbank).
3. **Legislative Events dokumentieren den Gesetzgebungsprozess** Schritt fuer Schritt – nützlich fuer "Wie kam dieses Gesetz zustande?"-Fragen.
4. **Fuer RAG-Kernfunktion nachrangig:** Drafts betreffen den Entstehungsprozess, nicht den geltenden Rechtstext.

---

## 7. Aenderungserfassung Alt vs. Neu (`_explore_changes.py`)

### Ergebnis: Drei Quellsysteme

| informationSource | Impacts | Anteil |
|-------------------|---------|--------|
| **data-from-geschaeftsstaende** (alt, Chronologie) | 190'454 | 63.9% |
| **data-from-mutation** (alt, Modifikationen) | 80'206 | 26.9% |
| **data-from-legiconso** (neu) | 27'527 | 9.2% |

**90.8% aller Impacts stammen aus den alten Systemen!** Das neue System (legiconso) erfasst nur 9.2%.

### Ergebnis: Alt-Methode vs. Neu-Methode

| Methode | Impacts | Beschreibung |
|---------|---------|-------------|
| **Nur Comment (alt)** | 38'701 | Freitext wie "Art. 5, 7, 12" |
| **Nur Subdivision (neu)** | 212'362 | Strukturierte LegalResourceSubdivision |
| **Beide** | 85'817 | Redundant erfasst |

### Ergebnis: Zeitlicher Uebergang

| Zeitraum | Dominant | Bemerkung |
|----------|----------|----------|
| 2010–2022 | **NEU** (Subdivision) | Strukturierte Methode dominiert |
| **2023–2026** | **ALT** (Comment) | **Ueberraschende Umkehr!** 15'000+ pro Jahr |
| 2027+ | ALT | Zukuenftige geplante Impacts |

**Ueberraschung:** Ab 2023 dominiert ploetzlich die ALT-Methode (Comment) wieder! 15'000+ Impacts/Jahr mit Freitext statt strukturierter Subdivision. Dies koennte auf eine Systemmigration oder auf kuenftig geplante (but unstrukturierte) Aenderungen hindeuten.

### Ergebnis: EnG-spezifisch

Beim EnG wechselt die Methode klar:
- **2018–2021:** Mix aus `data-from-geschaeftsstaende` und `data-from-mutation`
- **Ab 2022-10-01:** Wechsel zu `data-from-legiconso` mit strukturierten Subdivisions

### Schlussfolgerungen Changes

1. **Drei Quellsysteme koexistieren** – Datenqualitaet variiert je nach Quelle.
2. **Die Freitext-Methode (Comment) ist nicht tot** – ab 2023 dominiert sie sogar wieder. RAG muss Freitext-Parsing fuer "Art. 5, 7, 12"-Strings beherrschen.
3. **Fuer neuere Gesetze (ab ~2022) funktioniert die strukturierte Methode**, fuer historische Daten muss mit Freitext umgegangen werden.
4. **Der Systemwechsel bei 2023 ist anomal** und sollte bei zukuenftigen Analysen beobachtet werden.

---

---

## 8. CC-URI-Konstruktion und Rechtsverbindlichkeit (`_verify_cc_construction.py`)

### Ergebnis: CC-URI-Mapping

| Mapping | Anzahl (Stichprobe 500) | Anteil |
|---------|------------------------|--------|
| `oc/YYYY/ID` → `cc/YYYY/ID` | 500 | **100%** |
| `fga/YYYY/ID` → `cc/YYYY/ID_fga` | 0 | 0% |

Populationsstatistik (alle 69'045 CAs mit basicAct):

| Quelle | Anzahl | Anteil |
|--------|--------|--------|
| basicAct → OC (`eli/oc/...`) | 68'702 | **99.5%** |
| basicAct → FGA (`eli/fga/...`) | 343 | **0.5%** |

### Schlussfolgerungen

1. **CC-URI-Konstruktion:** Die CC-URI entsteht durch Ersetzen von `oc/` durch `cc/` in der BasicAct-URI. Fuer FGA-basierte Eintraege wird `_fga` an die ID angehaengt (z.B. `eli/fga/2012/1262` → `eli/cc/2012/1262_fga`). In der Stichprobe nur OC-basierte CAs gefunden; FGA-basierte sind selten (0.5%).

2. **CC ist NICHT rechtsverbindlich:** Jeder CC-Eintrag verweist via `jolux:basicAct` auf den OC-Grundakt (99.5% auf OC, 0.5% auf FGA). Die OC ist die rechtsverbindliche Quelle, die CC ist die konsolidierte Darstellung.

---

## 9. jolux:Memorial und Drei-Publikations-Lebenszyklus (`_verify_cc_construction.py`)

### Ergebnis: jolux:Memorial

| Kennzahl | Wert |
|----------|------|
| Memorial-Instanzen total | **238'107** |
| Zeitraum | 1849-02-24 bis 2026-04-02 |
| Verknuepfung | OC-Acts via `jolux:isPartOf` → Memorial |

Neueste 5 Memorials:

| Datum | Acts | URI |
|-------|-----:|-----|
| 2026-04-02 | 12 | `eli/collection/oc/2026/52` |
| 2026-04-02 | 289 | `eli/collection/fga/2026/64` |
| 2026-04-01 | 42 | `eli/collection/fga/2026/63` |
| 2026-04-01 | 12 | `eli/collection/oc/2026/51` |
| 2026-03-31 | 6 | `eli/collection/oc/2026/50` |

### Ergebnis: Drei-Publikations-Lebenszyklus (EnG)

```
1. Draft/Entwurf:  eli/proj/2012/1295  (Gesch.-Nr. 13.074)
2. BBl/FGA:        eli/fga/2013/1476   (Botschaft, 2013-10-15)
                   eli/fga/2016/1642   (Energiegesetz EnG, 2016-10-11)
                   eli/fga/2017/284    (Volksabstimmung, 2017-02-28)
3. OC/AS:          eli/oc/2017/762     (publiziert 2017-12-12)
4. CC/SR:          eli/cc/2017/762     (SR 730.0, in Kraft)
```

### Schlussfolgerungen

1. **jolux:Memorial** ist die Klasse fuer Wochen-Bulletins der OC und FGA. 238'107 Instanzen decken den Zeitraum 1849–2026 ab. Jede Memorial-Instanz buendelt die in der jeweiligen Woche publizierten Acts.

2. **Drei-Publikations-Lebenszyklus verifiziert:** BBl/FGA (politischer Prozess: Botschaft, Referendum, Volksabstimmung) → OC/AS (rechtsverbindliche Publikation) → CC/SR (konsolidierte Fassung). Die vier Schichten sind ueber SPARQL-Traversierung nachvollziehbar.

---

## 10. Drei-Achsen-Modell (FRBR) (`_verify_cc_construction.py`)

### Ergebnis

EnG (SR 730.0), Fassung 2026-04-01:

| Achse | Ebene | Eigenschaft | Anzahl |
|-------|-------|------------|--------|
| Work | `eli/cc/2017/762` | Sprachagnostisch | 1 |
| Expression | Work + `/de`, `/fr`, `/it` | Sprachspezifisch | **3** |
| Manifestation | Expr + Format | Formatspezifisch | **12** (3 Sprachen × 4 Formate) |

Verfuegbare Formate: docx, html, pdf-a, xml.

### Schlussfolgerung

**Das Drei-Achsen-Modell (Work → Expression → Manifestation) ist die Grundstruktur aller JOLux-Ressourcen.** Work ist sprach- und formatagnostisch, Expression fuegt die Sprachdimension hinzu, Manifestation die Formatdimension. Dieses Modell gilt fuer CC, OC und FGA gleichermassen.

---

## Gesamtfazit Phase 04

1. **JOLux-Zitationen sind grob** (Gesamtext-Ebene, ohne Beschreibung) – fuer praezise Verweise ist das AKN-XML noetig.
2. **Impact-Historie ist praezise** und liefert die juristische Aenderungsgeschichte pro Artikel.
3. **Die Abdeckungsluecke ist massiv:** JOLux kennt nur 8.5% aller eIds, nur 60% der Artikel, und 0% der Absaetze. **Dies ist der wichtigste Befund des gesamten Data Understanding.**
4. **OC-Eintraege haben teilweise XML** – aeltere nur DOC/PDF, neuere (ab ~2020) auch XML. Der Volltext ist auch ueber CC-Eintraege als AKN-XML verfuegbar.
5. **Vernehmlassungen und Drafts sind vollstaendig modelliert**, aber fuer RAG-Kernfragen (geltendes Recht) nachrangig. Sie liefern Kontext zur Entstehungsgeschichte.
6. **Die Datenlandschaft hat klare Schichten:** CC (geltendes Recht) → OC (Aenderungen) → Drafts (Entstehung) → Consultations (politischer Prozess).
7. **Drei Quellsysteme fuer Aenderungen** koexistieren; 90.8% der Impacts stammen aus den alten Systemen. Freitext-Parsing ist fuer historische Daten unvermeidlich.
8. **CC-URI-Konstruktion:** `oc/YYYY/ID` → `cc/YYYY/ID` (99.5% OC-basiert, 0.5% FGA-basiert). FGA-basierte CAs erhalten `_fga`-Suffix.
9. **CC ist NICHT rechtsverbindlich** – jeder CC-Eintrag verweist via `basicAct` auf die rechtsverbindliche OC-Quelle.
10. **jolux:Memorial** buendelt OC- und FGA-Acts in Wochen-Bulletins (238'107 Instanzen, 1849–2026).
11. **Drei-Publikations-Lebenszyklus:** BBl/FGA → OC/AS → CC/SR ist empirisch nachvollziehbar.
12. **Drei-Achsen-Modell (FRBR):** Work (sprachagnostisch) → Expression (sprachspezifisch) → Manifestation (formatspezifisch), bestaetigt mit 3 Sprachen × 4 Formate = 12 Manifestationen.
