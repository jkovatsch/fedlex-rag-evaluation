# Data Understanding — Fedlex-RAG-Evaluation

> CRISP-DM Phase 2: Data Understanding
> Systematische Analyse aller Datenquellen fuer das Fedlex-RAG-System.

## Ueberblick

Fedlex basiert auf zwei komplementaeren Datenquellen:

| Datenquelle | Format | Inhalt | Ordner |
|-------------|--------|--------|--------|
| **JOLux** | RDF/SPARQL | Metadaten: SR-Nummern, Titel, Impacts, Citations, Vernehmlassungen | `jolux/` |
| **AKN-XML** | Akoma Ntoso 3.0 | Gesetzestexte: Artikel, Absaetze, Tabellen, Fussnoten | `xml_akn/` |

### Kern-Erkenntnis

> JOLux (SPARQL) liefert **ausschliesslich Metadaten** — Titel, SR-Nummern, Aenderungshistorien.
> AKN-XML enthaelt den **eigentlichen Gesetzestext**.
> Beide Quellen sind ueber **ELI-URIs** (European Legislation Identifier) verbunden.
> Die FRBR-Kette (Work → Expression → Manifestation) ist das gemeinsame Rueckgrat.

## Ordnerstruktur

```
data_understanding/
├── README.md                  ← dieses Dokument
├── _parse_frbrer.py           ← FRBR-ER Ontologie-Parser (frbrer.xml → Klassen/Properties)
├── frbrer.xml                 ← IFLA FRBR-ER OWL-Ontologie (Referenz)
│
├── jolux/                     ← JOLux-Analyse (SPARQL/RDF)
│   ├── README.md
│   ├── rulebook_jolux.md      ← Regelbuch J0–J18 (~900 Zeilen)
│   ├── 01_data_overview/      ← Praedikate, Klassen, Sammlungen
│   ├── 02_data_quality/       ← Abdeckung, Luecken, Konsistenz
│   ├── 03_data_structure/     ← FRBR-Hierarchie, Versionierung
│   ├── 04_data_patterns/      ← Impacts, Citations, Subdivisions
│   ├── 05_edge_cases/         ← Mehrsprachigkeit, Annexe, Schnittstellen
│   ├── 06_test_understanding/ ← Validierung aller 23 Dokumenttypen
│   └── fedlex-jolux/          ← Referenz-Klon: swiss/fedlex-jolux Doku
│
└── xml_akn/                   ← AKN-XML-Analyse (Akoma Ntoso)
    ├── README.md
    ├── rulebook_xml_akn.md    ← Regelbuch X0–X19 (~1'130 Zeilen)
    ├── akomantoso30.xsd       ← AKN 3.0 XSD-Schema (Referenz)
    ├── 01_data_overview/      ← Datenbasis, Dokumenttypen
    ├── 02_data_quality/       ← Parse-Qualitaet, Encoding
    ├── 03_data_structure/     ← Elemente, Hierarchie, eId-System
    ├── 04_data_patterns/      ← Dokumentmuster (konsolidiert in 06)
    ├── 05_edge_cases/         ← No-Body, Subdivisions, Foreign
    ├── 06_complete_analysis/  ← Gesamtanalyse, XSD, FRBR, 32/32 Tests
    └── 99_supplementary/      ← Reorganisations-Hinweis
```

## Methodik

Jeder Unterordner (01–06) folgt dem gleichen Muster:

1. **Explorations-Scripts** (`_*.py`) — Empirische Analyse direkt auf den Daten
2. **FINDINGS.md** — Dokumentierte Ergebnisse mit Zahlen und Tabellen
3. **README.md** — Zusammenfassung und Navigation

Alle Findings fliessen in die **Rulebooks** (`rulebook_jolux.md`, `rulebook_xml_akn.md`),
die das konsolidierte, verifizierte Wissen enthalten.

## Verbindung JOLux ↔ AKN-XML

| Konzept | JOLux (SPARQL) | AKN-XML |
|---------|----------------|---------|
| Identifikation | ELI-URI (`/eli/cc/1998/246`) | `<FRBRWork>` / `<FRBRuri>` |
| Sprache | `jolux:isRealizedBy` → Expression | `<FRBRlanguage language="de">` |
| Autor | `jolux:responsibilityOf` → URI | `<FRBRauthor href="#ch.bk">` |
| Datum | `jolux:dateDocument` (Literal) | `<FRBRdate name="jolux:dateDocument">` |
| Aenderung | Impact-Graph (jolux:Impact) | `<mod>` + `<quotedStructure>` |
| Artikel | Nur wenn Impact existiert | Immer vorhanden (im `<body>`) |
| Cross-Ref | `jolux:citationOf` | `<ref href="...eli...">` |

## Datenbasis

| Quelle | Umfang | Zugang |
|--------|--------|--------|
| JOLux SPARQL | 69'350 CC + OC + FGA Eintraege | `https://fedlex.data.admin.ch/sparqlendpoint` |
| AKN-XML Dateien | 15'807 Dateien, 323.5 MB | `data/xml/{cc,oc,fga}/` |
| FRBR-ER Ontologie | 10 Klassen, 206 Properties | `frbrer.xml` (IFLA) |
| AKN 3.0 XSD | OASIS Standard 29.08.2018 | `xml_akn/akomantoso30.xsd` |

## Status

| Bereich | Rulebook | Findings | Verification | Status |
|---------|----------|----------|-------------|--------|
| JOLux | J0–J18 | F1–F8 (6 Phasen) | Vollstaendig | ✓ 100% |
| AKN-XML | X0–X19 | F1–F14 | 32/32 PASS | ✓ 100% |
