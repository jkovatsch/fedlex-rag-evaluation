# Rulebook XML/AKN — Fedlex AKN 3.0 Strukturwissen

> Empirisch verifiziert auf **15'807 XML-Dateien** (3'409 CC + 3'204 OC + 9'193 FGA + 1 Micro).
> Alle Zahlen stammen aus `_comprehensive_akn_analysis.py`, `_close_gaps.py`, `_xsd_vs_empirisch.py`, `_blind_spots.py` und `_frbr_cross_ref.py` (06_complete_analysis).
> XSD-Abgleich gegen `akomantoso30.xsd` (AKN 3.0, OASIS Standard 29.08.2018).
> Kein Parse-Fehler in der gesamten Datenbasis.
> **Dataset ist rein Deutsch (DE)** — 100% aller Dateien haben `FRBRlanguage/@language="de"`.

---

## X0: Ueberblick und Datenbasis

### X0.1 Sammlungen und Dateizahlen

| Sammlung | Dateien | Groesse | Elemente | Textzeichen | eIds |
|----------|---------|---------|----------|-------------|------|
| **CC** (Classified Compilation) | 3'409 | 116.2 MB | 2'346'569 | 59'585'940 | 299'447 |
| **OC** (Official Compilation) | 3'204 | 79.2 MB | 1'789'121 | 26'667'297 | 134'659 |
| **FGA** (Federal Gazette) | 9'193 | 127.8 MB | 1'602'498 | 72'365'701 | 162'393 |
| **Micro** (Einzeldokument EnG) | 1 | 0.2 MB | 3'826 | 117'498 | 779 |
| **TOTAL** | **15'807** | **323.5 MB** | **5'742'014** | **158'736'436** | **597'278** |

### X0.2 Was ist AKN 3.0?

Akoma Ntoso (AKN) 3.0 ist ein OASIS-Standard fuer die Strukturierung von Gesetzestexten als XML.
Fedlex verwendet ausschliesslich den Namespace `http://docs.oasis-open.org/legaldocml/ns/akn/3.0`.

> **Regel X0.2:** Alle 15'807 Dateien sind gueltige AKN 3.0 XMLs. Kein einziger Parse-Fehler.

### X0.3 Abgrenzung zu JOLux

