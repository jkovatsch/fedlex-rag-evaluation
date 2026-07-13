# Phase 03: Data Structure – Findings

**Testobjekt:** Energiegesetz (SR 730.0), URI `eli/cc/2017/762`
**Datum:** 2026-04-04

---

## 1. FRBR-Kette bis zum XML (`_fetch_xml_via_frbr.py`)

### Ergebnis

**FRBR-Traversierung erfolgreich:**
```
ConsolidationAbstract (eli/cc/2017/762)
  → Consolidation (20260401, neueste Fassung)
    → Expression (deutsch)
      → Manifestation
        → URL: .../fedlex-data-admin-ch-eli-cc-2017-762-20260401-de-xml.xml
```

**XML-Parsing der ersten 2 Artikel:**

| Artikel | eId | Absaetze | Textbeispiel |
|---------|-----|----------|-------------|
| Art. 1 (Zweck) | `art_1` | 2 | "Dieses Gesetz soll zu einer ausreichenden, breit gefaecherten..." |
| Art. 2 (Ziele) | `art_2` | 4 | "Die Produktion von Elektrizitaet aus erneuerbaren Energien..." |

### Schlussfolgerungen

1. **Die FRBR-Kette funktioniert Ende-zu-Ende:** SPARQL-Query → URL → HTTP-Download → XML-Parse → Textextraktion.
2. **Art. 2 enthaelt Aenderungs-Fussnote inline:** Der `<num>`-Text beinhaltet einen `<authorialNote>` mit "Fassung gemaess Ziff. I 1 des BG vom 29. Sept. 2023...". Diese Fussnoten sind im XML-Text verschachtelt und muessen bei der Textextraktion beruecksichtigt werden.
3. **Art. 1 Abs. 2 hat "Kein Text"** – leere Absaetze existieren und muessen gefiltert werden.
4. **Die eId-Hierarchie ist praezise:** `art_1/para_1`, `art_2/para_3` – jeder Absatz ist eindeutig adressierbar.

---

## 2. Ontologie-Crawler (`_ontology_crawler.py`)

### Ergebnis: Ausgehende Kanten

| Praedikat | Werte | Bemerkung |
|-----------|-------|-----------|
| `jolux:historicalLegalId` | `730.0` | SR-Nummer |
| `jolux:dateDocument` | `2016-09-30` | Erlass-Datum |
| `jolux:dateEntryInForce` | `2018-01-01` | Inkrafttreten |
| `jolux:basicAct` | `eli:oc/2017/762` | Ursprungserlass in OC |
| `jolux:isRealizedBy` | 4 URIs (DE/FR/IT/RM) | 4 Sprachversionen |
| `jolux:classifiedByTaxonomyEntry` | `legal-taxonomy/8495` | Rechtsgebiet |
| `jolux:inForceStatus` | `enforcement-status/0` | In Kraft |
| `jolux:typeDocument` | `resource-type/21` | Dokumenttyp |
| `jolux:historicalTypeDocument` | `resource-type/54` | Historischer Typ |
| `dct:identifier` | `20121295` | Dossier-Nummer |
| `cogni:firstPublicationDate` | `2018-01-01` | Internes Feld |
| `cogni:skipIndex` | `0` | Internes Feld |
| `rdf:type` | `ConsolidationAbstract` (28x!) | Mehrfach-Typisierung |

**Entdeckung:** Es gibt **interne Praedikate** (`cogni.internal.system/model#`) und **Dublin Core** (`dct:identifier`) die nicht in der JOLux-Dokumentation stehen.

### Ergebnis: Eingehende Kanten

