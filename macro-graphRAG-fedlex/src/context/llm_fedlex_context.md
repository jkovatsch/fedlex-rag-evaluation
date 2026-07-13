# ansV Fedlex-JOLux Projekt: LLM Kontext-Datei

Dieses Dokument enthält die Projektstruktur, die offizielle Dokumentation der JOLux-Ontologie sowie den aktuellen Code des Projekts und dessen Ausgaben.

> **⚠️ Kritische Datenquellen-Abgrenzung:**
> - **JOLUX (SPARQL)** = nur Metadaten (Titel, SR-Nummern, Inkrafttreten, Impacts, Zitationen). Enthält **keine Gesetzestexte**.
> - **JOLUX kennt nicht alle Artikel:** Nur Artikel mit mindestens einem Impact (Änderungserlass) sind als Subdivisions modelliert. Nie geänderte Artikel existieren in JOLUX nicht.
> - **AKN-XML** = vollständiger Gesetzesinhalt (alle Artikel, Absätze, Aufzählungen, Wortlaut — inkl. unveränderte Artikel).
> - Für inhaltliche Abfragen und vollständige Artikellisten sind zwingend die XML-Dateien erforderlich.

## TEIL 0: PROJEKTSTRUKTUR (TREE)

```text
ansv-fedlex/
├── data
│   ├── neo4j
│   │   ├── data
│   │   │   ├── databases
│   │   │   │   ├── neo4j
│   │   │   │   │   ├── schema
│   │   │   │   │   │   └── index
│   │   │   │   │   │       └── token-lookup-1.0
│   │   │   │   │   │           ├── 1
│   │   │   │   │   │           │   └── index-1
│   │   │   │   │   │           └── 2
│   │   │   │   │   │               └── index-2
│   │   │   │   │   ├── database_lock
│   │   │   │   │   ├── id-buffer.tmp.0
│   │   │   │   │   ├── neostore
│   │   │   │   │   ├── neostore.counts.db
│   │   │   │   │   ├── neostore.indexstats.db
│   │   │   │   │   ├── neostore.labeltokenstore.db
│   │   │   │   │   ├── neostore.labeltokenstore.db.id
│   │   │   │   │   ├── neostore.labeltokenstore.db.names
│   │   │   │   │   ├── neostore.labeltokenstore.db.names.id
│   │   │   │   │   ├── neostore.nodestore.db
│   │   │   │   │   ├── neostore.nodestore.db.id
│   │   │   │   │   ├── neostore.nodestore.db.labels
│   │   │   │   │   ├── neostore.nodestore.db.labels.id
│   │   │   │   │   ├── neostore.propertystore.db
│   │   │   │   │   ├── neostore.propertystore.db.arrays
│   │   │   │   │   ├── neostore.propertystore.db.arrays.id
│   │   │   │   │   ├── neostore.propertystore.db.id
│   │   │   │   │   ├── neostore.propertystore.db.index
│   │   │   │   │   ├── neostore.propertystore.db.index.id
│   │   │   │   │   ├── neostore.propertystore.db.index.keys
│   │   │   │   │   ├── neostore.propertystore.db.index.keys.id
│   │   │   │   │   ├── neostore.propertystore.db.strings
│   │   │   │   │   ├── neostore.propertystore.db.strings.id
│   │   │   │   │   ├── neostore.relationshipgroupstore.db
│   │   │   │   │   ├── neostore.relationshipgroupstore.db.id
│   │   │   │   │   ├── neostore.relationshipgroupstore.degrees.db
│   │   │   │   │   ├── neostore.relationshipstore.db
│   │   │   │   │   ├── neostore.relationshipstore.db.id
│   │   │   │   │   ├── neostore.relationshiptypestore.db
│   │   │   │   │   ├── neostore.relationshiptypestore.db.id
│   │   │   │   │   ├── neostore.relationshiptypestore.db.names
│   │   │   │   │   ├── neostore.relationshiptypestore.db.names.id
│   │   │   │   │   ├── neostore.schemastore.db
│   │   │   │   │   └── neostore.schemastore.db.id
│   │   │   │   ├── system
│   │   │   │   │   ├── schema
│   │   │   │   │   │   └── index
│   │   │   │   │   │       ├── range-1.0
│   │   │   │   │   │       │   ├── 3
│   │   │   │   │   │       │   │   └── index-3
│   │   │   │   │   │       │   ├── 4
│   │   │   │   │   │       │   │   └── index-4
│   │   │   │   │   │       │   ├── 7
│   │   │   │   │   │       │   │   └── index-7
│   │   │   │   │   │       │   └── 8
│   │   │   │   │   │       │       └── index-8
│   │   │   │   │   │       └── token-lookup-1.0
│   │   │   │   │   │           ├── 1
│   │   │   │   │   │           │   └── index-1
│   │   │   │   │   │           └── 2
│   │   │   │   │   │               └── index-2
│   │   │   │   │   ├── database_lock
│   │   │   │   │   ├── id-buffer.tmp.0
│   │   │   │   │   ├── neostore
│   │   │   │   │   ├── neostore.counts.db
│   │   │   │   │   ├── neostore.indexstats.db
│   │   │   │   │   ├── neostore.labeltokenstore.db
│   │   │   │   │   ├── neostore.labeltokenstore.db.id
│   │   │   │   │   ├── neostore.labeltokenstore.db.names
│   │   │   │   │   ├── neostore.labeltokenstore.db.names.id
│   │   │   │   │   ├── neostore.nodestore.db
│   │   │   │   │   ├── neostore.nodestore.db.id
│   │   │   │   │   ├── neostore.nodestore.db.labels
│   │   │   │   │   ├── neostore.nodestore.db.labels.id
│   │   │   │   │   ├── neostore.propertystore.db
│   │   │   │   │   ├── neostore.propertystore.db.arrays
│   │   │   │   │   ├── neostore.propertystore.db.arrays.id
│   │   │   │   │   ├── neostore.propertystore.db.id
│   │   │   │   │   ├── neostore.propertystore.db.index
│   │   │   │   │   ├── neostore.propertystore.db.index.id
│   │   │   │   │   ├── neostore.propertystore.db.index.keys
│   │   │   │   │   ├── neostore.propertystore.db.index.keys.id
│   │   │   │   │   ├── neostore.propertystore.db.strings
│   │   │   │   │   ├── neostore.propertystore.db.strings.id
│   │   │   │   │   ├── neostore.relationshipgroupstore.db
│   │   │   │   │   ├── neostore.relationshipgroupstore.db.id
│   │   │   │   │   ├── neostore.relationshipgroupstore.degrees.db
│   │   │   │   │   ├── neostore.relationshipstore.db
│   │   │   │   │   ├── neostore.relationshipstore.db.id
│   │   │   │   │   ├── neostore.relationshiptypestore.db
│   │   │   │   │   ├── neostore.relationshiptypestore.db.id
│   │   │   │   │   ├── neostore.relationshiptypestore.db.names
│   │   │   │   │   ├── neostore.relationshiptypestore.db.names.id
│   │   │   │   │   ├── neostore.schemastore.db
│   │   │   │   │   └── neostore.schemastore.db.id
│   │   │   │   └── store_lock
│   │   │   ├── transactions
│   │   │   │   ├── neo4j
│   │   │   │   │   ├── checkpoint.0
│   │   │   │   │   └── neostore.transaction.db.0
│   │   │   │   └── system
│   │   │   │       ├── checkpoint.0
│   │   │   │       └── neostore.transaction.db.0
│   │   │   └── server_id
│   │   ├── import
│   │   ├── logs
│   │   │   ├── debug.log
│   │   │   ├── http.log
│   │   │   ├── neo4j.log
│   │   │   ├── query.log
│   │   │   └── security.log
│   │   └── plugins
│   │       └── apoc.jar
│   ├── raw
│   │   ├── cc
│   │   │   └── 2017
│   │   │       └── 762
│   │   │           └── de.xml
│   │   └── oc
│   │       └── 2022
│   │           └── 729
│   │               └── de.xml
│   └── .gitkeep
├── doc
│   └── neo4j_ontology_rulebook.md
├── fedlex-jolux
│   ├── .github
│   │   └── workflows
│   │       └── documentation.yml
│   ├── doc
│   │   ├── _static
│   │   │   ├── custom.css
│   │   │   └── sparql_link.js
│   │   ├── img
│   │   │   ├── abstraction_levels.drawio
│   │   │   ├── abstraction_levels.png
│   │   │   ├── cc_general.drawio
│   │   │   ├── cc_general.png
│   │   │   ├── citation.drawio
│   │   │   ├── citation.png
│   │   │   ├── consultation.drawio
│   │   │   ├── consultation.png
│   │   │   ├── consultation_phase.drawio
│   │   │   ├── consultation_phase.png
│   │   │   ├── draft.drawio
│   │   │   ├── draft.png
│   │   │   ├── draft_example_1.drawio
│   │   │   ├── draft_example_1.png
│   │   │   ├── draft_example_2.drawio
│   │   │   ├── draft_example_2.png
│   │   │   ├── fga_general.drawio
│   │   │   ├── fga_general.png
│   │   │   ├── impact.drawio
│   │   │   ├── impact.png
│   │   │   ├── logo-ch.svg
│   │   │   ├── oc_general.drawio
│   │   │   ├── oc_general.png
│   │   │   ├── ontology_elements.drawio
│   │   │   ├── ontology_elements.png
│   │   │   ├── subdivision.drawio
│   │   │   ├── subdivision.png
│   │   │   ├── treaty_process.drawio
│   │   │   └── treaty_process.png
│   │   ├── abstraction_levels.md
│   │   ├── changes.md
│   │   ├── citations.md
│   │   ├── classified_compilation.md
│   │   ├── conf.py
│   │   ├── consultations.md
│   │   ├── dates.md
│   │   ├── drafts.md
│   │   ├── federal_gazette.md
│   │   ├── history.md
│   │   ├── impacts.md
│   │   ├── index.md
│   │   ├── introduction.md
│   │   ├── official_compilation.md
│   │   ├── reference.md
│   │   ├── subdivisions.md
│   │   ├── treaties.md
│   │   └── vocabularies.md
│   ├── .gitignore
│   ├── README.md
│   └── requirements.txt
├── src
│   ├── backend
│   │   ├── crawler.py
│   │   └── main.py
│   ├── context
│   │   ├── build_dev_stack_context.py
│   │   ├── build_llm_context.py
│   │   ├── dev_stack_context.md
│   │   └── llm_fedlex_context.md
│   ├── data_crisp
│   │   ├── jolux
│   │   │   ├── explore
│   │   │   │   ├── 01_explore_jolux.py
│   │   │   │   ├── 02_explore_jolux.py
│   │   │   │   ├── 03_fetch_xmls.py
│   │   │   │   ├── 04_map_everything.py
│   │   │   │   ├── 05_map_everything_deepdive.py
│   │   │   │   ├── 06_check_citations.py
│   │   │   │   ├── 07_explore_context.py
│   │   │   │   ├── 08_explore_article_history.py
│   │   │   │   ├── 09_check_formats.py
│   │   │   │   └── 10_fetch_impact_act.py
│   │   │   ├── 01_macro_context_rules.py
│   │   │   └── 02_meso_micro_xml_rules.py
│   │   └── xml
│   │       └── explore
│   │           ├── 01_explore_akn_structure.py
│   │           ├── 02_explore_akn_hollowing.py
│   │           ├── 03_explore_akn_rebuild.py
│   │           └── 04_explore_akn_refs.py
│   ├── frontend
│   │   ├── node_modules 2
│   │   │   └── @babel
│   │   │       └── helpers
│   │   │           └── lib
│   │   │               └── helpers
│   │   ├── public
│   │   │   ├── favicon.svg
│   │   │   └── icons.svg
│   │   ├── src
│   │   │   ├── assets
│   │   │   │   ├── hero.png
│   │   │   │   ├── react.svg
│   │   │   │   └── vite.svg
│   │   │   ├── App.css
│   │   │   ├── App.jsx
│   │   │   ├── index.css
│   │   │   └── main.jsx
│   │   ├── .gitignore
│   │   ├── eslint.config.js
│   │   ├── index.html
│   │   ├── package-lock.json
│   │   ├── package.json
│   │   ├── postcss.config.js
│   │   ├── README.md
│   │   ├── tailwind.config.js
│   │   └── vite.config.js
│   ├── flake.nix
│   └── README.md
└── docker-compose.yml
```

---

## TEIL 1: OFFIZIELLE FEDLEX-JOLUX DOKUMENTATION

### Dokument: `index.md`

<meta http-equiv="refresh" content="0; url=introduction.html" />

:::{toctree}
:maxdepth: 2
:caption: Content
:hidden:

introduction.md
abstraction_levels.md
federal_gazette.md
official_compilation.md
classified_compilation.md
drafts.md
impacts.md
subdivisions.md
history.md
changes.md
citations.md
consultations.md
treaties.md
vocabularies.md
dates.md
reference.md
:::


---

### Dokument: `drafts.md`

# Drafts

The process of a *draft* leads to a new or updated legislative resource.

## Example