| Aspekt | JOLux (SPARQL/RDF) | AKN (XML) |
|--------|---------------------|-----------|
| **Inhalt** | Metadaten, Relationen, Impacts | Volltext, Struktur, Markup |
| **Textabdeckung** | 0% (kein Gesetzestext) | 100% (voller Text) |
| **Strukturtiefe** | 0.4–8.5% der Textstruktur | 100% der Textstruktur |
| **Aenderungshistorie** | Impact-RDF (306'526 Datensaetze) | `<mod>/<quotedStructure>` inline |
| **Sprachen** | URI-basiert (sprachinvariant) | 1 Datei = 1 Sprache (100% DE im Dataset) |
| **Zugang** | SPARQL-Endpoint (live) | Datei-Download (via FRBR-Kette) |

> **Regel X0.3:** AKN liefert den **Text**, JOLux liefert die **Metadaten**. Beide ergaenzen sich.
>
> **Regel X0.3b (GAP C1 CLOSED):** Das gesamte XML-Dataset ist **monolingual Deutsch**. Alle 15'806 XML-Dateien (ohne Micro) haben `FRBRlanguage/@language="de"`. FR/IT/RM-Versionen sind nicht im Download enthalten.

---

## X1: Dokumenttypen und Envelope

### X1.1 Einziger Dokumenttyp: `<act>`

Alle 15'807 Dateien verwenden denselben Dokumenttyp:

```xml
<akomaNtoso xmlns="http://docs.oasis-open.org/legaldocml/ns/akn/3.0">
  <act name="publicLaw">
    <meta>...</meta>
    <preface>...</preface>
    <preamble>...</preamble>
    <body>...</body>        <!-- oder <mainBody> -->
  </act>
</akomaNtoso>
```

- Dokumenttyp: `act` — **100%** aller Dateien
- name-Attribut: `publicLaw` — **100%** aller Dateien
- Kein `<doc>`, `<bill>`, `<amendment>`, `<judgment>` als Root-Dokumenttyp (direkt unter `<akomaNtoso>`)
- `<doc>` existiert 5'195×, aber **ausschliesslich** innerhalb `<component>` (GAP C2 verifiziert: 0 ausserhalb)

> **Regel X1.1:** Es gibt nur einen Dokumenttyp. Jede Datei ist `<act name="publicLaw">`. Kein Sonderfall-Handling noetig.

### X1.2 Top-Level-Struktur

| Element | CC | OC | FGA | Bedeutung |
|---------|----|----|-----|-----------|
| `<meta>` | 100% | 100% | 100% | FRBR-Identifikation |
| `<preface>` | 100% | 100% | 100% | Titel, SR-Nummer |
| `<preamble>` | 99.9% | 99.9% | 28.1% | Rechtsgrundlage, Erwaegungen |
| `<body>` | 88.5% | 90.0% | 49.3% | Haupttext (EINZIGER Body-Typ auf act-Ebene) |
| `<conclusions>` | 0% | 0% | 0% | Schlussbestimmungen — nicht verwendet |
| `<attachments>` | 0% | 0% | 0% | Anhaenge — nicht als Element |

**KORREKTUR (GAP I1 CLOSED):** `<mainBody>` erscheint **NIEMALS** als direktes Kind von `<act>`. Alle Body-Elemente auf act-Ebene sind `<body>`. `<mainBody>` existiert ausschliesslich innerhalb `<component>/<doc>`. Die urspruengliche Analyse hatte wegen fehlender Parent-Filterung falsche body/mainBody-Prozentsaetze berichtet.

**5'378 Dateien (34%) haben keinen Body auf act-Ebene** — sie bestehen nur aus `<meta>` + `<preface>` + optional `<preamble>`. Nur 2 davon haben `<components>` — die restlichen 5'376 sind **Metadaten-Stubs** ohne Textinhalt.

> **Regel X1.2:** Nicht jede Datei hat einen Body. 34% sind body-los und enthalten typischerweise **keinen Text** — es sind Metadaten-Stubs (alte Dokumente, Staatsvertraege). Components existieren fast ausschliesslich in Dateien MIT Body (als Anhaenge).

---

## X2: FRBR-Metadaten im `<meta>`-Block

### X2.1 Identifikation

```xml
<meta>
  <identification source="#ch.bk">
    <FRBRWork>
      <FRBRthis value="/eli/cc/2017/762"/>
      <FRBRuri value="/eli/cc/2017/762"/>
      <FRBRdate date="2018-01-01" name="Erlass"/>
      <FRBRauthor href="#ch.bk"/>
      <FRBRcountry value="ch"/>
      <FRBRnumber value="SR 730.0"/>
      <FRBRname xml:lang="de" value="Energiegesetz"/>
      <FRBRauthoritative value="true"/>
    </FRBRWork>
    <FRBRExpression>
      <FRBRthis value="/eli/cc/2017/762/de"/>
      <FRBRuri value="/eli/cc/2017/762/de"/>
      <FRBRlanguage language="de"/>
    </FRBRExpression>
    <FRBRManifestation>
      <FRBRthis value="/eli/cc/2017/762/de/xml"/>
      <FRBRformat value="xml"/>
    </FRBRManifestation>
  </identification>
  <references>
    <TLCOrganization eId="ch.bk" href="..." showAs="Bundeskanzlei"/>
    <TLCRole eId="rightsHolder" href="..." showAs="Rechteinhaber"/>
    <!-- ggf. TLCReference fuer Verweise -->
  </references>
</meta>
```

### X2.2 Extrahierbare Metadaten

| Feld | XPath | Beispiel |
|------|-------|---------|
| ELI-URI | `//FRBRuri/@value` (FRBRWork) | `/eli/cc/2017/762` |
| SR-Nummer | `//FRBRnumber/@value` | `SR 730.0` |
| Titel (DE) | `//FRBRname[@xml:lang='de']/@value` | `Energiegesetz` |
| Sprache | `//FRBRlanguage/@language` | `de` |
| Erlass-Datum | `//FRBRdate[@name='Erlass']/@date` | `2018-01-01` |
| Format | `//FRBRformat/@value` | `xml` |
| Autor | `//TLCOrganization/@showAs` | `Bundeskanzlei` |

> **Regel X2.2:** Diese 7 Felder sind die essenziellen Metadaten fuer jeden Chunk. Sie sind in JEDER Datei vorhanden (100%).

---

## X3: Preface und Preamble

### X3.1 Preface (Titelblock)

```xml
<preface>
  <p>
    <docNumber>SR 730.0</docNumber>
    <docTitle>Energiegesetz (EnG)</docTitle>
  </p>
</preface>
```

- Vorhanden in **100%** aller Dateien (CC/OC/FGA)
- Enthaelt: `docNumber` (3'849×), `docTitle` (16'910×)
- Typisch 2–4 `<p>`-Elemente

### X3.2 Preamble (Rechtsgrundlage)

```xml
<preamble>
  <p>Die Bundesversammlung der Schweizerischen Eidgenossenschaft,</p>
  <p>gestützt auf die Artikel 64, 64bis, 65, 74 und 85 Ziffer 1 der Bundesverfassung
    <authorialNote placement="bottom" marker="1">
      [SR <ref href="/eli/cc/1999/404">101</ref>]
    </authorialNote>,
  </p>
  <p>nach Einsicht in die Botschaft des Bundesrates vom ...,</p>
  <p>beschliesst:</p>
</preamble>
```

- CC: **99.9%** | OC: **99.9%** | FGA: **28.1%**
- FGA hat selten eine Preamble (Botschaften/Berichte brauchen keine Rechtsgrundlage)
- Enthaelt typisch `<ref>`-Verweise auf SR-Nummern und `<authorialNote>` fuer Fussnoten

> **Regel X3.2:** Preamble ist fuer CC/OC quasi-universal, fuer FGA optional. Als Chunk-Einheit: Preamble = 1 Chunk pro Dokument.

---

## X4: Body-Hierarchie und Dokumentmuster

### X4.1 Body-Typ (KORRIGIERT)

**KORREKTUR:** Die urspruengliche Analyse zeigte zwei Body-Typen (`<body>` und `<mainBody>`). Verifizierung mit Parent-Filterung (GAP I1) ergab: `<mainBody>` existiert **NIEMALS** auf act-Ebene.

| Typ | Bedeutung | CC | OC | FGA |
|-----|-----------|----|----|-----|
| `<body>` | Einziger Body-Typ auf act-Ebene | 88.5% | 90.0% | 49.3% |
| Keiner | Body-los (Metadaten-Stub) | 11.5% | 10.0% | 50.7% |

`<mainBody>` kommt nur innerhalb `<component>/<doc>` vor (2 Dateien im gesamten Dataset).

**Cross-Tabulation body_type × pattern (GAP I1 CLOSED):**

| body_type | STRUCTURED | FLAT_ART | LEVEL | AMENDMENT | OTHER | NO_BODY |
|-----------|-----------|----------|-------|-----------|-------|---------|
| `<body>` | 434 | 3'712 | 5'512 | 544 | 226 | 0 |
| keiner | 0 | 0 | 0 | 0 | 0 | 5'378 |

### X4.2 Dokumentmuster-Klassifikation

| Muster | Gesamt | CC | OC | FGA | Beschreibung |
|--------|--------|----|----|-----|-------------|
| **STRUCTURED** (chap+art) | 435 (2.8%) | 309 (9.1%) | 73 (2.3%) | 52 (0.6%) | Kapitel → Abschnitte → Artikel |
| **FLAT_ARTICLES** (art only) | 3'712 (23.5%) | 2'524 (74.0%) | 426 (13.3%) | 762 (8.3%) | Nur Artikel, keine Kapitel |
| **LEVEL_BASED** | 5'514 (34.9%) | 135 (4.0%) | 2'189 (68.3%) | 3'190 (34.7%) | Generische `<level>`-Hierarchie |
| **NO_BODY** | 5'376 (34.0%) | 392 (11.5%) | 322 (10.0%) | 4'662 (50.7%) | Nur Meta + Preface + Components |
| **AMENDMENT** | 544 (3.4%) | 0 | 152 (4.7%) | 392 (4.3%) | Nur `<mod>`-Elemente |
| **OTHER** | 226 (1.4%) | 49 (1.4%) | 42 (1.3%) | 135 (1.5%) | Body ohne Artikel/Level |

> **Regel X4.2:** Es gibt **5 Dokumentmuster**, nicht eines. Ein Chunker braucht 5 Strategien:
> 1. STRUCTURED: Chunk = Artikel mit Kapitel/Abschnitt-Kontext
> 2. FLAT_ARTICLES: Chunk = Artikel
> 3. LEVEL_BASED: Chunk = Level-Einheit
> 4. NO_BODY: Chunk = Component-Dokument
> 5. AMENDMENT: Chunk = quotedStructure-Block

### X4.3 CC-Dominanzmuster

CC ist zu **74% FLAT_ARTICLES** — das sind Gesetze mit Artikeln aber ohne uebergeordnete Kapitelstruktur. Nur 9.1% haben die volle Hierarchie (Kapitel → Abschnitt → Artikel).

### X4.4 OC = Level-Dokumente

OC ist zu **68.3% LEVEL_BASED** — Aenderungserlasse verwenden generisches `<level>` statt benannter Hierarchie-Ebenen. 28.6% haben `<mod>/<quotedStructure>` fuer Artikelaenderungen.

### X4.5 FGA = Ueberwiegend body-los

Ueber die Haelfte der FGA-Dateien (50.7%) sind **NO_BODY** — sie enthalten nur `<components>`. Das sind Botschaften, Berichte und Anhaenge.

---

## X5: Hierarchie-Elemente (Empirische Zahlen)

### X5.1 Gesamtverteilung

| Element | CC | OC | FGA | Total | Beschreibung |
|---------|----|----|-----|-------|-------------|
| `paragraph` | 107'220 | 35'667 | 27'327 | **170'565** | Absaetze (innerhalb Artikel) |
| `article` | 51'329 | 9'971 | 8'709 | **70'114** | Artikel |
| `level` | 8'977 | 11'389 | 23'821 | **44'188** | Generische Hierarchie-Ebene |
| `section` | 3'323 | 1'755 | 719 | **5'803** | Abschnitt |
| `container` | 2'405 | 1'991 | 605 | **5'002** | Generischer Container |
| `chapter` | 1'950 | 599 | 411 | **2'975** | Kapitel |
| `title` | 693 | 75 | 89 | **857** | Titel (oberste Gliederung) |
| `subdivision` | 527 | 65 | 67 | **659** | Unterteilung |
| `part` | 285 | 74 | 14 | **373** | Teil |
| `book` | 1 | 0 | 0 | **1** | Abteilung (nur ZGB) |

### X5.2 Artikel-Statistik pro Datei

| Sammlung | Min | Max | Median | Mean | OHNE Artikel |
|----------|-----|-----|--------|------|-------------|
| CC | 0 | 228 | 11 | 15.1 | 576 (16.9%) |
| OC | 0 | 157 | 0 | 3.1 | 2'705 (84.4%) |
| FGA | 0 | 296 | 0 | 0.9 | 8'379 (91.1%) |

> **Regel X5.2:** Die meisten OC- und FGA-Dateien haben **keine Artikel**. Artikel-basiertes Chunking greift nur fuer CC (83.1% haben Artikel) und muss fuer OC/FGA durch Level/Component-Chunking ergaenzt werden.

### X5.3 Verschachtelungstiefe

| Sammlung | Min | Max | Median-Bereich |
|----------|-----|-----|---------------|
| CC | 5 | 21 | 10–12 |
| OC | 5 | 24 | 9–12 |
| FGA | 5 | 22 | 5–7 |

Die tiefste Verschachtelung (24) findet sich bei OC-Dokumenten mit komplexen Amendment-Strukturen.

---

## X6: Text-Elemente und Inline-Markup

### X6.1 Text-Elemente

| Element | Total | Beschreibung |
|---------|-------|-------------|
| `<p>` | **1'481'735** | Absatz (mit abstand haeufigster Tag) |
| `<content>` | **186'697** | Textinhalt eines Absatzes |
| `<blockList>` | **72'969** | Aufzaehlung |
| `<item>` | **233'363** | Listeneintrag |
| `<listIntroduction>` | **44'718** | Einleitung einer Liste |
| `<intro>` | **1'060** | Einleitung |

### X6.2 Inline-Elemente

| Element | Total | Beschreibung |
|---------|-------|-------------|
| `<ref>` | **83'710** | Querverweise (auf andere ELI-URIs) |
| `<authorialNote>` | **77'349** | Fussnoten (Aenderungshistorie) |
| `<b>` | **155'792** | Fett |
| `<i>` | **113'448** | Kursiv |
| `<sup>` | **32'438** | Hochgestellt |
| `<sub>` | **7'204** | Tiefgestellt |
| `<inline>` | **14'174** | Generisches Inline |
| `<span>` | **6'736** | Span |

### X6.3 Tabellen

| Element | Total |
|---------|-------|
| `<table>` | **21'836** |
| `<tr>` | **216'831** |
| `<td>` | **981'890** |
| `<th>` | **35'036** |

Tabellen-Praesenz pro Sammlung: CC 73.8%, OC 90.9%, FGA 51.8%.

> **Regel X6.3:** Tabellen sind **extrem haeufig** (CC: 74%, OC: 91% der Dateien). Ein Chunker muss Tabellen erkennen und als Einheit beibehalten — nicht zeilenweise aufteilen.

### X6.4 `<authorialNote>` = Aenderungshistorie

```xml
<authorialNote placement="bottom" marker="1">
  Fassung gemäss Ziff. I des BG vom 21. Juni 2019, in Kraft seit 1. Jan. 2021
  (<ref href="/eli/oc/2020/752">AS 2020 752</ref>).
</authorialNote>
```

77'349 Fussnoten in der gesamten Datenbasis. Sie enthalten die Aenderungshistorie als Prosatext und `<ref>`-Verweise auf OC-Eintraege.

**Detailanalyse (GAP I6 CLOSED):**
- **71.3%** der Notes enthalten mindestens einen `<ref>`
- **28.7%** ohne `<ref>` (reine Prosa-Anmerkungen)
- Median-Textlaenge: **30 Zeichen** (kurz!), Max: 2'887 Zeichen
- `placement`-Attribut: **100% absent** (Attribut fehlt komplett — XSD-Violation: XSD erlaubt nur `side|left|right|bottom|inline`)

> **Regel X6.4:** `<authorialNote>` ist semantisch wertvoll (Aenderungshistorie). 71% enthalten `<ref>`-Verweise. Typisch sehr kurz (30 Zeichen Median). Bei RAG-Chunking: im Chunk behalten, aber als Kontext markieren, nicht als Haupttext.

---

## X7: Amendments (`<mod>` / `<quotedStructure>`)

### X7.1 Vorkommen

| Sammlung | Dateien mit `<mod>` | Anteil |
|----------|---------------------|--------|
| CC | 31 | 0.9% |
| OC | 916 | **28.6%** |
| FGA | 694 | 7.5% |
| **Total** | **1'641** | **10.4%** |

Total `<mod>`-Elemente: **12'481**

### X7.2 Struktur

```xml
<mod>
  <quotedStructure>
    <article eId="art_15">
      <num>Art. 15</num>
      <heading>Neuer Titel</heading>
      <paragraph eId="art_15/para_1">
        <num>1</num>
        <content><p>Neuer Text des Artikels.</p></content>
      </paragraph>
    </article>
  </quotedStructure>
</mod>
```

Jeder `<mod>` enthaelt genau einen `<quotedStructure>` mit dem neuen Wortlaut.

**Verifizierung (GAP I3 CLOSED):** Alle **12'481** `<mod>`-Elemente haben **exakt 1** `<quotedStructure>`. Kein einziger mit 0 oder 2+. Die 1:1-Beziehung ist **100% bestaetigt**.

**Root-Elemente in `<quotedStructure>` (KORREKTUR):**
- `<paragraph>`: **11'935** (95.6%) — Einzelne Absaetze werden geaendert
- `<subdivision>`: **53** (0.4%) — Unterteilungen werden geaendert
- Andere: **493** (3.9%)

> **Achtung:** Das Original-Beispiel zeigte `<article>` als Root in `<quotedStructure>`, die Daten zeigen aber **fast ausschliesslich `<paragraph>`**.

> **Regel X7.2:** OC-Dokumente sind primaer Aenderungserlasse. 28.6% enthalten `<mod>`-Bloecke. Die 1:1-Beziehung mod:quotedStructure ist garantiert. In 95.6% der Faelle wird ein einzelner `<paragraph>` geaendert, nicht ein ganzer Artikel.

---

## X8: Components (Body-lose Dokumente)

### X8.1 Umfang

| Element | Total |
|---------|-------|
| `<components>` | **2'700** |
| `<component>` | **5'195** (alle `<doc>`-Elemente bestaetigt innerhalb `<component>`, GAP C2) |

**KRITISCHE KORREKTUR (GAP I2 CLOSED):** Die 5'378 body-losen Dateien haben fast **KEINE** Components! Nur **2 von 5'378** NO_BODY-Dateien enthalten `<components>`. Components existieren primaer in Dateien **MIT** `<body>` — als Anhaenge zu Gesetzen, nicht als Ersatz fuer den Body.

### X8.2 Component-Dokumente

Innerhalb von `<component>` liegt ein `<doc>` mit eigenem `<mainBody>` (nicht `<body>`!). Die 2 NO_BODY-Dateien mit Components haben `<doc name="annex">`.

**Namens-Attribut in Component-`<doc>` (Top 5):** `annex` (haeufigster Name)

> **Regel X8.2:** Components sind **Anhaenge zu bestehenden Gesetzen**, nicht Ersatz fuer body-lose Dateien. Body-lose Dateien sind typisch Metadaten-Stubs (alte Staatsvertraege, Reglemente). Ein Chunker muss Components innerhalb von body-haltigen Dateien finden, nicht bei body-losen.

### X8.3 CC NO_BODY Identitaet (GAP C3 CLOSED)

392 CC-Dateien ohne Body. Analyse nach Titelmustern:

| Kategorie | Anzahl | Anteil |
|-----------|--------|--------|
| Andere | 244 | 62.2% |
| Staatsvertraege (Abkommen, Uebereinkommen, Protokoll) | 89 | 22.7% |
| Reglemente | 31 | 7.9% |
| Verordnungen | 16 | 4.1% |
| Beschluesse | 6 | 1.5% |
| Anhaenge | 4 | 1.0% |
| Gesetze | 2 | 0.5% |

Beispiele: `0.631.242.349.1 Dichiarazione addizionale del 30 luglio/18 agosto 1897`, `0.274.181.721 Erklaerung vom 29. November 1900`. Viele mit franzoesischen/italienischen Titeln trotz `FRBRlanguage=de`. Typisch Dokumente vor 1960.

> **Regel X8.3:** CC-NO_BODY-Dateien sind **historische Stubs** — keine inhaltlich relevanten Gesetze fuer heutiges RAG. Sicher ignorierbar.

---

## X9: eId-System

### X9.1 Gesamtzahlen

Total eIds: **597'278** ueber alle 15'807 Dateien.

### X9.2 eId-Praefix-Muster

| Praefix | Total | Beispiel |
|---------|-------|---------|
| `art` | **311'673** | `art_14`, `art_14a`, `art_14/para_1` |
| `annex` | **80'645** | `annex_1`, `annex_1/lvl_1` |
| `lvl` | **52'352** | `lvl_1`, `lvl_1/lvl_2` |
| `mod` | **39'252** | `mod_1`, `mod_2` |
| `list` | **18'073** | `list_1` |
| `ch.bk` | **15'810** | Bundeskanzlei-Referenz |
| `publisher` | **15'810** | Herausgeber-Referenz |
| `rightsHolder` | **15'810** | Rechteinhaber |
| `sec` | **4'959** | `sec_1`, `chap_1/sec_2` |
| `chap` | **3'299** | `chap_1`, `chap_2` |

### X9.3 eId-Notation

```
art_14                    → Artikel 14
art_14a                   → Artikel 14a (bis-Artikel)
art_14/para_1             → Artikel 14, Absatz 1
art_14/para_1/lbl_a       → Artikel 14, Absatz 1, Buchstabe a
chap_1                    → Kapitel 1
chap_1/sec_2              → Kapitel 1, Abschnitt 2
annex_1                   → Anhang 1
lvl_1                     → Level 1 (generisch)
```

### X9.4 eId-Normalisierung (JOLux-Bruecke)

XML-eIds und JOLux-URIs verwenden leicht unterschiedliche Schreibweisen:

```python
import re
def normalize_eid(eid: str) -> str:
    return re.sub(r'_([a-z])($|/)', r'\1\2', eid)
```

| XML (roh) | JOLux (normiert) |
|-----------|------------------|
| `art_14_a` | `art_14a` |
| `chap_5_a` | `chap_5a` |
| `art_14` | `art_14` (keine Aenderung) |

> **Regel X9.4:** Vor jedem eId-Vergleich zwischen AKN-XML und JOLux muss `normalize_eid()` angewendet werden. Verifiziert fuer 7 Dokumenttypen.

---

## X10: Textlaengen und Chunking-Dimensionen

### X10.1 Textzeichen pro Datei

| Sammlung | Min | Max | Median | Mean |
|----------|-----|-----|--------|------|
| CC | 212 | 425'018 | 9'681 | 17'479 |
| OC | 0 | 353'106 | 1'636 | 8'323 |
| FGA | 24 | 1'887'180 | 850 | 7'872 |

### X10.2 Textzeichen pro Artikel (KORRIGIERT, GAP I4 CLOSED)

Tatsaechliche Messung an **70'009 Artikeln** (nicht Durchschnitt aus Datei-Totals):

| Sammlung | Artikel | Min | Max | Median | Mean | Std |
|----------|---------|-----|-----|--------|------|-----|
| CC | 51'329 | 7 | 40'376 | **551** | 818 | 925 |
| OC | 9'971 | 6 | 13'112 | **600** | 865 | 882 |
| FGA | 8'709 | 6 | 43'094 | **598** | 1'008 | 1'516 |

**Verteilung (CC):**
| Bereich | Anzahl | Anteil |
|---------|--------|--------|
| <200 Zeichen | 6'198 | 12.1% |
| 200–500 | 17'224 | 33.6% |
| 500–1'000 | 14'868 | 29.0% |
| 1'000–2'000 | 9'300 | 18.1% |
| 2'000–5'000 | 3'483 | 6.8% |
| 5'000+ | 256 | 0.5% |

> **Regel X10.2 (KORRIGIERT):** Artikel enthalten im Median **~550 Zeichen** (~140 Tokens), nicht ~850 wie zuvor fehlerhaft berichtet. 62.6% aller CC-Artikel liegen zwischen 200 und 1'000 Zeichen. Der Mean (~818) ist deutlich hoeher wegen wenigen sehr langen Artikeln.

### X10.3 Dateigroessen-Verteilung

| Sammlung | Min | Max | Median | Mean |
|----------|-----|-----|--------|------|
| CC | 3'186 B | 2.1 MB | 20.6 KB | 35.7 KB |
| OC | 3'218 B | 1.0 MB | 8.5 KB | 25.9 KB |
| FGA | 2'816 B | 2.3 MB | 4.5 KB | 14.6 KB |

Groesste Datei: FGA 2025/515 (2.3 MB, 1.9M Textzeichen, 0 Artikel — Botschaftstext).

---

## X11: Querverweise (`<ref>`)

### X11.1 Gesamtzahlen

Total `<ref>`-Elemente: **83'710**

| Sammlung | Refs | Refs/Datei |
|----------|------|-----------|
| CC | 29'447 | 8.6 |
| OC | 23'229 | 7.3 |
| FGA | 30'682 | 3.3 |

### X11.2 Ref-Struktur (KORRIGIERT, GAP C4 CLOSED)

Analyse aller **83'358** `<ref>`-Elemente:

| href-Muster | Anzahl | Anteil | Beispiel |
|-------------|--------|--------|----------|
| `https://fedlex.data.admin.ch/eli/...` | 58'511 | 70.2% | `https://fedlex.data.admin.ch/eli/cc/1999/404` |
| leer (kein href) | 12'490 | 15.0% | `<ref>101</ref>` |
| `https://fedlex.data.admin.ch/...` (andere) | 6'304 | 7.6% | Vocabulary-URIs, SKOS-Kataloge |
| Externe HTTP | 5'447 | 6.5% | `https://www.admin.ch/...`, etc. |
| `https://www.fedlex.admin.ch/eli/...` | 474 | 0.6% | Frontend-ELI-URI |
| Andere | 132 | 0.2% | Sonstige |

**KORREKTUR (VERIFIZIERT):** Die href-Attribute enthalten **absolute** `https://fedlex.data.admin.ch/eli/...`-URIs (70.2%) plus 0.6% `www.fedlex.admin.ch/eli/` = **70.8% ELI-URIs** total. 15% der Refs haben kein href-Attribut. 7.6% verweisen auf andere Fedlex-Ressourcen (Vocabulary, SKOS-Kataloge), 6.5% auf externe URLs.

Pro Sammlung: CC 99.6% http × OC 67.0% http + 32.4% leer × FGA 82.6% http + 15.9% leer.

> **Regel X11.2:** `<ref>`-Elemente verweisen primaer via absolute `https://fedlex.data.admin.ch/eli/...`-URIs auf andere Fedlex-Dokumente. **15% der Refs haben kein href** — die Zielangabe steckt dann nur im Ref-Text (z.B. "Art. 5").

---

## X12: Unbekannte und proprietaere Tags

### X12.1 Unbekannte Tags (81 Stueck)

Die Analyse fand 81 Tags die nicht im AKN 3.0 Standard definiert sind. Hauptkategorien:

| Kategorie | Beispiele | Anzahl Tags |
|-----------|----------|-------------|
| **SVG-Grafiken** | `svg`, `path`, `rect`, `g`, `circle`, `defs`, `clipPath`, `line`, `ellipse`, `tspan`, `use` | 11 |
| **MathML** | `mi`, `mn`, `mo`, `mrow`, `mfrac`, `msub`, `msup`, `msubsup`, `mtext`, `munderover` | 10 |
| **Fedlex-proprietaer** | `signature`, `placeholder`, `block`, `notation`, `type`, `heading-info`, `h1`, `h5`, `foreign-block` | ~15 |
| **JOLux-Metadaten** | `isMemberOf`, `isPartOf`, `isRealizedBy`, `isEmbodiedBy`, `typeDocument`, `dateDocument`, `legalResourceGenre`, etc. | ~18 |
| **Office/Word-Artefakte** | `smartTagPr`, `moveFromRangeStart`, `moveFromRangeEnd`, `del`, `delText` | 5 |
| **Sonstiges** | `RDF`, `altLabel`, `prefLabel`, `transitional`, `proviso` | ~10 |

### X12.2 Haeufigste proprietaere Tags

| Tag | Vorkommen | Bedeutung |
|-----|----------|-----------|
| `placeholder` | 6'524 | Platzhalter fuer dynamische Inhalte |
| `block` | 5'005 | Generischer Block |
| `signature` | 1'289 | Unterschriftsblock |
| `prefLabel` | 1'029 | SKOS-Label (eingebettet) |
| `text` | 520 | Generischer Text |
| `notation` | 349 | Klassifikationscode |
| `type` | 273 | Typ-Annotation |
| `h1` | 180 | HTML-Ueberschrift |

> **Regel X12.2:** 81 nicht-AKN-Tags kommen vor, sind aber selten (ausser `placeholder` und `block`). Fuer Chunking: ignorieren oder als Text extrahieren. SVG/MathML muessen als Einheit beibehalten werden.

---

## X13: Sammlungs-Spezifika

### X13.1 CC (Classified Compilation — Geltendes Recht)

- **3'409 Dateien**, 116.2 MB
- **74% FLAT_ARTICLES** (das Standardmuster fuer Gesetze)
- 51'329 Artikel (Median 11 pro Datei)
- 73.8% haben Tabellen
- 99.9% haben Preamble
- Nur 0.9% haben `<mod>` (konsolidierte Fassungen, Aenderungen bereits eingearbeitet)
- Tiefste Hierarchie: `book > part > title > chapter > section > article > paragraph`

> **Regel X13.1:** CC-Dateien sind das primaere Ziel fuer legal RAG. Sie enthalten den **geltenden Gesetzestext** in verlaesslich artikelbasierter Struktur.

### X13.2 OC (Official Compilation — Aenderungserlasse)

- **3'204 Dateien**, 79.2 MB
- **68.3% LEVEL_BASED** (generische Hierarchie)
- **28.6% haben `<mod>`** (Aenderungsbloecke)
- 84.4% haben **keine Artikel** (Aenderungserlasse aendern Artikel, enthalten aber selbst wenige)
- 90.9% haben Tabellen

> **Regel X13.2:** OC-Dokumente sind Aenderungserlasse. Fuer RAG: Nicht den OC-Text chunken, sondern die `<quotedStructure>`-Bloecke extrahieren — das sind die neuen Artikel-Fassungen.

### X13.3 FGA (Federal Gazette — Botschaften/Berichte)

- **9'193 Dateien**, 127.8 MB (groesste Sammlung)
- **50.7% NO_BODY** (Anhaenge, Botschaftsteile)
- 91.1% haben **keine Artikel**
- 28.1% haben Preamble
- Groesste Einzeldatei: 2.3 MB (FGA 2025/515)
- `<level>` statt `<article>` dominiert (23'821 Levels)

> **Regel X13.3:** FGA-Dokumente beantworten "Warum?"-Fragen (Botschaften, Berichte), nicht "Was gilt?"-Fragen. Chunking: Level-basiert oder Component-basiert. Grosse Dateien muessen gesplittet werden.

---

## X14: Chunking-Strategie (Empfehlung)

### X14.1 Primaere Chunk-Einheit: Artikel

Fuer CC-Dateien mit Artikeln (83.1% der CC-Dateien):

```
CHUNK = <article eId="art_N">
  Inhalt: <num> + <heading> + alle <paragraph>/<content>/<p>
  Kontext: Kapitel/Abschnitt-Pfad aus Vorfahren-eIds
  Metadaten: SR-Nummer, Titel, ELI-URI, Sprache, Datum
  Fussnoten: <authorialNote> beibehalten
  Inline: <b>/<i>/<ref> zu Plaintext flatten
```

Median-Chunk-Groesse: **~550 Zeichen** (~140 Tokens)

### X14.2 Fallback-Strategien

| Muster | Strategie | Betroffene Dateien |
|--------|-----------|-------------------|
| FLAT_ARTICLES | Chunk = Artikel | 3'712 (23.5%) |
| STRUCTURED | Chunk = Artikel + Kontext | 435 (2.8%) |
| LEVEL_BASED | Chunk = Level-Einheit | 5'514 (34.9%) |
| NO_BODY | Chunk = Component/Doc | 5'376 (34.0%) |
| AMENDMENT | Chunk = quotedStructure | 544 (3.4%) |
| OTHER | Chunk = `<p>`-Elemente | 226 (1.4%) |

### X14.3 Kontext-Metadaten pro Chunk

| Feld | Quelle | Beispiel |
|------|--------|---------|
| `sr_number` | `FRBRnumber/@value` | `SR 730.0` |
| `title` | `FRBRname/@value` | `Energiegesetz` |
| `eli_uri` | `FRBRuri/@value` | `/eli/cc/2017/762` |
| `language` | `FRBRlanguage/@language` | `de` |
| `date` | `FRBRdate/@date` | `2018-01-01` |
| `section_path` | Vorfahren-eIds | `chap_3 > sec_2` |
| `eid` | `@eId` | `art_15` |
| `collection` | Dateipfad | `cc` |

### X14.4 Spezialfaelle

1. **Tabellen:** Als Einheit im Chunk behalten (nicht zeilenweise trennen)
2. **Sehr lange Artikel** (>2'000 Zeichen): Am Absatz (`<paragraph>`) splitten
3. **`<authorialNote>`:** Beibehalten, als Kontext markieren
4. **SVG/MathML:** Als Einheit beibehalten oder skippen
5. **FGA-Anhaenge** (`-an`-Suffix): Auf Section/Table-Ebene chunken

> **Regel X14.4:** Das Chunking ist ein 5-Strategien-Problem, nicht ein 1-Strategie-Problem. 66% der Dateien brauchen **kein** Artikel-Chunking.

---

## X15: Qualitaetsmerkmale

### X15.1 Parse-Fehler

**0 Parse-Fehler** in 15'807 Dateien. Die XML-Qualitaet ist exzellent.

### X15.2 Tag-Konsistenz

- 147 unique Tags total
- 66 AKN-Standard-Tags
- 81 proprietaere/fremde Tags (SVG, MathML, Fedlex-spezifisch)
- Kein Tag-Chaos: Die proprietaeren Tags sind konsistent benannt

### X15.3 eId-Konsistenz (KORRIGIERT, GAP I5 CLOSED)

- 597'278 eIds total
- Konsistentes Praefix-Schema (`art_`, `chap_`, `sec_`, `annex_`, `lvl_`)
- **842 Dateien** haben doppelte eIds (9'304 doppelte Eintraege total)
- Betroffen: aeltere Dateien (vor 1960), typisch bei `annex_u1/lvl_u1`, `list_u2/lbl_tab`
- Beispiel: `eli_cc_1951_646_...`: `list_u2/lbl_tab` 29× doppelt

> **Regel X15.3 (KORRIGIERT):** Die eId-Eindeutigkeit ist **NICHT garantiert**. 842 von 15'806 Dateien (~5.3%) haben doppelte eIds. Ein eId-basiertes Lookup muss Duplikate abfangen. Betrifft primaer aeltere Gesetze mit komplexen Anhang-Strukturen.

---

## Zusammenfassung: Die 11 wichtigsten Regeln

| # | Regel | Referenz |
|---|-------|---------|
| 1 | Alle 15'807 Dateien sind `<act name="publicLaw">`. Kein Sonderfall-Handling noetig. | X1.1 |
| 2 | 34% der Dateien sind body-los — das sind **Metadaten-Stubs** (alte Staatsvertraege, Reglemente), nicht inhaltsreiche Dokumente. Nur 2 haben `<components>`. | X1.2, X8.2 |
| 3 | Es gibt 5 Dokumentmuster (STRUCTURED, FLAT_ARTICLES, LEVEL_BASED, NO_BODY, AMENDMENT). Ein Chunker braucht 5 Strategien. | X4.2 |
| 4 | CC = 74% FLAT_ARTICLES (Gesetze). OC = 68% LEVEL_BASED (Aenderungserlasse). FGA = 51% NO_BODY (Stubs). | X13.1–X13.3 |
| 5 | Median-Artikelgroesse: **~550 Zeichen** (~140 Tokens). Kompaktere Chunks als erwartet. | X10.2 |
| 6 | 91% der OC-Dateien und 91% der FGA-Dateien haben **keine Artikel**. Artikel-Chunking allein ist unzureichend. | X5.2 |
| 7 | Tabellen sind extrem haeufig (CC: 74%, OC: 91%). Median: 1 Zeile, Max: 5'308 Zeilen. Als Einheit beibehalten. | X6.3, M4 |
| 8 | 77'349 `<authorialNote>` — 71% mit `<ref>`, Median 30 Zeichen, placement absent (XSD-Violation). | X6.4 |
| 9 | eId-Normalisierung ist Pflicht fuer JOLux-Abgleich: `art_14_a` → `art_14a`. 842 Dateien haben Duplikate. | X9.4, X15.3 |
| 10 | Dataset 100% Deutsch. Refs verweisen via `https://fedlex.data.admin.ch/eli/...` (70.8% ELI), 15% ohne href, 7.6% andere Fedlex-URIs. | X0.3b, X11.2 |
| 11 | Vor dem Chunking MUSS ein Hollowing-Schritt durchgefuehrt werden: Eltern-Elemente erhalten Platzhalter, nur Blatt-Elemente behalten Volltext. Ohne Hollowing 87% Redundanz. | X20.1 |

---

## X16: Zusaetzliche Analyse-Ergebnisse (Gap Closure)

### X16.1 Temporale Verteilung (GAP I7 CLOSED)

FRBRdate-Attribute pro Datei:
- `jolux:dateDocument`: 15'806 (100%) — Erlass-/Dokumentdatum
- `jolux:publicationDate`: 12'397 (78.5%) — Publikationsdatum
- `jolux:dateEntryInForce`: 6'562 (41.5%) — Inkrafttreten
- `jolux:dateApplicability`: 3'409 (21.6%) — nur CC

**Zeitspannen:**
- CC: **1852 – 2033** (Schwerpunkt 2000er/2010er)
- OC: **1990 – 2028** (fast alles 2020er)
- FGA: **2005 – 2204** (1 Ausreisser, fast alles 2020er)

CC deckt 170+ Jahre Schweizer Recht ab. OC/FGA nur die juengsten Jahrzehnte.

### X16.2 FGA `-an` Suffix (GAP M1 CLOSED)

3'888 FGA-Dateien (42.3%) haben einen `-an` Suffix im Dateinamen:
- **71.5% NO_BODY** — bestaetigt: `-an` = Anhang-Stubs
- **28.5% LEVEL_BASED** — einige Anhaenge haben Level-Inhalt

Nicht-an FGA-Dateien: 39.2% LEVEL_BASED, 35.6% NO_BODY, 14.4% FLAT_ARTICLES.

### X16.3 blockList-Verschachtelung (GAP M3 CLOSED)

| Tiefe | Dateien |
|-------|---------|
| 1 | 5'627 |
| 2 | 2'227 |
| 3 | 244 |
| 4 | 21 |

2'492 Dateien haben verschachtelte blockLists (Tiefe > 1). Maximal 4 Ebenen tief. Chunker muss verschachtelte Listen als Einheit behandeln.

### X16.4 Tabellen-Dimensionen (GAP M4 CLOSED)

21'836 Tabellen analysiert:
- **Zeilen:** Median=1, Mean=9.9, Max=5'308
- **Spalten:** Median=2, Mean=2.7, Max=36
- **75.3%** aller Tabellen haben nur 1–5 Zeilen (Kopfzeile + wenige Datenzeilen)
- **1.6%** haben 100+ Zeilen — diese muessen beim Chunking gesplittet werden

### X16.5 `<container>` Parent-Kontext (GAP M5 CLOSED)

| Parent | Anzahl | Anteil |
|--------|--------|--------|
| `<preface>` | 4'913 | 98.2% |
| `<td>` | 66 | 1.3% |
| Andere | 22 | 0.4% |

`<container>` ist de facto ein **Preface-Element** — 98% kommen in `<preface>` vor. Nicht fuer Body-Strukturierung verwendet.

### X16.6 Proprietaere Tag-Kontexte (GAP M6 CLOSED)

**`<placeholder>` (6'524x):**
- **96.5%** in `<num>` — Platzhalter fuer Artikelnummern
- **3.4%** in `<p>` — Platzhalter fuer Textinhalte

**`<block>` (5'005x):**
- **99.98%** in `<container>` — also indirekt in `<preface>`

> **Regel X16.6:** Proprietaere Tags sind kontextuell klar: `placeholder` = Nummern-Platzhalter in `<num>`, `block` = Preface-Container. Kein Risiko fuer unerwartete Strukturbrueche.

---

## Gap-Closure-Status

Alle Gaps geschlossen:

| Gap | Schwere | Status | Ergebnis |
|-----|---------|--------|----------|
| C1 | CRITICAL | CLOSED | 100% Deutsch — monolinguales Dataset |
| C2 | CRITICAL | CLOSED | Alle 5'195 `<doc>` in `<component>` — 0 ausserhalb |
| C3 | CRITICAL | CLOSED | 392 CC-NO_BODY = historische Stubs (22.7% Staatsvertraege) |
| C4 | CRITICAL | CLOSED | 70.8% ELI-URIs (`fedlex.data.admin.ch/eli/`), 7.6% andere Fedlex-URIs, 15% leer |
| I1 | IMPORTANT | CLOSED | `<mainBody>` NIE auf act-Ebene. Nur `<body>`. |
| I2 | IMPORTANT | CLOSED | Nur 2 NO_BODY-Dateien mit Components (nicht 5'376) |
| I3 | IMPORTANT | CLOSED | 100% der 12'481 mods haben exakt 1 quotedStructure |
| I4 | IMPORTANT | CLOSED | Artikellaenge Median 551 Zeichen (nicht 850) |
| I5 | IMPORTANT | CLOSED | 842 Dateien mit doppelten eIds (9'304 Duplikate) |
| I6 | IMPORTANT | CLOSED | 71.3% Notes mit ref, Median 30 Zeichen, placement absent (nicht "none") |
| I7 | IMPORTANT | CLOSED | CC 1852–2033, OC 1990–2028, FGA 2005–2204 |
| M1 | MINOR | CLOSED | `-an` Suffix = 71.5% NO_BODY (Anhang-Korrelation) |
| M3 | MINOR | CLOSED | Max blockList-Tiefe = 4, 2'492 Dateien verschachtelt |
| M4 | MINOR | CLOSED | Median 1 Zeile/Tabelle, 75.3% haben 1–5 Zeilen |
| M5 | MINOR | CLOSED | 98.2% container in preface |
| M6 | MINOR | CLOSED | placeholder→num (96.5%), block→container (99.98%) |

---

## X17: XSD-Abgleich — Schema-Violations und Nutzungsprofil

> Quelle: `_xsd_vs_empirisch.py` — Systematischer Abgleich aller 15'806 Dateien gegen AKN 3.0 XSD (`akomantoso30.xsd`).

### X17.1 Schema-Violations (5 Kategorien)

| ID | Violation | Anzahl | Schwere | Beschreibung |
|----|-----------|--------|---------|--------------|
| V1 | `<ref>` ohne `href` | 12'490 (15.0%) | MAJOR | XSD definiert `href` als **required** (`xsd:anyURI`). Fedlex setzt es bei 15% aller Refs nicht. Zielangabe steckt nur im Text ("Art. 5"). |
| V2 | `authorialNote` ohne `placement` | 77'190 (100%) | MAJOR | XSD erlaubt Enum `{side, left, right, bottom, inline}`. Fedlex setzt das Attribut **nie**. |
| V3 | Ungueltige `@status`-Werte | 98 | MINOR | `annex` (92×) und `signature` (6×) sind nicht im XSD-Enum `{removed, temporarilyRemoved, translated, editorial, edited, verbatim, incomplete, unknown, undefined, ignored}`. |
| V4 | Nicht-AKN-Elemente | 10'917 (74 Typen) | INFO | SVG-Elemente (in `<foreign>`), MathML (`<mi>`, `<mrow>`, `<mo>`, `<mn>`), SKOS (`<prefLabel>`, `<altLabel>`, `<notation>`), OOXML (`<AlternateContent>`, `<Choice>`, `<Fallback>`), HTML (`<h1>` 180× in 54 Dateien). Alle in `<foreign>`-Kontext oder `<mainBody>` (doc-Ebene). |
| V5 | `td`/`th` mit direktem Text | 27 | MINOR | XSD erlaubt in `<td>`/`<th>` nur Block-Elemente (Text muss in `<p>` stehen). 27 von 1'016'926 verletzen dies. |

**Body-Schema-Verletzung (implizit):** `<body>` (Typ `bodyType`) erlaubt laut XSD **nur** Hierarchie-Elemente (`ANhier` + `hcontainer`) und `componentRef`. Fedlex hat jedoch direkte Kinder wie `<p>` (2'493×), `<table>` (240×), `<blockList>` (156×), `<signature>` (1'289×) im `<body>`. Diese sind technisch XSD-invalid, aber Fedlex nutzt eine **erweiterte/lockere Interpretation** des Schemas.

> **Regel X17.1:** Fedlex-XML ist **nicht strikt XSD-valid**. 5 Violations existieren — davon 2 MAJOR (ref.href, authorialNote.placement). Fuer RAG-Verarbeitung irrelevant, aber bei Schema-Validierung zu beachten.

### X17.2 Nutzungsprofil — Dokumenttypen

AKN 3.0 definiert **12 Dokumenttypen**. Fedlex nutzt nur **1**:

| Dokumenttyp | Genutzt | Kontext |
|-------------|---------|---------|
| `act` | **15'806** | Einziger Top-Level-Typ. Immer `name="publicLaw"`. |
| `doc` | 5'195 | **Nur innerhalb `<component>`**, nie top-level. |
| `bill`, `statement`, `debateReport`, `debate`, `judgment`, `amendment`, `portion`, `amendmentList`, `officialGazette`, `documentCollection` | 0 | Nicht genutzt. |

`@contains` wird **nie gesetzt** (Default `originalVersion` greift).

### X17.3 Nutzungsprofil — Hierarchie

Von **28 ANhier-Elementen** nutzt Fedlex **11**:

| Element | Vorkommen | Dateien | Beschreibung |
|---------|-----------|---------|--------------|
| `paragraph` | 170'214 | 5'633 | Häufigstes Hierarchie-Element |
| `article` | 70'009 | 4'146 | Artikel (Kernstruktur CC) |
| `level` | 44'187 | 6'946 | Generische Gliederungsebene |
| `section` | 5'797 | 786 | Abschnitt |
| `chapter` | 2'960 | 451 | Kapitel |
| `title` | 857 | 177 | Titel (Gliederungsebene) |
| `subdivision` | 659 | 127 | Unterabteilung |
| `part` | 373 | 91 | Teil |
| `transitional` | 32 | 18 | Uebergangsbestimmungen |
| `proviso` | 26 | 22 | Vorbehalt |
| `book` | 1 | 1 | Buch (Einzelvorkommen) |

**17 NIE genutzte Hierarchie-Elemente:** `alinea`, `clause`, `division`, `hcontainer`, `indent`, `list`, `point`, `rule`, `subrule`, `subchapter`, `subclause`, `sublist`, `subparagraph`, `subpart`, `subsection`, `subtitle`, `tome`.

### X17.4 Nutzungsprofil — Meta-Sektionen

Von **11 Meta-Sektionen** nutzt Fedlex nur **2**:

| Meta-Sektion | Vorkommen | In % der Dateien |
|-------------|-----------|-----------------|
| `identification` | 21'001 | 132.9% (mehrere FRBR-Expressions pro Datei) |
| `references` | 15'809 | 100.0% |

**9 NIE genutzte Meta-Sektionen:** `analysis`, `classification`, `lifecycle`, `notes`, `presentation`, `proprietary`, `publication`, `temporalData`, `workflow`.

> **Regel X17.4:** Fedlex nutzt ein **minimalistisches Meta-Profil** — nur FRBR-Identifikation und TLC-Referenzen. Keine Lifecycle-Events, keine Klassifikation, keine Workflow-Daten. Diese Informationen werden stattdessen ueber JOLux/SPARQL bereitgestellt.

### X17.5 Nutzungsprofil — Inline/Block-Elemente

**Stark genutzt:**
- `p` (1'481'034), `table` (21'836), `blockList` (72'908)
- `ref` (83'358), `mod` (12'481), `inline` (14'142), `placeholder` (6'524)
- `b` (155'386), `i` (113'391), `sup` (32'428), `br` (82'035)
- `authorialNote` (77'190), `img` (1'872)
- `docTitle` (16'909), `docNumber` (3'848)
- `signature` (1'289), `container` (5'001)

**Nie genutzt (Auswahl):** `a`, `abbr`, `ol`, `ul`, `blockContainer`, `tblock`, `toc`, `embeddedText`, `embeddedStructure`, `fillIn`, `omissis`, `longTitle`, `formula`, `subFlow`, alle Debate-Elemente, alle Judgment-Elemente, alle Amendment-Inline-Elemente.

### X17.6 FRBRExpression-Multiplizitaet

Viele Dateien enthalten **mehrere FRBRExpression-Bloecke** (mehrere Sprachversionen/Fassungen):

| FRBRExpression pro Datei | Dateien | Anteil |
|--------------------------|---------|--------|
| 1 | 13'111 | 82.9% |
| 2 | 1'774 | 11.2% |
| 3 | 437 | 2.8% |
| 4-10 | 448 | 2.8% |
| 11-36 | 36 | 0.2% |

17.1% der Dateien haben **mehrere FRBR-Expressions** — typisch fuer konsolidierte Fassungen mit Versionshistorie. Darum zaehlen wir 21'001 `<meta>`/`<identification>`-Bloecke bei nur 15'806 Dateien.

### X17.7 Strukturprofil

| Strukturelement | Vorkommen | In % der Dateien |
|----------------|-----------|-----------------|
| `preface` | 20'716 | 131.1% (in component/docs mitgezaehlt) |
| `preamble` | 9'190 | 58.1% |
| `conclusions` | **0** | 0% |
| `coverPage` | **0** | 0% |
| `attachments` | **0** | 0% |
| `components` | 5'195 | nur `<doc>` als Kind |

> **Regel X17.7:** Fedlex nutzt **keine** `<conclusions>`, `<coverPage>` oder `<attachments>`. Anhaenge werden ausschliesslich ueber `<components>/<component>/<doc>` modelliert.

### X17.8 Body-Kinder (XSD-Abweichung)

`<body>` (Typ `bodyType`) erlaubt laut XSD nur Hierarchie + `componentRef`. Tatsaechliche Kinder:

| Kind | Anzahl | XSD-konform? |
|------|--------|-------------|
| `article` | 27'869 | ✓ (ANhier) |
| `level` | 12'319 | ✓ (ANhier) |
| `section` | 4'025 | ✓ (ANhier) |
| `p` | 2'493 | ✗ (HTMLblock, nicht in bodyType) |
| `chapter` | 2'176 | ✓ (ANhier) |
| `signature` | 1'289 | ✗ (ANheaderInline) |
| `title` | 756 | ✓ (ANhier) |
| `table` | 240 | ✗ (HTMLblock) |
| `part` | 230 | ✓ (ANhier) |
| `blockList` | 156 | ✗ (ANblock) |
| `transitional` | 30 | ✓ (ANhier) |
| `proviso` | 26 | ✓ (ANhier) |

4'178 Body-Kinder (8.1%) sind **nicht XSD-konform** (`p`, `signature`, `table`, `blockList`).

### X17.9 Erweiterungen (Nicht-AKN-Namespaces)

| Namespace | Kontext | Vorkommen |
|-----------|---------|-----------|
| SVG (`http://www.w3.org/2000/svg`) | `<foreign>` | 78 |
| MathML-Elemente (`<mi>`, `<mrow>`, `<mo>`, `<mn>`) | `<foreign>` | ~2'312 in 13 Dateien |
| SKOS-Elemente (`<prefLabel>`, `<altLabel>`, `<notation>`) | `<foreign>` | ~1'818 in 18 Dateien |
| OOXML (`<AlternateContent>`, `<Choice>`, `<Fallback>`) | `<foreign>` | 468 in 15 Dateien |
| HTML-Erweiterungen (`<h1>`) | `<mainBody>` (doc) | 180 in 54 Dateien |

> **Regel X17.9:** Fremd-Inhalte (SVG, MathML, SKOS, OOXML) erscheinen in `<foreign>`-Containern und sind fuer RAG-Chunking zu **ignorieren oder separat zu behandeln**. `<h1>` in `<mainBody>` ist eine Fedlex-Erweiterung.

---

## X18: Blinde Flecken — Restanalyse

> Quelle: `_blind_spots.py`. Alle 15'806 Dateien.

### X18.1 Component-interne Tiefenstruktur

5'195 Component-Docs (innerhalb `<component>/<doc>`) verwenden **ausschliesslich `<mainBody>`** (nie `<body>`).

| Kennzahl | Wert |
|----------|------|
| Textlaenge Median | 2'212 Zeichen |
| Textlaenge Mean | 8'279 Zeichen |
| Textlaenge Max | 1'177'298 Zeichen |
| Elemente Median | 136 |
| Elemente Max | 59'217 |
| Leer-Stubs (< 100 chars) | 267 |

Hierarchie in Components: `<level>` (15'410), `<paragraph>` (11'077), `<article>` (3'139).

Haeufigste mainBody-Patterns: `[p,level]` (2'024), `[level]` (1'479), `[table]` (392).

> **Regel X18.1:** Component-Docs folgen denselben Strukturmustern wie act-level Bodies, aber mit `<mainBody>` statt `<body>`. Chunking-Regeln gelten analog. 267 Leer-Stubs (< 100 Zeichen) koennen uebersprungen werden.

### X18.2 Ref-Zielaufloesung

Von 15'264 unique ELI-URIs in `<ref>` sind nur **3'061 (20.1%) im Dataset aufloesbar**.

| Ziel-Typ | Anzahl |
|----------|--------|
| CC-Ziele | 2'732 |
| OC-Ziele | 9'253 |
| FGA-Ziele | 2'917 |

> **Regel X18.2:** 79.9% der Cross-References zeigen auf Dokumente **ausserhalb** des DE-XML-Corpus. Link-Resolution gegen den lokalen Bestand liefert nur ~20% Trefferquote. Fuer vollstaendige Verlinkung ist der SPARQL-Endpoint oder ein erweiterter Download noetig.

### X18.3 Text-Qualitaet

- 0 Unicode-Replacement-Zeichen — **keine Encoding-Korruption**
- 3'131 Soft-Hyphens (`\xad`) — unsichtbar, relevant fuer exaktes Text-Matching
- 662'695 NBSP (`\xa0`) — haeufig in Nummerierungen
- **63 Dateien** mit signifikantem FR/IT-Text trotz `FRBRlanguage="de"` (bilinguale Vertraege)

> **Regel X18.3:** Das Encoding ist sauber. Soft-Hyphens und NBSP muessen beim Text-Matching normalisiert werden. 63 Dateien (~0.4%) enthalten fremdsprachige Textabschnitte und sind bei sprachspezifischem Retrieval zu beachten.

### X18.4 Foreign-Inhalte (Detail)

24 Dateien enthalten `<foreign>`. MathML-Elemente (460) sind **ohne eigenen Namespace** eingebettet (fallen unter AKN-NS). SVG hat korrekten Namespace (78 Elemente).

> **Regel X18.4:** MathML in `<foreign>` muss ueber lokalen Elementnamen (`<mi>`, `<mo>`, `<mn>`, `<mrow>`) erkannt werden, nicht ueber den Namespace.

### X18.5 Inline-Profil

14'142 `<inline>`-Elemente dienen als **Formatierungs-Overrides** aus der Word→AKN-Konvertierung:

| name-Wert | Anzahl | Bedeutung |
|-----------|--------|-----------|
| `man-font-style-normal` | 4'726 | Kursiv-Override |
| `man-font-weight-normal` | 4'709 | Fett-Override |
| `(missing)` | 2'301 | Kein name-Attribut |
| `man-color-*` (44 Farben) | 1'406 | Farbmarkierungen |

> **Regel X18.5:** `<inline>` ist rein praesentation — fuer RAG-Inhalt irrelevant. Beim Chunking zu **ignorieren** (Text extrahieren, Wrapper verwerfen).

### X18.6 Subdivision

659 `<subdivision>`-Elemente, **nie verschachtelt** (alle Tiefe 0). Kinder: `<paragraph>` (999), `<heading>` (538). Median-Textlaenge: 423 Zeichen.

> **Regel X18.6:** `<subdivision>` ist eine flache Gliederung (Uebergangsbestimmungen). Chunking wie `<article>` — Heading + Kind-Paragraphen als eine Einheit.

### X18.7 Signature-Kontext

1'289 `<signature>`-Elemente — **100% direkt in `<body>`**. Median 364 Zeichen. XSD-Violation (signature ist kein bodyType-Kind).

> **Regel X18.7:** Signatures stehen am Body-Ende. Fuer Chunking als **eigene Einheit** behandeln oder an den letzten Artikel anhaengen. Enthalten Unterzeichner und Datum.

---

## X19: FRBR-Modell — Fedlex-Implementierung

> Quelle: `frbrer.xml` (IFLA FRBRer OWL-Ontologie, 10 Klassen, 206 Properties) + `_frbr_cross_ref.py`.
> Referenz: IFLA FRBR (Functional Requirements for Bibliographic Records) Entity-Relationship Model.

### X19.1 FRBR-Kette in AKN

Fedlex implementiert die klassische **WEMI-Kette** (Work → Expression → Manifestation → Item):

| FRBR-Ebene | AKN-Element | URI-Muster | Beispiel |
|-------------|-------------|-----------|----------|
| **Work** | `<FRBRWork>` | `/eli/{coll}/{year}/{nr}` | `/eli/cc/1998/246` |
| **Expression** | `<FRBRExpression>` | `.../de` | `/eli/cc/1998/246/de` |
| **Manifestation** | `<FRBRManifestation>` | `.../de/xml` | `/eli/cc/1998/246/de/xml` |
| **Item** | — | nicht vorhanden | — |

- **21'001 Identification-Bloecke** in 15'806 Dateien (1:1:1 Work:Expression:Manifestation)
- **15'284 unique URIs** pro Ebene (mehrere Bloecke zeigen auf dieselbe URI = konsolidierte Dateien)
- FRBRItem wird **nie** verwendet — das Item ist die XML-Datei selbst

> **Regel X19.1:** Jede Fedlex-XML-Datei enthaelt exakt die FRBR-Kette Work→Expression→Manifestation. Die Expression-Ebene fuegt die **Sprache** hinzu (`/de`), die Manifestation das **Format** (`/xml`). Item fehlt.

### X19.2 FRBR-Ontologie vs Fedlex-Nutzung

Die IFLA frbrer.xml definiert 10 Klassen und 206 Properties. Fedlex nutzt davon:

| FRBR-Klasse | Fedlex-Nutzung |
|-------------|----------------|
| Work (C1001) | ✓ `<FRBRWork>` — das abstrakte Gesetz |
| Expression (C1002) | ✓ `<FRBRExpression>` — sprachspezifische Fassung |
| Manifestation (C1003) | ✓ `<FRBRManifestation>` — formatspezifisch (XML) |
| Item (C1004) | ✗ nicht implementiert |
| Person (C1005) | ✗ (nur via `<FRBRauthor href="#ch.bk">`) |
| Corporate Body (C1006) | ✓ indirekt via `<FRBRauthor>` |
| Concept/Object/Event/Place | ✗ nicht verwendet |

FRBR-Properties die Fedlex nutzt:
- `isRealizedThrough` (Work→Expression): implizit durch URI-Hierarchie
- `isEmbodiedIn` (Expression→Manifestation): implizit durch URI-Erweiterung `/xml`
- `hasLanguageOfExpression`: via `<FRBRlanguage language="de">`
- `hasDateOfTheWork`: via `<FRBRdate name="jolux:dateDocument">`
- `hasFormOfCarrier`: implizit (XML)

Von 206 FRBR-Properties werden **< 10 direkt genutzt**. Fedlex bildet Relationen (Revision, Translation, Successor) ueber **JOLux RDF**, nicht ueber AKN-XML.

### X19.3 Identification Sub-Elemente

| Element | Anzahl | Ebene(n) |
|---------|--------|----------|
| `FRBRauthor` | 171'573 | Work + Expression (gespiegelt) |
| `FRBRdate` | 159'288 | Work + Expression (gespiegelt) |
| `FRBRthis` | 63'003 | alle 3 Ebenen |
| `FRBRuri` | 63'003 | alle 3 Ebenen |
| `FRBRname` | 53'253 | Work + Expression |
| `FRBRnumber` | 41'492 | Work + Expression |
| `FRBRcountry` | 21'001 | Work |
| `FRBRauthoritative` | 21'001 | Work |
| `FRBRlanguage` | 21'001 | Expression |
| `FRBRformat` | 21'001 | Manifestation |

> **Regel X19.3:** `FRBRauthor` und `FRBRdate` sind auf Work **und** Expression **identisch gespiegelt**. Es genuegt, sie von einer Ebene zu lesen. `FRBRcountry` ist **immer `CH`**.

### X19.4 FRBRdate-Namen (jolux-spezifisch)

| Name | Anzahl | Bedeutung |
|------|--------|-----------|
| `jolux:dateDocument` | 21'001 (100%) | Erstellungsdatum |
| `jolux:publicationDate` | 15'189 (72.3%) | Publikationsdatum |
| `jolux:dateEntryInForce` | 11'094 (52.8%) | Inkrafttreten |
| `jolux:dateApplicability` | 5'812 (27.7%) | Anwendbarkeitsdatum (nur CC) |

> **Regel X19.4:** `jolux:dateDocument` ist der einzige Date-Name mit 100%-Abdeckung. `jolux:dateApplicability` existiert nur bei CC (konsolidierte Fassungen).

### X19.5 FRBRauthor

Top-Autoren (via `#ch.*` Anchor-Referenzen auf `<TLCOrganization>`):

| Author | Anzahl | Organisation |
|--------|--------|-------------|
| `#ch.bk` | 42'866 | Bundeskanzlei |
| `#ch.estv` | 4'159 | Eidg. Steuerverwaltung |
| `#ch.seco` | 989 | Staatssekretariat fuer Wirtschaft |
| `#ch.dv` | 660 | Direktionsverordnung |
| `#ch.blv` | 647 | Bundesamt fuer Lebensmittelsicherheit |

> **Regel X19.5:** Die Bundeskanzlei (`#ch.bk`) ist der dominante Autor (>80%). Autoren sind **keine FRBR-Personen**, sondern Corporate Bodies.

### X19.6 Ref-Ziele sind Work-Level

Von 58'511 ELI-Referenzen in `<ref href="...">` zeigen:
- **58'495 (100.0%)** auf **Work-Level** URIs (kein Sprach-/Format-Suffix)
- **16 (0.03%)** auf Expression-Level (`/de`)
- **0** auf Manifestation-Level

> **Regel X19.6:** Cross-References verweisen **ausschliesslich auf Works** — niemals auf eine bestimmte Sprachfassung oder ein Format. Dies ist FRBR-konform: Verweisziel ist das abstrakte Gesetz, nicht eine konkrete Ausgabe.

### X19.7 Warum 79.9% der Refs nicht aufloesbar sind

Das Dataset enthaelt **15'284 unique Work-URIs** (aus FRBRWork). Ref-Ziele sind **15'264 unique ELI-URIs**. Nur 3'061 (20.1%) sind aufloesbar, weil:

1. Das Dataset enthaelt nur **eine Fassung pro Gesetz** (die aktuellste DE-XML)
2. Refs zeigen auf **alle Fassungen/Versionen** aller Gesetze (historisch und aktuell)
3. OC-Refs zeigen auf andere OC-Erlasse (das Dataset enthaelt nur 3'204 von >100'000 OC-Dokumenten)
4. FGA-Refs zeigen auf andere FGA-Dokumente (nur 9'193 von >200'000 im Bestand)

> **Regel X19.7:** Die tiefe Aufloesungsrate (20.1%) ist **kein Datenqualitaetsproblem**, sondern ein Artefakt des begrenzten Downloads. Fuer vollstaendige Resolution wird der SPARQL-Endpoint oder ein vollstaendiger Download benoetigt.

### X19.8 Component-Docs haben vollstaendiges FRBR

Alle **5'195 Component-Docs** (`<component>/<doc>`) haben eine eigene `<identification>` mit vollstaendigem FRBRWork/Expression/Manifestation — kein einziger ohne.

> **Regel X19.8:** Components sind **eigenstaendige FRBR-Entitaeten** (eigene Work-URI). Sie modellieren Anhaenge/Anhangverordnungen als separate Werke innerhalb einer Akte. Dies entspricht dem FRBR-Konzept `hasPartWork` (P2057).

### X19.9 Expression-Zeitraum

Die `FRBRdate`-Werte auf Expression-Ebene reichen von **1852 bis 2204** (Zukunftsdaten fuer planmaessiges Inkrafttreten). Verteilung stark auf 2022-2025 konzentriert (>60%).

> **Regel X19.9:** Das Dataset bildet den **aktuellen Rechtsstand** ab. Historische Fassungen sind nicht enthalten — sie existieren nur als separate FRBRExpression-URIs im SPARQL-Endpoint.

---

## X20: Hollowing-Konzept

### X20.1 Redundanz durch verschachtelte Elemente

AKN-XML ist hierarchisch: Ein `<chapter>` enthaelt `<article>`, ein `<article>` enthaelt `<paragraph>`. Wird der Textinhalt jedes Elements naiv extrahiert, erscheint der Text der Kinder auch im Eltern-Element — **massive Redundanz**.

**Empirisch am EnG (SR 730.0, 105 Artikel):**

| Kennzahl | Wert |
|----------|------|
| Rohtext (alle eId-Elemente konkateniert) | **117'647 Zeichen** |
| Nach Hollowing (nur Blaetter) | **15'156 Zeichen** |
| **Redundanzfaktor** | **87.1%** |
| Eltern-Elemente (benoetigen Hollowing) | 124 von 779 (15.9%) |
| Blatt-Elemente (keine Kinder) | 655 von 779 (84.1%) |

### X20.2 Hollowing-Methode

Eltern-Elemente erhalten einen **Platzhalter** anstelle des Kindtextes:

```
Originaltext (art_1):
  "Art. 1 Zweck\n1 Dieses Gesetz soll ...\n2 Es soll ..."

Nach Hollowing (art_1):
  "Art. 1 Zweck\n[Siehe Unterelemente: art_1__para_1, art_1__para_2]"
```

Dies bewahrt die hierarchische Zuordnung (welcher Artikel, welches Kapitel), ohne den Text zu duplizieren.

### X20.3 Auswirkung auf Chunking

Ohne Hollowing wuerde ein Chunker fuer das EnG ~118k Zeichen verarbeiten, wovon 87% redundant sind. Mit Hollowing sinkt das Volumen auf ~15k Zeichen — **nur die Blatt-Elemente tragen einzigartigen Text**.

> **Regel X20.1:** Vor dem Chunking MUSS ein Hollowing-Schritt durchgefuehrt werden: Eltern-Elemente erhalten einen Platzhalter (`[Siehe Unterelemente: ...]`), nur Blatt-Elemente behalten ihren Volltext. Ohne Hollowing entsteht 87% Textredundanz. Verifiziert in `_verify_hollowing.py`.
