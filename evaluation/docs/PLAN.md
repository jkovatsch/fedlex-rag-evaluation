# Evaluationsplan – Schritt für Schritt

> Stand: 2026-04-08

---

## Status-Übersicht

| Baustein | Status | Notiz |
|---|---|---|
| Zentrale Config | ✅ | Modellwechsel via 1 Zeile in `config.py` |
| Health Check | ✅ | `evaluation/health_check/health_check.py` |
| Test-Datensatz | ✅ | `evaluation/question/test/` (1 EnG + 1 Cross-Law) |
| DS 1 (EnG) | ✅ | 120 Fragen (30 × 4 Level A/B/C/D) |
| DS 2 (Cross-Law) | ✅ | 3 Fragen (D3, D1, D2) |
| Experiment-Runner | ❌ | Noch kein einheitliches Skript |
| Metriken-Rechner | ❌ | Noch kein einheitliches Skript |

---

## Phase 0 — Fundament (1×)

Ziel: Sicherstellen, dass alle Systeme funktionieren, bevor wir API-Budget verbrennen.

### Schritt 0.1 — Health Check ausführen
```
python evaluation/health_check/health_check.py
```
- [ ] Check 1 (Environment): ✓
- [ ] Check 2 (Daten): ✓
- [ ] Check 3 (Modelle): API erreichbar
- [ ] Check 4 (Smoke-Test): alle 4 Systeme antworten

### Schritt 0.2 — Smoke-Test mit Test-Datensatz
Jedes System einmal mit den 2 Test-Fragen laufen lassen.
Erwartet:
- `TEST-EnG-01`: Alle 4 Systeme finden Art. 1 EnG
- `TEST-CL-01`: Micro-Systeme finden nur EnG Art. 17, Macro-Systeme finden beide Normen

**Gate:** → Weiter nur wenn Health Check 0 Fehler zeigt.

---

## Phase 1 — Experiment-Runner bauen

Ziel: Ein Skript das alle Experimente einheitlich ausführt und strukturierte Ergebnisse liefert.

### Schritt 1.1 — `evaluation/run_experiment.py` erstellen

```
python evaluation/run_experiment.py \
  --system micro-vRAG \
  --dataset test \
  --model flash \
  --run-id smoke_001
```

Input:
- `--system`: micro-vRAG | micro-graphRAG | macro-vRAG | macro-graphRAG
- `--dataset`: test | enG | cross_law
- `--model`: flash | lite (→ setzt LLM_MODEL in config)
- `--run-id`: Bezeichner für den Durchlauf
- `--questions`: optional, spezifische Frage-Datei

Output pro Frage (JSON gemäss README «Erhobene Rohdaten»):
```
evaluation/results/{run_id}/{system}/{question_id}.json
```

Muss leisten:
- Fragen laden (je nach Dataset)
- System aufrufen (query_rag / retrieve / pipeline.run)
- Rohdaten normalisieren (unterschiedliche Return-Formate → einheitliches Schema)
- Match gegen Ground Truth (hit, norm_distance, recall, precision)
- Timing + Token-Verbrauch erfassen
- Fehler abfangen (error = true, nicht crashen)

### Schritt 1.2 — Normalisierungslayer

Die 4 Systeme liefern unterschiedliche Formate:

| System | Quellen-Feld | SR-Feld | eId-Feld |
|---|---|---|---|
| micro-vRAG | `quellen[].eid` | (kein SR — nur EnG) | `eid` |
| macro-vRAG | `quellen[].sr_number` | `sr_number` | (kein eid!) |
| micro-graphRAG | `eid` | (kein SR — nur EnG) | `eid` |
| macro-graphRAG | `verified_sources[].eid` | via `eli` | `eid` |

→ Braucht Mapping-Funktionen pro System → einheitliches `{sr, eid, eli}`.

### Schritt 1.3 — Validierung: Runner auf Test-Datensatz

