# Rulebook JOLux – Vollstaendige Referenz

**Status:** Ground Truth – konsolidiert aus 25 empirischen Scripts (Phase 01–05)
**Datum:** 2026-04-06
**Scope:** Alle empirisch verifizierten Regeln, Fakten und Kennzahlen zum JOLux-Datenmodell
**Testobjekte:** EnG (SR 730.0), ZGB (SR 210), OR (SR 220), BV (SR 101), + 12 weitere Typen (Phase 06)
**Abdeckung:** 65/65 Praedikate, 19/19 Klassen, 23 Dokumenttypen (typeDocument), 46 SKOS-Kataloge

---

## Inhaltsverzeichnis

- [J0: Grundlegendes](#j0-grundlegendes)
- [J1: Ontologie-Struktur](#j1-ontologie-struktur)
- [J2: FRBR-Kette](#j2-frbr-kette)
- [J3: Datensemantik](#j3-datensemantik)
- [J4: Subdivisions und Abdeckungsluecke](#j4-subdivisions-und-abdeckungsluecke)
- [J5: Vocabularies und Kodierungen](#j5-vocabularies-und-kodierungen)
- [J6: Aenderungshistorie (Impacts)](#j6-aenderungshistorie-impacts)
- [J7: Zitationen](#j7-zitationen)
- [J8: Amtliche Sammlung (OC/AS)](#j8-amtliche-sammlung-ocas)
- [J9: Bundesblatt (FGA/BBl)](#j9-bundesblatt-fgabbl)
- [J10: Vernehmlassungen](#j10-vernehmlassungen)
- [J11: Entwuerfe (Drafts)](#j11-entwuerfe-drafts)
- [J12: Staatsvertraege (Treaties)](#j12-staatsvertraege-treaties)
- [J13: Mehrsprachigkeit](#j13-mehrsprachigkeit)
- [J14: Temporale Versionierung](#j14-temporale-versionierung)
- [J15: Gesetzestypen und Volumen](#j15-gesetzestypen-und-volumen)
- [J16: Randpraedikate und Ignorierbare Felder](#j16-randpraedikate-und-ignorierbare-felder)
- [J17: SPARQL-Patterns](#j17-sparql-patterns)
- [J18: Schnittstelle JOLux ↔ AKN](#j18-schnittstelle-jolux--akn)
- [J19: CC-Konstruktion und Publikations-Lebenszyklus](#j19-cc-konstruktion-und-publikations-lebenszyklus)
- [J20: Phantom-Praedikate und Taxonomie-Bruecke](#j20-phantom-praedikate-und-taxonomie-bruecke)

---

## J0: Grundlegendes

### J0.1 Was ist JOLux?

JOLux (Joint Ontology for Luxembourg/Fedlex) ist das **RDF-Metadatenmodell** der Schweizer Bundesgesetzgebung. Es beschreibt die Struktur, Beziehungen und Metadaten von Gesetzen – **nicht den Gesetzestext selbst**.

> **Regel J0.1:** JOLux liefert Metadaten (Wer, Wann, Was, Wohin). Der eigentliche Rechtstext liegt ausschliesslich im AKN-XML.

### J0.2 Endpoint & Namespaces

| Ressource | URI |
|-----------|-----|
| **SPARQL-Endpoint** | `https://fedlex.data.admin.ch/sparqlendpoint` |
| **JOLux-Namespace** | `http://data.legilux.public.lu/resource/ontology/jolux#` |
| **SKOS-Namespace** | `http://www.w3.org/2004/02/skos/core#` |
| **ELI-Basis** | `https://fedlex.data.admin.ch/eli/` |

### J0.3 Graphstruktur pro Gesetz

Ein einzelnes CC-Gesetz erzeugt einen Teilgraph mit:
- **~90 direkte Kanten** (12 ausgehend, ~86 eingehend)
- **~200+ Knoten** (Consolidations × Expressions × Manifestations + Subdivisions + Impacts)
- **13 zeitliche Fassungen** (am Beispiel EnG, 2018–2026)

> **Regel J0.3:** JOLux ist ein tiefer Graph. Die Komplexitaet liegt in der Tiefe (verlinkte Knoten), nicht in der Breite (wenige direkte Praedikate auf der Hauptebene).

---

## J1: Ontologie-Struktur

### J1.1 Klassen (19 Stueck, empirisch verifiziert)

| # | Klasse | Domaene | Beschreibung |
|---|--------|---------|-------------|
| 1 | `ConsolidationAbstract` | CC-Kern | Abstraktes Gesetz (SR-Eintrag) |
| 2 | `Consolidation` | CC-Kern | Zeitliche Fassung |
| 3 | `Expression` | CC-Kern | Sprachversion |
| 4 | `Manifestation` | CC-Kern | Physische Datei (XML, PDF, HTML) |
| 5 | `Work` | CC-Kern | Abstraktes Werk (FRBR) |
| 6 | `Act` | OC/AS | Erlass in der Amtlichen Sammlung |
| 7 | `LegalResourceImpact` | Impacts | Aenderungsereignis |
| 8 | `LegalResourceSubdivision` | Subdivisions | Referenz auf Textbaustein |
| 9 | `Citation` | Zitationen | Formale Zitation |
| 10 | `Consultation` | Vernehmlassungen | Vernehmlassungsverfahren |
| 11 | `ConsultationTask` | Vernehmlassungen | Aufgabe im Verfahren |
| 12 | `ConsultationPhase` | Vernehmlassungen | Phase des Verfahrens |
| 13 | `ConsultationPreparation` | Vernehmlassungen | Vorbereitung |
| 14 | `PositionStatementPublication` | Vernehmlassungen | Stellungnahme |
| 15 | `ResultOfAConsultationPublication` | Vernehmlassungen | Ergebnisbericht |
| 16 | `Draft` | Entwuerfe | Parlamentarischer Entwurf |
| 17 | `TaskForTreaty` | Staatsvertraege | Vertragsaufgabe |
| 18 | `TreatyDocument` | Staatsvertraege | Vertragsdokument |
| 19 | `TreatyProcess` | Staatsvertraege | Vertragsverfahren |

### J1.2 Praedikate (65 Stueck, alle empirisch getestet)

> **Hinweis:** Die 65 Praedikate verteilen sich auf 8 Gruppen, die **unterschiedliche Entity-Typen** betreffen. Nicht alle 65 existieren auf jedem Knotentyp. Auf der CC-ConsolidationAbstract-Ebene erscheinen nur 14 Praedikate direkt.

**CC-Kern (20 Praedikate, davon 18 empirisch befuellt):**

| Praedikat | Ebene | Beschreibung |
|-----------|-------|-------------|
| `historicalLegalId` | ConsolidationAbstract | SR-Nummer (z.B. "730.0") |
| `title` | Expression | Voller Titel |
| `titleShort` | Expression | Kurztitel (**oft leer!**) |
| `basicAct` | ConsolidationAbstract | URI des Ursprungserlasses (OC) |
| `dateDocument` | ConsolidationAbstract | Erlass-Datum |
| `dateEntryInForce` | ConsolidationAbstract | Inkrafttreten |
| `dateApplicability` | Consolidation | Gueltigkeitsdatum der Fassung |
| `dateNoLongerInForce` | ConsolidationAbstract | Ende der Geltung |
| `dateEndApplicability` | Consolidation | Ende der Anwendbarkeit |
| `inForceStatus` | ConsolidationAbstract | In-Kraft-Status (Vocab-Link) |
| `isMemberOf` | Consolidation → CA | Fassung gehoert zu Gesetz |
| `isRealizedBy` | Work/Cons → Expression | Sprachversion |
| `isEmbodiedBy` | Expression → Manifestation | Dateiversion |
| `isExemplifiedBy` | Manifestation → URL | Download-Link |
| `language` | Expression | Sprache (DEU/FRA/ITA/...) |
| `classifiedByTaxonomyEntry` | ConsolidationAbstract | SR-Taxonomie |
| `typeDocument` | ConsolidationAbstract | Dokumenttyp (Vocab-Link) |
| `historicalTypeDocument` | ConsolidationAbstract | Historischer Typ |
| `legalResourceGenre` | ConsolidationAbstract | Erlass-Art — ⚠️ auf CC-Ebene leer (0/69'350), aber auf OC-Act-Ebene 99.6% befuellt |
| `responsibilityOf` | ConsolidationAbstract | Zustaendiges Amt — ⚠️ auf CC-Ebene leer (0/69'350), aber auf OC-Act-Ebene 47.4% befuellt |

**Aenderungen / Impacts (8 Praedikate):**

| Praedikat | Beschreibung |
|-----------|-------------|
| `impactToLegalResource` | Ziel der Aenderung (Artikel-URI) |
| `impactFromLegalResource` | Quelle der Aenderung |
| `legalResourceImpactHasDateEntryInForce` | Inkrafttreten der Aenderung |
| `legalResourceImpactHasType` | Art: Einfuegung / Aenderung / Aufhebung |
| `impactConsolidatedBy` | Consolidation die den Impact umsetzt |
| `impactToLegalResourceComment` | Freitext-Kommentar |
| `foreseenImpactToLegalResource` | Geplante Aenderung (0.8%, ignorierbar) |
| `informationSource` | Quellsystem: geschaeftsstaende / mutation / legiconso |

**Subdivisions (3 Praedikate):**

| Praedikat | Beschreibung |
|-----------|-------------|
| `legalResourceSubdivisionIsPartOf` | Elternteil (transitiv verwendbar mit `+`) |
| `legalResourceSubdivisionType` | Typ (Vocab-Link: artikel, kapitel, etc.) |
| `isPartOf` | Strukturelle Zugehoerigkeit |

**Zitationen (3 Praedikate):**

| Praedikat | Beschreibung |
|-----------|-------------|
| `citationFromLegalResource` | Quell-Subdivision |
| `citationToLegalResource` | Ziel-Subdivision |
| `descriptionFrom` | Beschreibungstext (**systematisch leer!**) |

**Vernehmlassungen (8 Praedikate):**

| Praedikat | Beschreibung |
|-----------|-------------|
| `consultationStatus` | Status (completed / open) |
| `eventStartDate` | Beginn |
| `eventEndDate` | Ende |
| `institutionInChargeOfTheEvent` | Federfuehrende Stelle (Departement) |
| `institutionInChargeOfTheEventLevel2` | Granulare Stelle (Staatssekretariat) |
| `isOpinionOf` | Stellungnahme von |
| `opinionIsAboutDraftDocument` | Stellungnahme betrifft Hauptentwurf |
| `opinionHasDraftRelatedDocument` | Alle zugehoerigen Dokumente (3.7× haeufiger) |

**Entwuerfe (7 Praedikate):**

| Praedikat | Beschreibung |
|-----------|-------------|
| `draftId` | Geschaeftsnummer |
| `parliamentDraftId` | Parlamentarische ID (Schluessel zu Curia Vista) |
| `draftHasLegislativeTask` | Verknuepfung zum Gesetzgebungsprozess |
| `processType` | Verfahrensart |
| `hasResultingLegalResource` | Resultierendes Gesetz |
| `hasSubTask` | Unteraufgaben (6 beim EnG) |
| `draftHasConsultation` | Verknuepfung zur Vernehmlassung |

**Amtliche Sammlung / OC (6 Praedikate):**

| Praedikat | Beschreibung |
|-----------|-------------|
| `publicationDate` | Publikationsdatum |
| `sequenceInTheYearOfPublication` | Laufnummer im Jahrgang |
| `legalResourcePublicationCompleteness` | Vollstaendigkeit (97.4% vollstaendig) |
| `legalResourceFamilyType` | Familie: BBl (50%) / AS (37%) / SR (13%) |
| `userFormat` | Verfuegbare Formate |
| `legalResourceWasPublishedByPublicationProcess` | Publikationsprozess (nur OC/FGA, 23'032 Verwendungen) |

**Staatsvertraege (10 Praedikate):**

| Praedikat | Beschreibung |
|-----------|-------------|
| `treatySignatureDate` | Unterzeichnungsdatum |
| `treatySignaturePlace` | Unterzeichnungsort |
| `bilateral` | Bilateral ja/nein |
| `treatyType` | Grundvertrag / Zusatzprotokoll / Aenderungsprotokoll |
| `treatySubject` | Sachgebiet |
| `treatyPartyCountry` | Vertragspartner-Laender |
| `approbationAct` | Genehmigungserlass |
| `treatyStatus` | Status |
| `treatyPartyOrganisation` | Beteiligte Organisation |
| `treatyDoc` | Vertragsdokument |

> **Regel J1.2:** Auf der ConsolidationAbstract-Ebene erscheinen nur 14 der 65 Praedikate. Die restlichen 51 sind auf verlinkten Knoten (Impacts, Citations, Subdivisions, etc.) verteilt.

---

## J2: FRBR-Kette

### J2.1 Die Kette zum Gesetzestext

```
ConsolidationAbstract  (= das abstrakte Gesetz, z.B. "Energiegesetz")
  │
  ├── [ausgehend] jolux:isRealizedBy → 4 Expressions (DE/FR/IT/RM)
  │
  └── [eingehend] ?cons jolux:isMemberOf <CA>
        │
        Consolidation  (= eine zeitliche Fassung, z.B. "Stand 01.04.2026")
          │
          ├── jolux:dateApplicability → "2026-04-01"
          │
          └── jolux:isRealizedBy → Expression (Sprachversion)
                │
                ├── jolux:language → DEU
                ├── jolux:title → "Energiegesetz vom 30. September 2016 (EnG)"
                │
                └── jolux:isEmbodiedBy → Manifestation
                      │
                      └── jolux:isExemplifiedBy → Download-URL (.xml)
```

> **ACHTUNG – FRBR-Richtung:** Die Beziehung ConsolidationAbstract → Consolidation laeuft **eingehend**: `?cons jolux:isMemberOf <CA>`, NICHT `<CA> jolux:isRealizedBy ?cons`. Letzteres liefert 0 Ergebnisse!

> **Regel J2.1:** Die FRBR-Kette ist der einzige Weg vom abstrakten Gesetz zum konkreten XML-Text. Sie ist produktionsreif und zuverlaessig.

### J2.2 SPARQL-Pattern fuer neueste Fassung

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>

SELECT ?url WHERE {
  ?cons jolux:isMemberOf <https://fedlex.data.admin.ch/eli/cc/2017/762> .
  ?cons jolux:dateApplicability ?date .
  ?cons jolux:isRealizedBy ?expr .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
  ?expr jolux:isEmbodiedBy ?manif .
  ?manif jolux:isExemplifiedBy ?url .
  FILTER(CONTAINS(STR(?url), "xml"))
}
ORDER BY DESC(?date) LIMIT 1
```

### J2.3 Manifestations-Formate

Die FRBR-Kette liefert verschiedene Formate. XML erkennt man mit `FILTER(CONTAINS(STR(?url), "xml"))` oder `jolux:format <.../file-type/XML>`.

| Sammlung | XML | PDF | DOC | HTML | Heruntergeladen |
|----------|-----|-----|-----|------|-----------------|
| **CC** | ✅ (ab ~2021) | ✅ | ❌ | ✅ | 3'409 XMLs |
| **OC** | ✅ (teilweise) | ✅ | ✅ | ✅ | 3'204 XMLs |
| **FGA** | ✅ (teilweise) | ✅ | ✅ | ✅ | 9'193 XMLs |

**Alle 3 Sammlungen haben XML-Manifestationen.** Der Unterschied liegt im Dokumenttyp:
- **CC-XMLs** sind AKN-Dokumente vom Typ `<act>` (konsolidiertes geltendes Recht)
- **OC-XMLs** sind AKN-Dokumente vom Typ `<act>` (Aenderungserlasse, chronologisch)
- **FGA-XMLs** sind AKN-Dokumente vom Typ `<doc>` oder `<bill>` (Botschaften, Berichte, Entwuerfe)

> **Regel J2.3:** Alle 3 Sammlungen liefern XML ueber die FRBR-Kette. CC = geltendes Recht, OC = Aenderungserlasse, FGA = Kontextdokumente. Nicht jeder einzelne Eintrag hat XML (z.B. der EnG-OC-Eintrag `eli/oc/2017/762` hat nur DOC+PDF), aber in der Breite sind tausende XMLs verfuegbar.

---

## J3: Datensemantik

### J3.1 Datum-Praedikate: Was tatsaechlich genutzt wird

| Praedikat | Verwendung | Praxis |
|-----------|-----------|--------|
| `dateEntryInForce` | 58'748 der 58'912 mit Status (100%) + 10'315 ohne Status | **Primaeres Startdatum** |
| `dateApplicability` | 3 Gesetze (0.004%) | **Phantom** – ignorieren |
| `dateNoLongerInForce` | 96% der abgelaufenen | **Primaeres Enddatum** |
| `dateEndApplicability` | 4% der abgelaufenen | Nur Sonderfaelle |
| `dateDocument` | Alle | Erlass-Datum (≠ Inkrafttreten) |

> **Regel J3.1:** Die dokumentierte Unterscheidung "in Kraft" vs. "anwendbar" ist theoretisch korrekt, aber praktisch irrelevant. `dateApplicability` wird bei 99.996% der Gesetze nicht benutzt.

### J3.2 Gueltigkeitspruefung (Gilt das Gesetz heute?)

```sparql
FILTER(
  !BOUND(?dateNoLongerInForce) || ?dateNoLongerInForce > NOW()
)
```

In seltenen Faellen (4%) kann `dateNoLongerInForce` sogar **vor** `dateEndApplicability` liegen (z.B. SR 916.350.18). Fuer absolute Korrektheit beide Felder pruefen:

```sparql
FILTER(
  (!BOUND(?dateNoLongerInForce) || ?dateNoLongerInForce > NOW())
  && (!BOUND(?dateEndApplicability) || ?dateEndApplicability > NOW())
)
```

### J3.3 In-Kraft-Status (empirisch 3 von 6 Werten genutzt)

| Code | Bedeutung | SPARQL-URI | Anzahl | Anteil |
|------|-----------|-----------|-------:|-------:|
| `0` | In Kraft | `enforcement-status/0` | 28'022 | 47.6% |
| `1` | Nicht mehr in SR | `enforcement-status/1` | 282 | 0.5% |
| `2` | Gegenstandslos | `enforcement-status/2` | **0** | 0% |
| `3` | Nicht mehr in Kraft | `enforcement-status/3` | 30'608 | 52.0% |
| `4` | Noch nicht in Kraft | `enforcement-status/4` | **0** | 0% |
| `5` | Sistiert | `enforcement-status/5` | **0** | 0% |
| — | **Kein Status gesetzt** | — | **10'479** | — |
| | **Total** | | **69'391** | |

⚠️ **10'479 ConsolidationAbstracts (15.1%) haben keinen `inForceStatus`.**
Diese verteilen sich ueber alle Dokumenttypen (5'425 VerordnungenBR, 2'044 DepartVO, 788 Int.bilateral, ...). Davon haben 10'315 ein `dateEntryInForce` — sie traten in Kraft, aber der Status wurde nie gesetzt. Die uebrigen 164 haben kein `dateEntryInForce`.
Der Zeitraum reicht von 1850 bis 2026 — es handelt sich also nicht um reine Neueintraege.
Fuer 6'532 dieser 10'479 existieren keine Consolidations.

> **Regel J3.3:** Status 2/4/5 sind im SKOS-Vokabular definiert, werden aber empirisch NICHT genutzt. Die eigentliche Luecke sind die 10'479 CAs ohne jeglichen Status — ein RAG-System muss `OPTIONAL { ?ca jolux:inForceStatus ?s }` verwenden, um diese nicht zu verlieren.

_Verifiziert: `03_data_structure/_verify_enforcement_status.py` + ad-hoc SPARQL (2026-04-04)_

### J3.4 titleShort ist unzuverlaessig

`titleShort` (Abkuerzung wie "EnG") ist **oft leer**. Alternative: Aus dem AKN-XML-Titel extrahieren via Regex-Muster `\(([A-Z][A-Za-z0-9]+)\)`.

> **Regel J3.4:** Nicht auf `titleShort` vertrauen. Abkuerzungen ggf. aus dem Volltitel parsen.

---

## J4: Subdivisions und Abdeckungsluecke

### J4.1 Die zentrale Erkenntnis: 8.5%-Abdeckung

JOLux kennt **nicht alle Teile** eines Gesetzes. Nur Elemente die mindestens einmal durch einen Impact (Aenderungserlass) betroffen waren, existieren als `LegalResourceSubdivision`.

**Empirische Abdeckung (EnG):**

| Element-Typ | Im AKN-XML | In JOLux | Abdeckung |
|-------------|-----------|----------|-----------|
| `<article>` (Artikel) | 105 | 63 | **60%** |
| `<paragraph>` (Absaetze) | 351 | 0 | **0%** |
| `<item>` (Aufzaehlungen) | 237 | 0 | **0%** |
| `<chapter>` (Kapitel) | 15 | 3 | **20%** |
| `<section>` (Abschnitte) | 6 | 0 | **0%** |
| **Gesamt eIds** | **779** | **66** | **8.5%** |

### J4.2 Abdeckung skaliert mit Alter

| Gesetz | Alter | JOLux-Abdeckung | Erklaerung |
|--------|-------|-----------------|-----------|
| **BV** (SR 101) | 1999 | **0.4%** | Alt, gross, wenige Aenderungen relativ |
| **OR** (SR 220) | 1912 | **3.1%** | Uralt, viele Artikel, manche geaendert |
| **EnG** (SR 730.0) | 2017 | **8.5%** | Jung, haeufig geaendert |

> **Regel J4.2:** Je aelter und stabiler ein Gesetz, desto weniger kennt JOLux davon. Wer "alle Artikel" via JOLux sucht, findet bestenfalls 60%, schlimmstenfalls 0.4%.

### J4.3 Was JOLux NICHT kennt

- **Absaetze (paragraphs):** 0% Abdeckung. JOLux modelliert keine Sub-Artikel-Struktur.
- **Aufzaehlungspunkte (items):** 0% Abdeckung.
- **Ungeaenderte Artikel:** 40% der Artikel (beim EnG) sind in JOLux absent – typischerweise Grundlagenbestimmungen (Art. 1 Zweck, Art. 4, Art. 11, etc.).
- **Abschnitte (sections):** 0% Abdeckung.
- **Gliederungsstufen (levels):** 0% Abdeckung.

> **Regel J4.3:** Die vollstaendige Inhaltsstruktur ist **ausschliesslich** ueber das AKN-XML verfuegbar. JOLux ist hier ein Lueckenkatalog, kein Vollspiegel.

### J4.4 Subdivision-Typen in JOLux (24 Werte)

`art` (Artikel), `chap` (Kapitel), `sec` (Abschnitt), `para` (Absatz), `tit` (Titel), `part` (Teil), `annex` (Anhang, **1'611 total**, davon 1'266 bei CC-CAs, 345 bei OC/FGA), `book` (Abteilung), `lvl` (Stufe), `preamb` (Ingress), `preface` (Vorspann), `maintext` (Textkoerper), `text` (Erlass), `dfin` (Schlussbestimmungen), `dtrans` (Uebergangsbestimmungen), `scope` (Geltungsbereich), u.a.

### J4.5b Subdivision-Zaehlung: Warum die Zahlen variieren

Die Subdivision-Anzahl fuer ein Gesetz haengt stark von der Query-Methode ab:

| Methode | EnG-Resultat | Erklaerung |
|---------|-------------|------------|
| Direkt vom CA (1 Hop) | **68** | Nur direkte Kinder |
| Transitiv ab CA (isPartOf+) | **68** | Kein Hierarchie-Unterbau |
| UNION CA + Consolidation-Pfade | **171** | Inkl. Consolidation-Datumsknoten |
| Nur mit subdivisionType | **81** | 63 Artikel + 14 Erlass + 3 Kapitel + 1 Textkoerper |

> **Regel J4.5b:** Fruehere Angaben (55/71/66/81) stammten von unterschiedlichen Query-Methoden und Datenzeitpunkten. Die Differenzen entstehen durch: (a) direkt vs. transitiv, (b) mit/ohne rdf:type-Filter, (c) UNION mit Consolidation-Pfad bringt Datumsknoten, (d) nicht alle Subdivisions haben einen subdivisionType. Verifiziert per `_verify_final_gaps.py`.

> **Regel J4.5 (Phase-06-Ergaenzung):** Die Subdivision-Anzahl variiert stark nach Dokumenttyp: von 296 (StGB) ueber 43 (Dringliches BG) bis 1 (Verordnungen, int. Texte). Bundesgesetze haben detaillierte Artikel-Unterteilung; Verordnungen oft nur den minimalen Erlass-Eintrag.

---

## J5: Vocabularies und Kodierungen

### J5.1 Umfang

**46 SKOS-Vokabular-Kataloge** mit insgesamt **49'184 Eintraegen**.

### J5.2 Top-10 Kataloge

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

### J5.3 Vocabulary-Aufloesung ist Pflicht

JOLux-Werte sind **opake URIs** wie `resource-type/21` oder `enforcement-status/0`. Ohne den SKOS-Katalog sind sie bedeutungslos.

```sparql
# Vocabulary-Label auflösen
SELECT ?label WHERE {
  <http://...vocabulary/resource-type/21> skos:prefLabel ?label .
  FILTER(LANG(?label) = "de")
}
```

> **Regel J5.3:** Jede RAG-Pipeline die JOLux-Daten nutzt, braucht eine Vocabulary-Aufloesung. Die 46 Kataloge sind hierfuer das Nachschlagewerk.

### J5.4 Empirisch verifizierte Kataloge

**Alle 46 Kataloge** wurden gegen den Live-Endpunkt verifiziert (`_verify_final_gaps.py`):

- **46/46** haben auflösbare Concepts (Stichproben-Test bestanden)
- **40/46** haben deutsche (DE) Labels
- **6 ohne DE-Labels** sind sprachspezifisch oder EU-Standards:
  - `legal-subject-theme-it`: nur IT (8'788 Eintraege)
  - `legal-subject-theme-fr`: nur FR (7'448 Eintraege)
  - `ELI LegalValueTable`: EN+FR (8 Eintraege)
  - `information-source`: nur EN (6 Eintraege)
  - `ELI InForceTable`: nur EN (3 Eintraege)
  - `license`: nur FR (1 Eintrag)

**7 Kataloge wurden zusaetzlich tief verifiziert** (Praedikat-Zuordnung, Werteverteilung):

| Katalog | Praedikat | Ergebnis |
|---------|-----------|----------|
| `resource-type` | `typeDocument` | 23 Codes, Labels OK |
| `enforcement-status` | `inForceStatus` | 3 von 6 genutzt, Labels OK |
| `legal-taxonomy` | `classifiedByTaxonomyEntry` | 10'132 CAs OHNE Eintrag, Labels OK |
| `impact-of-a-legal-resource-type` | `legalResourceImpactHasType` | **28 Typen** (Aenderung 56.5%, Inkrafttreten 16.4%, Aufhebung 8.7%), Labels OK |
| `subdivision-type` | `legalResourceSubdivisionType` | **18 Typen** (Erlass 91.5%, Artikel 5.4%, Anhang 0.5%), Labels OK |
| `legal-institution` | `responsibilityOf` | Top: ESTV, SECO, BLW — Labels OK |
| `country` | `treatyPartyCountry` | Top: EU, Frankreich, Deutschland — Labels OK |

> **Regel J5.4:** Alle 46 SKOS-Kataloge sind live auflösbar. 6 Kataloge liefern keine DE-Labels (sprachspezifisch/EU-Standard) — fuer diese muss die RAG-Pipeline auf EN/FR/IT-Labels ausweichen.

### J5.5 Wichtige Dokumenttypen (resource-type)

| Code | Typ | Anzahl in CC | Anteil |
|------|-----|-------------|--------|
| 21 | Bundesgesetz | 7'089 | 10.2% |
| 29 | Verordnung des Bundesrates | 27'964 | 40.3% |
| 26 | Departementsverordnung | 10'240 | 14.8% |
| 32 | Internationaler Rechtstext multilateral | 8'422 | 12.1% |
| 31 | Internationaler Rechtstext bilateral | 7'405 | 10.7% |
| 27 | Amtsverordnung | 3'385 | 4.9% |
| 23 | Botschaft BR | – | – |

---

## J6: Aenderungshistorie (Impacts)

### J6.1 Impact-Struktur

Jede Aenderung an einem Artikel ist als eigener `LegalResourceImpact`-Knoten erfasst:

```
LegalResourceImpact
  ├── impactFromLegalResource → OC-Erlass (Aenderungserlass)
  ├── impactToLegalResource → CC-Artikel (betroffene Stelle)
  ├── legalResourceImpactHasType → Art (Einfuegung/Aenderung/Aufhebung)
  ├── legalResourceImpactHasDateEntryInForce → Datum
  └── impactConsolidatedBy → Consolidation
```

> **Regel J6.1:** Die Kette `OC-Erlass → Impact → CC-Artikel` ist die formale Aenderungshistorie. "Wann und warum wurde Art. X geaendert?" ist damit beantwortbar.

### J6.2 Drei Quellsysteme (koexistierend)

| informationSource | Impacts | Anteil | Methode |
|-------------------|---------|--------|---------|
| `data-from-geschaeftsstaende` | 190'454 | 63.9% | ALT (Chronologie) |
| `data-from-mutation` | 80'206 | 26.9% | ALT (Modifikationen) |
| `data-from-legiconso` | 27'527 | 9.2% | NEU (strukturiert) |
| *(ohne Quelle)* | 8'339 | 2.7% | Nicht zugeordnet |

**Total: 306'526 Impacts.** 90.8% stammen aus den alten Systemen, 2.7% haben keine informationSource.

> **Hinweis:** Die Summe der 3 benannten Quellen (298'187) ist kleiner als das Total (306'526), weil 8'339 Impacts keiner informationSource zugeordnet sind. Die J6.3-Tabelle zaehlt anders (336'880), weil ein Impact sowohl Comment ALS AUCH Subdivision haben kann — dort wird nach Methode gezaehlt, nicht nach Impact-Knoten.

### J6.3 Freitext vs. strukturiert

> **Achtung:** Diese Tabelle zaehlt Impact-Methoden, nicht Impact-Knoten. Ein einzelner Impact kann sowohl Comment als auch Subdivision haben (85'817 Fälle), daher ist das Total hier (336'880) groesser als die 306'526 Impact-Knoten.

| Methode | Impacts | Beschreibung |
|---------|---------|-------------|
| Nur Comment (Freitext) | 38'701 | "Art. 5, 7, 12" als String |
| Nur Subdivision (strukturiert) | 212'362 | `LegalResourceSubdivision`-Knoten |
| Beide | 85'817 | Redundant erfasst |

### J6.4 Systembruch bei 2023

| Zeitraum | Dominante Methode | Bemerkung |
|----------|-------------------|----------|
| 2010–2022 | **NEU** (Subdivision) | Strukturiert |
| **2023–2026** | **ALT** (Comment) | Ueberraschende Umkehr! 15'000+/Jahr |
| 2027+ | ALT | Zukuenftig geplante Impacts |

> **Regel J6.4:** Ab 2023 dominiert die Freitext-Methode wieder. RAG-Systeme muessen Freitext-Parsing fuer "Art. 5, 7, 12"-Strings beherrschen, nicht nur strukturierte Subdivisions auswerten.

### J6.5 Geloeschte Artikel

JOLux kennt historisch aufgehobene Artikel, die im aktuellen AKN-XML nicht mehr existieren:
- **OR:** 36 aufgehobene Artikel (z.B. `art_274`, `art_274a-d`)
- **EnG:** 2 abstrakte Eintraege (`maintext_`, `text`)

> **Regel J6.5:** JOLux ist die einzige Quelle fuer die Existenz historisch geloeschter Artikel. Das aktuelle AKN-XML enthaelt sie nicht mehr.

---

## J7: Zitationen

### J7.1 Granularitaet

JOLux-Zitationen sind auf **Gesamttext-Ebene** (`/text`), nicht auf Artikelebene. Sie zeigen dass "Gesetz X zitiert irgendwo Gesetz Y", aber nicht wo.

### J7.2 descriptionFrom ist systematisch leer

Alle getesteten Zitationen haben `[Keine Beschreibung]`. Das Feld ist nicht befuellt.

### J7.3 JOLux-Zitationen vs. AKN-Referenzen

| Gesetz | AKN `<ref>` extern | JOLux Citations | Ueberschneidung |
|--------|--------------------|-----------------|-----------------|
| **BV** | 265 | 100 | **0** (0%) |
| **OR** | 286 | 99 | **75** (26%) |
| **EnG** | 37 | 46 | **20** (48%) |

> **Regel J7.3:** JOLux-Zitationen und AKN-Inline-Refs sind unterschiedliche Welten mit 0–48% Ueberlappung. Beide Quellen sind noetig. JOLux = formale, kuratierte Zitationen. AKN = alle im Text vorkommenden Verweise.

### J7.4 Duplikate pro Fassung

Jedes Gesetz hat mehrere Fassungen, und jede Fassung erzeugt eigene Citation-Eintraege → Redundanz. Bei Auswertung nach eindeutigen Quellgesetzen deduplizieren.

---

## J8: Amtliche Sammlung (OC/AS)

### J8.1 Rolle

Die Amtliche Sammlung dokumentiert die **Einzelaenderung** (chronologisch), waehrend CC den **aktuellen Gesamtstand** (konsolidiert) zeigt. Beide ergaenzen sich.

### J8.2 XML-Verfuegbarkeit

OC-Eintraege haben **teilweise AKN-XML** (3'204 heruntergeladene Dateien). Allerdings hat nicht jeder OC-Eintrag XML – manche liefern nur DOC/PDF (z.B. `eli/oc/2017/762`). OC-XMLs enthalten den **Aenderungserlasstext**, nicht den konsolidierten Gesamttext.

> **Regel J8.2:** Fuer den konsolidierten Gesamttext (geltendes Recht) immer den CC-Eintrag verwenden. OC-XMLs enthalten nur den einzelnen Aenderungserlass.

### J8.3 Praedikate

OC-Eintraege (`jolux:Act`) verwenden dasselbe Schema wie CC: `dateDocument`, `publicationDate`, `isPartOf` (Memorial), `typeDocument`, `sequenceInTheYearOfPublication`.

> **Hinweis:** `legalResourceGenre` und `responsibilityOf` existieren im Schema, sind aber empirisch nicht befuellt auf CC-Ebene (0/69'350). **Auf OC-Act-Ebene hingegen ist Genre zu 99.6% und Resp zu 47.4% befuellt.** Die Praedikate sind also OC-spezifisch, nicht CC-relevant.

### J8.4 Verknuepfung

Ein Aenderungsgesetz beeinflusst typischerweise mehrere CC-Gesetze → `jolux:legalResourceImpactHasType`-Kette.

### J8.5 Volumen

7'400–9'100 Acts/Jahr (2016–2020), Trend sinkend seit 2021.

---

## J9: Bundesblatt (FGA/BBl)

### J9.1 Dokumenttypen

| Genre | Anzahl | Anteil |
|-------|--------|--------|
| Andere (Botschaften, Berichte, Bekanntmachungen) | 93'680 | **95.2%** |
| Aenderungserlass | 3'595 | 3.7% |
| Grunderlass | 3'223 | 3.3% |
| Mantelerlass | 855 | 0.9% |

### J9.2 FGA-Relevanz fuer RAG

> **Regel J9.2:** 95% der FGA-Eintraege sind Kontextdokumente, keine Gesetzestexte. Nuetzlich fuer "Warum wurde dieses Gesetz erlassen?"-Fragen, aber nicht fuer geltendes Recht.

### J9.3 FGA-Struktur (empirisch verifiziert)

FGA-Dokumente (`jolux:Act` mit `/eli/fga/`) sind **strukturell anders als CC:**

| Eigenschaft | CC (ConsolidationAbstract) | FGA (Act) |
|-------------|---------------------------|-----------|
| FRBR-Kette | CA → Consolidation → Expr → Manif → URL | Act → Expr → Manif → URL (direkt) |
| Consolidation-Timeline | ✅ Mehrere Fassungen | ❌ Einzelpublikation |
| `legalResourceGenre` | ❌ Leer (0%) | ✅ Befuellt |
| `responsibilityOf` | ❌ Leer (0%) | ✅ Befuellt |
| `inForceStatus` | ✅ (bei 85%) | ❌ Nicht vorhanden |
| `historicalLegalId` (SR) | ✅ | ❌ Nicht vorhanden |
| Subdivisions | ✅ (1–296) | ❌ Keine |
| Impacts | ✅ | ❌ Keine |
| Zitationen | ✅ (0–11'496) | ❌ Keine |
| Sprachen | 3–5 (DE/FR/IT/EN/RM) | 3 (DE/FR/IT) |
| XML verfuegbar | ✅ | ✅ |

FGA hat 7/17 CC-Praedikate: `dateDocument`, `typeDocument`, `legalResourceGenre`, `responsibilityOf`, `publicationDate`, `legalResourceFamilyType`, `isRealizedBy`.

_Verifiziert: `06_test_understanding/_test_fga_doctypes.py` (2026-04-04)_

### J9.4 Volumen

3'274 – 6'228 Eintraege/Jahr, Trend sinkend seit 2019.

### J9.4 legalResourceFamilyType-Verteilung

| Familie | Anzahl | Anteil |
|---------|--------|--------|
| BBl (Bundesblatt) | 211'539 | 50.0% |
| AS (Amtliche Sammlung) | 155'737 | 36.8% |
| SR (Systematische Sammlung) | 55'962 | 13.2% |

---

## J10: Vernehmlassungen

### J10.1 Gesamtbestand

| Kennzahl | Wert |
|----------|------|
| Total Vernehmlassungen | **2'514** |
| Abgeschlossen | 2'302 (91.6%) |
| Laufend/Offen | 212 (8.4%) |

### J10.2 Phasen-Modell und Instanzen

Die Vernehmlassungs-Klassen und ihre Instanzzahlen:

| Klasse | Instanzen | Bedeutung |
|--------|----------|----------|
| `Consultation` | **2'514** | Vernehmlassungsverfahren |
| `ConsultationTask` | **6'279** | Aufgaben (Ø 2.5 pro Consultation) |
| `ConsultationPhase` | **2'459** | Durchfuehrungsphasen |
| `ConsultationPreparation` | **1'158** | Vorbereitungsdokumente |
| `ResultOfAConsultationPublication` | **1'789** | Ergebnisberichte |
| `PositionStatementPublication` | **873** | Stellungnahmen |

**Wichtig:** Die Verbindung Consultation ↔ ConsultationPhase laeuft NICHT direkt, sondern ueber `ConsultationTask` als Zwischenknoten. Eine direkte SPARQL-Abfrage `?phase ?rel ?consultation` liefert 0 Treffer.

**Status-Verteilung:**

| Status | Anzahl | Anteil |
|--------|--------|--------|
| Abgeschlossen | 2'302 | 91.6% |
| Abgeschlossen – abwarten Ergebnisbericht | 103 | 4.1% |
| Geplant | 36 | 1.4% |
| Laufend | 30 | 1.2% |
| Abgeschlossen – abwarten Stellungnahmen | 24 | 1.0% |
| Zurueckgezogen | 19 | 0.8% |

> **Regel J10.2:** Das Phasen-Modell ist kein linearer 4-Stufen-Prozess, sondern ein Graph: `Consultation ← ConsultationTask → ConsultationPhase`. Von 2'514 Consultations haben 2'459 eine Phase (97.8%). Tasks sind der zentrale Verknuepfungsknoten — verifiziert per `_verify_final_gaps.py`.

### J10.3 Level2-Institutionen

`institutionInChargeOfTheEventLevel2` (6'245 Verwendungen) ist die granulare zustaendige Stelle (z.B. "Staatssekretariat fuer internationale Finanzfragen" statt uebergeordnetes Departement). Fast 1:1 mit Level1 (6'279 = ConsultationTask-Anzahl).

### J10.4 RAG-Relevanz

> **Regel J10.4:** Vernehmlassungen liefern Kontext zur Entstehungsgeschichte, aber keine geltenden Rechtsnormen. Fuer "Warum wurde dieses Gesetz so formuliert?"-Fragen relevant, fuer "Was gilt heute?"-Fragen nicht.

---

## J11: Entwuerfe (Drafts)

### J11.1 Gesamtbestand

| Kennzahl | Wert |
|----------|------|
| Total Draft-Prozesse | **85'996** |
| Zeitraum | Ab ~1848 bis heute |

### J11.2 Schluesselattribute

- `parliamentDraftId` (z.B. "13.074") → Verknuepfung mit Curia Vista (Parlamentsdatenbank)
- `draftHasLegislativeTask` → Legislative Events dokumentieren den Gesetzgebungsprozess Schritt fuer Schritt
- Beim EnG: 6 LegislativeTasks mit je 1 Event (Botschaft → NR → SR → Schlussabstimmung → Referendum → Inkraftsetzung)

### J11.3 RAG-Relevanz

> **Regel J11.3:** Drafts betreffen den Entstehungsprozess, nicht das geltende Recht. Nuetzlich fuer "Wie kam dieses Gesetz zustande?"-Fragen. Die `parliamentDraftId` ist der Schluessel zu Curia Vista.

---

## J12: Staatsvertraege (Treaties)

### J12.1 Gesamtbestand

| Kennzahl | Wert |
|----------|------|
| Total Vertragsprozesse | **19'830** |
| Grundvertraege | 19'168 (96.7%) |
| Zusatzprotokolle | 337 |
| Aenderungsprotokolle | 325 |

### J12.2 Bilateral vs. Multilateral

| Typ | Anzahl | Anteil |
|-----|--------|--------|
| Bilateral | 6'283 | 31.7% |
| Multilateral | 13'222 | 66.7% |
| Unbekannt | 325 | 1.6% |

### J12.3 Top-5 Sachgebiete

1. Entwicklung und Zusammenarbeit (4'005)
2. Verkehr (2'415)
3. Zollwesen (2'163)
4. Steuern (1'892)
5. Sozialversicherung (1'654)

### J12.4 RAG-Relevanz

> **Regel J12.4:** Viele Staatsvertraege haben SR-Nummern (SR 0.xxx) und sind als konsolidierte Fassung im CC verfuegbar. Fuer voelkerrechtliche Fragen (Doppelbesteuerung, Sozialversicherung, Verkehr) unverzichtbar.

---

## J13: Mehrsprachigkeit

### J13.1 XML-Verfuegbarkeit

| Sprache | Gesetze mit XML | Bemerkung |
|---------|----------------|-----------|
| DEU | 5'854 | Vollstaendig |
| FRA | 5'854 | Vollstaendig |
| ITA | 5'853 | 1 Gesetz weniger (SR 0.101.2) |
| ENG | 290 | Nur ausgewaehlte |
| ROH | 85 | Raetoromanisch |

### J13.2 eId-Konsistenz: 100% identisch

| Sprache | Artikel | eIds | Textlaenge | Ratio zu DE |
|---------|---------|------|------------|-------------|
| DEU | 105 | 779 | 123'232 | 1.00 |
| FRA | 105 | 779 | 137'701 | **1.12** |
| ITA | 105 | 779 | 133'055 | **1.08** |

**779/779 eIds identisch** in allen 3 Sprachen – kein einziger Unterschied.

> **Regel J13.2:** eIds sind sprachinvariant. Cross-lingualer RAG (gleicher Chunk in verschiedenen Sprachen finden) ist trivial moeglich ueber eId-Matching.

### J13.3 Textlaengen-Unterschiede

Franzoesisch ist 12% laenger als Deutsch, Italienisch 8% laenger. Relevant fuer Token-Budgets bei LLM-Anfragen.

---

## J14: Temporale Versionierung

### J14.1 Consolidation-Timeline (EnG als Referenz)

13 zeitliche Fassungen von 2018-01-01 bis 2026-04-01:

| Phase | Datum-Beispiele | XML verfuegbar |
|-------|----------------|----------------|
| Fruehe Fassungen | 2018-01-01, 2018-05-15 | ❌ (nur PDF-A) |
| Ab ~2021 | 2021-01-01 ff. | ✅ |

**11 von 13 Consolidations haben XML.** Die 2 aeltesten nur als PDF-A.

### J14.1b Versionsanzahl nach Dokumenttyp (empirisch)

| Dokumenttyp | Docs | Ø Versionen | Min | Max |
|-------------|-----:|------------:|----:|----:|
| Bundesgesetz | 336 | 12.3 | 1 | 118 |
| Verordnung des Bundesrates | 867 | 9.1 | 1 | 189 |
| Internationaler Rechtstext multilateral | 937 | 7.3 | 1 | 91 |
| Dringliches Bundesgesetz | 4 | 7.2 | 1 | 22 |
| Departementsverordnung | 314 | 6.1 | 1 | 196 |
| Amtsverordnung | 262 | 4.6 | 1 | 83 |
| Internationaler Rechtstext bilateral | 2'163 | 1.5 | 1 | 35 |

> **Regel J14.1b:** Die Versionsanzahl ist stark typ-abhaengig. Bundesgesetze werden haeufig geaendert (Ø 12.3 Versionen), internationale bilaterale Texte selten (Ø 1.5). XML ab ~2021 gilt fuer ALLE Typen.

_Verifiziert: `03_data_structure/_verify_temporal_versioning.py` (2026-04-04)_

### J14.2 Versionsvergleich (EnG)

| Version | Artikel | Absaetze | Text (Zeichen) |
|---------|---------|----------|----------------|
| 2021-01-01 | 77 | 240 | 72'628 |
| 2024-01-01 | 87 | 274 | 88'766 |
| 2026-04-01 | 105 | 351 | 123'232 |

**Delta 2021 → 2026:** +28 Artikel, +111 Absaetze, +50'604 Zeichen (+70%).

> **Regel J14.2:** Historische Versionen sind ab ~2021 als XML abrufbar. "Was galt damals?"-Fragen sind beantwortbar. Fassungen vor ~2020 existieren nur als PDF-A.

### J14.3 SPARQL fuer bestimmten Stichtag

```sparql
SELECT ?url WHERE {
  ?cons jolux:isMemberOf <https://fedlex.data.admin.ch/eli/cc/2017/762> .
  ?cons jolux:dateApplicability ?date .
  FILTER(?date <= "2023-06-15"^^xsd:date)
  ?cons jolux:isRealizedBy ?expr .
  ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
  ?expr jolux:isEmbodiedBy ?manif .
  ?manif jolux:isExemplifiedBy ?url .
  FILTER(CONTAINS(STR(?url), "xml"))
}
ORDER BY DESC(?date) LIMIT 1
```

---

## J15: Gesetzestypen und Volumen

### J15.1 CC-Zusammensetzung

| Typ | Anzahl | Anteil |
|-----|--------|--------|
| Verordnung des Bundesrates | 27'964 | **40.3%** |
| Departementsverordnung | 10'240 | **14.8%** |
| Internationaler Rechtstext multilateral | 8'422 | 12.1% |
| Internationaler Rechtstext bilateral | 7'405 | 10.7% |
| **Bundesgesetz** | **7'089** | **10.2%** |
| Amtsverordnung | 3'385 | 4.9% |
| Erlass selbstaendiger Betriebe und Anstalten | 1'379 | 2.0% |
| Bundesbeschluss fak. Ref. (Andere) | 812 | 1.2% |
| Verordnung der Bundesversammlung | 448 | 0.6% |
| Vertraege zwischen Bund und Kantonen | 426 | 0.6% |
| Dringliches Bundesgesetz | 324 | 0.5% |
| Kantonsverfassung | 278 | 0.4% |
| Erlass von Kommissionen | 268 | 0.4% |
| Erlass der eidg. Gerichte | 257 | 0.4% |
| Einfacher Bundesbeschluss (andere) | 222 | 0.3% |
| Bundesbeschluss fak. Ref. (Vertraege) | 192 | 0.3% |
| Weitere 7 Typen (je <100) | ~239 | 0.3% |
| **Total** | **69'350** | **100%** |

> **Regel J15.1:** Bundesgesetze sind nur 10.2% des CC! Verordnungen dominieren mit 60%+. Ein RAG-System muss alle **23** Gesetzestypen beherrschen.

### J15.2 Annexe

**1'611 Subdivisions vom Typ 'annex'** (Anhaenge) sind in JOLux modelliert und ueber eIds zugaenglich.

### J15.3 Aeltestes Gesetz

Aeltestes Gesetz im CC: **1830** (SR 131.229, Kantonsverfassung). Die Zeitspanne ist groesser als erwartet.

---

## J16: Randpraedikate und Ignorierbare Felder

### J16.1 Ignorierbar fuer RAG

| Praedikat/Feld | Grund | Kennzahl |
|----------------|-------|----------|
| `foreseenImpactToLegalResource` | Nur 0.8% aller Impacts, ohne Typ/Datum | 2'598 vs. 306'520 |
| `dateApplicability` (auf CA-Ebene) | Phantom: 3 von 69'186 Gesetzen | 0.004% |
| `dateEndApplicability` | Nur 4% der abgelaufenen Gesetze | – |
| `descriptionFrom` (Zitationen) | Systematisch leer | 0% befuellt |
| `titleShort` | Oft leer | – |
| `cogni:*` (interne Praedikate) | Existieren NICHT im oeffentlichen Endpoint (verifiziert) | 0 Treffer |
| `dct:identifier` | Interner Dublin Core, Dossier-Nummer | – |

### J16.2 Undokumentierte Praedikate

Auf JOLux-Knoten existieren Praedikate aus fremden Namespaces:
- `cogni:firstPublicationDate`, `cogni:skipIndex` — **nicht im oeffentlichen Endpoint vorhanden** (0 Treffer bei direkter Abfrage, verifiziert 2026-04). Moeglicherweise nur in internen Graphen.
- `dct:identifier` (Dublin Core)
- `rdf:type` erscheint teilweise 28× (Quad-Store-Artefakt)

> **Regel J16.2:** `cogni:*`-Praedikate existieren nicht im oeffentlichen SPARQL-Endpoint. Sie sind fuer RAG irrelevant (empirisch bestaetigt).

### J16.3 Publikationsvollstaendigkeit

| Status | Anzahl | Anteil |
|--------|--------|--------|
| Vollstaendige Veroeffentlichung | 20'954 | **97.4%** |
| Textteil durch Verweis | 319 | 1.5% |
| Veroeffentlichung durch Verweis | 244 | 1.1% |

---

## J17: SPARQL-Patterns

### J17.1 Pflicht-Prefixes

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>
PREFIX xsd:   <http://www.w3.org/2001/XMLSchema#>
```

### J17.2 OPTIONAL ist Pflicht

Nicht alle Felder sind auf allen Knoten befuellt. Immer `OPTIONAL` verwenden:

```sparql
OPTIONAL { ?ca jolux:historicalLegalId ?sr . }
OPTIONAL { ?ca jolux:dateNoLongerInForce ?end . }
```

### J17.3 Transitive Closure fuer Subdivisions

```sparql
?sub jolux:legalResourceSubdivisionIsPartOf+ <ELI_URI> .
```

Das `+` traversiert die Hierarchie (Artikel ist Teil von Kapitel, Kapitel ist Teil von Gesetz).

### J17.4 Sprachfilter

```sparql
?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
```

Moegliche Werte: `DEU`, `FRA`, `ITA`, `ENG`, `ROH`.

### J17.5 Rate Limits

- Kein offizielles Rate-Limit, aber vorsichtig sein
- Timeout mindestens 30 Sekunden fuer komplexe Queries
- Immer `User-Agent` Header setzen

---

## J18: Schnittstelle JOLux ↔ AKN

### J18.1 Die 5 Schnittstellen-Typen

| # | Typ | Richtung | Beschreibung |
|---|-----|----------|-------------|
| 1 | `xml_url` | JOLux → AKN | FRBR-Kette liefert Download-URL |
| 2 | `subdivisions` | Bidirektional | eId-Abgleich (0.4–8.5% JOLux-Abdeckung) |
| 3 | `impacts_footnotes` | Komplementaer | JOLux = strukturiert (RDF), AKN = Prosatext (`<authorialNote>`) |
| 4 | `citations_refs` | Teilueberschneidung | JOLux = formal, AKN = inline `<ref>` (0–48% Overlap) |
| 5 | `eid_normalization` | Bruecke | `normalize_eid()` als gemeinsamer Kodierschluessel |

### J18.2 eId-Normalisierung (Pflicht!)

XML-eIds und JOLux-URIs verwenden leicht unterschiedliche Schreibweisen:

| XML (roh) | JOLux (normiert) | Regel |
|-----------|------------------|-------|
| `art_14_a` | `art_14a` | Unterstrich vor isoliertem Buchstaben entfernen |
| `chap_5_a` | `chap_5a` | Gleiche Regel |
| `art_14` | `art_14` | Keine Aenderung noetig |

```python
import re
def normalize_eid(eid: str) -> str:
    return re.sub(r'_([a-z])($|/)', r'\1\2', eid)
```

> **Regel J18.2:** Vor jedem Vergleich von eIds zwischen JOLux und AKN muss die Normalisierung angewendet werden. Verifiziert fuer 7 Dokumenttypen: BV, OR, EnG (Phase 05) + VO BR, DeptVO, AmtsVO, Int.bilateral (BS6). Bei 6 von 7 Typen liefert die Normalisierung zusaetzliche Matches.

### J18.2b Annexe im AKN-XML

JOLux-Annexe erscheinen im AKN-XML als **`<component>`-Elemente**, nicht als `<attachment>` oder `<componentRef>`. Die eId-Suffixe in JOLux (`annex_1`, `annex_2`) korrespondieren mit den Components im XML.

**Annex-Zahlen reconciled (`_verify_final_gaps.py`):**

| Methode | Anzahl | Erklaerung |
|---------|--------|------------|
| Alle annex-Subdivisions (total) | **1'611** | Gesamtzahl im System |
| Davon transitiv zu CA (CC) | **1'266** | 500 CAs haben Annexe |
| Nicht-CA-Annexe (OC/FGA) | **345** | Differenz = Annexe ausserhalb CC |

> Die fruehere Zahl "1'740" stammte aus einem aelteren Datenzeitpunkt. Aktuell verifiziert: 1'611 total, davon 1'266 bei CC.

### J18.3 Datenschichten-Modell

```
CC (geltendes Recht, konsolidiert)
  ↑ Impacts verknuepfen
OC (Aenderungen, chronologisch)
  ↑ hasResultingLegalResource
Drafts (Entstehungsprozess)
  ↑ draftHasConsultation
Consultations (politischer Prozess)
```

> **Regel J18.3:** Die 4 Schichten bilden die vollstaendige Lebensgeschichte eines Gesetzes: von der politischen Idee (Vernehmlassung) ueber den parlamentarischen Prozess (Draft) und die formale Publikation (OC) bis zum geltenden Recht (CC).

---

## J19: CC-Konstruktion und Publikations-Lebenszyklus

### J19.1 CC-URI-Konstruktion

Die CC-URI entsteht aus der BasicAct-URI durch Ersetzen des Sammlungspfads:

| Grundakt | CC-URI | Regel |
|----------|--------|-------|
| `eli/oc/YYYY/ID` | `eli/cc/YYYY/ID` | `oc` → `cc` |
| `eli/fga/YYYY/ID` | `eli/cc/YYYY/ID_fga` | `fga` → `cc` + Suffix `_fga` |

Empirisch: 99.5% der CAs basieren auf OC-Grundakten, 0.5% auf FGA-Grundakten (verifiziert ueber 69'045 CAs, `_verify_cc_construction.py`).

> **Regel J19.1:** Die CC-URI ist determinitisch aus der BasicAct-URI ableitbar. FGA-basierte CC-URIs erhalten den Suffix `_fga`.

### J19.2 CC ist NICHT rechtsverbindlich

Jeder CC-Eintrag (`ConsolidationAbstract`) verweist via `jolux:basicAct` auf den rechtsverbindlichen OC-Grundakt. Die CC ist die konsolidierte Darstellung, die OC ist die Quelle des geltenden Rechts.

> **Regel J19.2:** Die CC ist eine konsolidierte, nicht rechtsverbindliche Darstellung. Die rechtsverbindliche Quelle ist immer die OC (Amtliche Sammlung).

### J19.3 jolux:Memorial (Wochen-Bulletin)

`jolux:Memorial` ist die Klasse fuer die Wochen-Bulletins der OC und FGA. OC-Acts sind via `jolux:isPartOf` mit Memorial-Instanzen verknuepft.

| Kennzahl | Wert |
|----------|------|
| Memorial-Instanzen total | **238'107** |
| Zeitraum | 1849 bis 2026 |
| URI-Muster | `eli/collection/oc/YYYY/NN`, `eli/collection/fga/YYYY/NN` |

> **Regel J19.3:** OC-Acts sind in wöchentlichen Memorial-Bulletins gruppiert. Die Memorial-URI folgt dem Muster `eli/collection/{oc|fga}/YYYY/NN`.

### J19.4 Drei-Publikations-Lebenszyklus

Die drei Publikationssammlungen bilden den Lebenszyklus eines Gesetzes ab:

```
1. BBl/FGA (Botschaft, Referendum, Volksabstimmung)
     ↓ jolux:draftHasLegislativeTask → legislativeTaskHasResultingLegalResource
2. OC/AS  (Rechtsverbindliche Publikation)
     ↓ jolux:basicAct (invers)
3. CC/SR  (Konsolidierte Fassung)
```

Am Beispiel des EnG (SR 730.0):
- Draft: `eli/proj/2012/1295` (Gesch.-Nr. 13.074)
- BBl:   `eli/fga/2013/1476` (Botschaft), `eli/fga/2016/1642` (EnG-Text), `eli/fga/2017/284` (Volksabstimmung)
- OC:    `eli/oc/2017/762` (publiziert 2017-12-12)
- CC:    `eli/cc/2017/762` (SR 730.0, in Kraft)

> **Regel J19.4:** Der vollstaendige legislatorische Lebenszyklus ist ueber SPARQL nachvollziehbar: Draft → BBl/FGA → OC/AS → CC/SR. Dies beantwortet "Wie kam dieses Gesetz zustande?"-Fragen.

### J19.5 Drei-Achsen-Modell (FRBR-Erweiterung)

| Achse | Bedeutung | Eigenschaft |
|-------|-----------|------------|
| **Work** | Sprachagnostisch | Abstrakte Ressource (`ConsolidationAbstract`, `Act`) |
| **Expression** | Sprachspezifisch | Work + Sprache (`/de`, `/fr`, `/it`) |
| **Manifestation** | Formatspezifisch | Expression + Format (xml, pdf-a, html, docx) |

Verifiziert am EnG (Fassung 2026-04-01): **3 Sprachen × 4 Formate = 12 Manifestationen** pro Consolidation.

> **Regel J19.5:** Jede JOLux-Ressource existiert in 3 Achsen: Work (sprachagnostisch) → Expression (sprachspezifisch via `isRealizedBy`) → Manifestation (formatspezifisch via `isEmbodiedBy`). Die URL des physischen Dokuments liegt auf der Manifestation (`isExemplifiedBy`).

---

## J20: Phantom-Praedikate und Taxonomie-Bruecke

### J20.1 legalResourceLegalBasis ist ein Phantom

Das Praedikat `jolux:legalResourceLegalBasis` existiert in der JOLux-Ontologie, ist aber empirisch **nirgends befuellt** (0 Treffer auf CC- und OC-Ebene, verifiziert durch `_verify_dates_and_taxonomy.py`).

> **Regel J20.1:** `legalResourceLegalBasis` ist ein Phantom-Praedikat — in der Ontologie definiert, empirisch nicht genutzt. Fuer RAG ignorierbar.

### J20.2 dateEntryInForce vs dateApplicability

Zwei verschiedene Daten koennen divergieren:

| Datum | Bedeutung | Abdeckung |
|-------|-----------|-----------|
| `dateEntryInForce` | Beginn der rechtlichen Wirkung | 17'087 CAs |
| `dateApplicability` | Beginn der Anwendbarkeit | 55'981 Consolidations |

Empirisch bestaetigt: Divergenz von bis zu **927 Tagen** (SR 121.2). `dateEntryInForce` kann VOR `dateApplicability` liegen (Uebergangsperiode zur organisatorischen Vorbereitung).

> **Regel J20.2:** `dateEntryInForce` (Inkrafttreten) und `dateApplicability` (Anwendbarkeit) sind zwei verschiedene Daten die bis zu ~2.5 Jahre divergieren koennen. Fuer juristische Praezisionsfragen muessen beide beachtet werden.

### J20.3 Taxonomie als Bruecke fuer Cross-Law-RAG

`jolux:classifiedByTaxonomyEntry` verknuepft Gesetze mit hierarchischen Rechtsgebiets-Kategorien:

| Kennzahl | Wert |
|----------|------|
| CAs mit Taxonomie | **59'218** von 69'350 (**85.4%**) |
| Verschiedene Taxonomie-Eintraege | **9'027** |
| Hierarchisch | Ja (via `skos:broader`) |

Beispiel: EnG → "Energiegesetz vom 30. September 2016" → Parent: "Energie im Allgemeinen". Ueber die Parent-Kategorie koennen alle verwandten Gesetze im Energierecht gefunden werden.

> **Regel J20.3:** `classifiedByTaxonomyEntry` ist die thematische Bruecke fuer Cross-Law-RAG. 85.4% der CAs haben eine hierarchische Taxonomie-Zuordnung. Ueber `skos:broader` kann von einem spezifischen Gesetz zum uebergeordneten Rechtsgebiet navigiert werden, um thematisch verwandte Gesetze zu finden.

### J20.4 Consultation-URI-Muster

| Muster | Bestandteil | Beispiel |
|--------|------------|---------|
| `eli/dl/proj/YYYY/ID/cons_N` | dl=draft legislation, proj=project | `eli/dl/proj/2022/59/cons_1` |

100% der Consultations folgen diesem Muster (Stichprobe 50, `_verify_dates_and_taxonomy.py`).

### J20.5 Draft-Dokument-Typ-Vokabular

Die Vernehmlassungsdokumente sind ueber nummerische Typ-Codes klassifiziert:

| Code | Bedeutung | Dokumente |
|------|-----------|----------:|
| 11 | Vernehmlassungsvorlage (Entwurf) | 3'143 |
| 12 | Erlaeuternder Bericht | 2'331 |
| 14 | Adressatenliste | 1'909 |
| 21 | Stellungnahmen | 1'150 |
| 31 | Ergebnisbericht | 1'882 |

Superkategorien: 10 = ConsultationPhase, 20 = Stellungnahmen, 30 = Ergebnis.

> **Regel J20.5:** Die Codes des Draft-Dokument-Typ-Vokabulars folgen einer Superkategorie-Logik (10er=Phase, 20er=Antworten, 30er=Ergebnis). Die wichtigsten Einzelcodes sind 11, 12, 14, 21, 31.

---

## Zusammenfassung: Die 17 wichtigsten Regeln

| # | Regel | Referenz |
|---|-------|---------|
| 1 | JOLux liefert Metadaten, nicht Gesetzestext. AKN-XML liefert den Text. | J0.1 |
| 2 | Die FRBR-Kette (`CA → Cons → Expr → Manif → URL`) ist der Weg zum XML. Richtung beachten: `?cons isMemberOf <CA>`. Alle 3 Sammlungen (CC/OC/FGA) haben XMLs. | J2.1 |
| 3 | JOLux kennt nur 0.4–8.5% der Textstruktur. Absaetze: 0%. Die vollstaendige Struktur liefert nur das AKN-XML. | J4.1 |
| 4 | `dateApplicability` ist ein Phantom (0.004%). `dateEntryInForce` und `dateNoLongerInForce` genuegen. | J3.1 |
| 5 | Vocabulary-URIs sind opak – ohne SKOS-Lookup (46 Kataloge, 49'184 Eintraege, **alle 46 verifiziert**) nutzlos. 6 Kataloge nur EN/FR/IT. | J5.3, J5.4 |
| 6 | Drei Quellsysteme fuer Impacts koexistieren (ALT 90.8%, NEU 9.2%). Freitext-Parsing noetig. | J6.2 |
| 7 | JOLux-Zitationen und AKN-Referenzen ueberlappen nur 0–48%. Beide Quellen sind noetig. | J7.3 |
| 8 | eIds sind sprachinvariant (100% identisch DE/FR/IT). Cross-lingualer RAG ist trivial. | J13.2 |
| 9 | Bundesgesetze sind nur 10.2% des CC. Verordnungen dominieren (60%+). 23 Dokumenttypen total. | J15.1 |
| 10 | Historische Versionen sind ab ~2021 als XML abrufbar. Aeltere nur als PDF-A. Versionsanzahl ist typ-abhaengig (BG: Ø 12.3, Int.bilateral: Ø 1.5). | J14.2, J14.1b |
| 11 | `legalResourceGenre` und `responsibilityOf` sind auf CC-Ebene leer (0/69'350), aber auf OC-Act-Ebene befuellt (Genre 99.6%, Resp 47.4%). | J1.2 |
| 12 | 10'479 CAs (15%) haben keinen `inForceStatus`. Nur 3 der 6 Status-Werte sind empirisch genutzt (0/1/3). OPTIONAL-Klausel bei Status-Abfragen ist Pflicht. | J3.3 |
| 13 | FGA ist strukturell anders als CC: Keine Consolidation-Timeline, keine Subdivisions/Impacts/Zitationen, aber Genre/Resp SIND befuellt. | J9.3 |
| 14 | CC ist NICHT rechtsverbindlich. Die OC (Amtliche Sammlung) ist die Quelle des geltenden Rechts. CC-URI ist aus BasicAct-URI determinitisch ableitbar. | J19.1, J19.2 |
| 15 | `legalResourceLegalBasis` ist ein Phantom-Praedikat (0 Treffer CC+OC). In der Ontologie definiert, empirisch nicht genutzt. | J20.1 |
| 16 | `dateEntryInForce` und `dateApplicability` koennen bis zu 927 Tage divergieren. Beide Daten beachten. | J20.2 |
| 17 | `classifiedByTaxonomyEntry` ist die thematische Bruecke fuer Cross-Law-RAG (85.4% Abdeckung, 9'027 hierarchische Kategorien via `skos:broader`). | J20.3 |
