# JOLux Data Understanding – CRISP-DM Analyse

Systematische Analyse der Fedlex-JOLux-Ontologie (SPARQL/RDF) nach CRISP-DM Methodik.

## Kontext

JOLux ist die RDF-Ontologie hinter dem Fedlex SPARQL-Endpoint (`https://fedlex.data.admin.ch/sparqlendpoint`).
Sie modelliert **Metadaten** zu Bundesrecht: SR-Nummern, Titel, Änderungshistorien (Impacts),
Zitationen, Vernehmlassungen, Entwürfe, Staatsverträge – aber **nicht den Gesetzestext selbst**
(dieser liegt in AKN-XML).

## Ordnerstruktur (CRISP-DM Phasen)

```
jolux/
├── 01_data_overview/        # Was gibt es? Welche Prädikate, Klassen, Sammlungen?
├── 02_data_quality/         # Abdeckung, Lücken, Konsistenz der Ontologie
├── 03_data_structure/       # FRBR-Hierarchie, Ontologie-Anatomie, Konsolidierungen
├── 04_data_patterns/        # Impacts, Citations, Subdivisions – wiederkehrende Muster
├── 05_edge_cases/           # JOLux ↔ AKN Schnittstellen, fehlende Artikel, Normierungsprobleme
└── README.md
```

## Kern-Erkenntnis

> **JOLux (SPARQL) = nur Metadaten** (Titel, SR-Nummern, Impacts, Citations).
> **AKN-XML = der eigentliche Gesetzestext.**
> JOLux kennt nur Artikel die mindestens einen Impact (Änderung) haben –
> unveränderte Artikel existieren nur im XML.

## Datenquellen

- SPARQL-Endpoint: `https://fedlex.data.admin.ch/sparqlendpoint`
- JOLux-Ontologie: `http://data.legilux.public.lu/resource/ontology/jolux#`
- Referenz-Dokumentation: `macro-graphRAG-fedlex/fedlex-jolux/doc/`
