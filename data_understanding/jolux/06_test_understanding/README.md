# Phase 06: Test Understanding — Validierung aller Dokumenttypen

> Letzte umfassende Validierung des JOLux-Rulebooks gegen **alle 23 Dokumenttypen**
> im CC, OC und FGA. Bislang war nur mit wenigen Bundesgesetzen getestet worden.

## Scripts

| Script | Zweck |
|--------|-------|
| `_test_all_doctypes.py` | Stichproben-Queries ueber alle 23 CC-Dokumenttypen |
| `_test_fga_doctypes.py` | FGA-spezifische Dokumenttyp-Analyse (Botschaften, Berichte, etc.) |
| `_test_missing_types.py` | Pruefung fehlender/unerwarteter Typen im SPARQL-Endpoint |
| `_verify_final_gaps.py` | Abschluss-Verification: alle offenen Luecken im Rulebook schliessen |

## Ergebnisse

Siehe `FINDINGS.md` fuer die vollstaendigen Ergebnisse (F1–F8).

Kern-Erkenntnisse:
- **23 Dokumenttypen** im CC (nicht ~16 wie zuvor angenommen)
- Bundesgesetze (FederalAct) = nur 10.2% des CC
- OC hat **50+ Untertypen** via `jolux:typeDocument`
- FGA enthaelt 12 Dokumenttypen (Botschaften, Vernehmlassungen, Berichte, etc.)
- Alle Regeln J0–J18 gelten typuebergreifend — keine typspezifischen Ausnahmen gefunden