Throughout this sub-page, the following draft that led to a change in the [SR 192.12](https://www.fedlex.admin.ch/eli/cc/2007/860) is used as an example.

- URI: https://fedlex.data.admin.ch/eli/dl/proj/7021/0317
- URL: No URL for jolux:Draft available
- [Metadata viewer](https://fedlex.data.admin.ch/de-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Feli%2Fdl%2Fproj%2F7021%2F0317)

In the given example, the draft is about changing an already existing law, the necessary steps (independent from any JOLux modelling) included:

- 21-04-12: publication of opening of the consultation process, published in the [Federal Gazette (BBl)](https://www.fedlex.admin.ch/eli/fga/2021/761)
- 21-03-31 until 21-07-07: [consultation process](https://www.fedlex.admin.ch/de/consultation-procedures/ended/2021#https://fedlex.data.admin.ch/eli/dl/proj/2021/57/cons_1)
- 21-12-06: publication of the federal council dispatch from 21-11-24, published in the [Federal Gazette (BBl)](https://www.fedlex.admin.ch/eli/fga/2021/2805)
- 21-12-06: publication of the draft law, published in the [Federal Gazette (BBl)](https://www.fedlex.admin.ch/eli/fga/2021/2806)
- 22-03-10 until 22-06-17: [parliamentary process](https://www.parlament.ch/en/ratsbetrieb/suche-curia-vista/geschaeft?AffairId=20210076) (no changes for the draft)
- 22-06-28: publication of the changed law with decision from 22-06-17, published in the [Federal Gazette (BBl)](https://www.fedlex.admin.ch/eli/fga/2022/1564)
- 22-10-06: expiration of the referendum period
- 22-10-11: publication of the changed law with decision from 22-06-17 and entering into force on 22-11-01 in the [Official Compilation (OC)](https://www.fedlex.admin.ch/eli/oc/2022/572)
- 22-11-01: publication of the changed law in the [Classified Compilation (CC)](https://www.fedlex.admin.ch/eli/cc/2007/860)

## URI

The URI of a draft contains the following parts:

- Standard namespace and path: `https://fedlex.data.admin.ch/eli/`
- the part `dl/proj` is used as path for all drafts (dl stands for draft legislation and proj for project)
- `XXXX/YYYY` is an identifier

## General Structure

Every draft is of type jolux:Draft.

:::{admonition} jolux:Draft
:class: note
:name: Draft
The owl:Class **jolux:Draft** is used for drafts.
:::

The following figure shows the general structure of a draft:

:::{figure-md} fig_draft

<img src="img/draft.png" class="max-width-500">

General structure of a draft.
:::

As the draft process is closely related to the parliamentary process, the id for this process is given by jolux:parliamentDraftId:

:::{admonition} jolux:parliamentDraftId
:class: note
:name: parliamentDraftId
The data property **jolux:parliamentDraftId** is used to connect a [jolux:Draft](#Draft) to the identifier of the parliamentary process that leads to the new legal resource.
:::

For each draft, there is also a draft id registered that is also part of the URI but is given as separate property for easier access:

:::{admonition} jolux:draftId
:class: note
:name: draftId
The data property **jolux:draftId** is used to connect a [jolux:Draft](#Draft) to the identifier of the draft.
:::

The main result of the draft process is the draft law that is connected to the draft via jolux:hasResultingLegalResource and is from type jolux:Act:

:::{admonition} jolux:hasResultingLegalResource
:class: note
:name: hasResultingLegalResource
The object property **jolux:hasResultingLegalResource** is used to connect a [jolux:Draft](#Draft) to the resulting legal resource that is of type [jolux:Act](#Act). The draft law enters afterward the parliamentary process.
:::

The different tasks of the draft process are connected to the draft via jolux:draftHasLegislativeTask:

:::{admonition} jolux:draftHasLegislativeTask
:class: note
:name: draftHasLegislativeTask
The object property **jolux:draftHasLegislativeTask** is used to connect a [jolux:Draft](#Draft) to the different legislative tasks that are part of the draft process.
:::

:::{admonition} Connection between the jolux:Draft and the Official Compilation (OC)
:class: hint
The draft process is connected (metadata wise) to the Official Compilation (OC) via a [jolux:hasResultingLegalResource](#hasResultingLegalResource) relationship.
:::

## Datatype Properties

- [jolux:parliamentDraftId](#parliamentDraftId)
- [jolux:draftId](#draftId)

## Object Properties

Object properties that point to an individual:

- [jolux:hasResultingLegalResource](#hasResultingLegalResource)
- [jolux:draftHasLegislativeTask](#draftHasLegislativeTask)

## Graph Structure of the Example

The following figures show the graph structure of above example. Please note that the graph is not complete and only shows the main connections between the draft and the resulting legal resources.

:::{figure-md} fig_draft_ex1

<img src="img/draft_example_1.png" class="max-width-500">

Graph structure of the example draft - part 1. Open image in new tab for better visibility.
:::

:::{figure-md} fig_draft_ex2

<img src="img/draft_example_2.png" class="max-width-500">

Graph structure of the example draft - part 2. Open image in new tab for better visibility.
:::

## SPARQL Examples

The following SPARQL query retrieves the 10 latest drafts that involve a consultation process and have a published draft law:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>

SELECT DISTINCT ?draft ?date WHERE {
  ?draft a jolux:Draft ;
         jolux:draftHasLegislativeTask ?task ;
         jolux:hasResultingLegalResource/jolux:dateDocument ?date .
  ?task jolux:legislativeTaskType <https://fedlex.data.admin.ch/vocabulary/type-projet/1> . 
} ORDER BY DESC(?date) LIMIT 10
```

The following SPARQL query retrieves all drafts with their resulting legal resource and the type and date of the resulting legal resource, ordered by date of the resulting legal resource:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

SELECT DISTINCT * WHERE {

  ?draft a jolux:Draft;
         jolux:parliamentDraftId ?CuriaId ;
         jolux:hasResultingLegalResource ?act .
  ?act jolux:typeDocument/skos:prefLabel ?type ;
                         jolux:dateDocument ?date .
      
      FILTER(lang(?type) = "de")
  
} ORDER BY DESC(?date)
```


---

### Dokument: `reference.md`

# Reference

The following terms are all to be understood as prefixed with `jolux:`, so the full URI for e.g. [Act](#Act) is: `http://data.legilux.public.lu/resource/ontology/jolux#Act`. The terms are sorted alphabetically.

## JOLux Classes

- [Act](#Act)
- [Citation](#Citation)
- [Consolidation](#Consolidation)
- [ConsolidationAbstract](#ConsolidationAbstract)
- [Consultation](#Consultation)
- [ConsultationTask](#ConsultationTask)
- [ConsultationPhase](#ConsultationPhase)
- [ConsultationPreparation](#ConsultationPreparation)
- [Draft](#Draft)
- [Expression](#Expression)
- [LegalResourceImpact](#LegalResourceImpact)
- [LegalResourceSubdivision](#LegalResourceSubdivision)
- [Manifestation](#Manifestation)
- [PositionStatementPublication](#PositionStatementPublication)
- [ResultOfAConsultationPublication](#ResultOfAConsultationPublication)
- [TaskForTreaty](#TaskForTreaty)
- [TreatyDocument](#TreatyDocument)
- [TreatyProcess](#TreatyProcess)
- [Work](#Work)

## JOLux Datatype Properties

Dates:

- [dateApplicability](#dateApplicability)
- [dateDocument](#dateDocument)
- [dateEndApplicability](#dateEndApplicability)
- [dateEntryInForce](#dateEntryInForce)
- [dateNoLongerInForce](#dateNoLongerInForce)
- [eventEndDate](#eventEndDate)
- [eventStartDate](#eventStartDate)
- [legalResourceImpactHasDateEntryInForce](#legalResourceImpactHasDateEntryInForce)
- [publicationDate](#publicationDate)

Others:

- [bilateral](#bilateral)
- [draftId](#draftId)
- [impactToLegalResourceComment](#impactToLegalResourceComment)
- [parliamentDraftId](#parliamentDraftId)
- [sequenceInTheYearOfPublication](#sequenceInTheYearOfPublication)
- [treatySignatureDate](#treatySignatureDate)
- [treatySignaturePlace](#treatySignaturePlace)
- [titleTreaty](#titleTreaty)

## JOLux Object Properties

Link to vocabulary entries:

- [classifiedByTaxonomyEntry](#legal-taxonomy)
- [consultationStatus](#consultation-status)
- [foreseenImpactToLegalResource](#foreseenImpactToLegalResource)
- [historicalTypeDocument](#text-types)
- [inForceStatus](#enforcement-status)
- [informationSource](#information-sources)
- [institutionInChargeOfTheEvent](#legal-institution)
- [institutionInChargeOfTheEventLevel2](#legal-institution)
- [isOpinionOf](#legal-institution)
- [legalResourceFamilyType](#resource-family)
- [legalResourceGenre](#act-types)
- [legalResourceImpactHasType](#impact-types)
- [legalResourcePublicationCompleteness](#publication-completeness)
- [legalResourceSubdivisionType](#subdivision-types)
- [processType](#procedure-types)
- [responsibilityOf](#legal-institution)
- [treatyPartyCountry](#countries)
- [treatySubject](#treaty-subject-themes)
- [treatyType](#treaty-types)
- [typeDocument](#text-types)
- [userFormat](#user-formats)

Link to individuals:

- [approbationAct](#approbationAct)
- [basicAct](#basicAct)
- [citationFromLegalResource](#citationFromLegalResource)
- [citationToLegalResource](#citationToLegalResource)
- [draftHasLegislativeTask](#draftHasLegislativeTask)
- [opinionHasDraftRelatedDocument](#opinionHasDraftRelatedDocument)
- [opinionIsAboutDraftDocument](#opinionIsAboutDraftDocument)
- [hasResultingLegalResource](#hasResultingLegalResource)
- [hasSubTask](#hasSubTask)
- [impactConsolidatedBy](#impactConsolidatedBy)
- [impactFromLegalResource](#impactFromLegalResource)
- [impactToLegalResource](#impactToLegalResource)
- [isEmbodiedBy](#isEmbodiedBy)
- [isExemplifiedBy](#isExemplifiedBy)
- [isMemberOf](#isMemberOf)
- [isPartOf](#isPartOf)
- [isRealizedBy](#isRealizedBy)
- [legalResourceSubdivisionIsPartOf](#legalResourceSubdivisionIsPartOf)
- [legalResourceWasPublishedByPublicationProcess](#legalResourceWasPublishedByPublicationProcess)
- [treatyProcessHasResultingTreatyDocument](#treatyProcessHasResultingTreatyDocument)
- [treatyProcessHasTask](#treatyProcessHasTask)

## Concepts

- [Abstraction Levels](abstraction_levels.md)
- [Changes](changes.md)
- [Citations](citations.md)
- [Classified Compilation (CC)](classified_compilation.md)
- [Consultations](consultations.md)
- [Dates](dates.md)
- [Drafts](drafts.md)
- [Federal Gazette (BBl)](federal_gazette.md)
- [History](history.md)
- [Impacts](impacts.md)
- [Official Compilation (OC)](official_compilation.md)
- [Subdivisions](subdivisions.md)
- [Treaties](treaties.md)
- [Vocabularies](vocabularies.md)


---

### Dokument: `official_compilation.md`

# Official Compilation (OC)

The *Official Compilation (OC)* is according to the [lexicon of parliamentary terms](https://www.parlament.ch/en/%C3%BCber-das-parlament/parlamentsw%C3%B6rterbuch/parlamentsw%C3%B6rterbuch-detail?WordId=11#q=official) the compilation of primarily the federal constitution, federal acts and federal decrees.

This part explains all the important objects that build an entry in the Official Compilation and it does so with the help of the federal constitution as an example of an entry in the Official Compilation.

:::{admonition} Hint for legal laypersons
:class: hint
Entries in the Official Compilation do not represent something like a current consolidated version of a legislative resource but are some kind of "building blocks" of an actual legislative resource. Updates to a legal text are published as "deltas" to already existing texts - much like an additional commit in software development.

In distinction from the Official Compilation, the current consolidated legislative resources are modelled in the [Classified Compilation (CC)](classified_compilation.md).
:::

## Example

Throughout this sub-page, the federal constitution is used as an example of an entry in the Official Compilation.

- URI: https://fedlex.data.admin.ch/eli/oc/1999/404
- URL: https://www.fedlex.admin.ch/eli/oc/1999/404
- [Metadata viewer](https://fedlex.data.admin.ch/en-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Feli%2Foc%2F1999%2F404)

## URI

The URI of an entry in the Official Compilation contains the following parts:

- Standard namespace and path: `https://fedlex.data.admin.ch/eli/`
- the part `oc/` denotes the Official Compilation, meaning that this URI identifies something that is part of the Official Compilation of the federal law
- `YYYY/` is the year of the publication (for older acts this can just be a number from 1 to 63 and roman I to XI)
- `ID` an identifier that has no specific meaning but is restarting every new year and for older entries, this can also be linked to the starting page number for each language (e.g. `https://fedlex.data.admin.ch/eli/oc/1/183_154_179`)

## General Structure

Every entry in the Official Compilation is of type [jolux:Act](#Act).

For jolux:Act in the Official Compilation, the additional [abstraction levels](abstraction_levels.md) jolux:Expression and jolux:Manifestation are also available for all entries except some older ones (e.g. `https://fedlex.data.admin.ch/eli/oc/1/183_154_179`).

The following figure shows the general structure of an entry in the Official Compilation:

:::{figure-md} oc_general

<img src="img/oc_general.png" class="max-width-500">

General structure of an entry in the Official Compilation.
:::

As the [jolux:Act](#Act) is a very abstract representation of a legislative resource, there is e.g. no title of the law attached to the [jolux:Act](#Act) because this is something language specific and therefore added to the [jolux:Expression](#Expression) of the jolux:Act.

As the Official Compilation is released in a weekly bulletin, all [jolux:Act](#Act) are part of such a bulletin via [jolux:isPartOf](#isPartOf) and the bulletin itself is a type [jolux:Memorial](#Memorial):

:::{admonition} jolux:isPartOf
:class: note
:name: isPartOf
The object property **jolux:isPartOf** is used to connect a [jolux:Act](#Act) to the weekly bulletin that it is part of.
:::

:::{admonition} jolux:Memorial
:class: note
:name: Memorial
The owl:Class **jolux:Memorial** is used for the weekly bulletin that contains the new entries of the Official Compilation and for the Federal Gazette.
:::

## Datatype Properties

- [jolux:publicationDate](#publicationDate)
- [jolux:dateEndApplicability](#dateEndApplicability)
- [jolux:dateEntryInForce](#dateEntryInForce)
- [jolux:dateNoLongerInForce](#dateNoLongerInForce)
- [jolux:dateDocument](#dateDocument)

## Object Properties

Object properties that point to a vocabulary entry:

- [jolux:processType](#procedure-types)
- [jolux:typeDocument](#text-types)
- [jolux:classifiedByTaxonomyEntry](#legal-taxonomy)
- [jolux:legalRessourceGenre](#act-types)
- [jolux:responsibilityOf](#legal-institution)

Object properties that point to an individual:

- [jolux:isRealizedBy](#isRealizedBy)
- [jolux:isPartOf](#isPartOf)

## SPARQL Examples

The following SPARQL query shows all the different jolux:Expression for the federal constitution:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?expression WHERE {
    <https://fedlex.data.admin.ch/eli/oc/1999/404> jolux:isRealizedBy ?expression.
}
```

The following SPARQL query shows all the different jolux:Manifestation for the federal constitution:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?manifestation WHERE {
    <https://fedlex.data.admin.ch/eli/oc/1999/404> jolux:isRealizedBy ?expression.
    ?expression jolux:isEmbodiedBy ?manifestation.
}
```

The following SPARQL query shows all the different jolux:Act that have the legal genre "Basic legislation" and are not yet in force.

```sparql
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?act ?date WHERE {
    ?act jolux:legalResourceGenre <https://fedlex.data.admin.ch/vocabulary/legal-resource-genre/100>;
         jolux:dateEntryInForce ?date.
  FILTER(?date > xsd:date(NOW()))
}
```


---

### Dokument: `subdivisions.md`

# Subdivisions

To structure a legislative resource further, jolux:LegalResourceSubdivision is used:

:::{admonition} jolux:LegalResourceSubdivision
:class: note
:name: LegalResourceSubdivision
The class **jolux:LegalResourceSubdivision** is used to structure each legislative resource into units: Article (basic unit) and elements above and below this in the hierarchy, as well as annexes and other elements. The concrete unit is attached by using [jolux:legalResourceSubdivisionType](#subdivision-types).
:::

## Example

Throughout this sub-page, the following [jolux:LegalResourceSubdivision](#LegalResourceSubdivision) is used as an example.

- URI: https://fedlex.data.admin.ch/eli/cc/1999/404/text
- URL: No URL available for jolux:LegalResourceSubdivision
- [Metadata viewer](https://fedlex.data.admin.ch/de-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Feli%2Fcc%2F1999%2F404%2Ftext)

## URI

The URI of a [jolux:LegalResourceSubdivision](#LegalResourceSubdivision) contains the following parts:

- it starts with the URI of the entry in the Official or Consolidated Compilation
- `/type` denotes the type of the subdivision

## General Structure

The following figure shows the general structure of a [jolux:LegalResourceSubdivision](#LegalResourceSubdivision):

:::{figure-md} subdivision

<img src="img/subdivision.png" class="max-width-600">

General structure of a [jolux:LegalResourceSubdivision](#LegalResourceSubdivision).
:::

The [jolux:LegalResourceSubdivision](#LegalResourceSubdivision) is bound to a [jolux:Work](#Work) through [jolux:legalResourceSubdivisionIsPartOf](#legalResourceSubdivisionIsPartOf).

:::{admonition} jolux:legalResourceSubdivisionIsPartOf
:class: note
:name: legalResourceSubdivisionIsPartOf
The property **jolux:legalResourceSubdivisionIsPartOf** is used to connect a [jolux:LegalResourceSubdivision](#LegalResourceSubdivision) with its [jolux:Work](#Work).
:::

The [jolux:LegalResourceSubdivision](#LegalResourceSubdivision) have a type from the [subdivision types vocabulary](#subdivision-types).

:::{admonition} Hint for legal laypersons
:class: hint
With help of [jolux:LegalResourceSubdivision](#LegalResourceSubdivision), it is possible to divide a legislative resource also on the level of the individual [articles](https://fedlex.data.admin.ch/de-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Fsubdivision-type%2Fart). But this is not systematically done (yet). The single articles are only modelled when it is necessary for a [jolux:LegalResourceImpact](#LegalResourceImpact) (see [SPARQL examples](#sparql-examples) below).
:::

## Object Properties

Object properties that point to a vocabulary entry:

- [jolux:legalResourceSubdivisionType](#subdivision-types)

Object properties that point to an individual:

- [jolux:legalResourceSubdivisionIsPartOf](#legalResourceSubdivisionIsPartOf)

## SPARQL Examples

The following query shows all the subdivisions of the federal constitution in the Classified Compilation with its types:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT * WHERE {
  ?subdivison jolux:legalResourceSubdivisionIsPartOf <https://fedlex.data.admin.ch/eli/cc/1999/404>;
  	jolux:legalResourceSubdivisionType ?type.
}
```

---

### Dokument: `federal_gazette.md`

# Federal Gazette (BBl)

The *Federal Gazette (BBl)* is according to the [lexicon of parliamentary terms](https://www.parlament.ch/en/%C3%BCber-das-parlament/parlamentsw%C3%B6rterbuch/parlamentsw%C3%B6rterbuch-detail?WordId=24#q=federal%20gaz) a general bulletin published by the Confederation, that includes the following texts:

- dispatches from the Federal Council with drafts of laws and other decisions for submission to the Federal Assembly
- reports by Federal Assembly committees with draft proposals and the relevant opinions of the Federal Council
- decrees and acts approved by the Federal Assembly that are subject to an optional or a mandatory referendum, with the exception of federal acts declared to be urgent, which are published in the Official Compilation
- rulings by the Federal Chancellery on the preliminary examination, success or failure of popular initiatives and referendums
- decrees issued by the Federal Council on the results of the popular votes (including all cantonal results)
- reports by the Federal Council on the National Council elections (including all cantonal results) submitted to the National Council
- instructions issued by the Federal Council

The abbreviation BBl is the official English abbreviation according to [Termdat](https://register.ld.admin.ch/termdat/57194) but origins from the German "Bundesblatt".

:::{admonition} Hint for legal laypersons
:class: hint
Federal Gazette (BBl), [Official Compilation (OC)](official_compilation.md) and [Classified Compilation (CC)](classified_compilation.md) are the three main publications in the legislation process. The basic idea (greatly simplified) is the following:

- the Federal Gazette is used to publish the reasons for a legislative process and documents the process
- the Official Compilation is the legally binding publication of all legislation in chronologically order with only the delta (changes) to already existing legislation
- the Classified Compilation is sorted by topics and contains the consolidated legislation (only the currently valid legislation)

During the legislative process, these three publications are of different importance. During development, the Federal Gazette (BBl) is the most important, for entry into force, the Official Compilation (OC) and for working with the current state of the law, the Classified Compilation (CC).
:::

## Example

Throughout this sub-page, the federal council dispatch to the change in the federal constitution for a 13th monthly pension payment.

- URI: https://fedlex.data.admin.ch/eli/fga/2022/1485
- URL: https://www.fedlex.admin.ch/eli/fga/2022/1485
- [Metadata viewer](https://fedlex.data.admin.ch/de-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Feli%2Ffga%2F2022%2F1485)

## URI

The URI of an entry in the Federal Gazette contains the following parts:

- Standard namespace and path: `https://fedlex.data.admin.ch/eli/`
- the part `fga/` denotes the Federal Gazette, meaning that this URI identifies something that is part of the Federal Gazette
- `YYYY/` is the year of the publication
- `ID` an identifier that has no specific meaning but is restarting every new year, for older entries there are also combined numbers possible like `https://fedlex.data.admin.ch/eli/fga/1849/3_215__` that refer to pages in the pulication.

## General Structure

Every entry in the Federal Gazette is of type jolux:Act.

:::{admonition} jolux:Act
:class: note
:name: Act
The owl:Class **jolux:Act** is used for entries in the Federal Gazette and the Official Compilation. It is of the same [abstraction level](abstraction_levels.md) as [jolux:Work](#Work) and all jolux:Act are also jolux:Work.
:::

For jolux:Act in the Federal Gazette, the additional [abstraction levels](abstraction_levels.md) [jolux:Expression](#Expression) and [jolux:Manifestation](#Manifestation) are also available for all entries in the Federal Gazette.

The following figure shows the general structure of an entry in the Federal Gazette:

:::{figure-md} fga_general

<img src="img/fga_general.png" class="max-width-500">

General structure of an entry in the Federal Gazette.
:::

As the Federal Gazette is published in a sequential and chronologically order, the sequence within the current year is annotated via jolux:sequenceInTheYearOfPublication:

:::{admonition} jolux:sequenceInTheYearOfPublication
:class: note
:name: sequenceInTheYearOfPublication
The data property **jolux:sequenceInTheYearOfPublication** is used to connect the [jolux:Act](#Act) of the Federal Gazette to the number of the sequence in the current year.
:::

Each entry in the Federal Gazette is the result of publication process that is linked via jolux:legalResourceWasPublishedByPublicationProcess:

:::{admonition} jolux:legalResourceWasPublishedByPublicationProcess
:class: note
:name: legalResourceWasPublishedByPublicationProcess
The object property **jolux:legalResourceWasPublishedByPublicationProcess** is used to connect an entry in the Federal Gazette to the publication process that led to the publication of this entry.
:::

## Datatype Properties

- [jolux:publicationDate](#publicationDate)
- [jolux:dateDocument](#dateDocument)
- [jolux:sequenceInTheYearOfPublication](#sequenceInTheYearOfPublication)

## Object Properties

Object properties that point to a vocabulary entry:

- [jolux:processType](#procedure-types)
- [jolux:typeDocument](#text-types)
- [jolux:legalResourceFamilyType](#resource-family)
- [jolux:legalResourcePublicationCompleteness](#publication-completeness)
- [jolux:legalResourceGenre](#act-types)
- [jolux:responsibilityOf](#legal-institution)

Object properties that point to an individual:

- [jolux:legalResourceWasPublishedByPublicationProcess](#legalResourceWasPublishedByPublicationProcess)
- [jolux:isRealizedBy](#isRealizedBy)
- [jolux:isPartOf](#isPartOf)

## SPARQL Examples

The following SPARQL query shows the 10 latest federal council dispatches in the Federal Gazette with Italian titles:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>

SELECT ?dispatch ?date ?title WHERE {

	?dispatch jolux:legalResourceFamilyType <https://fedlex.data.admin.ch/vocabulary/resource-family/fga> ;
        jolux:typeDocument <https://fedlex.data.admin.ch/vocabulary/resource-type/23> ;
        jolux:publicationDate ?date ;
        jolux:isRealizedBy ?expression .
  
  ?expression jolux:title ?title ;
        jolux:language <http://publications.europa.eu/resource/authority/language/ITA> .
  
} ORDER BY DESC(?date) LIMIT 10
```

---

### Dokument: `history.md`

# History

The term **history** is used to list all legislative resources that are relevant for a specific entry in the [Classified Compilation (CC)](classified_compilation.md).

There is the possibility to see all relevant events for a specific entry in the [Classified Compilation](classified_compilation.md) in the web frontend by adding `/history` to the URL of the entry. E.g. for seeing all the events for the federal constitution (not available in English), the URL would be `https://www.fedlex.admin.ch/eli/cc/1999/404/de/history`.

There are different mechanisms how legislative resources can be relevant for the history:

## Draft

In creating a new legislative resource, a [jolux:Draft](#Draft) is created.

:::{admonition} jolux:Draft
:class: note
:name: Draft
A **jolux:Draft** is used to bundle all the activities and documents during the process of drafting a new legislative resource.
:::

The following figure shows the general structure of a [jolux:Draft](#Draft):

:::{figure-md} draft_fig

<img src="img/draft.png" class="max-width-600">

General structure of a jolux:Draft.
:::

The following SPARQL query shows all the [jolux:Act](#Act) that werde involved in drafting the federal constitution:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?act WHERE {
    ?draft jolux:hasResultingLegalResource <https://fedlex.data.admin.ch/eli/oc/1999/404>;
        jolux:draftHasLegislativeTask ?task.
    ?task jolux:legislativeTaskHasResultingLegalResource ?act.
} 
```

## Impact

If new legislative resources are created that have an impact on existing ones, they are modelled as [jolux:Impact](#Impact).

The following SPARQL query shows all the [jolux:Act](#Act) that have an impact on the federal constitution:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?act WHERE {
    ?impact jolux:impactFromLegalResource/jolux:legalResourceSubdivisionIsPartOf ?act;
        jolux:impactToLegalResource/jolux:legalResourceSubdivisionIsPartOf <https://fedlex.data.admin.ch/eli/cc/1999/404>.
}
```


---

### Dokument: `introduction.md`


# Introduction

This introduction explains some key terms to understand the scope and structure of this webpage and shows how to use it.

## Fedlex

The Swiss federal government operates the **Fedlex** platform to publish the **federal law**. This platform provides a [website](https://www.fedlex.admin.ch/en) as frontend with easy navigable functions for finding and reading the federal law.

## Metadata and the Actual Text

The data on the Fedlex platform can be divided into two main categories: the **metadata** and the **actual text** of the legal documents. The metadata contains all the information about a legal document that is not part of the actual text but is necessary to understand the context of the document, its relationships to other documents and its history. The actual text on the other hand, is the content of the legal document itself.

The actual text of the legal documents is available in different formats (e.g. HTML, XML, PDF) through the website of Fedlex. Thereby, only the XML files contain the actual text as **structured data**. This machine readable data is modelled according to the [Akoma Ntoso](https://www.oasis-open.org/standard/akn-v1-0/) standard. But this is not part of the JOLux ontology and not the focus of this website.

## JOLux Ontology

The metadata of all the legislative documents of the Fedlex platform is available as [RDF](https://www.w3.org/TR/rdf11-primer/) metadata that is modelled according to the **JOLux ontology**. This ontology is used for describing **legislative resources and their relationships**. JOLux is based on recent developments in bibliographical description, adapting the [FRBR model](https://repository.ifla.org/handle/123456789/811) (Functional requirements for Bibliographic Records, developed by the [IFLA](https://www.ifla.org/)) in order to describe legislative resources.

This website's goal is to document the JOLux ontology and help users to find their way into the RDF metadata of the Fedlex platform and make the most use of it. It is not the basis for the JOLux ontology meaning that there is no completeness of all the aspects of JOLux in this documentation. So this website can not be used to model metadata according to the JOLux ontology but rather to understand metadata that is already modelled with help of JOLux. If complete insight into the JOLux ontology is necessary, it can be [downloaded](https://fedlex.data.admin.ch/filestore/resources/jolux_ontology.zip) as Turtle file for further investigation.

## How to Use this Website

This website has sub-pages for all the important [concepts](reference.md#concepts). A concept is loosely defined an important element of the JOLux ontology. These sub-pages describe the concept in prose. Additional call-out boxes give short definition of JOLux and other terms (see the example below for [ontology](#Ontology)). These boxes are all linked in the [reference](reference.md).

:::{admonition} Ontology
:class: note
:name: Ontology
An ontology is a set of precise descriptive statements about some part of the world (usually referred to as the domain of interest or the subject matter of the ontology). Precise descriptions satisfy several purposes: most notably, they prevent misunderstandings in human communication and they ensure that software behaves in a uniform, predictable way and works well with other software. [Source](https://www.w3.org/TR/owl2-primer/)
:::

The visual representation of parts of the JOLux ontology on this website is loosely based on the [VOWL](https://service.tib.eu/webvowl/) project. In addition, multiple colors represent the different [abstraction levels](abstraction_levels.md) of JOLux.

The following figure shows the elements of graphical representation of JOLux in this documentation using an example of a [jolux:Act](#Act):

:::{figure-md} ontology_elements

<img src="img/ontology_elements.png" class="max-width-600">

Graphical representation of JOLux ontology elements.
:::

The figure above can be read as: Some object of type [jolux:Act](#Act) is connected to an object of type [jolux:Expression](#Expression) via predicate [jolux:isRealizedBy](#isRealizedBy). So the single bubbles do not represent concrete objects but signal class memberships.

## Website as PDF

This website is also available as [PDF](https://raw.githubusercontent.com/swiss/jolux/gh-pages/pdf/jolux.pdf).

## SPARQL Queries

Throughout this webpage, there are examples of SPARQL queries given. The idea is, that these are real queries that can be executed on the [Fedlex SPARQL GUI](https://fedlex.data.admin.ch/en-CH/sparql) to get real up to date results. To do so, below every SPARQL example query, there is a "Execute Query" button that transfers the corresponding query into the SPARQL GUI and executes it to show the tabular result. As the source code of these queries is also given, the user should be encouraged to modify these queries directly in the SPARQL GUI or use it programmatically to their own needs.

The following SPARQL query shows this method by giving the 10 newest published [jolux:Act](#Act) that are available:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT * WHERE {
    ?act a jolux:Act;
         jolux:publicationDate ?date.
} ORDER BY DESC(?date)
LIMIT 10
```

## SPARQL Tutorial for JOLux

There is also a tutorial in the form of a *JupyterLite notebook* available that can be run in the browser. The main focus of this interactive tutorial are the SPARQL queries necessary to work with the Fedlex JOLux data. In the notebook, these queries can be directly executed and changed by the user. The tutorial is available [here](https://swiss.github.io/fedlex-sparql).

## Fedlex URI and URL

All URI of Fedlex raw data resources start with: `https://fedlex.data.admin.ch/eli` whereas `eli` is an abbreviation for [European Legislation Identifier](https://eur-lex.europa.eu/content/help/eurlex-content/eli.html).

These URI can be found on the website of [Fedlex](https://www.fedlex.admin.ch/) through a search. The raw data URI is not the URL shown in the browser address field but can be copied by clicking on the chain icon. If an an URI is put into the browser address field, there is an automatic redirection to the webpage URL that displays the corresponding resource.

Examples for the federal constitution in the Classified Compilation:

- URI: https://fedlex.data.admin.ch/eli/cc/1999/404
- URL: https://www.fedlex.admin.ch/eli/cc/1999/404

The easiest way to have a graph like representation of a Fedlex URI (and not a redirection to the URL) is to put it into the [metadata viewer](https://fedlex.data.admin.ch/en-CH/metadata) of the Fedlex platform. Links to the metadata viewer with prefilled URI can also be programmatically created via URL parameter `value` with the desired URI:

`https://fedlex.data.admin.ch/en-CH/metadata?value=https://fedlex.data.admin.ch/eli/cc/1999/404`

The URLs given in this documentation are given without language identifier. In reality, there is no such URL as https://www.fedlex.admin.ch/eli/cc/1999/404 but only https://www.fedlex.admin.ch/eli/cc/1999/404/en or with other language identifiers like `de`, `fr`, `it` or `rm` in the end. But there is a redirection mechanism in place that automatically redirects to the correct language URL according to browser settings if no language identifier is given.

## Namespaces Declarations

The following namespaces are used throughout this documentation:

| PREFIX | URI |
| :--- | :--- |
| jolux | http://data.legilux.public.lu/resource/ontology/jolux# |
| schema | http://schema.org/ |
| skos | http://www.w3.org/2004/02/skos/core# |
| dcterm | http://purl.org/dc/terms/ |
| xsd | http://www.w3.org/2001/XMLSchema# |
| rdfs | http://www.w3.org/2000/01/rdf-schema# |
| rdf | http://www.w3.org/1999/02/22-rdf-syntax-ns# |
| owl | http://www.w3.org/2002/07/owl# |
| eu | http://publications.europa.eu/resource/authority/ |


---

### Dokument: `dates.md`

# Dates

Concerning legislation, there are a number of dates that are important during the legislative process. All the date literals are modelled with datatype `xsd:date`. The following list tries to give the most important date properties according the lifetime of a legal resource.

## Creation of Legislative Resources

:::{admonition} jolux:eventStartDate
:class: note
:name: eventStartDate
The property jolux:eventStartDate is used to indicate the start date of a legislative process (e.g. [jolux:Consultation](#Consultation)).
:::

:::{admonition} jolux:eventEndDate
:class: note
:name: eventEndDate
The property jolux:eventEndDate is used to indicate the end date of a legislative process (e.g. [jolux:Consultation](#Consultation)).
:::

## Legislative Resources

:::{admonition} jolux:dateDocument
:class: note
:name: dateDocument
The property jolux:dateDocument is used to indicate the decision date of an act, or the date on which the document was adopted. For bills, where there is no formal adoption date, the Document Date is used as the reference date.
:::

:::{admonition} jolux:publicationDate
:class: note
:name: publicationDate
The property jolux:publicationDate denotes the date of first publication in one of the collections. If the same document is republished, this date does not change: it is always the date of the initial publication that is decisive. On the other hand, for consolidations, several publication dates may exist: each new publication of the file generates a new date.
:::

:::{admonition} Hint for legal laypersons
:class: hint
During introduction of a new law, there are two similar but different dates relevant: the date of the **entry into force** and the date of the **applicability** of the law. These two dates can differ. It can happen that the entry into force comes before the law is applicable. This is mainly to allow for preparing the necessary changes in the affected organizations. During this period of time there could be some transitional provisions in place.
:::

:::{admonition} jolux:dateEntryInForce
:class: note
:name: dateEntryInForce
The property jolux:dateEntryInForce denotes the date on which the law starts to have a legal effect (see above).
:::

:::{admonition} jolux:dateApplicability
:class: note
:name: dateApplicability
The property jolux:dateApplicability denotes the date from which a law is applicable (see above).
:::

:::{admonition} Hint for legal laypersons
:class: hint
During cancellation of a law, there are two similar but different dates relevant: the date of the **end of applicability** and the date of the **no longer in force**. The end of applicability is the last day where the law is applicable. The no longer in force date is the first day that the law has no more a legal effect. These two dates can differ in both direction. It could be that the law is first no more applicable and no longer in force later or vice versa.
:::

:::{admonition} jolux:dateEndApplicability
:class: note
:name: dateEndApplicability
The property jolux:dateEndApplicability denotes the last day where a law is applicable.
:::

:::{admonition} jolux:dateNoLongerInForce
:class: note
:name: dateNoLongerInForce
The property jolux:dateNoLongerInForce denotes the first day on which the law has no more a legal effect.
:::

## Special Dates

:::{admonition} jolux:legalResourceImpactHasDateEntryInForce
:class: note
:name: legalResourceImpactHasDateEntryInForce
The property jolux:legalResourceImpactHasDateEntryInForce denotes the effective date of an [jolux:LegalResourceImpact](#LegalResourceImpact).
:::


---

### Dokument: `vocabularies.md`

# Vocabularies

In RDF, a vocabulary is a **set of predefined terms**, that is used to describe resources. These terms are defined in a way that allows them to be used **consistently across different datasets**. In the case of JOLux, vocabularies are specifically used only on the object position of RDF triples.

Fedlex defines and makes use of multiple vocabularies. This sub-page lists an overview and the main vocabularies and its associated properties that are used in describing the legislative resources.

## Available Vocabularies

As all vocabularies are modelled as having the class [skos:ConceptScheme](https://www.w3.org/TR/skos-reference/#schemes), the metadata viewer can give all the vocabularies as incoming relations to skos:ConceptScheme and therefore serves as an [overview on all available vocabularies](https://fedlex.data.admin.ch/de-CH/metadata?value=http:%2F%2Fwww.w3.org%2F2004%2F02%2Fskos%2Fcore%23ConceptScheme).

In addition, the following SPARQL query shows all vocabularies with its name in English, German and French. The name is either `dcterms:title` where available and otherwise `rdfs:label` or empty if there is neither:

```sparql
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT DISTINCT ?vocabulary ?name_en ?name_de ?name_fr WHERE {
    ?vocabulary a skos:ConceptScheme.
  
  # English title
  OPTIONAL {
    ?vocabulary dcterms:title ?title_en .
    FILTER(LANG(?title_en) = "en")
  }
  
  # German title
  OPTIONAL {
    ?vocabulary dcterms:title ?title_de .
    FILTER(LANG(?title_de) = "de")
  }
  
  # French title
  OPTIONAL {
    ?vocabulary dcterms:title ?title_fr .
    FILTER(LANG(?title_fr) = "fr")
  }
  
  # English label
  OPTIONAL {
    ?vocabulary rdfs:label ?label_en .
    FILTER(LANG(?label_en) = "en")
  }
  
  # German label
  OPTIONAL {
    ?vocabulary rdfs:label ?label_de .
    FILTER(LANG(?label_de) = "de")
  }
  
  # French label
  OPTIONAL {
    ?vocabulary rdfs:label ?label_fr .
    FILTER(LANG(?label_fr) = "fr")
  }
  
  # Use ?title if available and otherwise ?label
  BIND(COALESCE(?title_en, ?label_en) AS ?name_en)
  BIND(COALESCE(?title_de, ?label_de) AS ?name_de)
  BIND(COALESCE(?title_fr, ?label_fr) AS ?name_fr)
}
```

## Hierarchical Vocabularies

Some vocabularies are modelled as hierarchy or taxonomy of entries. The following SPARQL query lists all vocabularies that use a hierarchy:

```sparql
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT DISTINCT ?vocabulary ?name_en WHERE {
    ?vocabulary a skos:ConceptScheme;
                skos:hasTopConcept ?top_concept.
  ?top_concept skos:narrower ?narrow.
  
  # English title
  OPTIONAL {
    ?vocabulary dcterms:title ?title_en .
    FILTER(LANG(?title_en) = "en")
  }
  
  # English label
  OPTIONAL {
    ?vocabulary rdfs:label ?label_en .
    FILTER(LANG(?label_en) = "en")
  }
  
  # Use ?title if available and otherwise ?label
  BIND(COALESCE(?title_en, ?label_en) AS ?name_en)
}
```

## Act Types

:::{admonition} Act Types
:class: important
:name: act-types
- URI: https://fedlex.data.admin.ch/vocabulary/legal-resource-genre
- Description: The **act types** vocabulary is used to classify the type of a jolux:Act.
- Predicates: jolux:legalResourceGenre
- [Metadata viewer](https://fedlex.data.admin.ch/en-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Flegal-resource-genre)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/legal-resource-genre>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "en")
}
```

## Consultation Status

:::{admonition} Consultation Status
:class: important
:name: consultation-status
- URI: https://fedlex.data.admin.ch/vocabulary/consultation-status
- Description: The **consultation status** vocabulary is used to classify the current status of a [jolux:Consultation](#Consultation).
- Predicates: jolux:consultationStatus
- [Metadata viewer](https://fedlex.data.admin.ch/en-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Fconsultation-status)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/consultation-status>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "en")
}
```

## Countries

:::{admonition} Countries
:class: important
:name: countries
- URI: https://fedlex.data.admin.ch/vocabulary/country
- Description: The **countries** vocabulary is used to link to a specific country.
- Predicates: jolux:treatyPartyCountry
- [Metadata viewer](https://fedlex.data.admin.ch/de-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Fcountry)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/country>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "en")
}
```

## Draft Document Types

:::{admonition} Draft Document Types
:class: important
:name: draft-document-types
- URI: https://fedlex.data.admin.ch/vocabulary/draft-document-type
- Description: The **draft document types** vocabulary is used to classify the different types in a [jolux:Consultation](#Consultation).
- Predicates: jolux:draftProcessDocumentType
- [Metadata viewer](https://fedlex.data.admin.ch/de-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Fdraft-document-type)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/draft-document-type>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "de")
}
```

As this is a hierarchical vocabulary, the following SPARQL query shows the hierarchy of the entries:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

SELECT (GROUP_CONCAT(CONCAT(STR(?endpoint_level), ": ", STR(?endpoint_label)); separator = " <---- ") AS ?hierarchy) WHERE {
    SELECT * WHERE {
        ?endpoint skos:narrower* ?intermediate;
            skos:prefLabel ?endpoint_label.
        FILTER(lang(?endpoint_label) = "de")
        {
            SELECT ?endpoint (COUNT(?endpoint) as ?endpoint_level) WHERE {
                BIND (<https://fedlex.data.admin.ch/vocabulary/draft-document-type> as ?root)
                ?root skos:hasTopConcept/skos:narrower* ?intermediate.
                ?intermediate skos:narrower* ?endpoint.
            } GROUP BY ?endpoint ORDER BY ?endpoint_level
        }
    } ORDER BY ?intermediate ?endpoint_level
} GROUP BY ?intermediate ORDER BY ?hierarchy
```

## Enforcement Status

:::{admonition} Enforcement Status
:class: important
:name: enforcement-status
- URI: https://fedlex.data.admin.ch/vocabulary/enforcement-status
- Description: The **enforcement status** vocabulary is used to classify the type of a [jolux:ConsolidationAbstract](#ConsolidationAbstract).
- Predicates: jolux:inForceStatus
- [Metadata viewer](https://fedlex.data.admin.ch/en-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Fenforcement-status)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/enforcement-status>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "en")
}
```

## Impact Types

:::{admonition} Impact Types
:class: important
:name: impact-types
- URI: https://fedlex.data.admin.ch/vocabulary/impact-type
- Description: The **impact types** vocabulary is used to classify the type of a jolux:LegalResourceImpact.
- Predicates: jolux:legalResourceImpactHasType
- [Metadata viewer](https://fedlex.data.admin.ch/en-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Fimpact-type)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/impact-type>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "en")
}
```

## Information Sources

:::{admonition} Information Sources
:class: important
:name: information-sources
- URI: https://fedlex.data.admin.ch/vocabulary/information-source
- Description: The **information sources** vocabulary is used to give the information source of a jolux:LegalResourceImpact.
- Predicates: jolux:informationSource
- [Metadata viewer](https://fedlex.data.admin.ch/en-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Finformation-source)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/information-source>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "en")
}
```

There is a special case where the predicate [jolux:informationSource](#information-sources) is used with a predicate that is not in the vocabulary. The following SPARQL query shows the first 100 entries with this object:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT * {
    ?act jolux:informationSource <https://fedlex.data.admin.ch/vocabulary/information-source/data-from-ff-excel> .
} LIMIT 100
```

## Legal Institutions

:::{admonition} Legal Institutions
:class: important
:name: legal-institution
- URI: https://fedlex.data.admin.ch/vocabulary/legal-institution
- Description: The **legal institutions** vocabulary is used to add the responsibility of an institution for [jolux:Act](#Act).
- Predicates: jolux:responsibilityOf, jolux:isOpinionOf, jolux:jolux:institutionInChargeOfTheEvent, jolux:institutionInChargeOfTheEventLevel2
- [Metadata viewer](https://fedlex.data.admin.ch/en-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Flegal-institution)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/legal-institution>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "en")
}
```

As this is a hierarchical vocabulary, the following SPARQL query shows the hierarchy of the entries:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

SELECT (GROUP_CONCAT(CONCAT(STR(?endpoint_level), ": ", STR(?endpoint_label)); separator = " <---- ") AS ?hierarchy) WHERE {
    SELECT * WHERE {
        ?endpoint skos:narrower* ?intermediate;
            skos:prefLabel ?endpoint_label.
        FILTER(lang(?endpoint_label) = "de")
        {
            SELECT ?endpoint (COUNT(?endpoint) as ?endpoint_level) WHERE {
                BIND (<https://fedlex.data.admin.ch/vocabulary/legal-institution> as ?root)
                ?root skos:hasTopConcept/skos:narrower* ?intermediate.
                ?intermediate skos:narrower* ?endpoint.
            } GROUP BY ?endpoint ORDER BY ?endpoint_level
        }
    } ORDER BY ?intermediate ?endpoint_level
} GROUP BY ?intermediate ORDER BY ?hierarchy
```

## Legal Taxonomy

:::{admonition} Legal Taxonomy
:class: important
:name: legal-taxonomy
- URI: https://fedlex.data.admin.ch/vocabulary/legal-taxonomy
- Description: The **legal taxonomy** vocabulary is used to classify entries of a [jolux:ConsolidationAbstract](#ConsolidationAbstract).
- Predicates: jolux:classifiedByTaxonomyEntry 
- [Metadata viewer](https://fedlex.data.admin.ch/en-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Flegal-taxonomy)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/legal-taxonomy>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "en")
}
```

As this is a hierarchical vocabulary, the following SPARQL query shows the hierarchy of the entries:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

SELECT (GROUP_CONCAT(CONCAT(STR(?endpoint_level), ": ", STR(?endpoint_label)); separator = " <---- ") AS ?hierarchy) WHERE {
    SELECT * WHERE {
        ?endpoint skos:narrower* ?intermediate;
            skos:prefLabel ?endpoint_label.
        FILTER(lang(?endpoint_label) = "de")
        {
            SELECT ?endpoint (COUNT(?endpoint) as ?endpoint_level) WHERE {
                BIND (<https://fedlex.data.admin.ch/vocabulary/legal-taxonomy> as ?root)
                ?root skos:hasTopConcept/skos:narrower* ?intermediate.
                ?intermediate skos:narrower* ?endpoint.
            } GROUP BY ?endpoint ORDER BY ?endpoint_level
        }
    } ORDER BY ?intermediate ?endpoint_level
} GROUP BY ?intermediate ORDER BY ?hierarchy
```

As this is a very important vocabulary, there are also two special webpages that show these hierarchical legal taxonomy entries. One for [Swiss law](https://www.fedlex.admin.ch/en/cc/internal-law/1) and one for [international law](https://www.fedlex.admin.ch/en/cc/international-law/0.1).

## Procedure Types

:::{admonition} Procedure Types
:class: important
:name: procedure-types
- URI: https://fedlex.data.admin.ch/vocabulary/type-procedure
- Description: The **procedure types** vocabulary is used to classify the type of a jolux:Act.
- Predicates: jolux:processType
- [Metadata viewer](https://fedlex.data.admin.ch/en-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Ftype-procedure)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/type-procedure>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "en")
}
```

## Publication Completeness

:::{admonition} Publication Completeness
:class: important
:name: publication-completeness
- URI: https://fedlex.data.admin.ch/vocabulary/publication-completeness
- Description: The **publication completeness** vocabulary is used to classify the completeness of a jolux:Act.
- Predicates: jolux:legalResourcePublicationCompleteness
- [Metadata viewer](https://fedlex.data.admin.ch/en-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Fpublication-completeness)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/publication-completeness>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "en")
}
```

## Resource Family

:::{admonition} Resource Family
:class: important
:name: resource-family
- URI: https://fedlex.data.admin.ch/vocabulary/resource-family
- Description: The **resource family** vocabulary is used to classify the type of a jolux:Act.
- Predicates: jolux:legalResourceFamilyType
- [Metadata viewer](https://fedlex.data.admin.ch/en-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Fresource-family)
:::

The following SPARQL query shows all the entries of this vocabulary with its German labels (no English labels available):

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/resource-family>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "de")
}
```

## Subdivision Types

:::{admonition} Subdivision Types
:class: important
:name: subdivision-types
- URI: https://fedlex.data.admin.ch/vocabulary/subdivision-type
- Description: The **subdivision types** vocabulary is used to classify the type of a jolux:LegalResourceSubdivision.
- Predicates: jolux:legalResourceSubdivisionType
- [Metadata viewer](https://fedlex.data.admin.ch/en-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Fsubdivision-type)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/subdivision-type>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "en")
}
```

As this is a hierarchical vocabulary, the following SPARQL query shows the hierarchy of the entries:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

SELECT (GROUP_CONCAT(CONCAT(STR(?endpoint_level), ": ", STR(?endpoint_label)); separator = " <---- ") AS ?hierarchy) WHERE {
    SELECT * WHERE {
        ?endpoint skos:narrower* ?intermediate;
            skos:prefLabel ?endpoint_label.
        FILTER(lang(?endpoint_label) = "de")
        {
            SELECT ?endpoint (COUNT(?endpoint) as ?endpoint_level) WHERE {
                BIND (<https://fedlex.data.admin.ch/vocabulary/subdivision-type> as ?root)
                ?root skos:hasTopConcept/skos:narrower* ?intermediate.
                ?intermediate skos:narrower* ?endpoint.
            } GROUP BY ?endpoint ORDER BY ?endpoint_level
        }
    } ORDER BY ?intermediate ?endpoint_level
} GROUP BY ?intermediate ORDER BY ?hierarchy
```

## Text Types

:::{admonition} Text Types
:class: important
:name: text-types
- URI: https://fedlex.data.admin.ch/vocabulary/resource-type
- Description: The **text types** vocabulary is used to classify the text type of a jolux:Work.
- Predicates: jolux:typeDocument, jolux:historicalTypeDocument
- [Metadata viewer](https://fedlex.data.admin.ch/en-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Fresource-type)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/resource-type>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "en")
}
```

As this is a hierarchical vocabulary, the following SPARQL query shows the hierarchy of the entries:

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

SELECT (GROUP_CONCAT(CONCAT(STR(?endpoint_level), ": ", STR(?endpoint_label)); separator = " <---- ") AS ?hierarchy) WHERE {
    SELECT * WHERE {
        ?endpoint skos:narrower* ?intermediate;
            skos:prefLabel ?endpoint_label.
        FILTER(lang(?endpoint_label) = "de")
        {
            SELECT ?endpoint (COUNT(?endpoint) as ?endpoint_level) WHERE {
                BIND (<https://fedlex.data.admin.ch/vocabulary/resource-type> as ?root)
                ?root skos:hasTopConcept/skos:narrower* ?intermediate.
                ?intermediate skos:narrower* ?endpoint.
            } GROUP BY ?endpoint ORDER BY ?endpoint_level
        }
    } ORDER BY ?intermediate ?endpoint_level
} GROUP BY ?intermediate ORDER BY ?hierarchy
```

## Treaty Subject Themes

:::{admonition} Treaty Subject Themes
:class: important
:name: treaty-subject-themes
- URI: https://fedlex.data.admin.ch/vocabulary/treaty-subject-theme
- Description: The **treaty subject themes** vocabulary is used to classify the subject of a [jolux:TreatyProcess](#TreatyProcess).
- Predicates: jolux:treatySubject
- [Metadata viewer](https://fedlex.data.admin.ch/de-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Ftreaty-subject-theme)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels (only in German because there are no English labels):

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/treaty-subject-theme>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "de")
}
```

## Treaty Types

:::{admonition} Treaty Types
:class: important
:name: treaty-types
- URI: https://fedlex.data.admin.ch/vocabulary/treaty-type
- Description: The **treaty types** vocabulary is used to classify the type of a [jolux:TreatyProcess](#TreatyProcess).
- Predicates: jolux:treatyType
- [Metadata viewer](https://fedlex.data.admin.ch/de-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Ftreaty-type)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels (only in German because there are no English labels):

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/treaty-type>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "de")
}
```

## User Formats

:::{admonition} User Formats
:class: important
:name: user-formats
- URI: https://fedlex.data.admin.ch/vocabulary/user-format
- Description: The **user formats** vocabulary is used to classify the file type of a [jolux:Manifestation](#Manifestation).
- Predicates: jolux:userFormat
- [Metadata viewer](https://fedlex.data.admin.ch/de-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Fvocabulary%2Fuser-format)
:::

The following SPARQL query shows all the entries of this vocabulary with its labels (only in German because there are no English labels):

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?term ?label WHERE {
    ?term a skos:Concept;
        skos:inScheme <https://fedlex.data.admin.ch/vocabulary/user-format>;
        skos:prefLabel ?label.
    FILTER (lang(?label) = "de")
}
```


---

### Dokument: `impacts.md`

# Impacts

Impacts is what connect entries in the [Classified Compilation (CC)](classified_compilation.md) and [Official Compilation (OC)](official_compilation.md). The entries in the Classified Compilation are consolidations of entries in the Official Compilation. This means that entries in the Official Compilation usually have an impact on entries in the Classified Compilation.

Impacts are modelled as jolux:LegalResourceImpact.

:::{admonition} jolux:LegalResourceImpact
:class: note
:name: LegalResourceImpact
The owl:Class **jolux:LegalResourceImpact** is used to build an entry in the Classified Compilation out of different entries in the Official Compilation. Entries in the Official Compilation have impacts on entries in in the Classified Compilation. The jolux:LegalResourceImpact has two main predicates. [jolux:impactFromLegalResource](#impactFromLegalResource) points to the source of the impact and [jolux:impactToLegalResource](#impactToLegalResource) points to the impacted resource.
:::

## Example

Throughout this sub-page, the following [jolux:LegalResourceImpact](#LegalResourceImpact) is used as an example.

- URI: https://fedlex.data.admin.ch/eli/oc/2015/104/legal-analysis/LegalResourceImpact/1
- URL: No URL available for jolux:LegalResourceImpact
- [Metadata viewer](https://fedlex.data.admin.ch/de-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Feli%2Foc%2F2015%2F104%2Flegal-analysis%2FLegalResourceImpact%2F1)

## URI

The URI of a [jolux:LegalResourceImpact](#LegalResourceImpact) contains the following parts:

- it starts with the URI of the entry in the Official Compilation that is the source for the impact.
- `/legal-analysis/LegalResourceImpact/` denotes all impacts
- `ID` an identifier that has no specific meaning

## General Structure

The following figure shows the connection between entries in the Official Compilation and Classified Compilation trough [jolux:LegalResourceImpact](#LegalResourceImpact):

:::{figure-md} impact

<img src="img/impact.png">

Connection between entries in the Official Compilation and the Classified Compilation through impacts.
:::

As it is shown in the figure above, the connection between [jolux:LegalResourceImpact](#LegalResourceImpact) and the entries in the Official Compilation and Classified Compilation is not direct but through [jolux:LegalResourceSubdivision](#LegalResourceSubdivision). The predicates used to connect the source and the target of the impact are [jolux:impactFromLegalResource](#impactFromLegalResource) and [jolux:impactToLegalResource](#impactToLegalResource).

:::{admonition} jolux:impactFromLegalResource
:class: note
:name: impactFromLegalResource
The object predicate **jolux:impactFromLegalResource** is used to connect a [jolux:LegalResourceImpact](#LegalResourceImpact) to a [jolux:LegalResourceSubdivision](#LegalResourceSubdivision) as a source of the impact.
:::

:::{admonition} jolux:impactToLegalResource
:class: note
:name: impactToLegalResource
The object predicate **jolux:impactToLegalResource** is used to connect a [jolux:LegalResourceImpact](#LegalResourceImpact) to a [jolux:LegalResourceSubdivision](#LegalResourceSubdivision) as a target of the impact. The difference to [jolux:impactConsolidatedBy](#impactConsolidatedBy) is that the target here is the [jolux:ConsolidationAbstract](#ConsolidationAbstract).
:::

:::{admonition} jolux:impactConsolidatedBy
:class: note
:name: impactConsolidatedBy
The object predicate **jolux:impactConsolidatedBy** is used to connect a [jolux:LegalResourceImpact](#LegalResourceImpact) to a [jolux:LegalResourceSubdivision](#LegalResourceSubdivision) that is part of the corresponding [jolux:Consolidation](#Consolidation). The difference to [jolux:impactToLegalResource](#impactToLegalResource) is that the target here is the [jolux:Consolidation](#Consolidation) and not the [jolux:ConsolidationAbstract](#ConsolidationAbstract).
:::

## Datatype Properties

- [jolux:legalResourceImpactHasDateEntryInForce](#legalResourceImpactHasDateEntryInForce)

## Object Properties

Object properties that point to a vocabulary entry:

- [jolux:legalResourceImpactHasType](#impact-types)
- [jolux:informationSource](#information-sources)

Object properties that point to an individual:

- [jolux:impactFromLegalResource](#impactFromLegalResource)
- [jolux:impactToLegalResource](#impactToLegalResource)
- [jolux:impactConsolidatedBy](#impactConsolidatedBy)

## SPARQL Examples

The following query shows all the entries in the Official Compilation, that have an impact on the federal constitution:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?act ?date WHERE {
  ?impact jolux:impactFromLegalResource/jolux:legalResourceSubdivisionIsPartOf ?act;
    jolux:impactToLegalResource/jolux:legalResourceSubdivisionIsPartOf <https://fedlex.data.admin.ch/eli/cc/1999/404>.
  ?act jolux:dateEntryInForce ?date.
} ORDER BY ?date
```


---

### Dokument: `citations.md`

# Citations

Legal texts often refer other legislative resources in the form of citations. In JOLux, citations are modelled as [jolux:Citation](#Citation).

:::{admonition} jolux:Citation
:class: note
:name: Citation
A **jolux:Citation** is used to model citations between legislative resources.
:::

The following figure shows the general structure of a citation:

:::{figure-md} citation_fig

<img src="img/citation.png">

General structure of a citation. The dashed lines mean either one of the outgoing connections can be set.
:::

The citations for an entry in the [Classified Compilation](classified_compilation.md) can be shown with the following URL (example for the federal constitution): https://www.fedlex.admin.ch/eli/cc/1999/404/de/quotes. These pages are only available in German, French, and Italian.

## From and To

A citation *from* means the citing resource whereas *to* means the cited resource. So if a legislative resource cites the federal constitution, the citation goes *from* this resource *to* the federal constitution.

:::{admonition} jolux:citationFromLegalResource
:class: note
:name: citationFromLegalResource
The object property **jolux:citationFromLegalResource** is used to connect a [jolux:Citation](#Citation) to a [jolux:LegalResourceSubdivision](#LegalResourceSubdivision) that is the **citing** document.
:::

:::{admonition} jolux:citationToLegalResource
:class: note
:name: citationToLegalResource
The object property **jolux:citationToLegalResource** is used to connect a [jolux:Citation](#Citation) to a [jolux:LegalResourceSubdivision](#LegalResourceSubdivision) that is the **cited** document.
:::

The Citation can either go from a [jolux:Act](#Act) or a [jolux:Consolidation](#Consolidation) to another [jolux:Act](#Act) or [jolux:ConsolidationAbstract](#ConsolidationAbstract). All combinations are possible. But on the *to* side, there is no direct [jolux:Consolidation](#Consolidation) possible, so if the cited resource is in the [Classified Compilation](classified_compilation.md), it is always the [jolux:ConsolidationAbstract](#ConsolidationAbstract) that is cited.

## SPARQL Examples

The following SPARQL query shows all the [jolux:ConsolidationAbstract](#ConsolidationAbstract) with its German titles that cite the federal constitution:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT * WHERE {
	?citation jolux:citationToLegalResource/jolux:legalResourceSubdivisionIsPartOf <https://fedlex.data.admin.ch/eli/cc/1999/404>;
                                        jolux:citationFromLegalResource/jolux:legalResourceSubdivisionIsPartOf/jolux:isMemberOf ?consolidationAbstractFrom.
  ?citation jolux:descriptionFrom ?descriptionFrom;
            jolux:language <http://publications.europa.eu/resource/authority/language/DEU>.
  ?consolidationAbstractFrom jolux:isRealizedBy ?expressionFrom.
  ?expressionFrom jolux:language <http://publications.europa.eu/resource/authority/language/DEU>;
              jolux:title ?titleFrom.
}
```

The following SPARQL query shows the first 100 [jolux:Citation](#Citation) between two [jolux:Act](#Act):

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
SELECT DISTINCT * WHERE {
    ?citation a jolux:Citation;
  	    jolux:citationFromLegalResource/jolux:legalResourceSubdivisionIsPartOf/rdf:type jolux:Act;
	    jolux:citationToLegalResource/jolux:legalResourceSubdivisionIsPartOf/rdf:type jolux:Act.
}
limit 100
```

---

### Dokument: `changes.md`

# Changes

The term **changes** is used to list all changes to a specific entry in the [Classified Compilation](classified_compilation.md) on the level of single articles.

There is the possibility to see all changes of a specific entry in the [Classified Compilation](classified_compilation.md) in the web frontend by adding `/changes` to the URL of the entry. E.g. for seeing all the changes of the federal constitution (not available in English), the URL would be `https://www.fedlex.admin.ch/eli/cc/1999/404/de/changes`.

Changes are extracted from [jolux:Impact](#Impact). There are two methods used to depict the concerned articles depending on the date of the change.

## Older Changes

The concerned articles of older changes are modelled via a [jolux:impactToLegalResourceComment](#impactToLegalResourceComment):

:::{admonition} jolux:impactToLegalResourceComment
:class: note
:name: impactToLegalResourceComment
The datatype property **jolux:impactToLegalResourceComment** lists the impacted articles on the legislative resource from the [jolux:Impact](#Impact) as `rdf:langString`.
:::

## Newer Changes

For newer changes, the impacted articles are modelled as [jolux:LegalResourceSubdivision](#LegalResourceSubdivision) and connected via [jolux:impactToLegalResource](#impactToLegalResource).

## Information Sources

To find out, whether a [jolux:Impact](#Impact) and accordingly the change is generated by the old or the new method, the property [jolux:informationSource](#information-sources) can be used. The following objects are used:

- old system for chronology: <https://fedlex.data.admin.ch/vocabulary/information-source/data-from-geschaeftsstaende>
- old system for modifications: <https://fedlex.data.admin.ch/vocabulary/information-source/data-from-mutation>
- new system, used for chronology and modifications: <https://fedlex.data.admin.ch/vocabulary/information-source/data-from-legiconso>

## SPARQL Examples

The following sparql query lists all the impacts on the federal constitution. The concerned articles are either given in the [jolux:impactToLegalResourceComment](#impactToLegalResourceComment) or modelled as [jolux:LegalResourceSubdivision](#LegalResourceSubdivision):

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT * WHERE {

    ?subdivision jolux:legalResourceSubdivisionIsPartOf <https://fedlex.data.admin.ch/eli/cc/1999/404>.
    ?impact jolux:impactToLegalResource ?subdivision;
        jolux:impactFromLegalResource/jolux:legalResourceSubdivisionIsPartOf ?act;
        jolux:legalResourceImpactHasType ?type.
  
    OPTIONAL {
        ?impact jolux:impactToLegalResourceComment ?comment.
    }
    
    FILTER (!BOUND(?comment) || lang(?comment) = "de")
}
```


---

### Dokument: `classified_compilation.md`

# Classified Compilation (CC)

The *Classified Compilation (CC)* (also known as Systematic Compilation) is according to the [lexicon of parliamentary terms](https://www.parlament.ch/en/%C3%BCber-das-parlament/parlamentsw%C3%B6rterbuch/parlamentsw%C3%B6rterbuch-detail?WordId=216) a regularly updated and revised collection of the legislative resources of the [Official Compilation (OC)](official_compilation.md) arranged under subject headings.

An important aspect of the Classified Compilation is the classification of the entries according to a legal taxonomy. A deeper explanation of the Classified Compilation is also available in [German](https://www.fedlex.admin.ch/de/cc/explanations-cc)/[French](https://www.fedlex.admin.ch/fr/cc/explanations-cc)/[Italian](https://www.fedlex.admin.ch/it/cc/explanations-cc).

This part explains all the important objects that build an entry in the Classified Compilation and it does so with the help of the federal constitution as an example of an entry in the Classified Compilation.

:::{admonition} Hint for legal laypersons
:class: hint
Entries in the Classified Compilation (CC) are consolidations of entries in the Official Compilation (OC). The main reason for having a Classified Compilation is a better usability of the legislative resources because the Classified Compilation represents the current state of a legislative resource.

It is important to realize that the Classified Compilation is not legally binding, the source of the "true law" is always the [Official Compilation](official_compilation.md).
:::

## Example

Throughout this sub-page, the federal constitution is used as an example of an entry in the Classified Compilation.

- URI: https://fedlex.data.admin.ch/eli/cc/1999/404
- URL: https://www.fedlex.admin.ch/eli/cc/1999/404
- [Metadata viewer](https://fedlex.data.admin.ch/en-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Feli%2Fcc%2F1999%2F404)

## URI

The URI of an entry in the Classified Compilation contains the following parts:

- Standard namespace and path: `https://fedlex.data.admin.ch/eli/`
- the part `cc/` denotes the Classified Compilation, meaning that this URI identifies something that is part of the Classified Compilation of the federal law
- `YYYY/` is the year of the publication
- `ID` an identifier that has no specific meaning

The `ID` part has no specific meaning but is following the basic act in the Official Compilation. So the URI of an entry in the Classified Compilation can be created by replacing the `oc` in the URI of the basic act with `cc`. E.g. the URI of the federal constitution in the Official Compilation is `https://fedlex.data.admin.ch/eli/oc/1999/404` and the URI of the federal constitution in the Classified Compilation is `https://fedlex.data.admin.ch/eli/cc/1999/404`. This does not hold true for cases where the base act is not part of the Official Compilation but of the Federal Gazette. In this case, the `fga` part is replaced by `cc` and a suffix `_fga` is appended to the `ID` part E.g. `https://fedlex.data.admin.ch/eli/fga/2012/1262` becomes `https://fedlex.data.admin.ch/eli/cc/2012/1262_fga`. There are other special cases like `https://fedlex.data.admin.ch/eli/cc/2012/136` is based on `https://fedlex.data.admin.ch/eli/fga/2008/1057`.

## General Structure

Every entry in the Classified Compilation is of type jolux:ConsolidationAbstract.

:::{admonition} jolux:ConsolidationAbstract
:class: note
:name: ConsolidationAbstract
The owl:Class **jolux:ConsolidationAbstract** is used for entries in the Classified Compilation.

It is a consolidation because it consolidates different entries from the Official Compilation into a single document that shows the current state. The term *abstract* is not so much meant as a summary but as an abstraction.
:::

A jolux:ConsolidationAbstract has a [jolux:Expression](#Expression) attached for representing the title and abbreviation in different languages of this consolidation because this does not change. But there are no [jolux:Manifestation](#Manifestation) these only exist for [jolux:Consolidation](#Consolidation).

:::{admonition} jolux:Consolidation
:class: note
:name: Consolidation
The owl:Class **jolux:Consolidation** is used for versions that represent a [jolux:ConsolidationAbstract](#ConsolidationAbstract) at a specific time. It is of the same [abstraction level](abstraction_levels.md) as [jolux:Work](#Work) and all jolux:Consolidation are also jolux:Work.

The different jolux:Consolidation are no "deltas" of the changes but always the complete state a the specific point in time.
:::

For [jolux:Consolidation](#Consolidation), the additional [abstraction levels](abstraction_levels.md) [jolux:Expression](#Expression) and [jolux:Manifestation](#Manifestation) are usually also available for all entries. This excludes some older ones and those that are not yet published.

The connection between [jolux:Consolidation](#Consolidation) and [jolux:ConsolidationAbstract](#ConsolidationAbstract) is made with [jolux:isMemberOf](#isMemberOf).

:::{admonition} jolux:isMemberOf
:class: note
:name: isMemberOf
The object property **jolux:isMemberOf** is used to connect a [jolux:Consolidation](#Consolidation) to a [jolux:ConsolidationAbstract](#ConsolidationAbstract). It is also used to connect the weekly bulletins of the Official Compilation to the yearly collection.
:::

Each jolux:ConsolidationAbstract is based on an [jolux:Act](#Act) through [jolux:basicAct](#basicAct).

:::{admonition} jolux:basicAct
:class: note
:name: basicAct
The object property **jolux:basicAct** is used to connect a [jolux:ConsolidationAbstract](#ConsolidationAbstract) to a [jolux:Act](#Act). The connected act is the first version of the consolidation.
:::

The following figure shows the general structure of an entry in the Classified Compilation:

:::{figure-md} cc_general

<img src="img/cc_general.png">

General structure of an entry in the Classified Compilation.
:::

## Legal Taxonomy

As the name Classified Compilation suggests, there is a classification scheme that sorts the entries in the Classified Compilation according to a legal taxonomy. This taxonomy is hierarchical and formulated as [vocabulary](#legal-taxonomy).

## Datatype Properties

### jolux:ConsolidationAbstract

- [jolux:dateEntryInForce](#dateEntryInForce)
- [jolux:dateDocument](#dateDocument)
- [jolux:dateNoLongerInForce](#dateNoLongerInForce)
- [jolux:dateEndApplicability](#dateEndApplicability)

### jolux:Consolidation

- [jolux:publicationDate](#publicationDate)
- [jolux:dateApplicability](#dateApplicability)
- [jolux:dateEndApplicability](#dateEndApplicability)

## Object Properties

### jolux:ConsolidationAbstract

Object properties that point to a vocabulary entry:

- [jolux:typeDocument](#text-types)
- [jolux:classifiedByTaxonomyEntry](#legal-taxonomy)
- [jolux:inForceStatus](#enforcement-status)

Object properties that point to an individual:

- [jolux:basicAct](#basicAct)
- [jolux:isRealizedBy](#isRealizedBy)

### jolux:Consolidation

Object properties that point to an individual:

- [jolux:isMemberOf](#isMemberOf)
- [jolux:isRealizedBy](#isRealizedBy)

## SPARQL Examples

The following SPARQL query shows all the different versions of the federal constitution:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT * WHERE {
	?consolidation jolux:isMemberOf <https://fedlex.data.admin.ch/eli/cc/1999/404>.
}
```

The following SPARQL query gives the PDF link to the latest version of the constitution in English through a chain to [jolux:Consolidation](#Consolidation), [jolux:Expression](#Expression) and [jolux:Manifestation](#Manifestation):

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT * WHERE {
	?work jolux:isMemberOf <https://fedlex.data.admin.ch/eli/cc/1999/404>;
                jolux:dateApplicability ?date;
                jolux:isRealizedBy ?expression.
  ?expression jolux:language <http://publications.europa.eu/resource/authority/language/ENG>;
              jolux:isEmbodiedBy ?manifestation.
  ?manifestation jolux:format <http://publications.europa.eu/resource/authority/file-type/PDF>;
                 jolux:isExemplifiedBy ?url.
} ORDER BY DESC(?date)
LIMIT 1
```

---

### Dokument: `abstraction_levels.md`

# Abstraction Levels

In JOLux, all the different legislative resources are usually described through **three different levels of abstraction**. These levels are necessary to be able to reference legislative resources either depending on language and file format or not.

## Work, Expression and Manifestation

:::{admonition} jolux:Work
:class: note
:name: Work
The owl:Class **jolux:Work** is a general abstraction for all the different legislative resources in JOLux. All the objects with type jolux:Work have additional types added to differentiate between the diverse legislative resources. 

As jolux:Work is a general abstraction, the jolux:Work is *language and file-format agnostic*.
:::

:::{admonition} jolux:Expression
:class: note
:name: Expression
The owl:Class **jolux:Expression** is a *language specific* representation of a jolux:Work. The jolux:Expression is *file-format agnostic*.
:::

:::{admonition} jolux:Manifestation
:class: note
:name: Manifestation
The owl:Class **jolux:Manifestation** is a *file-format specific* representation of a jolux:Expression entity. So an jolux:Manifestation is a *language and file-format specific* representation of a jolux:Work.
:::

So basically, [jolux:Work](#Work), [jolux:Expression](#Expression) and [jolux:Manifestation](#Manifestation) always come together to form a rich representation of a legislative resource. 

## Object Properties

The vocabulary used to connect these abstraction levels is as following:

:::{admonition} jolux:isRealizedBy
:class: note
:name: isRealizedBy
The object property **jolux:isRealizedBy** points from a [jolux:Work](#Work) to a [jolux:Expression](#Expression).
:::

:::{admonition} jolux:isEmbodiedBy
:class: note
:name: isEmbodiedBy
The object property **jolux:isEmbodiedBy** points from a [jolux:Expression](#Expression) to a [jolux:Manifestation](#Manifestation).
:::

:::{admonition} jolux:isExemplifiedBy
:class: note
:name: isExemplifiedBy
The object property **jolux:isExemplifiedBy** points from a [jolux:Manifestation](#Manifestation) to an object that represent the URL of the actual document.
:::

The following figure shows the different abstraction levels and the object properties to connect them:

:::{figure-md} abs_levels

<img src="img/abstraction_levels.png" class="max-width-500">

Relation between jolux:Work, jolux:Expression und jolux:Manifestation.
:::

## SPARQL Examples

The following question uses the above introduced abstraction levels to drill down from the URI of the federal constitution in the [Official Compilation](official_compilation.md) to the link of the PDF document in German:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT * WHERE {
    <https://fedlex.data.admin.ch/eli/oc/1999/404> jolux:isRealizedBy ?expression.
    ?expression jolux:language <http://publications.europa.eu/resource/authority/language/DEU>;
        jolux:isEmbodiedBy ?manifestation.
    ?manifestation jolux:userFormat <https://fedlex.data.admin.ch/vocabulary/user-format/pdf-a>;
        jolux:isExemplifiedBy ?url.
}
```


---

### Dokument: `consultations.md`

# Consultations

A *consultation* is the process of asking for feedback on a draft of a legislative resource.

## Example

Throughout this sub-page, the following consultation with a possible impact on the federal constitution is used as an example:

- URI: https://fedlex.data.admin.ch/eli/dl/proj/2022/59/cons_1
- URL: https://www.fedlex.admin.ch/de/consultation-procedures/ended/2022#https://fedlex.data.admin.ch/eli/dl/proj/2022/59/cons_1
- [Metadata viewer](https://fedlex.data.admin.ch/de-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Feli%2Fdl%2Fproj%2F2022%2F59%2Fcons_1)

## URI

The URI of a consultation contains the following parts:

- Standard namespace and path: `https://fedlex.data.admin.ch/eli/`
- the part `dl/proj` is used as path for all consultations (dl stands for draft legislation and proj for project)
- `YYYY/` is the year of the consultation
- `ID` an identifier that has no specific meaning but restarts every year
- `cons_1` is used for every consultation

## General Structure

Every consultation is of type jolux:Consultation.

:::{admonition} jolux:Consultation
:class: note
:name: Consultation
The owl:Class **jolux:Consultation** is used for consultations.
:::

A jolux:Consultation has a foreseen impact to a legislative resource. This is given by jolux:foreseenImpactToLegalResource:

:::{admonition} jolux:foreseenImpactToLegalResource
:class: note
:name: foreseenImpactToLegalResource
The object property **jolux:foreseenImpactToLegalResource** is used to connect a [jolux:Consultation](#Consultation) to a [jolux:Work](#Work) (usually a [jolux:ConsolidationAbstract](#ConsolidationAbstract)).
:::

The jolux:Consultation is structured into different jolux:ConsultationTask that are connected to the [jolux:Consultation](#Consultation) with the object property [jolux:hasSubTask](#hasSubTask):

:::{admonition} jolux:ConsultationTask
:class: note
:name: ConsultationTask
The owl:Class **jolux:ConsultationTask** is used for the different tasks of a jolux:Consultation.
:::

:::{admonition} jolux:hasSubTask
:class: note
:name: hasSubTask
The object property **jolux:hasSubTask** is used to connect a [jolux:Consultation](#Consultation) to a [jolux:ConsultationTask](#ConsultationTask).
:::

The following figure shows the general structure of a consultation:

:::{figure-md} fig_consultation

<img src="img/consultation.png" class="max-width-500">

General structure of a consultation.
:::

There are four types of jolux:ConsultationTask:

- jolux:ConsultationPreparation
- jolux:ConsultationPhase
- jolux:PositionStatementPublication
- jolux:ResultOfAConsultationPublication

:::{admonition} jolux:ConsultationPreparation
:class: note
:name: ConsultationPreparation
The owl:Class **jolux:ConsultationPreparation** is used for the preparation of a consultation. It contains mainly some metadata. It is not always present for every consultation.
:::

:::{admonition} jolux:ConsultationPhase
:class: note
:name: ConsultationPhase
The owl:Class **jolux:ConsultationPhase** is used to form the actual object of the consultation.
:::

The following figure shows the structure of the [jolux:ConsultationPhase](#ConsultationPhase):

:::{figure-md} fig_consultation_phase

<img src="img/consultation_phase.png">

Structure of a jolux:ConsultationPhase. There are multiple documents of type jolux:DraftRelatedDocument.
:::

The most important properties for a jolux:ConsultationPhase are:

- jolux:opinionIsAboutDraftDocument
- jolux:opinionHasDraftRelatedDocument

:::{admonition} jolux:opinionIsAboutDraftDocument
:class: note
:name: opinionIsAboutDraftDocument
The property **jolux:opinionIsAboutDraftDocument** is used to connect the actual consultation document to the jolux:ConsultationPhase.
:::

:::{admonition} jolux:opinionHasDraftRelatedDocument
:class: note
:name: opinionHasDraftRelatedDocument
The property **jolux:opinionHasDraftRelatedDocument** is used to connect the accompanying documents to the different jolux:ConsultationTask (e.g. jolux:ConsultationPhase).
:::

All the [jolux:DraftRelatedDocument](#DraftRelatedDocument) from the [jolux:ConsultationPhase](#ConsultationPhase) have a [jolux:draftProcessDocumentType](#draftProcessDocumentType) that has the supercategory https://fedlex.data.admin.ch/vocabulary/draft-document-type/10

The most important documents of the [jolux:ConsultationPhase](#ConsultationPhase) have the following entries from the [draft document types vocabulary](#draft-document-types):

- the actual draft document: https://fedlex.data.admin.ch/vocabulary/draft-document-type/11
- the explanatory report: https://fedlex.data.admin.ch/vocabulary/draft-document-type/12
- The recipients list: https://fedlex.data.admin.ch/vocabulary/draft-document-type/14 

:::{admonition} jolux:PositionStatementPublication
:class: note
:name: PositionStatementPublication
The owl:Class **jolux:PositionStatementPublication** is used to publish the complete collected position statements of the consultation recipients.
:::

All the [jolux:DraftRelatedDocument](#DraftRelatedDocument) from the [jolux:PositionStatementPublication](#PositionStatementPublication) have a [jolux:draftProcessDocumentType](#draftProcessDocumentType) that has the supercategory https://fedlex.data.admin.ch/vocabulary/draft-document-type/20

The most important document of the [jolux:PositionStatementPublication](#PositionStatementPublication) has the following entry from the [draft document types vocabulary](#draft-document-types):

- the complete collected opinions from the consultation recipients: https://fedlex.data.admin.ch/vocabulary/draft-document-type/21

:::{admonition} jolux:ResultOfAConsultationPublication
:class: note
:name: ResultOfAConsultationPublication
The owl:Class **jolux:ResultOfAConsultationPublication** is used to publish the result of a consultation in form of a report of the consultation publishing authority.
:::

All the [jolux:DraftRelatedDocument](#DraftRelatedDocument) from the [jolux:ResultOfAConsultationPublication](#ResultOfAConsultationPublication) have a [jolux:draftProcessDocumentType](#draftProcessDocumentType) that has the supercategory https://fedlex.data.admin.ch/vocabulary/draft-document-type/30

The most important document of the [jolux:ResultOfAConsultationPublication](#ResultOfAConsultationPublication) has the following entry from the [draft document types vocabulary](#draft-document-types):

- the results report: https://fedlex.data.admin.ch/vocabulary/draft-document-type/31

## Datatype Properties

### jolux:Consultation

The [following SPARQL query](https://fedlex.data.admin.ch/de-CH/sparql#query=PREFIX+jolux%3A+%3Chttp%3A%2F%2Fdata.legilux.public.lu%2Fresource%2Fontology%2Fjolux%23%3E%0ASELECT+DISTINCT+%3Fp+WHERE+%7B%0A%0A%09%3Fcon+a+jolux%3AConsultation%3B%0A++++++%3Fp+%3Fo.%0A++%0A++FILTER(isLiteral(%3Fo))%0A%7D&contentTypeConstruct=text%2Fturtle&contentTypeSelect=application%2Fsparql-results%2Bjson&endpoint=%2Fsparqlendpoint&requestMethod=POST&tabTitle=Query&headers=%7B%7D&outputFormat=table) shows all different datatype properties for jolux:Consultation. These properties are self explanatory.

### jolux:ConsultationTask

- [jolux:eventEndDate](#eventEndDate)
- [jolux:eventStartDate](#eventStartDate)

## Object Properties

### jolux:Consultation

Object properties that point to a vocabulary entry:

- [jolux:consultationStatus](#consultation-status)
- [jolux:isOpinionOf](#legal-institution)

Object properties that point to an individual:

- [jolux:foreseenImpactToLegalResource](#foreseenImpactToLegalResource)
- [jolux:hasSubTask](#hasSubTask)

### jolux:ConsultationTask

Object properties that point to a vocabulary entry:

- [jolux:institutionInChargeOfTheEvent](#legal-institution)
- [jolux:institutionInChargeOfTheEventLevel2](#legal-institution)

Object properties that point to an individual:

- [jolux:opinionHasDraftRelatedDocument](#opinionHasDraftRelatedDocument)
- [jolux:opinionIsAboutDraftDocument](#opinionIsAboutDraftDocument)

## SPARQL Examples

The following SPARQL query shows all the [jolux:Consultation](#Consultation) with their title in French that have a foreseen impact to the federal constitution:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT * WHERE {

    ?consultation a jolux:Consultation;
        jolux:foreseenImpactToLegalResource <https://fedlex.data.admin.ch/eli/cc/1999/404>;
        jolux:eventTitle ?title.
  
    FILTER(lang(?title) = "fr")
}
```

The following SPARQL query shows all the planned consultations and the one that are in preparation with their title in German:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT * WHERE {

	?consultation a jolux:Consultation;
        jolux:eventTitle ?title;
        jolux:consultationStatus ?status.
  
  VALUES ?status {
    <https://fedlex.data.admin.ch/vocabulary/consultation-status/0>
    <https://fedlex.data.admin.ch/vocabulary/consultation-status/1>
  }
   
  FILTER(lang(?title) = "de")
  }
```

The following SPARQL query gives the links to the Italian result reports of the 10 last closed consultations.

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?title ?date ?url WHERE {

	?consultation a jolux:Consultation;
        jolux:eventTitle ?title;
        jolux:hasSubTask ?result_phase, ?consultation_phase.
  
    FILTER(lang(?title) = "it")

    ?result_phase a jolux:ResultOfAConsultationPublication;
        jolux:opinionHasDraftRelatedDocument ?result.
    ?result jolux:draftProcessDocumentType <https://fedlex.data.admin.ch/vocabulary/draft-document-type/31>;
        jolux:isRealizedBy ?expression.
    ?expression jolux:language <http://publications.europa.eu/resource/authority/language/ITA>;
        jolux:isEmbodiedBy ?manifestation.
    ?manifestation jolux:userFormat <https://fedlex.data.admin.ch/vocabulary/user-format/pdf-a>;
        jolux:isExemplifiedBy ?url.
    
    ?consultation_phase a jolux:ConsultationPhase;
          jolux:eventEndDate ?date.

} ORDER BY DESC(?date)
LIMIT 10
```


---

### Dokument: `treaties.md`

# International Treaties

According to [Termdat](https://www.termdat.bk.admin.ch/entry/109678), an international treaty is an "international agreement concluded between states in written form and governed by international law, whether embodied in a single instrument or in two or more related instruments and whatever its particular designation".

:::{admonition} Hint for legal laypersons
:class: hint
International Treaties are sometimes but not always approbated into the [Official Compilation](official_compilation.md).
:::

## Example

Throughout this sub-page, the following treaty process is used as an example.

- URI: https://fedlex.data.admin.ch/eli/treaty/2024/0311
- URL: https://www.fedlex.admin.ch/eli/treaty/2024/0311/de
- [Metadata viewer](https://fedlex.data.admin.ch/de-CH/metadata?value=https:%2F%2Ffedlex.data.admin.ch%2Feli%2Ftreaty%2F2024%2F0311)

## URI

The URI of a treaty process contains the following parts:

- Standard namespace and path: `https://fedlex.data.admin.ch/eli/`
- the part `treaty/` shows that it is about a treaty
- `YYYY/` is the year of the publication
- `ID` an identifier that has no specific meaning

## General Structure

Treaties evolve around a jolux:TreatyProcess.

:::{admonition} jolux:TreatyProcess
:class: note
:name: TreatyProcess
The owl:Class **jolux:TreatyProcess** is used group the important elements of an international treaty.
:::

The following figure shows the general structure of a treaty process:

:::{figure-md} treaty_process

<img src="img/treaty_process.png">

General structure of a treaty process.
:::

A jolux:TreatyProcess is described by the following properties:

:::{admonition} jolux:bilateral
:class: note
:name: bilateral
The datatype property **jolux:bilateral** is used to classify whether a treaty is bilateral. The datatype is xsd:boolean.
:::

:::{admonition} jolux:titleTreaty
:class: note
:name: titleTreaty
The datatype property **jolux:titleTreaty** links to the title of the treaty. The datatype is rdf:langString.
:::

:::{admonition} jolux:treatySignatureDate
:class: note
:name: treatySignatureDate
The datatype property **jolux:treatySignatureDate** links to the date of the signature of the treaty. The datatype is xsd:date.
:::

:::{admonition} jolux:treatySignaturePlace
:class: note
:name: treatySignaturePlace
The datatype property **jolux:treatySignaturePlace** links to the place of the signature of the treaty. The datatype is xsd:string.
:::

Entities of class jolux:TreatyProcess have different jolux:TaskForTreaty added.

:::{admonition} jolux:TaskForTreaty
:class: note
:name: TaskForTreaty
The owl:Class **jolux:TaskForTreaty** is used as class for all the tasks that are necessary for concluding a treaty.
:::

The tasks are linked to the process via jolux:treatyProcessHasTask.

:::{admonition} jolux:treatyProcessHasTask
:class: note
:name: treatyProcessHasTask
The object property **jolux:treatyProcessHasTask** links a jolux:TreatyProcess to a jolux:TaskForTreaty.
:::

The possible types of tasks are given in the section [SPARQL Example](#sparql-examples).

The result of an international treaty is always a jolux:TreatyDocument.

:::{admonition} jolux:TreatyDocument
:class: note
:name: TreatyDocument
The owl:Class **jolux:TreatyDocument** is used for the resulting treaty of the [jolux:TreatyProcess](#TreatyProcess).
:::

The jolux:TreatyDocument is linked via jolux:treatyProcessHasResultingTreatyDocument.

:::{admonition} jolux:treatyProcessHasResultingTreatyDocument
:class: note
:name: treatyProcessHasResultingTreatyDocument
The object property **jolux:treatyProcessHasResultingTreatyDocument** links a [jolux:TreatyProcess](#TreatyProcess) to a [jolux:TreatyDocument](#TreatyDocument).
:::

If there is an approbation into the [Official Compilation](official_compilation.md) The approbation act is linked to the treaty process via jolux:approbationAct.

:::{admonition} jolux:approbationAct
:class: note
:name: approbationAct
The object property **jolux:approbationAct** links a [jolux:TreatyProcess](#TreatyProcess) to a [jolux:Act](#Act) in the [Official Compilation](official_compilation.md).
:::

## Datatype Properties for jolux:TreatyProcess

- [jolux:bilateral](#bilateral)
- [jolux:titleTreaty](#titleTreaty)
- [jolux:treatySignatureDate](#treatySignatureDate)
- [jolux:treatySignaturePlace](#treatySignaturePlace)

## Object Properties for jolux:TreatyProcess

Object properties that point to a vocabulary entry:

- [jolux:treatySubject](#treaty-subject-themes)
- [jolux:treatyType](#treaty-types)
- [jolux:treatyPartyCountry](#countries)
- [jolux:classifiedByTaxonomyEntry](#legal-taxonomy)

Object properties that point to an individual:

- [jolux:treatyProcessHasTask](#treatyProcessHasTask)
- [jolux:treatyProcessHasResultingTreatyDocument](#treatyProcessHasResultingTreatyDocument)
- [jolux:approbationAct](#approbationAct)  

## SPARQL Examples

The following SPARQL query shows all the different classes that are used on a jolux:TaskForTreaty to further segment these tasks:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT DISTINCT ?class WHERE {
  ?task a jolux:TaskForTreaty;
        a ?class.
  FILTER(?class != <http://data.legilux.public.lu/resource/ontology/jolux#Event>)
}
```

The class jolux:Event is filtered because all jolux:TaskForTreaty are also jolux:Event.

The following SPARQL query shows the 100 newest treaties that have an English title with the approbation act if available:

```sparql
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT * WHERE {

  ?treaty_process a jolux:TreatyProcess;
                  jolux:treatySignatureDate ?date;
                  jolux:titleTreaty ?title.
  
  OPTIONAL {
    ?treaty_process jolux:approbationAct ?act.
  }
  
  FILTER(lang(?title) = "en")
  FILTER(?title != ""@en)
  
} 
ORDER BY DESC(?date)
LIMIT 100
```


---

## TEIL 2: PROJECT CODE & OUTPUTS

### Ordner: `src/data_crisp/jolux/`

#### Skript: `01_macro_context_rules.py`

##### Code:
```python
"""
CRISP-DM: Data Understanding & Data Preparation
PHASE 1: MAKRO-EBENE (JOLux Context & Metadata)

Regelwerk:
1. JOLux ist die alleinige Ground Truth (Master) für Metadaten eines Gesetzes.
2. Ein Gesetz wird als URI der Systematischen Sammlung (cc) abstrahiert (ConsolidationAbstract).
3. Wir benötigen die SR-Nummer (Taxonomie), den Ursprungserlass (BasicAct) und 
   den wahren Download-Link zum Akoma Ntoso XML der aktuellsten Fassung.
"""

import requests

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

def extract_macro_context(eli_uri):
    """
    Extrahiert die entscheidenden Makro-Metadaten aus JOLux und bereitet sie 
    für den Neo4j `:LegalWork` Knoten vor.
    """
    
    # Diese Query liest die essenziellen Eigenschaften des abstrakten Gesetzes aus
    # und sucht die aktuellste Fassung, um den XML-Link (Manifestation) zu holen.
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    
    SELECT DISTINCT ?srNumber ?shortTitle ?basicActUri ?xmlUrl WHERE {{
      
      # 1. Metadaten des abstrakten Gesetzes
      OPTIONAL {{ <{eli_uri}> jolux:historicalLegalId ?srNumber . }}
      OPTIONAL {{ <{eli_uri}> jolux:basicAct ?basicActUri . }}
      
      # Den Titel der deutschen Ursprungsfassung für Abkürzungen holen
      OPTIONAL {{
        <{eli_uri}> jolux:isRealizedBy ?expr .
        ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
              jolux:title ?shortTitle .
      }}
      
      # 2. Aktuellste zeitliche Fassung suchen, um die XML-Datei zu finden
      OPTIONAL {{
        ?consolidation jolux:isMemberOf <{eli_uri}> ;
                       jolux:dateApplicability ?date ;
                       jolux:isRealizedBy ?consExpr .
        ?consExpr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
                  jolux:isEmbodiedBy ?manifestation .
        ?manifestation jolux:isExemplifiedBy ?xmlUrl .
        FILTER(CONTAINS(STR(?xmlUrl), "xml"))
      }}
    }}
    ORDER BY DESC(?date)
    LIMIT 1
    """
    
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    
    macro_data = {
        "id": eli_uri,
        "type": "LegalWork",
        "sr_number": None,
        "title": None,
        "basic_act": None,
        "xml_download_url": None,
        "is_stub": False
    }
    
    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])
        if bindings:
            b = bindings[0]
            macro_data["sr_number"] = b.get("srNumber", {}).get("value")
            macro_data["title"] = b.get("shortTitle", {}).get("value")
            macro_data["basic_act"] = b.get("basicActUri", {}).get("value")
            macro_data["xml_download_url"] = b.get("xmlUrl", {}).get("value")
            
    return macro_data

if __name__ == "__main__":
    ENG_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
    result = extract_macro_context(ENG_ELI)
    
    print("=== CRISP-DM: JOLUX MACRO CONTEXT EXTRACTED ===")
    for k, v in result.items():
        print(f"{k}: {v}")
```

##### Terminal Ausgabe (Output):
```text
=== CRISP-DM: JOLUX MACRO CONTEXT EXTRACTED ===
id: https://fedlex.data.admin.ch/eli/cc/2017/762
type: LegalWork
sr_number: 730.0
title: Energiegesetz vom 30. September 2016 (EnG)
basic_act: https://fedlex.data.admin.ch/eli/oc/2017/762
xml_download_url: https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2017/762/20260401/de/xml/fedlex-data-admin-ch-eli-cc-2017-762-20260401-de-xml.xml
is_stub: False

```

---

#### Skript: `02_meso_micro_xml_rules.py`

##### Code:
```python

```

##### Terminal Ausgabe (Output):
```text
[Keine Ausgabe / Stille Ausführung]
```

---

### Ordner: `src/data_crisp/jolux/explore/`

#### Skript: `01_explore_jolux.py`

##### Code:
```python
import requests
import json

# Der offizielle oeffentliche SPARQL-Endpoint von Fedlex
SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

def explore_legal_work(eli_uri):
    print(f"\n🚀 Pinge Fedlex SPARQL Endpoint fuer: {eli_uri} ...\n")
    
    query = f"""
    SELECT ?subject ?predicate ?object
    WHERE {{
      {{
        <{eli_uri}> ?predicate ?object .
        BIND(<{eli_uri}> AS ?subject)
      }}
      UNION
      {{
        ?subject ?predicate <{eli_uri}> .
        BIND(<{eli_uri}> AS ?object)
      }}
      FILTER(CONTAINS(STR(?predicate), "jolux"))
    }}
    """
    
    headers = {
        "Accept": "application/sparql-results+json",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print("=== GEFUNDENE JOLUX DATEN (SR 730.0) ===")
        print(f"{'KNOTEN / WERT':<60} | KANTE (PRAEDIKAT)")
        print("-" * 100)
        
        for row in data["results"]["bindings"]:
            subj = row["subject"]["value"]
            pred = row["predicate"]["value"]
            obj = row["object"]["value"]
            
            pred_short = "jolux:" + (pred.split("#")[-1] if "#" in pred else pred.split("/")[-1])
            
            if subj == eli_uri:
                print(f"[Ausgehend] {obj:<49} | {pred_short}")
            else:
                print(f"[Eingehend] {subj:<49} | {pred_short}")
                
        print("-" * 100 + "\n")
    else:
        print(f"❌ Fehler: {response.status_code} - {response.text}")

if __name__ == "__main__":
    ENG_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
    explore_legal_work(ENG_ELI)
```

##### Terminal Ausgabe (Output):
```text

🚀 Pinge Fedlex SPARQL Endpoint fuer: https://fedlex.data.admin.ch/eli/cc/2017/762 ...

=== GEFUNDENE JOLUX DATEN (SR 730.0) ===
KNOTEN / WERT                                                | KANTE (PRAEDIKAT)
----------------------------------------------------------------------------------------------------
[Ausgehend] 2016-09-30                                        | jolux:dateDocument
[Ausgehend] 730.0                                             | jolux:historicalLegalId
[Ausgehend] https://fedlex.data.admin.ch/eli/cc/2017/762/de   | jolux:isRealizedBy
[Ausgehend] https://fedlex.data.admin.ch/eli/cc/2017/762/fr   | jolux:isRealizedBy
[Ausgehend] https://fedlex.data.admin.ch/eli/cc/2017/762/it   | jolux:isRealizedBy
[Ausgehend] https://fedlex.data.admin.ch/eli/cc/2017/762/rm   | jolux:isRealizedBy
[Ausgehend] https://fedlex.data.admin.ch/vocabulary/enforcement-status/0 | jolux:inForceStatus
[Ausgehend] https://fedlex.data.admin.ch/vocabulary/resource-type/54 | jolux:historicalTypeDocument
[Ausgehend] https://fedlex.data.admin.ch/vocabulary/legal-taxonomy/8495 | jolux:classifiedByTaxonomyEntry
[Ausgehend] https://fedlex.data.admin.ch/eli/oc/2017/762      | jolux:basicAct
[Ausgehend] 2018-01-01                                        | jolux:dateEntryInForce
[Ausgehend] https://fedlex.data.admin.ch/vocabulary/resource-type/21 | jolux:typeDocument
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/20221001 | jolux:isMemberOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/20251001 | jolux:isMemberOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/20180101 | jolux:isMemberOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/20230315 | jolux:isMemberOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/20240101 | jolux:isMemberOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/20240201 | jolux:isMemberOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/20230101 | jolux:isMemberOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/20250101 | jolux:isMemberOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/20260101 | jolux:isMemberOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/20210101 | jolux:isMemberOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/20180515 | jolux:isMemberOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/20230901 | jolux:isMemberOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/20260401 | jolux:isMemberOf
[Eingehend] https://fedlex.data.admin.ch/eli/dl/proj/6020/14/cons_1 | jolux:foreseenImpactToLegalResource
[Eingehend] https://fedlex.data.admin.ch/eli/dl/proj/2023/52/cons_1 | jolux:foreseenImpactToLegalResource
[Eingehend] https://fedlex.data.admin.ch/eli/dl/proj/2022/4/cons_1 | jolux:foreseenImpactToLegalResource
[Eingehend] https://fedlex.data.admin.ch/eli/dl/proj/6008/20/cons_1 | jolux:foreseenImpactToLegalResource
[Eingehend] https://fedlex.data.admin.ch/eli/dl/proj/6010/32/cons_1 | jolux:foreseenImpactToLegalResource
[Eingehend] https://fedlex.data.admin.ch/eli/dl/proj/6012/46/cons_1 | jolux:foreseenImpactToLegalResource
[Eingehend] https://fedlex.data.admin.ch/eli/dl/proj/2024/96/cons_1 | jolux:foreseenImpactToLegalResource
[Eingehend] https://fedlex.data.admin.ch/eli/dl/proj/2025/47/cons_1 | jolux:foreseenImpactToLegalResource
[Eingehend] https://fedlex.data.admin.ch/eli/pudocc/cc/2017/762/20260101/3 | jolux:publicationProcessForConsolidationAbstract
[Eingehend] https://fedlex.data.admin.ch/eli/pudocc/cc/2017/762/20260101/2 | jolux:publicationProcessForConsolidationAbstract
[Eingehend] https://fedlex.data.admin.ch/eli/pudocc/cc/2017/762/20251001/2 | jolux:publicationProcessForConsolidationAbstract
[Eingehend] https://fedlex.data.admin.ch/eli/pudocc/cc/2017/762/20251001/1 | jolux:publicationProcessForConsolidationAbstract
[Eingehend] https://fedlex.data.admin.ch/eli/pudocc/cc/2017/762/20250101/1 | jolux:publicationProcessForConsolidationAbstract
[Eingehend] https://fedlex.data.admin.ch/eli/pudocc/cc/2017/762/20250101/4 | jolux:publicationProcessForConsolidationAbstract
[Eingehend] https://fedlex.data.admin.ch/eli/pudocc/cc/2017/762/20250101/2 | jolux:publicationProcessForConsolidationAbstract
[Eingehend] https://fedlex.data.admin.ch/eli/pudocc/cc/2017/762/20260101/1 | jolux:publicationProcessForConsolidationAbstract
[Eingehend] https://fedlex.data.admin.ch/eli/pudocc/cc/2017/762/20250101/5 | jolux:publicationProcessForConsolidationAbstract
[Eingehend] https://fedlex.data.admin.ch/eli/pudocc/cc/2017/762/20260401/1 | jolux:publicationProcessForConsolidationAbstract
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_50a | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_8a | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_15 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_16 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_19 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_24 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_25 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_25a | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_26 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_27 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_27a | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_27b | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_28 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_29 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_30 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_33 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_33a | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_38 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_56 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_58 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_59 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_62 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_70 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_73 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/chap_5 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_45 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_71c | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/text | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_10 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_12 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_13 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_17 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_18 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_18a | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_2 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_29a | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_29b | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_29c | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_29d | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_29e | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_2a | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_3 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_32 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_34 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_35 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_37 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_37a | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_44 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_45a | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_45b | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_46a | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_46b | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_55 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_57 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_64 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_71a | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_71b | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_75a | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_75c | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/chap_1 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/chap_5a | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_36 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/maintext_ | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_53 | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_14a | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_14b | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_14c | jolux:legalResourceSubdivisionIsPartOf
[Eingehend] https://fedlex.data.admin.ch/eli/cc/2017/762/art_75d | jolux:legalResourceSubdivisionIsPartOf
----------------------------------------------------------------------------------------------------


```

---

#### Skript: `02_explore_jolux.py`

##### Code:
```python
import requests
import json

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

def explore_legal_work(eli_uri):
    print(f"\n🚀 Frage Fedlex SPARQL Endpoint fuer: {eli_uri} ...\n")
    
    # Wir holen gezielt die historische ID (SR Nummer) und den deutschen Titel der Expression
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    
    SELECT ?sr_number ?title ?abbreviation WHERE {{
      # SR-Nummer ist laut deinem Output unter historicalLegalId gespeichert!
      OPTIONAL {{ <{eli_uri}> jolux:historicalLegalId ?sr_number . }}
      
      # Die deutsche Fassung (Expression) ist direkt mit dem Gesetz verknüpft
      <{eli_uri}> jolux:isRealizedBy ?expression .
      ?expression jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
      
      # Hole den Titel und (falls vorhanden) die Abkürzung
      OPTIONAL {{ ?expression jolux:title ?title . }}
      OPTIONAL {{ ?expression jolux:abbreviation ?abbreviation . }}
    }}
    LIMIT 1
    """
    
    headers = {
        "Accept": "application/sparql-results+json",
        "Content-Type": "application/x-www-form-urlencoded",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    }
    
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        bindings = data.get("results", {}).get("bindings", [])
        
        if bindings:
            result = bindings[0]
            sr_num = result.get("sr_number", {}).get("value", "Nicht gefunden")
            title = result.get("title", {}).get("value", "Nicht gefunden")
            abbr = result.get("abbreviation", {}).get("value", "Keine Abkürzung")
            
            print("✅ ERGEBNIS: JOLUX METADATEN GEFUNDEN!")
            print(f"Gesetz URI  : {eli_uri}")
            print(f"SR-Nummer   : {sr_num}")
            print(f"Titel (DE)  : {title}")
            print(f"Abkürzung   : {abbr}")
            print("==========================================\n")
        else:
            print("❌ Query war erfolgreich, aber das Ergebnis ist leer.")
    else:
        print(f"❌ Fehler: {response.status_code} - {response.text}")

if __name__ == "__main__":
    ENG_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
    explore_legal_work(ENG_ELI)
```

##### Terminal Ausgabe (Output):
```text

🚀 Frage Fedlex SPARQL Endpoint fuer: https://fedlex.data.admin.ch/eli/cc/2017/762 ...

✅ ERGEBNIS: JOLUX METADATEN GEFUNDEN!
Gesetz URI  : https://fedlex.data.admin.ch/eli/cc/2017/762
SR-Nummer   : 730.0
Titel (DE)  : Energiegesetz vom 30. September 2016 (EnG)
Abkürzung   : Keine Abkürzung
==========================================


```

---

#### Skript: `03_fetch_xmls.py`

##### Code:
```python
import os
import requests
import xml.etree.ElementTree as ET

BASE_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

def fetch_true_xml_url():
    print(f"\n🕵️ Frage JOLux nach dem wahren Dateiserver-Link für {BASE_ELI}...")
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT ?url WHERE {{
        ?consolidation jolux:isMemberOf <{BASE_ELI}> ;
                       jolux:dateApplicability ?date ;
                       jolux:isRealizedBy ?expression .
        ?expression jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
                    jolux:isEmbodiedBy ?manifestation .
        ?manifestation jolux:isExemplifiedBy ?url .
        FILTER(CONTAINS(STR(?url), "xml"))
    }} ORDER BY DESC(?date) LIMIT 1
    """
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])
        if bindings:
            return bindings[0].get("url", {}).get("value")
    return None

# Hilfsfunktion: Holt den ganzen Text eines XML-Knotens, egal wie viele <b> oder <i> Tags drinstecken.
def extract_full_text(element):
    if element is None:
        return "Kein Text"
    # itertext() liest alle Text-Fragmente innerhalb des Elements und seiner Kinder
    return "".join(element.itertext()).strip()

def download_and_parse(xml_url):
    print(f"🚀 Lade rohes XML herunter von: {xml_url}\n")
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(xml_url, headers=headers)
    
    if response.status_code == 200:
        filepath = "data/raw/cc/2017/762/de.xml"
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "wb") as f:
            f.write(response.content)
            
        print("=== AKOMA NTOSO STRUKTUR (Meso- & Mikro-Ebene) ===")
        print("Exakte Extraktion nach offizieller XML-Hierarchie\n")
        
        tree = ET.parse(filepath)
        root = tree.getroot()
        ns = {'akn': 'http://docs.oasis-open.org/legaldocml/ns/akn/3.0'}
        
        # Wir holen uns die ersten 2 Artikel, um die Hierarchie (Artikel -> Absatz) zu beweisen
        articles = root.findall('.//akn:article', ns)
        
        for article in articles[:2]:
            art_eid = article.get("eId", "")
            art_num = extract_full_text(article.find('akn:num', ns))
            art_heading = extract_full_text(article.find('akn:heading', ns))
            
            art_uri = f"{BASE_ELI}#{art_eid}"
            print(f"[{art_num}] {art_heading}")
            print(f"Node-ID: {art_uri}")
            
            # Jetzt schauen wir in den Artikel rein: Welche Absätze (Paragraphs) hat er?
            paragraphs = article.findall('.//akn:paragraph', ns)
            for para in paragraphs:
                para_eid = para.get("eId", "")
                para_num = extract_full_text(para.find('akn:num', ns))
                
                # Der Fliesstext liegt im <content><p>
                content_elem = para.find('.//akn:content/akn:p', ns)
                para_text = extract_full_text(content_elem)
                
                para_uri = f"{BASE_ELI}#{para_eid}"
                print(f"  -> Absatz {para_num} (ID: {para_uri})")
                
                # Wir kürzen den Text fürs Terminal auf 60 Zeichen
                short_text = (para_text[:60] + '...') if len(para_text) > 60 else para_text
                print(f"     Text: \"{short_text}\"")
                
            print("-" * 80)
            
if __name__ == "__main__":
    true_url = fetch_true_xml_url()
    if true_url:
        download_and_parse(true_url)
```

##### Terminal Ausgabe (Output):
```text

🕵️ Frage JOLux nach dem wahren Dateiserver-Link für https://fedlex.data.admin.ch/eli/cc/2017/762...
🚀 Lade rohes XML herunter von: https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2017/762/20260401/de/xml/fedlex-data-admin-ch-eli-cc-2017-762-20260401-de-xml.xml

=== AKOMA NTOSO STRUKTUR (Meso- & Mikro-Ebene) ===
Exakte Extraktion nach offizieller XML-Hierarchie

[Art. 1] Zweck
Node-ID: https://fedlex.data.admin.ch/eli/cc/2017/762#art_1
  -> Absatz 1 (ID: https://fedlex.data.admin.ch/eli/cc/2017/762#art_1/para_1)
     Text: "Dieses Gesetz soll zu einer ausreichenden, breit gefächerten..."
  -> Absatz 2 (ID: https://fedlex.data.admin.ch/eli/cc/2017/762#art_1/para_2)
     Text: "Kein Text"
--------------------------------------------------------------------------------
[Art. 2
		 Fassung gemäss Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).] Ziele für den Ausbau der Produktion von Elektrizität aus erneuerbaren Energien
Node-ID: https://fedlex.data.admin.ch/eli/cc/2017/762#art_2
  -> Absatz 1 (ID: https://fedlex.data.admin.ch/eli/cc/2017/762#art_2/para_1)
     Text: "Die Produktion von Elektrizität aus erneuerbaren Energien, a..."
  -> Absatz 2 (ID: https://fedlex.data.admin.ch/eli/cc/2017/762#art_2/para_2)
     Text: "Die Nettoproduktion von Elektrizität aus Wasserkraft hat im ..."
  -> Absatz 3 (ID: https://fedlex.data.admin.ch/eli/cc/2017/762#art_2/para_3)
     Text: "Der Import von Elektrizität im Winterhalbjahr (1. Oktober−31..."
  -> Absatz 4 (ID: https://fedlex.data.admin.ch/eli/cc/2017/762#art_2/para_4)
     Text: "Der Bundesrat legt gesamthaft und für einzelne Technologien ..."
--------------------------------------------------------------------------------

```

---

#### Skript: `04_map_everything.py`

##### Code:
```python
import os
import xml.etree.ElementTree as ET
import requests
import re
from collections import defaultdict

BASE_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
LOCAL_XML = "data/raw/cc/2017/762/de.xml"

def get_all_jolux_subdivisions_deep():
    print(f"\n🕵️ Frage JOLux (SPARQL): Suche ALLE Knoten transitiv für {BASE_ELI}...\n")
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT DISTINCT ?subdivision WHERE {{
      {{ ?subdivision jolux:legalResourceSubdivisionIsPartOf+ <{BASE_ELI}> . }}
      UNION
      {{ ?consolidation jolux:isMemberOf <{BASE_ELI}> .
         ?subdivision jolux:legalResourceSubdivisionIsPartOf+ ?consolidation . }}
    }}
    """
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    
    jolux_nodes = set()
    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])
        for b in bindings:
            uri = b.get("subdivision", {}).get("value")
            suffix = uri.split("/")[-1].split("#")[-1]
            jolux_nodes.add(suffix)
        return jolux_nodes
    return set()

def normalize_eid(eid):
    # XML: "art_14_a" -> JOLux: "art_14a"
    # XML: "chap_5_a" -> JOLux: "chap_5a"
    normalized = re.sub(r'_([a-z])($|/)', r'\1\2', eid)
    return normalized

def map_all_xml_elements_to_jolux(jolux_suffixes):
    print("🔍 Durchsuche das KOMPLETTE Akoma Ntoso XML nach JEDER eId...\n")
    
    if not os.path.exists(LOCAL_XML):
        print(f"❌ Lokale Datei {LOCAL_XML} nicht gefunden!")
        return

    tree = ET.parse(LOCAL_XML)
    root = tree.getroot()
    # Der korrekte Namespace ohne Klammern fuer String-Replacement
    ns_string = '{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}'
    
    all_elements_with_eid = defaultdict(list)
    
    for element in root.iter():
        eid = element.get("eId")
        if eid:
            tag_name = element.tag.replace(ns_string, "")
            all_elements_with_eid[tag_name].append(eid)
    
    total_xml_ids = sum(len(eids) for eids in all_elements_with_eid.values())
    
    matched_total = 0
    missing_by_tag = defaultdict(list)
    
    for tag_name, eids in all_elements_with_eid.items():
        for raw_eid in eids:
            norm_eid = normalize_eid(raw_eid)
            
            if norm_eid in jolux_suffixes:
                matched_total += 1
            else:
                missing_by_tag[tag_name].append(norm_eid)
                
    print(f"=== VOLLSTÄNDIGER TIEFEN-REPORT (NACH HARMONISIERUNG) ===")
    print(f"XML eIds Gesamt : {total_xml_ids}")
    print(f"In JOLux gemappt: {matched_total}")
    print(f"Fehlen in JOLux : {total_xml_ids - matched_total}")
    print("=========================================================\n")
    
    print("⚠️ DIESE KNOTEN FEHLEN IN JOLUX (Gruppiert nach XML-Tag):")
    
    for tag_name, missing_eids in sorted(missing_by_tag.items()):
        total_of_tag = len(all_elements_with_eid[tag_name])
        missing_count = len(missing_eids)
        mapped_count = total_of_tag - missing_count
        
        print(f"\n➤ Tag: <{tag_name}> (Gesamt: {total_of_tag} | Gemappt: {mapped_count} | Fehlend: {missing_count})")
        
        if missing_count > 0:
            for m in sorted(missing_eids):
                print(f"    - {m}")

if __name__ == "__main__":
    suffixes = get_all_jolux_subdivisions_deep()
    if suffixes:
        map_all_xml_elements_to_jolux(suffixes)
```

##### Terminal Ausgabe (Output):
```text

🕵️ Frage JOLux (SPARQL): Suche ALLE Knoten transitiv für https://fedlex.data.admin.ch/eli/cc/2017/762...

🔍 Durchsuche das KOMPLETTE Akoma Ntoso XML nach JEDER eId...

=== VOLLSTÄNDIGER TIEFEN-REPORT (NACH HARMONISIERUNG) ===
XML eIds Gesamt : 779
In JOLux gemappt: 66
Fehlen in JOLux : 713
=========================================================

⚠️ DIESE KNOTEN FEHLEN IN JOLUX (Gruppiert nach XML-Tag):

➤ Tag: <TLCOrganization> (Gesamt: 1 | Gemappt: 0 | Fehlend: 1)
    - ch.bk

➤ Tag: <TLCRole> (Gesamt: 2 | Gemappt: 0 | Fehlend: 2)
    - publisher
    - rightsHolder

➤ Tag: <article> (Gesamt: 105 | Gemappt: 63 | Fehlend: 42)
    - art_1
    - art_11
    - art_14
    - art_20
    - art_21
    - art_22
    - art_23
    - art_31
    - art_39
    - art_4
    - art_40
    - art_41
    - art_42
    - art_43
    - art_46
    - art_47
    - art_48
    - art_49
    - art_5
    - art_50
    - art_51
    - art_52
    - art_54
    - art_6
    - art_60
    - art_61
    - art_63
    - art_65
    - art_66
    - art_67
    - art_68
    - art_69
    - art_7
    - art_71
    - art_72
    - art_74
    - art_75
    - art_75b
    - art_76
    - art_77
    - art_8
    - art_9

➤ Tag: <chapter> (Gesamt: 15 | Gemappt: 3 | Fehlend: 12)
    - chap_10
    - chap_11
    - chap_12
    - chap_13
    - chap_14
    - chap_2
    - chap_3
    - chap_4
    - chap_6
    - chap_7
    - chap_8
    - chap_9

➤ Tag: <item> (Gesamt: 237 | Gemappt: 0 | Fehlend: 237)
    - art_1/para_2/lbla
    - art_1/para_2/lblb
    - art_1/para_2/lblc
    - art_12/para_2_bis/lbla
    - art_12/para_2_bis/lblb
    - art_12/para_2_bis/lblc
    - art_13/para_1/lbla
    - art_13/para_1/lblb
    - art_14a/para_4/lbla
    - art_14a/para_4/lblb
    - art_14a/para_4/lblc
    - art_14a/para_4/lbld
    - art_14c/para_1/lbla
    - art_14c/para_1/lblb
    - art_18/para_2/lbla
    - art_18/para_2/lblb
    - art_18/para_2/lblc
    - art_19/para_1/lbla
    - art_19/para_1/lblb
    - art_19/para_1/lblc
    - art_19/para_1/lbld
    - art_19/para_1/lble
    - art_19/para_4/lbla
    - art_19/para_4/lblb
    - art_19/para_4/lblc
    - art_19/para_4/lbld
    - art_19/para_4/lble
    - art_19/para_5/lbla
    - art_19/para_5/lblb
    - art_19/para_7/lbla
    - art_19/para_7/lblb
    - art_19/para_7/lblc
    - art_19/para_7/lbld
    - art_19/para_7/lble
    - art_19/para_7/lblf
    - art_19/para_7/lblg
    - art_22/para_3/lbla
    - art_22/para_3/lblb
    - art_22/para_3/lblc
    - art_22/para_3/lbld
    - art_22/para_3/lble
    - art_25a/para_4/lbla
    - art_25a/para_4/lblb
    - art_25a/para_4/lblc
    - art_26/para_1/lbla
    - art_26/para_1/lblb
    - art_26/para_1/lblc
    - art_26/para_3/lbla
    - art_26/para_3/lblb
    - art_26/para_5/lbla
    - art_26/para_5/lblb
    - art_27b/para_1/lbla
    - art_27b/para_1/lblb
    - art_27b/para_1/lblc
    - art_29/para_1/lbla
    - art_29/para_1/lblb
    - art_29/para_1/lblc
    - art_29/para_1/lbld
    - art_29/para_1/lble
    - art_29/para_3/lbl_b_bis
    - art_29/para_3/lbla
    - art_29/para_3/lblb
    - art_29/para_3/lblc
    - art_29/para_3/lbld
    - art_29/para_3/lble
    - art_29/para_3/lblf
    - art_29/para_3/lblg
    - art_29/para_3/lblh
    - art_29/para_3/lbli
    - art_29/para_3/lblj
    - art_29a/para_1/lbla
    - art_29a/para_1/lblb
    - art_29a/para_1/lblc
    - art_29a/para_1/lbld
    - art_29a/para_1/lble
    - art_29a/para_3/lbla
    - art_29a/para_3/lblb
    - art_29a/para_3/lblc
    - art_29a/para_3/lbld
    - art_29a/para_5/lbla
    - art_29a/para_5/lblb
    - art_29a/para_5/lblc
    - art_29a/para_5/lbld
    - art_29a/para_5/lble
    - art_29a/para_5/lblf
    - art_29a/para_5/lblg
    - art_29e/para_5/lbla
    - art_29e/para_5/lblb
    - art_29e/para_5/lblc
    - art_30/para_4/lbla
    - art_30/para_4/lblb
    - art_30/para_4/lblc
    - art_30/para_4/lbld
    - art_30/para_4/lble
    - art_30/para_4/lblf
    - art_30/para_4/lblg
    - art_30/para_4/lblh
    - art_32/para_1/lbla
    - art_32/para_1/lblb
    - art_32/para_1/lblc
    - art_33a/para_4/lbla
    - art_33a/para_4/lblb
    - art_33a/para_4/lblc
    - art_33a/para_5/lbla
    - art_33a/para_5/lblb
    - art_33a/para_5/lblc
    - art_35/para_2/lbl_d_bis
    - art_35/para_2/lbl_d_ter
    - art_35/para_2/lbl_h_bis
    - art_35/para_2/lbla
    - art_35/para_2/lblb
    - art_35/para_2/lblc
    - art_35/para_2/lbld
    - art_35/para_2/lble
    - art_35/para_2/lblf
    - art_35/para_2/lblg
    - art_35/para_2/lblh
    - art_35/para_2/lbli
    - art_35/para_2/lblj
    - art_36/para_1/lbla
    - art_36/para_1/lbla/lbl_1
    - art_36/para_1/lbla/lbl_2
    - art_36/para_1/lbla/lbl_3
    - art_36/para_1/lblb
    - art_36/para_1/lblc
    - art_38/para_1/lbla
    - art_38/para_1/lblb
    - art_38/para_1/lblb/lbl_1
    - art_38/para_1/lblb/lbl_2
    - art_38/para_1/lblb/lbl_3
    - art_38/para_1/lblb/lbl_4
    - art_38/para_1/lblb/lbl_5
    - art_40/para/lbla
    - art_40/para/lblb
    - art_40/para/lblc
    - art_40/para/lbld
    - art_41/para_5/lbla
    - art_41/para_5/lblb
    - art_41/para_5/lblc
    - art_44/para_1/lbla
    - art_44/para_1/lblb
    - art_44/para_1/lblc
    - art_44/para_1/lbld
    - art_45/para_3/lbla
    - art_45/para_3/lblb
    - art_45/para_3/lblc
    - art_45/para_3/lbld
    - art_45/para_3/lble
    - art_45a/para_2/lbla
    - art_45a/para_2/lblb
    - art_45a/para_2/lblc
    - art_45b/para_2/lbla
    - art_45b/para_2/lblb
    - art_45b/para_2/lblc
    - art_46b/para_5/lbla
    - art_46b/para_5/lblb
    - art_46b/para_5/lblc
    - art_46b/para_5/lbld
    - art_49/para_2/lbla
    - art_49/para_2/lblb
    - art_5/para_1/lbla
    - art_5/para_1/lblb
    - art_5/para_1/lblc
    - art_50/para/lbla
    - art_50/para/lblb
    - art_50/para/lblc
    - art_51/para_1/lbla
    - art_51/para_1/lblb
    - art_53/para_3/lbla
    - art_53/para_3/lblb
    - art_53/para_3/lblc
    - art_56/para_1/lbla
    - art_56/para_1/lblb
    - art_56/para_1/lblc
    - art_56/para_1/lbld
    - art_56/para_1/lble
    - art_56/para_1/lblf
    - art_56/para_1/lblg
    - art_56/para_1/lblh
    - art_56/para_1/lbli
    - art_56/para_1/lblj
    - art_59/para_1/lbla
    - art_59/para_1/lblb
    - art_59/para_1/lblc
    - art_59/para_2/lbla
    - art_59/para_2/lblb
    - art_62/para_4/lbla
    - art_62/para_4/lblb
    - art_63/para_1/lbla
    - art_63/para_1/lblb
    - art_63/para_1/lblc
    - art_63/para_1/lbld
    - art_63/para_1/lble
    - art_63/para_1/lblf
    - art_67/para_1/lbla
    - art_67/para_1/lblb
    - art_67/para_1/lblc
    - art_67/para_1/lbld
    - art_67/para_1/lble
    - art_67/para_3/lbla
    - art_67/para_3/lblb
    - art_67/para_3/lblc
    - art_70/para_1/lbla
    - art_70/para_1/lblb
    - art_70/para_1/lblc
    - art_70/para_1/lbld
    - art_70/para_1/lble
    - art_70/para_1/lblf
    - art_70/para_1/lblg
    - art_71a/para_1/lbla
    - art_71a/para_1/lblb
    - art_71a/para_1/lblc
    - art_71a/para_1/lbld
    - art_71a/para_1/lble
    - art_71a/para_1/lble/lbl_1
    - art_71a/para_1/lble/lbl_2
    - art_71a/para_1/lble/lbl_3
    - art_71a/para_2/lbla
    - art_71a/para_2/lblb
    - art_71c/para_1/lbla
    - art_71c/para_1/lblb
    - art_71c/para_1/lblc
    - art_71c/para_1/lbld
    - art_71c/para_2/lbla
    - art_71c/para_2/lblb
    - art_72/para_2/lbla
    - art_72/para_2/lbla/lbl_1
    - art_72/para_2/lbla/lbl_2
    - art_72/para_2/lbla/lbl_3
    - art_72/para_2/lblb
    - art_72/para_2/lblc
    - art_73/para_4/lbla
    - art_73/para_4/lblb
    - art_8a/para_3/lbla
    - art_8a/para_3/lblb
    - art_9/para_3/lbla
    - art_9/para_3/lblb

➤ Tag: <level> (Gesamt: 1 | Gemappt: 0 | Fehlend: 1)
    - annex_u1/lvl_u1

➤ Tag: <listIntroduction> (Gesamt: 61 | Gemappt: 0 | Fehlend: 61)
    - art_1/para_2/listintro
    - art_12/para_2_bis/listintro
    - art_13/para_1/listintro
    - art_14a/para_4/listintro
    - art_14c/para_1/listintro
    - art_18/para_2/listintro
    - art_19/para_1/listintro
    - art_19/para_4/listintro
    - art_19/para_5/listintro
    - art_19/para_7/listintro
    - art_22/para_3/listintro
    - art_25a/para_4/listintro
    - art_26/para_1/listintro
    - art_26/para_3/listintro
    - art_26/para_5/listintro
    - art_27b/para_1/listintro
    - art_29/para_1/listintro
    - art_29/para_3/listintro
    - art_29a/para_1/listintro
    - art_29a/para_3/listintro
    - art_29a/para_5/listintro
    - art_29e/para_5/listintro
    - art_30/para_4/listintro
    - art_32/para_1/listintro
    - art_33a/para_4/listintro
    - art_33a/para_5/listintro
    - art_35/para_2/listintro
    - art_36/para_1/lbla/listintro
    - art_36/para_1/listintro
    - art_38/para_1/lblb/listintro
    - art_38/para_1/listintro
    - art_40/para/listintro
    - art_41/para_5/listintro
    - art_44/para_1/listintro
    - art_45/para_3/listintro
    - art_45a/para_2/listintro
    - art_45b/para_2/listintro
    - art_46b/para_5/listintro
    - art_49/para_2/listintro
    - art_5/para_1/listintro
    - art_50/para/listintro
    - art_51/para_1/listintro
    - art_53/para_3/listintro
    - art_56/para_1/listintro
    - art_59/para_1/listintro
    - art_59/para_2/listintro
    - art_62/para_4/listintro
    - art_63/para_1/listintro
    - art_67/para_1/listintro
    - art_67/para_3/listintro
    - art_70/para_1/listintro
    - art_71a/para_1/lble/listintro
    - art_71a/para_1/listintro
    - art_71a/para_2/listintro
    - art_71c/para_1/listintro
    - art_71c/para_2/listintro
    - art_72/para_2/lbla/listintro
    - art_72/para_2/listintro
    - art_73/para_4/listintro
    - art_8a/para_3/listintro
    - art_9/para_3/listintro

➤ Tag: <paragraph> (Gesamt: 351 | Gemappt: 0 | Fehlend: 351)
    - art_1/para_1
    - art_1/para_2
    - art_10/para_1
    - art_10/para_1_bis
    - art_10/para_1_quater
    - art_10/para_1_ter
    - art_10/para_2
    - art_10/para_3
    - art_11/para_1
    - art_11/para_2
    - art_12/para_1
    - art_12/para_2
    - art_12/para_2_bis
    - art_12/para_3
    - art_12/para_3_bis
    - art_12/para_4
    - art_12/para_5
    - art_13/para_1
    - art_13/para_2
    - art_13/para_3
    - art_14/para_1
    - art_14/para_2
    - art_14/para_3
    - art_14/para_4
    - art_14a/para_1
    - art_14a/para_2
    - art_14a/para_3
    - art_14a/para_4
    - art_14a/para_5
    - art_14a/para_6
    - art_14a/para_7
    - art_14a/para_8
    - art_14a/para_9
    - art_14b/para
    - art_14c/para_1
    - art_14c/para_2
    - art_14c/para_3
    - art_14c/para_4
    - art_14c/para_5
    - art_14c/para_6
    - art_14c/para_7
    - art_15/para_1
    - art_15/para_1_bis
    - art_15/para_1_quater
    - art_15/para_1_ter
    - art_15/para_2
    - art_15/para_3
    - art_15/para_4
    - art_16/para_1
    - art_16/para_2
    - art_17/para_1
    - art_17/para_2
    - art_17/para_3
    - art_17/para_4
    - art_18/para_1
    - art_18/para_2
    - art_18a/para_1
    - art_18a/para_2
    - art_18a/para_3
    - art_19/para_1
    - art_19/para_2
    - art_19/para_3
    - art_19/para_4
    - art_19/para_5
    - art_19/para_6
    - art_19/para_7
    - art_2/para_1
    - art_2/para_2
    - art_2/para_3
    - art_2/para_4
    - art_20/para_1
    - art_20/para_2
    - art_21/para_1
    - art_21/para_2
    - art_21/para_3
    - art_21/para_4
    - art_21/para_5
    - art_22/para_1
    - art_22/para_2
    - art_22/para_3
    - art_23/para_1
    - art_23/para_2
    - art_24/para_1
    - art_24/para_2
    - art_25/para_1
    - art_25/para_2
    - art_25/para_3
    - art_25a/para_1
    - art_25a/para_2
    - art_25a/para_3
    - art_25a/para_4
    - art_26/para_1
    - art_26/para_2
    - art_26/para_3
    - art_26/para_3_bis
    - art_26/para_4
    - art_26/para_5
    - art_27/para_1
    - art_27/para_2
    - art_27/para_3
    - art_27a/para_1
    - art_27a/para_2
    - art_27a/para_3
    - art_27b/para_1
    - art_27b/para_2
    - art_27b/para_3
    - art_28/para_1
    - art_28/para_2
    - art_28/para_3
    - art_29/para_1
    - art_29/para_2
    - art_29/para_3
    - art_29a/para_1
    - art_29a/para_2
    - art_29a/para_3
    - art_29a/para_4
    - art_29a/para_5
    - art_29b/para_1
    - art_29b/para_2
    - art_29c/para_1
    - art_29c/para_2
    - art_29d/para_1
    - art_29d/para_2
    - art_29d/para_3
    - art_29e/para_1
    - art_29e/para_2
    - art_29e/para_3
    - art_29e/para_4
    - art_29e/para_5
    - art_2a/para
    - art_3/para_1
    - art_3/para_2
    - art_30/para_1
    - art_30/para_2
    - art_30/para_3
    - art_30/para_4
    - art_30/para_5
    - art_31/para_1
    - art_31/para_2
    - art_31/para_3
    - art_31/para_4
    - art_32/para_1
    - art_32/para_2
    - art_33/para_1
    - art_33/para_2
    - art_33/para_3
    - art_33a/para_1
    - art_33a/para_2
    - art_33a/para_3
    - art_33a/para_4
    - art_33a/para_5
    - art_34/para
    - art_35/para_1
    - art_35/para_2
    - art_35/para_3
    - art_36/para_1
    - art_36/para_2
    - art_36/para_3
    - art_36/para_4
    - art_37/para_1
    - art_37/para_2
    - art_37/para_3
    - art_37/para_4
    - art_37/para_5
    - art_37/para_6
    - art_37a/para_1
    - art_37a/para_2
    - art_37a/para_3
    - art_37a/para_4
    - art_37a/para_5
    - art_38/para_1
    - art_38/para_2
    - art_38/para_3
    - art_39/para_1
    - art_39/para_2
    - art_39/para_3
    - art_4/para_1
    - art_4/para_2
    - art_4/para_3
    - art_40/para
    - art_41/para_1
    - art_41/para_2
    - art_41/para_3
    - art_41/para_4
    - art_41/para_5
    - art_42/para
    - art_43/para
    - art_44/para_1
    - art_44/para_2
    - art_44/para_3
    - art_44/para_4
    - art_44/para_5
    - art_44/para_6
    - art_45/para_1
    - art_45/para_2
    - art_45/para_3
    - art_45/para_4
    - art_45/para_5
    - art_45a/para_1
    - art_45a/para_2
    - art_45a/para_3
    - art_45a/para_4
    - art_45b/para_1
    - art_45b/para_2
    - art_46/para_1
    - art_46/para_2
    - art_46/para_3
    - art_46a/para_1
    - art_46a/para_2
    - art_46a/para_3
    - art_46b/para_1
    - art_46b/para_2
    - art_46b/para_3
    - art_46b/para_4
    - art_46b/para_5
    - art_46b/para_6
    - art_47/para_1
    - art_47/para_2
    - art_48/para_1
    - art_48/para_2
    - art_49/para_1
    - art_49/para_2
    - art_49/para_3
    - art_49/para_4
    - art_5/para_1
    - art_5/para_2
    - art_50/para
    - art_50a/para_1
    - art_50a/para_2
    - art_50a/para_3
    - art_50a/para_4
    - art_50a/para_5
    - art_51/para_1
    - art_51/para_2
    - art_51/para_3
    - art_51/para_4
    - art_52/para_1
    - art_52/para_2
    - art_52/para_3
    - art_52/para_4
    - art_52/para_5
    - art_52/para_6
    - art_53/para_1
    - art_53/para_2
    - art_53/para_2_bis
    - art_53/para_3
    - art_53/para_4
    - art_53/para_5
    - art_54/para_1
    - art_54/para_2
    - art_55/para_1
    - art_55/para_2
    - art_55/para_3
    - art_56/para_1
    - art_56/para_2
    - art_57/para_1
    - art_57/para_2
    - art_58/para_1
    - art_58/para_2
    - art_58/para_3
    - art_59/para_1
    - art_59/para_2
    - art_6/para_1
    - art_6/para_2
    - art_60/para_1
    - art_60/para_2
    - art_60/para_3
    - art_60/para_4
    - art_61/para_1
    - art_61/para_2
    - art_61/para_3
    - art_62/para_1
    - art_62/para_2
    - art_62/para_3
    - art_62/para_4
    - art_63/para_1
    - art_63/para_2
    - art_63/para_3
    - art_64/para_1
    - art_64/para_2
    - art_64/para_3
    - art_64/para_4
    - art_64/para_5
    - art_64/para_6
    - art_65/para_1
    - art_65/para_2
    - art_65/para_3
    - art_66/para_1
    - art_66/para_2
    - art_66/para_3
    - art_67/para_1
    - art_67/para_2
    - art_67/para_3
    - art_67/para_4
    - art_67/para_5
    - art_68/para
    - art_69/para_1
    - art_69/para_2
    - art_69/para_3
    - art_7/para_1
    - art_7/para_2
    - art_7/para_3
    - art_70/para_1
    - art_70/para_2
    - art_71/para_1
    - art_71/para_2
    - art_71a/para_1
    - art_71a/para_2
    - art_71a/para_3
    - art_71a/para_4
    - art_71a/para_5
    - art_71c/para_1
    - art_71c/para_2
    - art_71c/para_3
    - art_71c/para_4
    - art_72/para_1
    - art_72/para_2
    - art_72/para_3
    - art_72/para_4
    - art_72/para_5
    - art_72/para_6
    - art_73/para_1_2
    - art_73/para_3
    - art_73/para_4
    - art_73/para_5
    - art_74/para_1
    - art_74/para_2
    - art_74/para_3
    - art_74/para_4
    - art_74/para_5
    - art_75/para
    - art_75a/para_1
    - art_75a/para_2
    - art_75a/para_3
    - art_75c/para
    - art_75d/para
    - art_76/para
    - art_77/para_1
    - art_77/para_2
    - art_8/para_1
    - art_8/para_2
    - art_8/para_3
    - art_8/para_4
    - art_8a/para_1
    - art_8a/para_2
    - art_8a/para_3
    - art_9/para_1
    - art_9/para_2
    - art_9/para_3
    - art_9/para_4
    - art_9/para_5

➤ Tag: <section> (Gesamt: 6 | Gemappt: 0 | Fehlend: 6)
    - chap_2/sec_1
    - chap_2/sec_2
    - chap_7/sec_1
    - chap_7/sec_2
    - chap_9/sec_1
    - chap_9/sec_2

```

---

#### Skript: `05_map_everything_deepdive.py`

##### Code:
```python
import requests
import json

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

# Wir untersuchen genau EINEN Knoten, der in unserem letzten Test "fehlte".
MISSING_NODE_URI = "https://fedlex.data.admin.ch/eli/cc/2017/762/art_4"

def investigate_missing_node():
    print(f"\n🕵️ FORENSISCHE SUCHE: Existiert {MISSING_NODE_URI} im JOLux RDF-Graphen?\n")
    
    # Query 1: Kommt diese exakte URI in JOLux vor? (Egal als was!)
    query_exist = f"""
    SELECT DISTINCT ?p ?o WHERE {{
      <{MISSING_NODE_URI}> ?p ?o .
    }}
    LIMIT 10
    """
    
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}
    
    print("-> Sende Anfrage an Fedlex...")
    response = requests.post(SPARQL_ENDPOINT, data={"query": query_exist}, headers=headers)
    
    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])
        
        if not bindings:
            print("❌ ERGEBNIS: NULL!")
            print("   Der Knoten existiert nicht. Er hat keine Eigenschaften. Er ist kein Subjekt in JOLux.")
            
            # Gegenprobe: Kommt er vielleicht als Objekt vor?
            query_obj = f"""
            SELECT DISTINCT ?s ?p WHERE {{
              ?s ?p <{MISSING_NODE_URI}> .
            }}
            LIMIT 5
            """
            resp_obj = requests.post(SPARQL_ENDPOINT, data={"query": query_obj}, headers=headers)
            bind_obj = resp_obj.json().get("results", {}).get("bindings", [])
            
            if not bind_obj:
                print("❌ ERGEBNIS GEGENPROBE: NULL!")
                print("   Der Knoten wird auch von keinem anderen Knoten referenziert.")
                print("\n   FAZIT: Deine Intuition, JOLux infrage zu stellen, war richtig geprüft zu werden, ABER das Resultat ist eindeutig: FEDLEX HAT DIESEN ARTIKEL NICHT IN DER RDF DATENBANK! Das XML ist der einzige Ort, wo er existiert.")
            else:
                print("✅ GEGENPROBE ERFOLGREICH: Er wird referenziert von:")
                for b in bind_obj:
                    print(f" - {b['s']['value']} (via {b['p']['value']})")
        else:
            print("✅ GEFUNDEN! Der Knoten existiert als Subjekt! Hier sind seine Eigenschaften:")
            for b in bindings:
                pred = b['p']['value'].split('#')[-1]
                obj = b['o']['value']
                print(f" - {pred}: {obj}")
                
            print("\n   FAZIT: Wir haben in den vorherigen Skripten falsch gesucht. Der Knoten ist da!")
    else:
        print(f"❌ Fehler bei SPARQL-Abfrage: HTTP {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    investigate_missing_node()
```

##### Terminal Ausgabe (Output):
```text

🕵️ FORENSISCHE SUCHE: Existiert https://fedlex.data.admin.ch/eli/cc/2017/762/art_4 im JOLux RDF-Graphen?

-> Sende Anfrage an Fedlex...
❌ ERGEBNIS: NULL!
   Der Knoten existiert nicht. Er hat keine Eigenschaften. Er ist kein Subjekt in JOLux.
❌ ERGEBNIS GEGENPROBE: NULL!
   Der Knoten wird auch von keinem anderen Knoten referenziert.

   FAZIT: Deine Intuition, JOLux infrage zu stellen, war richtig geprüft zu werden, ABER das Resultat ist eindeutig: FEDLEX HAT DIESEN ARTIKEL NICHT IN DER RDF DATENBANK! Das XML ist der einzige Ort, wo er existiert.

```

---

#### Skript: `06_check_citations.py`

##### Code:
```python
import requests
import json

BASE_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

def explore_citations():
    print(f"\n🕵️ Suchen nach Verweisen (Citations) für das Energiegesetz ({BASE_ELI})...\n")
    
    # Diese komplexe Query sucht nach Zitaten, die ENTWEDER vom Energiegesetz ausgehen
    # ODER auf das Energiegesetz zeigen. Und zwar auf allen Ebenen (Gesetz, Fassung, Artikel)!
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    
    SELECT DISTINCT ?citation ?fromNode ?toNode ?fromDesc ?toDesc WHERE {{
      # Wir suchen alle Citation-Objekte
      ?citation a jolux:Citation ;
                jolux:citationFromLegalResource ?fromNode ;
                jolux:citationToLegalResource ?toNode .
                
      # Optional holen wir uns die Beschreibung (den deutschen Verweistext, falls vorhanden)
      OPTIONAL {{ ?citation jolux:descriptionFrom ?fromDesc . FILTER(LANG(?fromDesc) = "de") }}
      OPTIONAL {{ ?citation jolux:descriptionTo ?toDesc . FILTER(LANG(?toDesc) = "de") }}
      
      # Filter: Der Verweis muss mit dem Energiegesetz (oder seinen Artikeln/Fassungen) zu tun haben
      FILTER (
        CONTAINS(STR(?fromNode), "{BASE_ELI}") ||
        CONTAINS(STR(?toNode), "{BASE_ELI}")
      )
    }}
    LIMIT 20
    """
    
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    
    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])
        
        if not bindings:
            print("❌ Keine Citations in JOLux gefunden, die das Energiegesetz berühren.")
            print("Das würde bedeuten, JOLux modelliert Querverweise entweder gar nicht systematisch oder auf einer anderen Ebene.")
        else:
            print(f"✅ JOLux hat {len(bindings)} (oder mehr) Citations gefunden! Hier sind Beispiele:")
            
            for i, b in enumerate(bindings):
                from_node = b.get("fromNode", {}).get("value")
                to_node = b.get("toNode", {}).get("value")
                from_desc = b.get("fromDesc", {}).get("value", "[Keine Beschreibung]")
                
                print(f"\n--- Zitat {i+1} ---")
                print(f"VON : {from_node}")
                print(f"ZU  : {to_node}")
                print(f"Text: \"{from_desc}\"")
                
                # Checken, ob die Artikel als Knoten referenziert werden
                if "art_" in from_node or "art_" in to_node:
                    print("⚠️ BINGO! Hier wird tatsächlich auf Artikel-Ebene zitiert!")
    else:
        print(f"❌ Fehler bei SPARQL: {response.status_code}")

if __name__ == "__main__":
    explore_citations()
```

##### Terminal Ausgabe (Output):
```text

🕵️ Suchen nach Verweisen (Citations) für das Energiegesetz (https://fedlex.data.admin.ch/eli/cc/2017/762)...

✅ JOLux hat 20 (oder mehr) Citations gefunden! Hier sind Beispiele:

--- Zitat 1 ---
VON : https://fedlex.data.admin.ch/eli/cc/2005/478/text/20251001
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 2 ---
VON : https://fedlex.data.admin.ch/eli/cc/2022/310/text/20251201
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 3 ---
VON : https://fedlex.data.admin.ch/eli/cc/2022/310/text/20251201
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 4 ---
VON : https://fedlex.data.admin.ch/eli/cc/2022/310/text/20251201
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 5 ---
VON : https://fedlex.data.admin.ch/eli/cc/2005/478/text/20251223
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 6 ---
VON : https://fedlex.data.admin.ch/eli/cc/2005/478/text/20251223
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 7 ---
VON : https://fedlex.data.admin.ch/eli/cc/2005/478/text/20251223
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 8 ---
VON : https://fedlex.data.admin.ch/eli/cc/2016/168/text/20180101
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 9 ---
VON : https://fedlex.data.admin.ch/eli/cc/2016/168/text/20180101
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 10 ---
VON : https://fedlex.data.admin.ch/eli/cc/2016/168/text/20180101
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 11 ---
VON : https://fedlex.data.admin.ch/eli/cc/2016/168/text/20180101
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 12 ---
VON : https://fedlex.data.admin.ch/eli/cc/2016/168/text/20180101
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 13 ---
VON : https://fedlex.data.admin.ch/eli/cc/2016/168/text/20180101
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 14 ---
VON : https://fedlex.data.admin.ch/eli/cc/2012/855/text/20220101
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 15 ---
VON : https://fedlex.data.admin.ch/eli/cc/2012/855/text/20220101
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 16 ---
VON : https://fedlex.data.admin.ch/eli/cc/2012/855/text/20220101
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 17 ---
VON : https://fedlex.data.admin.ch/eli/cc/2012/855/text/20220101
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 18 ---
VON : https://fedlex.data.admin.ch/eli/cc/2005/478/text/20240601
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 19 ---
VON : https://fedlex.data.admin.ch/eli/cc/2005/478/text/20240601
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

--- Zitat 20 ---
VON : https://fedlex.data.admin.ch/eli/cc/2005/478/text/20240601
ZU  : https://fedlex.data.admin.ch/eli/cc/2017/762/text
Text: "[Keine Beschreibung]"

```

---

#### Skript: `07_explore_context.py`

##### Code:
```python
import requests
from collections import defaultdict

BASE_ELI = "https://fedlex.data.admin.ch/eli/cc/2017/762"
SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

def clean_uri(uri):
    """Macht URIs lesbarer durch Entfernen von langen Prefixen."""
    if "data.legilux.public.lu/resource/ontology/jolux#" in uri:
        return "jolux:" + uri.split("#")[-1]
    if "fedlex.data.admin.ch/vocabulary/" in uri:
        return "vocab:" + uri.split("vocabulary/")[-1]
    if "www.w3.org/1999/02/22-rdf-syntax-ns#" in uri:
        return "rdf:" + uri.split("#")[-1]
    if "www.w3.org/2004/02/skos/core#" in uri:
        return "skos:" + uri.split("#")[-1]
    if "fedlex.data.admin.ch/eli/" in uri:
        return "eli:" + uri.split("eli/")[-1]
    return uri

def execute_query(query):
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    if response.status_code == 200:
        return response.json().get("results", {}).get("bindings", [])
    else:
        print(f"❌ Fehler bei SPARQL: {response.status_code}\n{response.text}")
        return []

def explore_total_ontology():
    print(f"\n{'='*80}")
    print(f"🌌 FEDLEX ONTOLOGIE-CRAWLER: Die Anatomie von {BASE_ELI}")
    print(f"{'='*80}\n")
    
    # -------------------------------------------------------------------------
    # 1. WAS GEHT VOM GESETZ AB? (Ausgehende Kanten)
    # -------------------------------------------------------------------------
    print("--- 1. AUSGEHENDE KANTEN (Eigenschaften des Gesetzes) ---")
    query_out = f"""
    SELECT ?p ?o (datatype(?o) AS ?dtype) WHERE {{
      <{BASE_ELI}> ?p ?o .
    }}
    """
    results_out = execute_query(query_out)
    
    out_map = defaultdict(list)
    for b in results_out:
        p = clean_uri(b['p']['value'])
        o_val = b['o']['value']
        
        # Unterscheidung zwischen Literal (Text/Datum) und URI (Link zu anderem Knoten)
        if b['o']['type'] == 'uri':
            out_map[p].append(f"URI: {clean_uri(o_val)}")
        else:
            dtype = clean_uri(b.get('dtype', {}).get('value', 'string'))
            out_map[p].append(f"Wert: '{o_val}' ({dtype})")
            
    for p, values in sorted(out_map.items()):
        print(f"\n{p}:")
        for v in values[:5]: # Zeige max 5 Beispiele pro Prädikat
            print(f"  -> {v}")
        if len(values) > 5:
            print(f"  -> ... und {len(values)-5} weitere")

    # -------------------------------------------------------------------------
    # 2. WER ZEIGT AUF DAS GESETZ? (Eingehende Kanten)
    # -------------------------------------------------------------------------
    print("\n\n--- 2. EINGEHENDE KANTEN (Wer referenziert das Gesetz?) ---")
    query_in = f"""
    SELECT ?p ?s_type (COUNT(?s) AS ?count) WHERE {{
      ?s ?p <{BASE_ELI}> .
      OPTIONAL {{ ?s a ?s_type_raw }}
      BIND(COALESCE(?s_type_raw, "Unbekannter Typ") AS ?s_type)
    }}
    GROUP BY ?p ?s_type
    ORDER BY DESC(?count)
    """
    results_in = execute_query(query_in)
    
    for b in results_in:
        p = clean_uri(b['p']['value'])
        s_type = clean_uri(b['s_type']['value'])
        count = b['count']['value']
        print(f"[{count}x] Knoten vom Typ <{s_type}> zeigen via <{p}> auf das Gesetz.")

    # -------------------------------------------------------------------------
    # 3. TIEFENSCHLÜRFEN: Welche Prädikate haben die Kinderknoten?
    # Wir nehmen den wichtigsten Kind-Knoten: Die Consolidation (Fassung)
    # -------------------------------------------------------------------------
    print("\n\n--- 3. DIE ANATOMIE EINER FASSUNG (Consolidation) ---")
    query_consolidation = f"""
    SELECT ?p (COUNT(?o) AS ?count) WHERE {{
      ?consolidation <http://data.legilux.public.lu/resource/ontology/jolux#isMemberOf> <{BASE_ELI}> .
      ?consolidation ?p ?o .
    }}
    GROUP BY ?p
    ORDER BY DESC(?count)
    """
    results_cons = execute_query(query_consolidation)
    
    print("Wenn wir in eine zeitliche Fassung (Consolidation) hineinzoomen, finden wir diese Prädikate:")
    for b in results_cons:
        p = clean_uri(b['p']['value'])
        count = b['count']['value']
        print(f" - {p} (kommt {count}x vor)")

if __name__ == "__main__":
    explore_total_ontology()
```

##### Terminal Ausgabe (Output):
```text

================================================================================
🌌 FEDLEX ONTOLOGIE-CRAWLER: Die Anatomie von https://fedlex.data.admin.ch/eli/cc/2017/762
================================================================================

--- 1. AUSGEHENDE KANTEN (Eigenschaften des Gesetzes) ---

http://cogni.internal.system/model#firstPublicationDate:
  -> Wert: '2018-01-01' (http://www.w3.org/2001/XMLSchema#date)

http://cogni.internal.system/model#skipIndex:
  -> Wert: '0' (http://www.w3.org/2001/XMLSchema#boolean)

http://purl.org/dc/terms/identifier:
  -> Wert: '20121295' (https://fedlex.data.admin.ch/datatype/dossier)

jolux:basicAct:
  -> URI: eli:oc/2017/762

jolux:classifiedByTaxonomyEntry:
  -> URI: vocab:legal-taxonomy/8495

jolux:dateDocument:
  -> Wert: '2016-09-30' (http://www.w3.org/2001/XMLSchema#date)

jolux:dateEntryInForce:
  -> Wert: '2018-01-01' (http://www.w3.org/2001/XMLSchema#date)

jolux:historicalLegalId:
  -> Wert: '730.0' (http://www.w3.org/2001/XMLSchema#string)

jolux:historicalTypeDocument:
  -> URI: vocab:resource-type/54

jolux:inForceStatus:
  -> URI: vocab:enforcement-status/0

jolux:isRealizedBy:
  -> URI: eli:cc/2017/762/de
  -> URI: eli:cc/2017/762/fr
  -> URI: eli:cc/2017/762/it
  -> URI: eli:cc/2017/762/rm

jolux:typeDocument:
  -> URI: vocab:resource-type/21

rdf:type:
  -> URI: jolux:ConsolidationAbstract
  -> URI: jolux:ConsolidationAbstract
  -> URI: jolux:ConsolidationAbstract
  -> URI: jolux:ConsolidationAbstract
  -> URI: jolux:ConsolidationAbstract
  -> ... und 23 weitere


--- 2. EINGEHENDE KANTEN (Wer referenziert das Gesetz?) ---
[71x] Knoten vom Typ <jolux:LegalResourceSubdivision> zeigen via <jolux:legalResourceSubdivisionIsPartOf> auf das Gesetz.
[13x] Knoten vom Typ <jolux:Work> zeigen via <jolux:isMemberOf> auf das Gesetz.
[13x] Knoten vom Typ <jolux:Consolidation> zeigen via <jolux:isMemberOf> auf das Gesetz.
[10x] Knoten vom Typ <jolux:Event> zeigen via <jolux:publicationProcessForConsolidationAbstract> auf das Gesetz.
[10x] Knoten vom Typ <jolux:PublicationProcess> zeigen via <jolux:publicationProcessForConsolidationAbstract> auf das Gesetz.
[8x] Knoten vom Typ <jolux:LegislativeTask> zeigen via <jolux:foreseenImpactToLegalResource> auf das Gesetz.
[8x] Knoten vom Typ <jolux:Consultation> zeigen via <jolux:foreseenImpactToLegalResource> auf das Gesetz.
[8x] Knoten vom Typ <jolux:Event> zeigen via <jolux:foreseenImpactToLegalResource> auf das Gesetz.
[3x] Knoten vom Typ <jolux:WorkAtOj> zeigen via <jolux:isMemberOf> auf das Gesetz.


--- 3. DIE ANATOMIE EINER FASSUNG (Consolidation) ---
Wenn wir in eine zeitliche Fassung (Consolidation) hineinzoomen, finden wir diese Prädikate:
 - jolux:isRealizedBy (kommt 54x vor)
 - jolux:publicationDate (kommt 30x vor)
 - rdf:type (kommt 29x vor)
 - jolux:dateApplicability (kommt 13x vor)
 - jolux:isMemberOf (kommt 13x vor)
 - http://purl.org/dc/terms/created (kommt 13x vor)
 - http://purl.org/dc/terms/modified (kommt 13x vor)
 - jolux:legalResourceFamilyType (kommt 13x vor)
 - jolux:dateEndApplicability (kommt 12x vor)
 - http://cogni.internal.system/model#skipIndex (kommt 3x vor)

```

---

#### Skript: `08_explore_article_history.py`

##### Code:
```python
import requests
import json
from collections import defaultdict

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"

# Wir zielen exakt auf den Artikel 19 des Energiegesetzes (Basis-URI + art_19)
ART_URI = "https://fedlex.data.admin.ch/eli/cc/2017/762/art_19"

def clean_uri(uri):
    """Macht URIs lesbarer durch Entfernen von langen Prefixen."""
    if "data.legilux.public.lu/resource/ontology/jolux#" in uri:
        return "jolux:" + uri.split("#")[-1]
    if "fedlex.data.admin.ch/vocabulary/" in uri:
        return "vocab:" + uri.split("vocabulary/")[-1]
    if "fedlex.data.admin.ch/eli/" in uri:
        return "eli:" + uri.split("eli/")[-1]
    return uri

def explore_article_history():
    print(f"\n🔬 MIKROSKOP AUF ARTIKEL 19: {ART_URI}\n")
    print("Suche nach juristischen 'Operationen' (Impacts) an diesem Artikel...\n")
    
    # Diese Query sucht nach LegalResourceImpacts.
    # Ein Impact verbindet die "Quelle" der Änderung (z.B. ein neues Gesetz) 
    # mit dem "Ziel" der Änderung (unserem art_19).
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    
    SELECT DISTINCT ?impact ?sourceAct ?date ?impactTypeLabel ?sourceTitle WHERE {{
      # Finde den Impact, der auf unseren Artikel zeigt
      ?impact a jolux:LegalResourceImpact ;
              jolux:impactToLegalResource <{ART_URI}> ;
              jolux:impactFromLegalResource/jolux:legalResourceSubdivisionIsPartOf ?sourceAct .
              
      # Wann trat diese Änderung in Kraft?
      OPTIONAL {{ ?impact jolux:legalResourceImpactHasDateEntryInForce ?date . }}
      
      # Welche Art von Änderung war das? (z.B. "Einfügung", "Änderung", "Aufhebung")
      OPTIONAL {{ 
        ?impact jolux:legalResourceImpactHasType ?impactTypeUri . 
        ?impactTypeUri skos:prefLabel ?impactTypeLabel . 
        FILTER(LANG(?impactTypeLabel) = "de")
      }}
      
      # Wie heisst das Gesetz/Der Erlass, der die Änderung verursacht hat?
      OPTIONAL {{
        ?sourceAct jolux:isRealizedBy ?expr .
        ?expr jolux:language <http://publications.europa.eu/resource/authority/language/DEU> ;
              jolux:title ?sourceTitle .
      }}
    }}
    ORDER BY DESC(?date)
    """
    
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    
    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])
        
        if not bindings:
            print("❌ Keine Impacts für diesen Artikel gefunden.")
        else:
            print(f"✅ BINGO! JOLux kennt {len(bindings)} historische Änderungs-Ereignisse für Artikel 19:")
            
            for i, b in enumerate(bindings):
                date = b.get("date", {}).get("value", "[Kein Datum]")
                impact_type = b.get("impactTypeLabel", {}).get("value", "[Unbekannte Operation]")
                source_act = clean_uri(b.get("sourceAct", {}).get("value"))
                source_title = b.get("sourceTitle", {}).get("value", "[Kein Titel gefunden]")
                
                print(f"\n--- Änderung {i+1} ---")
                print(f"Datum der Änderung : {date}")
                print(f"Art der Änderung   : {impact_type}")
                print(f"Verursacht durch   : {source_act}")
                print(f"Titel des Erlasses : {source_title}")
                
    else:
        print(f"❌ Fehler bei SPARQL: {response.status_code}")

if __name__ == "__main__":
    explore_article_history()
```

##### Terminal Ausgabe (Output):
```text

🔬 MIKROSKOP AUF ARTIKEL 19: https://fedlex.data.admin.ch/eli/cc/2017/762/art_19

Suche nach juristischen 'Operationen' (Impacts) an diesem Artikel...

✅ BINGO! JOLux kennt 1 historische Änderungs-Ereignisse für Artikel 19:

--- Änderung 1 ---
Datum der Änderung : 2023-01-01
Art der Änderung   : Änderung
Verursacht durch   : eli:oc/2022/729
Titel des Erlasses : Energiegesetz (EnG)

```

---

#### Skript: `09_check_formats.py`

##### Code:
```python
import requests

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
IMPACT_ACT_URI = "https://fedlex.data.admin.ch/eli/oc/2022/729"

def check_available_formats():
    print(f"\n🔬 PRÜFE FORMATE FÜR ÄNDERUNGSERLASS: {IMPACT_ACT_URI}\n")
    
    # Diese Query geht vom Erlass zur deutschen Expression und dann zu JEDER Manifestation.
    # Wir holen uns das Format (z.B. PDF, XML, HTML) und den Download-Link (ExemplifiedBy).
    query = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    
    SELECT DISTINCT ?formatLabel ?downloadUrl WHERE {{
      # 1. Gehe vom Erlass zur deutschen Sprachfassung
      <{IMPACT_ACT_URI}> jolux:isRealizedBy ?expression .
      ?expression jolux:language <http://publications.europa.eu/resource/authority/language/DEU> .
      
      # 2. Gehe zu den physischen Dateien (Manifestations)
      ?expression jolux:isEmbodiedBy ?manifestation .
      
      # 3. Hole das Format und den Download-Link
      ?manifestation jolux:format ?formatUri ;
                     jolux:isExemplifiedBy ?downloadUrl .
                     
      # Hole den menschenlesbaren Namen des Formats (falls vorhanden)
      OPTIONAL {{ ?formatUri skos:prefLabel ?formatLabel . FILTER(LANG(?formatLabel) = "de" || LANG(?formatLabel) = "en") }}
    }}
    """
    
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0"}
    response = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
    
    if response.status_code == 200:
        bindings = response.json().get("results", {}).get("bindings", [])
        
        if not bindings:
            print("❌ Keine Manifestations (Dateien) in Deutsch für diesen Erlass gefunden!")
        else:
            print(f"✅ JOLux hat {len(bindings)} verschiedene Dateiformate für diesen Erlass:")
            for b in bindings:
                fmt = b.get("formatLabel", {}).get("value", "[Unbekanntes Format]")
                url = b.get("downloadUrl", {}).get("value", "[Keine URL]")
                print(f" - FORMAT: {fmt:<20} | URL: {url}")
                
    else:
        print(f"❌ Fehler bei SPARQL: {response.status_code}")

if __name__ == "__main__":
    check_available_formats()
```

##### Terminal Ausgabe (Output):
```text

🔬 PRÜFE FORMATE FÜR ÄNDERUNGSERLASS: https://fedlex.data.admin.ch/eli/oc/2022/729

✅ JOLux hat 4 verschiedene Dateiformate für diesen Erlass:
 - FORMAT: [Unbekanntes Format] | URL: https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/oc/2022/729/de/html/fedlex-data-admin-ch-eli-oc-2022-729-de-html.html
 - FORMAT: [Unbekanntes Format] | URL: https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/oc/2022/729/de/docx/fedlex-data-admin-ch-eli-oc-2022-729-de-docx-1.docx
 - FORMAT: [Unbekanntes Format] | URL: https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/oc/2022/729/de/xml/fedlex-data-admin-ch-eli-oc-2022-729-de-xml.xml
 - FORMAT: [Unbekanntes Format] | URL: https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/oc/2022/729/de/pdf-a/fedlex-data-admin-ch-eli-oc-2022-729-de-pdf-a.pdf

```

---

#### Skript: `10_fetch_impact_act.py`

##### Code:
```python
import os
import requests

IMPACT_ACT_URI = "https://fedlex.data.admin.ch/eli/oc/2022/729"
# Wir wissen aus unserem vorherigen Test, dass das die exakte Download-URL für das XML ist:
XML_DOWNLOAD_URL = "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/oc/2022/729/de/xml/fedlex-data-admin-ch-eli-oc-2022-729-de-xml.xml"

def download_impact_act():
    print(f"\n🚀 Lade Änderungserlass (Impact Act) herunter: {IMPACT_ACT_URI}")
    print(f"URL: {XML_DOWNLOAD_URL}\n")
    
    # Tarnkappe für die Fedlex WAF
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    }
    
    response = requests.get(XML_DOWNLOAD_URL, headers=headers)
    
    if response.status_code == 200:
        # Wir bauen den Pfad dynamisch aus der URI (eli/oc/2022/729)
        uri_parts = IMPACT_ACT_URI.split("eli/")[-1].split("/")
        save_dir = os.path.join("data", "raw", *uri_parts)
        os.makedirs(save_dir, exist_ok=True)
        
        filepath = os.path.join(save_dir, "de.xml")
        
        # XML binaer abspeichern
        with open(filepath, "wb") as f:
            f.write(response.content)
            
        print(f"✅ Datei erfolgreich gespeichert unter: {filepath}")
        
        # Kurzer Sicherheitscheck
        with open(filepath, "r", encoding="utf-8") as f:
            first_chars = f.read(50)
            if first_chars.strip().startswith("<?xml"):
                print("✅ Es ist ein valides XML-Dokument!")
            else:
                print("❌ Warnung: Die heruntergeladene Datei scheint kein XML zu sein.")
                
    else:
        print(f"❌ Fehler beim Herunterladen: HTTP {response.status_code}")

if __name__ == "__main__":
    download_impact_act()
```

##### Terminal Ausgabe (Output):
```text

🚀 Lade Änderungserlass (Impact Act) herunter: https://fedlex.data.admin.ch/eli/oc/2022/729
URL: https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/oc/2022/729/de/xml/fedlex-data-admin-ch-eli-oc-2022-729-de-xml.xml

✅ Datei erfolgreich gespeichert unter: data/raw/oc/2022/729/de.xml
✅ Es ist ein valides XML-Dokument!

```

---

### Ordner: `src/data_crisp/xml/explore/`

#### Skript: `01_explore_akn_structure.py`

##### Code:
```python
"""
CRISP-DM: Data Understanding & Data Preparation
PHASE 1 (XML-Ebene): AKOMA NTOSO STRUKTUR- & SNIPPET-EXTRAKTION

Dieses Skript liest das rohe Akoma Ntoso XML (z.B. das Energiegesetz).
Es iteriert durch den XML-Baum und sucht nach Elementen mit einer 'eId'
(wie chapter, article, paragraph). 

Für jedes Element speichert es den exakten rohen XML-String ("Snippet").
Das ist die Vorbereitung, um später die Volltexte als Properties 
in Neo4j zu speichern, ohne dass Formatierungen verloren gehen.
"""

import os
import xml.etree.ElementTree as ET

# Pfad zu dem XML, das du zuvor heruntergeladen hast
LOCAL_XML = "data/raw/cc/2017/762/de.xml"

# Der Namespace von Akoma Ntoso, der in fast jedem Element vorkommt
NS = {'akn': 'http://docs.oasis-open.org/legaldocml/ns/akn/3.0'}
NS_PREFIX = '{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}'

def explore_and_extract_snippets():
    if not os.path.exists(LOCAL_XML):
        print(f"❌ Lokale Datei {LOCAL_XML} nicht gefunden! Bitte lade sie zuerst herunter.")
        return

    print(f"\n🚀 Lese XML: {LOCAL_XML}")
    
    # 1. Wir parsen das XML
    tree = ET.parse(LOCAL_XML)
    root = tree.getroot()

    # Wir registrieren den Namespace, damit beim Wieder-Export (tostring)
    # nicht überall "ns0:" steht, sondern sauberes XML herauskommt.
    ET.register_namespace('', NS['akn'])

    # Eine Liste für unsere "Puzzle-Teile"
    extracted_nodes = []

    # 2. Wir iterieren über ALLE Elemente im Dokument
    for element in root.iter():
        eid = element.get("eId")
        
        # Uns interessieren nur logische Blöcke, die eine eId haben (z.B. chap_1, art_1, art_1/para_1)
        if eid:
            # Den Tag-Namen bereinigen (z.B. von '{http://docs...}article' zu 'article')
            tag_name = element.tag.replace(NS_PREFIX, "")
            
            # MAGIE: Wir extrahieren genau DIESEN Knoten als rohen XML-String (Byte-getreu)
            # encoding='unicode' gibt uns einen String anstelle von Bytes.
            raw_xml_snippet = ET.tostring(element, encoding='unicode', method='xml')
            
            # Whitespaces/Zeilenumbrüche am Anfang/Ende trimmen für saubere Ausgabe
            raw_xml_snippet = raw_xml_snippet.strip()

            extracted_nodes.append({
                "eId": eid,
                "tag": tag_name,
                "snippet": raw_xml_snippet
            })

    # 3. Auswertung anzeigen
    print(f"✅ Erfolgreich {len(extracted_nodes)} Knoten mit einer eId extrahiert!\n")
    print("=== BEISPIELE FÜR DIE EXTRAHIERTEN PUZZLE-TEILE ===\n")

    # Wir zeigen zur Demonstration die ersten 5 Artikel/Absätze
    count = 0
    for node in extracted_nodes:
        # Wir filtern zum Zeigen mal nur auf 'article' oder 'paragraph'
        if node['tag'] in ['article', 'paragraph']:
            print(f"🏷️ eId: {node['eId']}")
            print(f"📦 Typ: <{node['tag']}>")
            
            # Wir kürzen den Snippet für die Console auf 200 Zeichen, damit es nicht explodiert
            snippet_preview = node['snippet']
            if len(snippet_preview) > 200:
                snippet_preview = snippet_preview[:200] + "\n  [... XML GEKÜRZT ...]"
                
            print(f"📄 Snippet:\n  {snippet_preview}")
            print("-" * 80)
            
            count += 1
            if count >= 5:
                break

    print("\n💡 Dieses Snippet-Feld ist es, das wir später in Neo4j im Eigenschaftsfeld `xml_content` speichern!")
    print("So können wir das Dokument später wieder zu 100% zusammenkleben.")

if __name__ == "__main__":
    explore_and_extract_snippets()
```

##### Terminal Ausgabe (Output):
```text

🚀 Lese XML: data/raw/cc/2017/762/de.xml
✅ Erfolgreich 779 Knoten mit einer eId extrahiert!

=== BEISPIELE FÜR DIE EXTRAHIERTEN PUZZLE-TEILE ===

🏷️ eId: art_1
📦 Typ: <article>
📄 Snippet:
  <article xmlns="http://docs.oasis-open.org/legaldocml/ns/akn/3.0" eId="art_1"><num><b>Art. 1</b></num><heading>Zweck</heading><paragraph eId="art_1/para_1"><num>1</num><content><p> Dieses Gesetz soll 
  [... XML GEKÜRZT ...]
--------------------------------------------------------------------------------
🏷️ eId: art_1/para_1
📦 Typ: <paragraph>
📄 Snippet:
  <paragraph xmlns="http://docs.oasis-open.org/legaldocml/ns/akn/3.0" eId="art_1/para_1"><num>1</num><content><p> Dieses Gesetz soll zu einer ausreichenden, breit gefächerten, sicheren, wirtschaftlichen
  [... XML GEKÜRZT ...]
--------------------------------------------------------------------------------
🏷️ eId: art_1/para_2
📦 Typ: <paragraph>
📄 Snippet:
  <paragraph xmlns="http://docs.oasis-open.org/legaldocml/ns/akn/3.0" eId="art_1/para_2"><num>2</num><content><blockList><listIntroduction eId="art_1/para_2/listintro"> Es bezweckt:</listIntroduction><i
  [... XML GEKÜRZT ...]
--------------------------------------------------------------------------------
🏷️ eId: art_2
📦 Typ: <article>
📄 Snippet:
  <article xmlns="http://docs.oasis-open.org/legaldocml/ns/akn/3.0" eId="art_2"><num><b>Art. 2</b><authorialNote>
		<p> Fassung gemäss Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgu
  [... XML GEKÜRZT ...]
--------------------------------------------------------------------------------
🏷️ eId: art_2/para_1
📦 Typ: <paragraph>
📄 Snippet:
  <paragraph xmlns="http://docs.oasis-open.org/legaldocml/ns/akn/3.0" eId="art_2/para_1"><num>1</num><content><p> Die Produktion von Elektrizität aus erneuerbaren Energien, ausgenommen aus Wasserkraft, 
  [... XML GEKÜRZT ...]
--------------------------------------------------------------------------------

💡 Dieses Snippet-Feld ist es, das wir später in Neo4j im Eigenschaftsfeld `xml_content` speichern!
So können wir das Dokument später wieder zu 100% zusammenkleben.

```

---

#### Skript: `02_explore_akn_hollowing.py`

##### Code:
```python
"""
CRISP-DM: Data Understanding & Data Preparation
PHASE 2 (XML-Ebene): AKOMA NTOSO HOLLOWING (AUSHÖHLEN)

Dieses Skript liest das rohe Akoma Ntoso XML und zerlegt es in 
redundanzfreie, "ausgehöhlte" Snippets.
Wenn ein Knoten (z.B. article) Kinder-Knoten mit eigenen eIds (z.B. paragraph) hat,
werden die Kinder im Snippet des Elternteils durch Platzhalter ersetzt.

Ziel: Perfekt isolierte XML-Blöcke, die 1:1 in Neo4j gespeichert werden können.
"""

import os
import xml.etree.ElementTree as ET
from copy import deepcopy

LOCAL_XML = "data/raw/cc/2017/762/de.xml"

# Namespace-Setup
NS = {'akn': 'http://docs.oasis-open.org/legaldocml/ns/akn/3.0'}
NS_PREFIX = '{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}'

def extract_hollow_snippets():
    if not os.path.exists(LOCAL_XML):
        print(f"❌ Lokale Datei {LOCAL_XML} nicht gefunden!")
        return

    print(f"\n🚀 Lese XML für Hollowing: {LOCAL_XML}")
    
    # 1. Parsen
    tree = ET.parse(LOCAL_XML)
    root = tree.getroot()
    ET.register_namespace('', NS['akn'])

    hollow_nodes = []

    # 2. Iteriere durch alle Knoten im Baum
    for element in root.iter():
        eid = element.get("eId")
        
        # Nur Elemente mit eId interessieren uns (die logischen Bausteine)
        if eid:
            tag_name = element.tag.replace(NS_PREFIX, "")
            
            # WICHTIG: Wir arbeiten auf einer Kopie des Elements!
            # Wenn wir das Original-Element aushöhlen, zerstören wir den Baum
            # für die nachfolgenden Iterationen.
            elem_copy = deepcopy(element)
            
            # 3. Das "Aushöhlen" (Hollowing)
            # Wir suchen in der Kopie nach direkten Kindern, die eine eigene eId haben.
            # Um das sicher zu tun, iterieren wir durch die Kinder der Kopie.
            
            # Wir verwenden eine Liste der Kinder, um sie während der Iteration sicher verändern zu können
            for child in list(elem_copy):
                child_eid = child.get("eId")
                
                # Wenn das Kind auch eine eId hat, gehört es nicht in das Snippet des Elternteils!
                if child_eid:
                    # Wir merken uns, wo das Kind war (Index)
                    index = list(elem_copy).index(child)
                    
                    # Wir erstellen einen XML-Kommentar als Platzhalter
                    placeholder = ET.Comment(f" CHILD: {child_eid} ")
                    
                    # Wenn das Kind Text davor/danach hatte (tail), müssen wir das übernehmen,
                    # damit die Leerzeichen/Einrückungen im Parent nicht kaputt gehen.
                    placeholder.tail = child.tail
                    
                    # Ersetze das Kind durch den Kommentar
                    elem_copy.insert(index, placeholder)
                    elem_copy.remove(child)

            # 4. Generiere das Snippet aus der (jetzt ausgehöhlten) Kopie
            raw_xml_snippet = ET.tostring(elem_copy, encoding='unicode', method='xml').strip()

            hollow_nodes.append({
                "eId": eid,
                "tag": tag_name,
                "snippet": raw_xml_snippet
            })

    # 5. Auswertung
    print(f"✅ Erfolgreich {len(hollow_nodes)} Knoten ausgehöhlt!\n")
    print("=== VERGLEICH DER AUSGEHÖHLTEN PUZZLE-TEILE ===\n")

    # Wir suchen uns gezielt den Artikel 1 und seinen ersten Absatz heraus, 
    # um den Erfolg zu beweisen.
    for node in hollow_nodes:
        if node['eId'] == "art_1":
            print(f"🏷️ eId: {node['eId']} (ELTERN-KNOTEN)")
            print(f"📄 Snippet (Beachte die Platzhalter!):")
            print(node['snippet'])
            print("-" * 80)
            
        elif node['eId'] == "art_1/para_1":
            print(f"🏷️ eId: {node['eId']} (KIND-KNOTEN)")
            print(f"📄 Snippet (Das ist der echte Inhalt):")
            print(node['snippet'])
            print("-" * 80)
            
    print("\n💡 Perfekt! Der Artikel-Knoten enthält nun keine Volltexte der Absätze mehr.")
    print("   Stattdessen enthält er saubere <!-- CHILD: ... --> Verweise.")

if __name__ == "__main__":
    extract_hollow_snippets()
```

##### Terminal Ausgabe (Output):
```text

🚀 Lese XML für Hollowing: data/raw/cc/2017/762/de.xml
✅ Erfolgreich 779 Knoten ausgehöhlt!

=== VERGLEICH DER AUSGEHÖHLTEN PUZZLE-TEILE ===

🏷️ eId: art_1 (ELTERN-KNOTEN)
📄 Snippet (Beachte die Platzhalter!):
<article xmlns="http://docs.oasis-open.org/legaldocml/ns/akn/3.0" eId="art_1"><num><b>Art. 1</b></num><heading>Zweck</heading><!-- CHILD: art_1/para_1 --><!-- CHILD: art_1/para_2 --></article>
--------------------------------------------------------------------------------
🏷️ eId: art_1/para_1 (KIND-KNOTEN)
📄 Snippet (Das ist der echte Inhalt):
<paragraph xmlns="http://docs.oasis-open.org/legaldocml/ns/akn/3.0" eId="art_1/para_1"><num>1</num><content><p> Dieses Gesetz soll zu einer ausreichenden, breit gefächerten, sicheren, wirtschaftlichen und umweltverträglichen Energieversorgung beitragen.</p></content></paragraph>
--------------------------------------------------------------------------------

💡 Perfekt! Der Artikel-Knoten enthält nun keine Volltexte der Absätze mehr.
   Stattdessen enthält er saubere <!-- CHILD: ... --> Verweise.

```

---

#### Skript: `03_explore_akn_rebuild.py`

##### Code:
```python
"""
CRISP-DM: Data Understanding & Data Preparation
PHASE 3 (XML-Ebene): AKOMA NTOSO REBUILD (ZUSAMMENBAU)

Dieses Skript beweist die bidirektionale Dokumenten-Transformation:
1. Es extrahiert alle logischen eId-Knoten.
2. Es höhlt sie aus (Hollowing) und speichert sie flach in einem Dictionary (simulierter Graph).
3. Es startet beim Root-Knoten (oft <act> oder <akomaNtoso>) und ersetzt rekursiv 
   alle <!-- CHILD: [eId] --> Platzhalter durch die echten Snippets aus dem Dictionary.
4. Es prüft, ob alle Platzhalter erfolgreich aufgelöst wurden und das Dokument valide ist.
"""

import os
import xml.etree.ElementTree as ET
from copy import deepcopy
import re

LOCAL_XML = "data/raw/cc/2017/762/de.xml"
NS = {'akn': 'http://docs.oasis-open.org/legaldocml/ns/akn/3.0'}
NS_PREFIX = '{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}'

def build_hollow_graph():
    """Liest das XML, höhlt die eId-Knoten aus und gibt ein Dictionary (eId -> Snippet) zurück."""
    tree = ET.parse(LOCAL_XML)
    root = tree.getroot()
    ET.register_namespace('', NS['akn'])
    
    # Unser simulierter Neo4j Graph: eId -> {tag, hollow_snippet}
    graph_db = {}
    
    # 1. Finde alle Elemente mit eId (und den Root, falls er keine eId hat, geben wir ihm eine virtuelle)
    # Für Akoma Ntoso ist der Root oft <akomaNtoso> oder <act>
    
    # Wir geben dem alleräussersten Element eine virtuelle eId, damit wir einen Startpunkt haben
    if not root.get("eId"):
        root.set("eId", "virtual_root")

    for element in root.iter():
        eid = element.get("eId")
        if eid:
            tag_name = element.tag.replace(NS_PREFIX, "")
            elem_copy = deepcopy(element)
            
            # Aushöhlen: Alle direkten Kinder MIT eId werden durch Platzhalter ersetzt
            for child in list(elem_copy):
                child_eid = child.get("eId")
                if child_eid:
                    index = list(elem_copy).index(child)
                    placeholder = ET.Comment(f" CHILD: {child_eid} ")
                    placeholder.tail = child.tail
                    elem_copy.insert(index, placeholder)
                    elem_copy.remove(child)
            
            # Snippet generieren
            snippet = ET.tostring(elem_copy, encoding='unicode', method='xml').strip()
            
            # In "Datenbank" speichern
            graph_db[eid] = {
                "tag": tag_name,
                "snippet": snippet
            }
            
    return graph_db

def rebuild_document(graph_db, start_eid="virtual_root"):
    """Baut das Dokument rekursiv aus den ausgehöhlten Snippets wieder zusammen."""
    if start_eid not in graph_db:
        print(f"❌ Fehler: Startknoten {start_eid} nicht in der Datenbank gefunden!")
        return None
        
    current_snippet = graph_db[start_eid]["snippet"]
    
    # Wir suchen nach allen Platzhaltern im Format <!-- CHILD: eId -->
    # Regex Erklärung: <!--\s*CHILD:\s*(.*?)\s*-->
    pattern = re.compile(r"<!--\s*CHILD:\s*(.*?)\s*-->")
    
    # Wir machen das in einer Schleife, bis keine Platzhalter mehr gefunden werden
    # (Da das eingefügte Kind wiederum Platzhalter haben kann!)
    while True:
        match = pattern.search(current_snippet)
        if not match:
            break # Keine Platzhalter mehr da, wir sind fertig!
            
        child_eid = match.group(1)
        
        # Holen wir das Kind aus der Datenbank
        if child_eid in graph_db:
            child_snippet = graph_db[child_eid]["snippet"]
            
            # Ersetze den gefundenen Kommentar durch den echten Kind-String
            # WICHTIG: count=1, da wir nur diesen spezifischen Match ersetzen wollen,
            # falls es unerwarteterweise Duplicate gibt.
            current_snippet = current_snippet.replace(match.group(0), child_snippet, 1)
        else:
            print(f"⚠️ Warnung: Platzhalter für {child_eid} gefunden, aber das Kind fehlt im Graphen!")
            # Wir ersetzen es durch einen Fehler-Kommentar, um eine Endlosschleife zu verhindern
            current_snippet = current_snippet.replace(match.group(0), f"<!-- MISSING: {child_eid} -->", 1)
            
    return current_snippet

def verify_rebuild():
    if not os.path.exists(LOCAL_XML):
        print(f"❌ Lokale Datei {LOCAL_XML} nicht gefunden!")
        return

    print("🚀 Starte bidirektionalen Proof of Concept...\n")
    
    print("1️⃣ Extrahiere und höhle alle eId-Knoten aus (simuliere Graph-Speicherung)...")
    graph_db = build_hollow_graph()
    print(f"   ✅ {len(graph_db)} Knoten im Graphen gespeichert.")
    
    print("\n2️⃣ Rekonstruiere das gesamte Dokument aus dem Graphen (ab virtual_root)...")
    rebuilt_xml_string = rebuild_document(graph_db, "virtual_root")
    
    if not rebuilt_xml_string:
        return
        
    # Wir prüfen, ob noch fehlerhafte Platzhalter im String sind
    missing_count = rebuilt_xml_string.count("<!-- MISSING:")
    if missing_count > 0:
        print(f"   ⚠️ Das rekonstruierte Dokument hat {missing_count} fehlende Kinder.")
    else:
        print("   ✅ Rekonstruktion abgeschlossen. Keine fehlenden Kinder!")
        
    print("\n3️⃣ Validiere das rekonstruierte XML (Kann es vom Parser gelesen werden?)...")
    try:
        # Wir versuchen, den rekonstruierten String wieder in einen XML-Baum zu parsen
        rebuilt_tree = ET.ElementTree(ET.fromstring(rebuilt_xml_string))
        
        # Wenn wir hier ankommen, ist das XML syntaktisch 100% korrekt!
        print("   ✅ ERFOLG! Das rekonstruierte XML ist wohlgeformt (Well-Formed) und valide!")
        
        # Zähle die Artikel im rekonstruierten Baum als finalen Beweis
        articles = rebuilt_tree.findall('.//akn:article', NS)
        print(f"   ✅ Es wurden {len(articles)} <article> Elemente im rekonstruierten Dokument gefunden.")
        
    except ET.ParseError as e:
        print(f"   ❌ FEHLER: Das generierte XML ist ungültig! Parser sagt: {e}")

    print("\n========================================================")
    print("🎉 BIDIREKTIONALE TRANSFORMATION BEWIESEN!")
    print("========================================================")
    print("Du kannst nun jeden <article>, <chapter> oder <paragraph> sicher als ")
    print("Knoten in Neo4j abspeichern, mit anderen Gesetzen verknüpfen (Zitationen) ")
    print("und jederzeit das perfekte Originaldokument für das Frontend rekonstruieren!")

if __name__ == "__main__":
    verify_rebuild()
```

##### Terminal Ausgabe (Output):
```text
🚀 Starte bidirektionalen Proof of Concept...

1️⃣ Extrahiere und höhle alle eId-Knoten aus (simuliere Graph-Speicherung)...
   ✅ 780 Knoten im Graphen gespeichert.

2️⃣ Rekonstruiere das gesamte Dokument aus dem Graphen (ab virtual_root)...
   ✅ Rekonstruktion abgeschlossen. Keine fehlenden Kinder!

3️⃣ Validiere das rekonstruierte XML (Kann es vom Parser gelesen werden?)...
   ✅ ERFOLG! Das rekonstruierte XML ist wohlgeformt (Well-Formed) und valide!
   ✅ Es wurden 105 <article> Elemente im rekonstruierten Dokument gefunden.

========================================================
🎉 BIDIREKTIONALE TRANSFORMATION BEWIESEN!
========================================================
Du kannst nun jeden <article>, <chapter> oder <paragraph> sicher als 
Knoten in Neo4j abspeichern, mit anderen Gesetzen verknüpfen (Zitationen) 
und jederzeit das perfekte Originaldokument für das Frontend rekonstruieren!

```

---

#### Skript: `04_explore_akn_refs.py`

##### Code:
```python
"""
CRISP-DM: Data Understanding
PHASE 4 (XML-Ebene): AKOMA NTOSO REFERENZ-EXTRAKTION

Sucht nach <ref> Tags im XML. Diese sind das Gold für unsere Dep-Map,
da sie die :CITES Kanten zwischen den Gesetzen bilden.
"""

import os
import xml.etree.ElementTree as ET

LOCAL_XML = "data/raw/cc/2017/762/de.xml"
NS = {'akn': 'http://docs.oasis-open.org/legaldocml/ns/akn/3.0'}

def explore_references():
    if not os.path.exists(LOCAL_XML):
        print(f"❌ Datei {LOCAL_XML} nicht gefunden!")
        return

    print("\n🚀 Scanne XML nach Querverweisen (<ref> Tags)...")
    tree = ET.parse(LOCAL_XML)
    root = tree.getroot()
    
    references = root.findall('.//akn:ref', NS)
    print(f"✅ {len(references)} <ref> Tags im Dokument gefunden!\n")
    
    print("=== BEISPIELE FÜR QUERVERWEISE ===")
    
    external_refs = []
    internal_refs = []
    
    for ref in references:
        href = ref.get("href", "KEIN_HREF")
        text = "".join(ref.itertext()).strip()
        
        # Geht der Link nach aussen (anderes Gesetz) oder nach innen (anderer Artikel im selben Gesetz)?
        if href.startswith("#"):
            internal_refs.append({"href": href, "text": text})
        else:
            external_refs.append({"href": href, "text": text})
            
    print(f"=== INTERNE VERWEISE (Anzahl: {len(internal_refs)}) ===")
    for r in internal_refs[:5]:
        print(f" - Text: '{r['text']:<30}' -> Link: {r['href']}")
    print(" ...\n")
    
    print(f"=== EXTERNE VERWEISE [Unsere Stub-Nodes!] (Anzahl: {len(external_refs)}) ===")
    for r in external_refs[:10]:
        print(f" - Text: '{r['text']:<30}' -> Link: {r['href']}")
    print(" ...\n")

    print("========================================================")
    print("💡 Wenn diese Links saubere ELI-URIs sind, haben wir")
    print("alles, was wir brauchen, um unsere :CITES Kanten zu ziehen!")
    print("========================================================\n")

if __name__ == "__main__":
    explore_references()
```

##### Terminal Ausgabe (Output):
```text

🚀 Scanne XML nach Querverweisen (<ref> Tags)...
✅ 352 <ref> Tags im Dokument gefunden!

=== BEISPIELE FÜR QUERVERWEISE ===
=== INTERNE VERWEISE (Anzahl: 0) ===
 ...

=== EXTERNE VERWEISE [Unsere Stub-Nodes!] (Anzahl: 352) ===
 - Text: 'SR 101                        ' -> Link: https://fedlex.data.admin.ch/vocabulary/legal-taxonomy/4715
 - Text: 'BBl 2013 7561                 ' -> Link: https://fedlex.data.admin.ch/eli/fga/2013/1476
 - Text: 'AS 2024 679                   ' -> Link: https://fedlex.data.admin.ch/eli/oc/2024/679
 - Text: 'BBl 2021 1666                 ' -> Link: https://fedlex.data.admin.ch/eli/fga/2021/1666
 - Text: 'AS 2024 679                   ' -> Link: https://fedlex.data.admin.ch/eli/oc/2024/679
 - Text: 'BBl 2021 1666                 ' -> Link: https://fedlex.data.admin.ch/eli/fga/2021/1666
 - Text: 'AS 2024 679                   ' -> Link: https://fedlex.data.admin.ch/eli/oc/2024/679
 - Text: 'BBl 2021 1666                 ' -> Link: https://fedlex.data.admin.ch/eli/fga/2021/1666
 - Text: 'SR 814.20                     ' -> Link: https://fedlex.data.admin.ch/vocabulary/legal-taxonomy/9477
 - Text: 'AS 2024 679                   ' -> Link: https://fedlex.data.admin.ch/eli/oc/2024/679
 ...

========================================================
💡 Wenn diese Links saubere ELI-URIs sind, haben wir
alles, was wir brauchen, um unsere :CITES Kanten zu ziehen!
========================================================


```

---

