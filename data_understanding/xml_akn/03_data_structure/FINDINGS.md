# Phase 03: Data Structure — FINDINGS

> Scripts: `_akn_structure_analysis.py`, `_tree_akn.py`, `_tree_akn2.py`
> Datenbasis: `data/xml/{cc,oc,fga}/*.xml` — 15'807 Dateien, 5'742'014 Elemente

---

## F1: Element-Inventar

- **147 unique Tags** total
- 11/28 AKN-Hierarchie-Elemente genutzt
- 81 nicht-AKN-Tags (proprietaer: SVG, MathML, JOLux, Fedlex-spezifisch)

Top 10 Tags:

| Tag | Anzahl |
|-----|--------|
| `<p>` | 1'481'735 |
| `<td>` | 981'890 |
| `<num>` | 478'503 |
| `<item>` | 233'363 |
| `<tr>` | 216'831 |
| `<content>` | 186'697 |
| `<FRBRauthor>` | 171'585 |
| `<paragraph>` | 170'565 |
| `<FRBRdate>` | 159'306 |
| `<b>` | 155'792 |

## F2: Verschachtelungstiefe

- Max Tiefe: **21 Ebenen**
- Median: 8–12 (abhaengig von Sammlung)
- Deepest: Tabellen in verschachtelten blockLists

## F3: 5 Dokumentmuster (empirisch klassifiziert)

| Muster | Total | CC | OC | FGA | Beschreibung |
|--------|-------|----|----|-----|-------------|
| LEVEL_BASED | 5'514 (34.9%) | 135 | 2'189 | 3'190 | `<level>`-Hierarchie |
| NO_BODY | 5'376 (34.0%) | 392 | 322 | 4'662 | Metadaten-Stubs |
| FLAT_ARTICLES | 3'712 (23.5%) | 2'524 | 426 | 762 | `<article>` direkt in `<body>` |
| AMENDMENT | 544 (3.4%) | 0 | 152 | 392 | `<mod>`/`<quotedStructure>` |
| STRUCTURED | 435 (2.8%) | 309 | 73 | 52 | chapter > section > article |
| OTHER | 226 (1.4%) | 49 | 42 | 135 | Sonstige |

**Erkenntnis:** Nur 26.3% (STRUCTURED + FLAT_ART) lassen sich direkt per Artikel chunken.

## F4: eId-Schema

- Pattern: `art_N/para_N/...` (artikel-basiert) oder `lvl_N/lvl_N/...` (level-basiert)
- **597'278 eIds** total
- 842 Dateien mit Duplikaten (5.3%)
- Normalisierung noetig: `art_14_a` → `art_14a` (Buchstaben-Suffixe)

## F5: Body-Typ auf act-Ebene

| Body-Typ | Dateien | Anteil |
|----------|---------|--------|
| `<body>` | 10'428 | 66.0% |
| Kein Body | 5'378 | 34.0% |
| `<mainBody>` | **0** | 0% |

**Korrektur:** `<mainBody>` erscheint **nie** auf act-Ebene — nur innerhalb `<component>/<doc>`.

## F6: Tabellen

- **21'836 `<table>`-Elemente** total
- CC: 73.8% der Dateien mit Tabellen, OC: 90.9%, FGA: 51.8%
- Zeilen: Median=1, Max=5'308
- Spalten: Median=2, Max=36
- 75.3% haben 1–5 Zeilen (kurze Tabellen)

## F7: AuthorialNote (Fussnoten)

- **77'190 `<authorialNote>`** total
- 71.3% mit `<ref>`, 28.7% ohne
- Median: 30 Zeichen, Max: 2'887
- `placement`-Attribut: in 100% der Faelle **absent** (XSD-Violation)

## F8: Refs

- **82'937 `<ref>`-Elemente** total
- Muster:
  - 70.2% ELI-URIs (`fedlex.data.admin.ch/eli/...`)
  - 15.0% ohne href (leer)
  - 7.6% Vocabulary/SKOS-Kataloge
  - 6.5% externe HTTP-URLs
  - 0.6% Frontend-ELI (`www.fedlex.admin.ch/eli/...`)

## F9: Amendments (mod/quotedStructure)

- **12'481 `<mod>`-Elemente** in 1'641 Dateien
- **100%** mit exakt 1 `<quotedStructure>` (1:1-Verhaeltnis)
- Root in quotedStructure: 95.6% `<paragraph>`, 0.4% `<subdivision>`
- CC: fast keine Amendments (0.9%), OC: 28.6%, FGA: 7.5%

## F10: Proprietaere Tags

81 nicht-AKN-Tags, darunter:
- 11 SVG-Tags (Grafiken)
- 10 MathML-Tags (Formeln)
- ~18 JOLux-Metadaten
- ~15 Fedlex-spezifisch (`placeholder` 6'524x, `block` 5'005x, `signature` 1'289x)

> Konsolidierte Details: `06_complete_analysis/FINDINGS.md` → F3-F5, F6-F10
> Rulebook: X2-X7, X9-X11
