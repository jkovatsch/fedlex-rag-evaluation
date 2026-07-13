# Phase 01: Data Overview — FINDINGS

> Script: `_analyze_akn.py`
> Datenbasis: `data/xml/{cc,oc,fga}/*.xml` — 15'807 Dateien, 323.5 MB

---

## F1: Datenbasis und Grundzahlen

| Kennzahl | CC | OC | FGA | Micro | Total |
|----------|----|----|-----|-------|-------|
| Dateien | 3'409 | 3'204 | 9'193 | 1 | **15'807** |
| Groesse (MB) | 116.2 | 79.2 | 127.8 | 0.2 | **323.5** |
| Elemente | 2'346'569 | 1'789'121 | 1'602'498 | 3'826 | **5'742'014** |
| Textzeichen | 59'585'940 | 26'667'297 | 72'365'701 | 117'498 | **158'736'436** |
| eIds | 299'447 | 134'659 | 162'393 | 779 | **597'278** |
| Parse-Fehler | 0 | 0 | 0 | 0 | **0** |

## F2: Einheitlicher Dokumenttyp

- **100%** aller Dateien: `<act name="publicLaw">` — kein anderer Dokumenttyp
- Kein `<doc>`, `<bill>`, `<amendment>`, `<judgment>` als Root-Dokumenttyp
- `<doc>` existiert 5'195x — aber **ausschliesslich** innerhalb `<component>`
- Namespace: `http://docs.oasis-open.org/legaldocml/ns/akn/3.0` (einheitlich)

## F3: Top-Level-Struktur

Jede Datei folgt dem Schema:
```
<akomaNtoso>
  <act name="publicLaw">
    <meta>             ← immer vorhanden
      <identification> ← FRBR Work/Expression/Manifestation
      <references>     ← TLCOrganization, TLCRole, TLCConcept
    <preface>          ← optional (CC: ~88%, OC: ~90%, FGA: ~49%)
    <preamble>         ← selten
    <body>             ← oder absent (34% NO_BODY)
    <components>       ← optional (5'195 Dateien mit Component-Docs)
```

## F4: Hierarchie-Elemente pro Sammlung

| Element | CC | OC | FGA | Total |
|---------|----|----|-----|-------|
| paragraph | 107'220 | 35'667 | 27'327 | 170'565 |
| article | 51'329 | 9'971 | 8'709 | 70'114 |
| level | 8'977 | 11'389 | 23'821 | 44'188 |
| section | 3'323 | 1'755 | 719 | 5'803 |
| container | 2'405 | 1'991 | 605 | 5'002 |
| chapter | 1'950 | 599 | 411 | 2'975 |
| subdivision | 527 | 65 | 67 | 659 |

- **CC**: `article` dominiert (74% FLAT_ARTICLES-Muster)
- **OC**: `level` dominiert (68.3% LEVEL_BASED-Muster)
- **FGA**: 50.7% haben keinen Body (Metadaten-Stubs), Rest nutzt `level`

## F5: Sprache

- **100% Deutsch** — `FRBRlanguage/@language="de"` in allen Dateien
- Monolinguales Dataset (keine FR/IT/RM-Versionen im Download)
- 63 Dateien enthalten FR/IT-Textpassagen im Body (bilinguale Vertraege), aber FRBRlanguage ist DE

> Konsolidierte Details: `06_complete_analysis/FINDINGS.md` → F1, F2
> Rulebook: X0, X1