| Typ | Anzahl | Via Praedikat | Bedeutung |
|-----|--------|--------------|-----------|
| `LegalResourceSubdivision` | **71** | `legalResourceSubdivisionIsPartOf` | Artikel/Kapitel |
| `Consolidation` + `Work` | **13+13** | `isMemberOf` | Zeitliche Fassungen |
| `PublicationProcess` + `Event` | **10+10** | `publicationProcessForConsolidationAbstract` | Publikationen |
| `LegislativeTask` + `Consultation` + `Event` | **8+8+8** | `foreseenImpactToLegalResource` | Geplante Aenderungen |
| `WorkAtOj` | **3** | `isMemberOf` | OC/AS-Eintraege |

### Ergebnis: Anatomie einer Consolidation (Fassung)

| Praedikat | Haeufigkeit | Bedeutung |
|-----------|-------------|-----------|
| `jolux:isRealizedBy` | 54x | ~4 Sprachen × 13 Fassungen |
| `jolux:publicationDate` | 30x | Publikationsdatum pro Version |
| `jolux:dateApplicability` | 13x | 1 pro Fassung |
| `jolux:dateEndApplicability` | 12x | 12 von 13 Fassungen abgelaufen |
| `jolux:legalResourceFamilyType` | 13x | 1 pro Fassung |
| `dct:created`, `dct:modified` | je 13x | Erstellungs-/Aenderungsdatum |

### Schlussfolgerungen

1. **71 Subdivisions** (nicht 55 wie in Phase 01 via `explore_triples`) – der Ontologie-Crawler findet mehr, weil er ueber `rdf:type` filtert, nicht nur `jolux:`-Praedikate. Die Differenz von 16 koennte an der Query-Methode liegen.

2. **13 Consolidations** bestaetigten sich: Das EnG hat 13 zeitliche Fassungen (2018-01-01 bis 2026-04-01). 12 davon haben ein `dateEndApplicability` → nur die neueste ist offen.

3. **Interne Praedikate existieren:** `cogni:firstPublicationDate`, `cogni:skipIndex`, `dct:identifier` sind auf dem Knoten vorhanden, aber nicht in der JOLux-Ontologie dokumentiert. Fuer RAG irrelevant, aber fuer Vollstaendigkeit wichtig zu wissen.

4. **rdf:type = 28x ConsolidationAbstract** ist auffaellig – wahrscheinlich technisches Artefakt (Quad-Store mit mehreren Named Graphs).

5. **Die Graphtiefe ist klar:** ConsolidationAbstract → 13 Consolidations → je 4 Expressions → je N Manifestations. Das ist ein Baum mit ~200+ Knoten fuer ein einzelnes Gesetz.

---

## 3. Temporale Versionierung (`_explore_versions.py`)

### Ergebnis: Consolidation-Timeline (EnG)

| Datum | ID | XML verfuegbar |
|-------|----|-----------------|
| 2018-01-01 | 20180101 | ❌ (nur PDF-A) |
| 2018-05-15 | 20180515 | ❌ (nur PDF-A) |
| 2021-01-01 | 20210101 | ✅ |
| 2022-10-01 | 20221001 | ✅ |
| 2023-01-01 | 20230101 | ✅ |
| 2023-03-15 | 20230315 | ✅ |
| 2023-09-01 | 20230901 | ✅ |
| 2024-01-01 | 20240101 | ✅ |
| 2024-02-01 | 20240201 | ✅ |
| 2025-01-01 | 20250101 | ✅ |
| 2025-10-01 | 20251001 | ✅ |
| 2026-01-01 | 20260101 | ✅ |
| 2026-04-01 | 20260401 | ✅ |

**11 von 13 Consolidations haben XML.** Die 2 aeltesten (2018) nur als PDF-A.

### Ergebnis: Versionsvergleich (XML-Inhalt)

| Version | Artikel | Absaetze | Refs | Text (Zeichen) | XML (Bytes) |
|---------|---------|----------|------|----------------|-------------|
| **2021-01-01** | 77 | 240 | 35 | 72'628 | 125'009 |
| **2024-01-01** | 87 | 274 | 192 | 88'766 | 174'774 |
| **2026-04-01** | 105 | 351 | 352 | 123'232 | 261'525 |

