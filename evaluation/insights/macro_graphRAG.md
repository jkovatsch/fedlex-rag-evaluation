# macro-graphRAG – Erkenntnisse

## eid-only Matching liefert bei Lite mehr Treffer als exakt (sr+eid)

**Quelle**: [eid_ambiguity_check.py](../analysis/data_quality/error_analyse/eid_ambiguity_check.py)

Lite liefert Sources häufig ohne SR-Nummer (leerer String). Dadurch scheitert exaktes Matching (sr+eid), obwohl die eid korrekt ist.

| Matching-Stufe | Flash | Lite |
|---|---|---|
| exakt (sr+eid) | 31/42 = 74% | 17/45 = 38% |
| eid-only | 31/42 = 74% | 21/45 = 47% |

Bei Lite findet eid-only **+4 Treffer** mehr als exakt. Bei Flash gibt es keinen Unterschied.

**Achtung**: eid-only ist bei Cross-Law-Fragen nicht eindeutig – 10/34 eids kommen in mehreren Gesetzen vor (z.B. `art_17` in 730.0 und 730.01). SR-only Matching (62%) ist bei Lite sogar besser als eid-only (47%).
