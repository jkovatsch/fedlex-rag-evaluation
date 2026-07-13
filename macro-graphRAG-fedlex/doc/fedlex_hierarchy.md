# Fedlex Hierarchie & Kontextuelle Einordnung

**Quelle:** Empirische Analyse der Fedlex SPARQL-API (März 2026)  
**Zweck:** Dokumentation der entdeckten Hierarchie-Strukturen in JOLux für die kontextuelle Einordnung von Rechtsdokumenten im Beziehungsbaum.

---

## 1. Drei Hierarchie-Achsen

Ein Rechtsdokument lässt sich in JOLux auf **drei unabhängigen Achsen** einordnen:

| Achse | JOLux-Predicate | Beispiel |
|---|---|---|
| **Sammlung** (CC/OC/FGA/Treaty) | Ableitbar aus der ELI-URI | `eli/cc/...` → SR, `eli/oc/...` → AS |
| **Normenhierarchie** (Dokumenttyp) | `jolux:typeDocument` + `skos:broader` | Bundesgesetz → Kategorie "BV, BG und BB" |
| **Sachgebiet** (Taxonomie) | `jolux:classifiedByTaxonomyEntry` + `skos:broader/narrower` | 730.0 → 730 → 73 → 7 |

---

## 2. Sammlungen (aus ELI-URI)

| URI-Muster | Sammlung | Label |
|---|---|---|
| `eli/cc/...` | Systematische Rechtssammlung (SR) | CC |
| `eli/oc/...` | Amtliche Sammlung (AS) | OC |
| `eli/fga/...` | Bundesblatt (BBl) | FGA |
| `eli/treaty/...` | Staatsverträge | Treaty |

Kein explizites SPARQL-Predicate nötig — die Sammlung ist direkt in der ELI-URI kodiert.

---

## 3. Normenhierarchie (resource-type Vocabulary)

### Top-Level-Kategorien

Dokumenttypen (`jolux:typeDocument`) verweisen via `skos:broader` auf übergeordnete Kategorien:

| Kategorie (broader) | URI-Suffix | Beispiel-Typen |
|---|---|---|
| **Bundesverfassung, Bundesgesetze und Bundesbeschlüsse** | `/resource-type/46` | Bundesgesetz, Fakultatives Referendum, Dringliches BG |
| **Verordnungen** | `/resource-type/47` | Verordnung des Bundesrates, Departementsverordnung, Amtsverordnung |
| **Andere Erlassformen** | `/resource-type/48` | Erlass selbständiger Betriebe, Kantonsverfassung, Gerichte |
| **Internationale Rechtstexte** | `/resource-type/49` | Bilateral, Multilateral |
| **Botschaften und Berichte** | `/resource-type/50` | — |
| **Diverse Texte (BBl, AS)** | `/resource-type/51` | — |
| **Entwürfe** | `/resource-type/52` | — |

### Häufigste Dokumenttypen (ConsolidationAbstract)

| Typ | Anzahl | URI-Suffix |
|---|---|---|
| Verordnung des Bundesrates | 27'961 | `/resource-type/29` |
| Departementsverordnung | 10'239 | `/resource-type/26` |
| Internationaler Rechtstext multilateral | 8'421 | `/resource-type/32` |
| Internationaler Rechtstext bilateral | 7'405 | `/resource-type/31` |
| Bundesgesetz | 7'084 | `/resource-type/21` |
| Amtsverordnung | 3'385 | `/resource-type/27` |
| Erlass selbständiger Betriebe und Anstalten | 1'379 | `/resource-type/1` |
| Bundesbeschluss (fak. Referendum, Andere) | 812 | `/resource-type/9` |
| Verordnung der Bundesversammlung | 448 | `/resource-type/28` |
| Verträge zwischen Bund und Kantonen | 426 | `/resource-type/15` |

### SPARQL-Abfrage

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?typeLabel ?typeCatLabel WHERE {
  <ELI_URI> jolux:typeDocument/skos:prefLabel ?typeLabel .
  FILTER(LANG(?typeLabel) = "de")
  <ELI_URI> jolux:typeDocument/skos:broader/skos:prefLabel ?typeCatLabel .
  FILTER(LANG(?typeCatLabel) = "de")
}
```

---

## 4. Sachgebiet-Taxonomie (legal-taxonomy Vocabulary)

### Aufbau

Die Taxonomie ist ein SKOS-Baum mit `skos:broader` / `skos:narrower` Beziehungen:

```
7   Öffentliche Werke - Energie - Verkehr
 └─ 73   Energie
     └─ 730   Energie im Allgemeinen
         └─ 730.0   Energiegesetz (EnG)          ← classifiedByTaxonomyEntry
             ├─ 730.01   Energieverordnung (EnV)    [Verordnung des BR]
             ├─ 730.02   Anforderungsverordnung     [Verordnung des BR]
             ├─ 730.03   Förderungsverordnung        [Verordnung des BR]
             └─ 730.05   Gebührenverordnung          [Verordnung des BR]
```

### Verfügbare Prädikate

| Predicate | Richtung | Beschreibung |
|---|---|---|
| `skos:broader` | ↑ direkter Elternteil | Genau ein Level nach oben |
| `skos:broaderTransitive` | ↑ alle Vorfahren | Alle Levels bis zur Wurzel |
| `skos:narrower` | ↓ direkte Kinder | Genau ein Level nach unten |
| `skos:notation` | — | SR-Nummer (z.B. "730.0") |
| `skos:prefLabel` | — | Titel inkl. Sprache (de/fr/it/rm) |

### Übergeordnet (Vorfahren) — Beispiel EnG

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?entry ?label ?notation WHERE {
  <TAXONOMY_ENTRY> skos:broaderTransitive ?entry .
  ?entry skos:prefLabel ?label . FILTER(LANG(?label) = "de")
  ?entry skos:notation ?notation .
}
```