**Delta 2021 → 2026:** +28 Artikel, +111 Absaetze, +50'604 Zeichen (+70%!).

### Schlussfolgerungen Temporale Versionierung

1. **Historische Versionen sind abrufbar!** Die FRBR-Kette liefert XML fuer jede Consolidation ab ~2021. "Was galt damals?"-Fragen sind beantwortbar.
2. **Fruehe Versionen (vor ~2020) haben kein XML** – nur PDF-A. Fuer historische Analysen frueherer Fassungen ist OCR/PDF-Parsing noetig.
3. **Das EnG waechst massiv:** In 5 Jahren von 77 auf 105 Artikel, Textumfang +70%. Das Energierecht expandiert stark.
4. **Fuer RAG:** Die FRBR-Kette mit `dateApplicability`-Filter liefert zuverlaessig die Version zu einem bestimmten Stichtag.

---

## Gesamtfazit Phase 03

1. **Die FRBR-Kette ist produktionsreif:** JOLux → XML-URL → Download → Parse funktioniert zuverlaessig.
2. **Fussnoten im XML sind Herausforderung:** `<authorialNote>` erscheint inline in `<num>`-Elementen und muss bei der Textextraktion separiert werden.
3. **Das Graphmodell ist tief:** Ein einzelnes CC-Gesetz erzeugt einen Teilgraph mit ~200+ Knoten und hunderten Kanten.
4. **Undokumentierte Praedikate existieren** auf Dublin-Core- und interner Ebene, sind aber fuer den RAG-Use-Case nicht relevant.
5. **Historische Versionen sind ab ~2021 als XML abrufbar** – die FRBR-Kette liefert nicht nur die neueste, sondern jede Consolidation. Fruehe Fassungen existieren nur als PDF-A.

---

## Ergaenzung: Enforcement-Status (`_verify_enforcement_status.py`)

**10'479 ConsolidationAbstracts (15%) haben keinen `inForceStatus`.**

| Status | Anzahl | Anteil |
|--------|-------:|-------:|
| In Kraft (0) | 28'022 | 47.6% |
| Nicht mehr in Kraft (3) | 30'608 | 52.0% |
| Nicht mehr in SR (1) | 282 | 0.5% |
| **Kein Status gesetzt** | **10'479** | **15.1%** |
| **Total** | **69'391** | |

- Status 2 (Gegenstandslos), 4 (Noch nicht in Kraft), 5 (Sistiert): **0 Eintraege**
- 10'315 der 10'479 haben trotzdem `dateEntryInForce` → sie traten in Kraft
- 164 haben kein `dateEntryInForce` → wahrscheinlich echte "Noch nicht in Kraft"
- 6'532 der 10'479 haben keine Consolidations
- Zeitraum: 1850–2026 (nicht nur neue Eintraege)

⚠️ Ohne `OPTIONAL { ?ca jolux:inForceStatus ?s }` verliert ein RAG-System 15% der Daten.

---

## Ergaenzung: Temporale Versionierung ueber Dokumenttypen (`_verify_temporal_versioning.py`)

**Versionsanzahl ist typ-abhaengig:**

| Dokumenttyp | Docs | Ø Versionen | Min | Max |
|-------------|-----:|------------:|----:|----:|
| Bundesgesetz | 336 | 12.3 | 1 | 118 |
| Verordnung BR | 867 | 9.1 | 1 | 189 |
| Int. Text multilateral | 937 | 7.3 | 1 | 91 |
| Dringliches BG | 4 | 7.2 | 1 | 22 |
| Departementsverordnung | 314 | 6.1 | 1 | 196 |
| Amtsverordnung | 262 | 4.6 | 1 | 83 |
| Int. Text bilateral | 2'163 | 1.5 | 1 | 35 |

XML ab ~2021 bestaetigt fuer alle Typen (nicht nur BG).