```
python evaluation/run_experiment.py --system micro-vRAG --dataset test --run-id validate_001
python evaluation/run_experiment.py --system macro-vRAG --dataset test --run-id validate_001
# ... alle 4 Systeme
```

Prüfen: JSON-Output korrekt, Ground-Truth-Matching funktioniert.

**Gate:** → Weiter nur wenn Runner für alle 4 Systeme × Test-Datensatz saubere JSONs liefert.

---

## Phase 2 — Metriken-Rechner bauen

Ziel: Aus den Roh-Ergebnissen automatisch alle Metriken berechnen.

### Schritt 2.1 — `evaluation/calc_metrics.py` erstellen

```
python evaluation/calc_metrics.py --run-id validate_001
```

Input: Alle `evaluation/results/{run_id}/` JSON-Dateien
Output: `evaluation/results/{run_id}/metrics_summary.json`

Berechnet (gemäss README Dimensionen 1–3):
- **D1:** Hit@1, Candidate Match, Norm Distance (Verteilung), nDCG@K, Context Recall, Context Precision (law + art), MRR, Hit@K-Kurve, DRM, Geltungsstatus-Rate
- **D2:** Δ Hit Rate (Level A vs. C)
- **D3:** TTC, Latenz, Tool-Calls, Loops, Error Rate

D4 (Reproduzierbarkeit) und D5 (Signifikanz) kommen erst mit mehreren Runs.

### Schritt 2.2 — Validierung: Metriken auf Test-Ergebnisse

Manuelle Plausibilitätsprüfung:
- TEST-EnG-01 mit micro-vRAG: Hit@1 sollte 1.0 sein
- TEST-CL-01 mit micro-vRAG: Context Recall sollte 0.5 sein (findet nur EnG, nicht StromVG)

**Gate:** → Weiter nur wenn Metriken plausibel sind.

---

## Phase 3 — EXP 1: Micro × DS1

> «Wie gut sind die Systeme bei isolierten, optimalen Bedingungen?»

| Parameter | Wert |
|---|---|
| Systeme | micro-vRAG, micro-graphRAG |
| Datensatz | DS 1 (120 Fragen: 30 × Level A/B/C/D) |
| Modell | Gemini 3 Flash (Baseline) |
| Runs | 1× initial, dann 5× für Varianz |
| Queries | 2 × 120 = **240** (1 Run) |

### Schritt 3.1 — Erster Durchlauf (1 Run)
```
python evaluation/run_experiment.py --system micro-vRAG    --dataset enG --model flash --run-id exp1_flash_r1
python evaluation/run_experiment.py --system micro-graphRAG --dataset enG --model flash --run-id exp1_flash_r1
python evaluation/calc_metrics.py --run-id exp1_flash_r1
```

### Schritt 3.2 — Ergebnis-Review
- Sind die Metriken plausibel?
- Gibt es Crashes (error_rate > 0)?
- Hit@1 für Level A sollte hoch sein (>0.8)

### Schritt 3.3 — Reproduzierbarkeit (4 weitere Runs)
```
for r in 2 3 4 5; do
  python evaluation/run_experiment.py --system micro-vRAG    --dataset enG --model flash --run-id exp1_flash_r${r}
  python evaluation/run_experiment.py --system micro-graphRAG --dataset enG --model flash --run-id exp1_flash_r${r}
done
```

### Schritt 3.4 — Varianz-Berechnung (D4)
```
python evaluation/calc_metrics.py --aggregate exp1_flash_r1 exp1_flash_r2 exp1_flash_r3 exp1_flash_r4 exp1_flash_r5
```

**Gate:** → Weiter wenn error_rate < 10% und Ergebnisse plausibel.

---

## Phase 4 — EXP 2: Macro × DS1

> «Was passiert, wenn 7000 andere Gesetze das Retrieval ablenken?»