Ergebnis für EnG (730.0):

| Notation | Label |
|---|---|
| 7 | Öffentliche Werke - Energie - Verkehr |
| 73 | Energie |
| 730 | Energie im Allgemeinen |

### Untergeordnet (Kinder) — Beispiel EnG

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
SELECT ?notation ?label ?ccUri ?typeLabel WHERE {
  <TAXONOMY_ENTRY> skos:narrower ?entry .
  ?entry skos:notation ?notation .
  OPTIONAL { ?entry skos:prefLabel ?label . FILTER(LANG(?label) = "de") }
  OPTIONAL {
    ?ccUri jolux:classifiedByTaxonomyEntry ?entry .
    FILTER(CONTAINS(STR(?ccUri), "/eli/cc/"))
    OPTIONAL { ?ccUri jolux:typeDocument/skos:prefLabel ?typeLabel . FILTER(LANG(?typeLabel) = "de") }
  }
} ORDER BY ?notation
```

Ergebnis für EnG:

| SR | Titel | Dokumenttyp |
|---|---|---|
| 730.01 | Energieverordnung (EnV) | Verordnung des Bundesrates |
| 730.02 | Anforderungsverordnung | Verordnung des Bundesrates |
| 730.03 | Förderungsverordnung | Verordnung des Bundesrates |
| 730.05 | Gebührenverordnung | Verordnung des Bundesrates |

### Geschwister — Beispiel EnG

Über den gemeinsamen Eltern-Eintrag (`skos:broader → skos:narrower`):

| SR | Titel | Dokumenttyp |
|---|---|---|
| 730.1 | BB über Ermächtigung des BR | Bundesbeschluss |
| 730.11 | BB über Förderung privater Investitionen | Dringliches BG |
| 730.111 | VO über Förderung privater Investitionen | Verordnung des BR |
| 730.111.3 | VO über Bemessung der Bundesbeiträge | Departementsverordnung |
| 730.6 | Abzüge bei der direkten Bundessteuer | — |
| 730.7 | Stärkung der Energiesicherheit | — |
| 730.8 | Bereitstellung von Daten nach EnG | — |

---

## 5. Erkenntnisse & Nicht-vorhandene Relationen

### `legalResourceLegalBasis` — nicht verfügbar

**Hypothese:** Verordnungen sollten via `jolux:legalResourceLegalBasis` auf ihr Stammgesetz verweisen.

**Ergebnis:** Die Abfrage liefert **keine Resultate** — weder für EnV → EnG noch für EnG → irgendwas. Dieses Predicate ist nicht (oder nicht konsistent) in den Fedlex-Daten befüllt.

**Workaround:** Die hierarchische Beziehung wird **über die Taxonomie abgebildet**: EnV (730.01) ist `skos:narrower` von EnG-Taxonomie-Eintrag (730.0). Das ist zuverlässig befüllt.

### Taxonomie-Eintrag als Brücke

Das Predicate `jolux:classifiedByTaxonomyEntry` verbindet CC-Gesetze mit dem SKOS-Taxonomie-Baum. Von dort können über `skos:narrower` die untergeordneten Erlasse und über `skos:broader` die übergeordneten Gebiete gefunden werden.

```
CC-Gesetz  ──classifiedByTaxonomyEntry──►  SKOS:Concept  ──broader──►  Eltern
                                                          ──narrower──► Kinder
```

### Vererbte Ordnung über SR-Nummern

Die `skos:notation` des Taxonomie-Eintrags entspricht der SR-Nummer. Die hierarchische Tiefe ist direkt in der Nummernstruktur kodiert:

```
7        → Hauptgruppe
73       → Gruppe
730      → Untergruppe
730.0    → Gesetz
730.01   → Verordnung (1. Stufe)
730.010.1 → Departementsverordnung (2. Stufe)
```

---

## 6. Integration im Beziehungsbaum

Die Funktion `_tree_context(eli_uri)` in `jolux_tools.py` nutzt diese Erkenntnisse:

```python
def _tree_context(eli_uri: str) -> dict:
    return {
        "collection": "cc",              # Aus ELI-URI abgeleitet
        "type_document": "Bundesgesetz", # jolux:typeDocument/skos:prefLabel
        "type_category": "BV, BG und BB", # jolux:typeDocument/skos:broader/skos:prefLabel
        "taxonomy_path": [               # skos:broaderTransitive
            {"notation": "7", "label": "Öff. Werke"},
            {"notation": "73", "label": "Energie"},
            {"notation": "730", "label": "Energie im Allg."},
        ],
        "child_laws": [...],             # skos:narrower + classifiedByTaxonomyEntry
        "sibling_laws": [...],           # skos:broader → skos:narrower (ohne self)
    }
```

### Verifizierte Testfälle

| Gesetz | Typ | Kategorie | Taxonomie-Pfad | Kinder | Geschwister |
|---|---|---|---|---|---|
| EnG (730.0) | Bundesgesetz | BV, BG und BB | 7 › 73 › 730 | 4 VOs | 7 |
| EnV (730.01) | VO des Bundesrates | Verordnungen | 7 › 73 › 730 › 730.0 | 9 Dept-VOs | 3 |
| BV (101) | BB (obl. Referendum) | BV, BG und BB | 1 › 10 | 0 | 1 |
| Int. Vertrag (0.631...) | Int. Rechtstext bilateral | Int. Rechtstexte | 0.6 › 0.63 › 0.631 › 0.631.2 | 0 | 30 |
