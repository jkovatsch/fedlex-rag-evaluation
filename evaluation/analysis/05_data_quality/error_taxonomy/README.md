# Error Taxonomy — systematische Fehleranalyse

CRISP-DM-Phase: *Evaluation → Error Analysis*. Ein Skript = eine Erkenntnis.

## Pipeline

| # | Skript | Frage | Output |
|---|---|---|---|
| 00 | `00_inventory.py` | Wie viele Frage-Runs pro System × Modell? Welche Felder sind belegt? Schema konsistent? | Konsole |
| 00b | `00b_questions_inventory.py` | Welche Fragen existieren in welchem Katalog? Mit Ground Truth. | Konsole |
| 00o | `00o_error_flag_semantik.py` | Ist `error=1` konsequent als „kein Messwert / synthetische Defaults" implementiert? AST-Lesung von `run.py` + CSV + JSON-Stichprobe. | Konsole, exit 1 bei Verletzung |
| 00p | `00p_error_taxonomy_latenz.py` | Sind alle 218 abgebrochenen Runs Latenz-Abbrüche? Regex-Klassifikation auf Konzept-Tokens (TIMEOUT / nicht geantwortet / DEADLINE_EXCEEDED). | Konsole, exit 1 bei Verletzung |
| 00q | `00q_error_run_variance.py` | Sind die ABC-Timeouts bei Macro-Graph-RAG komplexitätsgetrieben oder mit pipeline-exogener (Server-)Variabilität vereinbar? Drei Tests: (T1) Flash-D-Rate < max(A,B,C); (T2) Run-zu-Run-Spannweite ≥ 15 pp auf Flash Level A; (T3) Permutationstest auf Bursting (kein p < 0,10). | Konsole, exit 1 bei Verletzung |
| 01 | `01_perfect_runs.py` | Welche Runs sind perfekt (`error == 0`, schemakonform, Recall = 1)? Was haben sie gemeinsam? | `perfect_runs.csv` |
| 02 | `02_error_codes.py` | Klassifikation jedes Runs in genau einen Code (E1–E5 / OK). | `run_codes.csv` |
| 03 | `03_code_distribution.py` | Verteilung der Codes pro System × Modell × Level. | `code_distribution.csv` |
| 04 | `04_impact_on_metrics.py` | Wie verändern sich Recall/Precision/Stabilität, wenn man jeweils einen Code ausschliesst? | `metric_impact.csv` |

## Code-Schema (final festzulegen nach 00 + 01)

| Code | Definition |
|---|---|
| **OK** | `error == 0` ∧ `sources` schemakonform (alle haben `sr` und `eid`) |
| **E1** Pipeline-Timeout | `error == 1` ∧ `error_message` matcht `TIMEOUT nach …s` |
| **E2** Agent-Timeout | `error == 1` ∧ `error_message` matcht `… hat nach 120s nicht geantwortet` |
| **E3** Provider/API | `error == 1` ∧ Rest (5xx, RESOURCE_EXHAUSTED, RetryError, …) |
| **E4** Empty Success | `error == 0` ∧ `sources == []` |
| **E5** Schema Violation | `error == 0` ∧ mind. eine Source ohne `sr` oder mit duplikaten/divergenten EIDs |

Schritt 02 fixiert das Schema verbindlich. Bis dahin nur lesen.