| Parameter | Wert |
|---|---|
| Systeme | macro-vRAG, macro-graphRAG |
| Datensatz | DS 1 (120 Fragen) |
| Modell | Gemini 3 Flash |
| Queries | 2 × 120 = **240** (1 Run) |
| Geschätzte Dauer | macro-graphRAG ≈ 60s/Frage → ~2h für 120 Fragen |

### Schritt 4.1 — Erster Durchlauf
### Schritt 4.2 — Ergebnis-Review (Fokus: DRM — wie viel landet in falschen Gesetzen?)
### Schritt 4.3 — 4 weitere Runs
### Schritt 4.4 — Varianz + Vergleich EXP 1 vs. EXP 2

**Zentrale Frage:** Wie stark fällt Hit@1 von Micro → Macro? Ist der DRM-Effekt messbar?

---

## Phase 5 — EXP 3: Macro × DS2 (Cross-Law)

> «Können die Systeme Multi-Hop-Querverweise verknüpfen?»

| Parameter | Wert |
|---|---|
| Systeme | macro-vRAG, macro-graphRAG |
| Datensatz | DS 2 (aktuell: **3 Fragen**) |
| Modell | Gemini 3 Flash |
| Queries | 2 × 3 = **6** (1 Run) |

### Schritt 5.1 — Durchlauf
### Schritt 5.2 — Review (Fokus: Context Recall — wie viele Normen pro Kette gefunden?)

---

## Phase 6 — EXP 4: Micro × DS2 (Negativkontrolle)

> «Bestätigung: Ein Single-Law-System scheitert an Cross-Law-Fragen.»

| Parameter | Wert |
|---|---|
| Systeme | micro-vRAG, micro-graphRAG |
| Datensatz | DS 2 (3 Fragen) |
| Modell | Gemini 3 Flash |
| Queries | 2 × 3 = **6** |

### Schritt 6.1 — Durchlauf
### Schritt 6.2 — Bestätigung: Context Recall ≤ 0.5 (nur EnG-Normen gefunden)

---

## Phase 7 — Modellvergleich (Flash Lite)

> «Lohnt sich das günstigere Modell?»

EXP 1–4 wiederholen mit `--model lite`:
```
# config.py: LLM_MODEL = LLM_LITE
```

| EXP | Queries | Priorität |
|---|---|---|
| EXP 1 lite | 240 | Hoch (vRAG: kein Effekt erwartet, graphRAG: Effekt erwartet) |
| EXP 2 lite | 240 | Mittel |
| EXP 3 lite | 6 | Niedrig (wenig Daten) |
| EXP 4 lite | 6 | Niedrig (Negativkontrolle) |

---

## Phase 8 — Auswertung & Vergleich

### Schritt 8.1 — Paarweise Signifikanztests (D5)
- micro-vRAG vs. micro-graphRAG (EXP 1)
- macro-vRAG vs. macro-graphRAG (EXP 2)
- Micro vs. Macro (EXP 1 vs. EXP 2)
- Flash vs. Lite (je EXP)

### Schritt 8.2 — Zusammenfassende Tabelle

### Schritt 8.3 — RechtGPT-Vergleich (nur DS2, qualitativ)

---

## Query-Budget Gesamtübersicht

| Phase | Queries (1 Run) | × 5 Runs | Total |
|---|---|---|---|
| Phase 0 (Smoke) | 8 | 1 | 8 |
| Phase 3 (EXP 1) | 240 | 5 | 1'200 |
| Phase 4 (EXP 2) | 240 | 5 | 1'200 |
| Phase 5 (EXP 3) | 6 | 5 | 30 |
| Phase 6 (EXP 4) | 6 | 5 | 30 |
| Phase 7 (Lite) | 492 | 1–5 | 492–2'460 |
| **Total** | | | **2'960–4'928** |

graphRAG-Queries sind ≈100× teurer als vRAG (Token-Verbrauch + Latenz).
→ Budget-Priorisierung: vRAG zuerst, graphRAG danach.

---

## Nächste Aktion

**→ Phase 0, Schritt 0.1: Health Check ausführen.**
