# 03 Data Structure

> Scripts: `_akn_structure_analysis.py`, `_tree_akn.py`, `_tree_akn2.py`

Strukturelle Analyse der AKN-3.0-Dokumente: Element-Inventar, Hierarchie-Muster, Verschachtelungstiefe, eId-Schemata.

## Scripts

| Script | Zweck |
|--------|-------|
| `_akn_structure_analysis.py` | Vollstaendiger Tag-Zensus, eId-Patterns, Tiefenverteilung, Cross-Collection-Vergleich, Chunking-Empfehlungen |
| `_tree_akn.py` | Baumdarstellung repraesentativer Dateien (Artikel, Levels, Preface, Components) |
| `_tree_akn2.py` | Gezieltes Finden spezifischer Muster (chapter>section>article, level-only, preface-only, components) |

## Findings

### Element-Inventar (5'742'014 Elemente total)
- 11/28 AKN-Hierarchie-Elemente genutzt
- Top: `level` (37'139), `article` (27'869), `paragraph` (78'637), `p` (183'694)
- Inline: `ref` (82'937), `authorialNote` (77'190), `inline` (14'142)
- Tabellen: 4'289 `<table>`, 54'363 `<td>`

### Verschachtelung
- Max Tiefe: 21 Ebenen
- Median: 8-12 (abhaengig von Sammlung)

### eId-Schema
- Pattern: `art_N/para_N/...` (artikel-basiert) oder `lvl_N/lvl_N/...` (level-basiert)
- 597'278 eIds total, 842 Dateien mit Duplikaten

### 5 Dokumentmuster
1. **STRUCTURED** (434) — chapter/section/article
2. **FLAT_ART** (3'712) — article direkt in body
3. **LEVEL_BASED** (5'514) — level-Hierarchie
4. **AMENDMENT** (544) — mod/quotedStructure
5. **NO_BODY** (5'378) — Metadaten-Stubs

> Details: rulebook X2-X5, X7, X9, X10 + FINDINGS F3-F5, F7, F9, F10
