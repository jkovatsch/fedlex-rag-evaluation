# Retrieval-Evaluationsmetriken – Fedlex RAG

> **Scope: Nur Retrieval.** Dieses Dokument misst ausschliesslich, ob das System die richtigen Gesetzesartikel *findet* — nicht, ob es sie korrekt zusammenfasst. Generation wird nicht evaluiert.

## Scope: Nur Retrieval (das «R» in RAG)

Diese Evaluation misst ausschliesslich die **Retrieval-Komponente** der RAG-Systeme – also die Fähigkeit, die korrekten Gesetzesartikel zu finden. Die Qualität der generierten Antwort (Generation, das «G» in RAG) wird **nicht** bewertet.

**Begründung:** Die Generation hängt primär vom eingesetzten LLM ab und ist bei identischem Modell (Gemini) zwischen den Systemen vergleichbar. Der entscheidende Unterschied zwischen Vektor-RAG und Graph-RAG liegt im Retrieval-Mechanismus: *Findet das System die richtige Norm?* Nur wenn die richtige Rechtsgrundlage gefunden wird, kann eine korrekte Antwort generiert werden. Retrieval ist somit die notwendige Vorbedingung und der limitierende Faktor.

**Was wir nicht messen:**
- Keine Antwortqualität (kein BLEU, ROUGE, BERTScore)
- Keine Faithfulness (halluziniert die Antwort über den Kontext hinaus?)
- Keine Answer Correctness (stimmt die juristische Schlussfolgerung?)

**Was wir messen:**
- Wurden die richtigen Gesetze/Artikel gefunden? (Dimension 1)
- Wie robust ist das Retrieval bei Sprachvarianz? (Dimension 2)
- Was kostet das Retrieval an Tokens, Zeit und Aufwand? (Dimension 3)

---

## Dimension 1: Retrieval-Effektivität

Die harte Trefferquote – findet das System die Ground-Truth-Normen?

### Hit@1 (vRAG) / Found Rate (graphRAG)

Die Metrik misst dasselbe binäre Ereignis — *wurde die erwartete Norm gefunden?* — aber der Name unterscheidet sich nach System-Architektur:

- **Hit@1** (vRAG): Ist die Ground-Truth-Norm unter den Top-K gerankten Ergebnissen? Bei vRAG existiert eine nach Embedding-Distanz sortierte Rangliste, daher ist Hit@K mit variablem K sinnvoll (→ siehe `vrag_ranking.py` für Hit@K-Kurven, MRR, nDCG@K).
- **Found Rate** (graphRAG): Ist die Ground-Truth-Norm irgendwo im Agenten-Output enthalten? GraphRAG liefert eine **ungeordnete Menge** von Sources zurück — es gibt kein Ranking, daher sind Hit@K, MRR und nDCG@K nicht anwendbar.

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Ist der exakt erwartete Artikel (`expected_eid` im korrekten `expected_sr`) unter den zurückgegebenen Quellen? (1 = Ja, 0 = Nein) |
| **Wann wichtig** | Datensatz 1 (Single-Hop, Level A–D) — 1 erwartete Norm pro Frage |
| **Berechnung** | `hit = 1 if (sr, eid) in retrieved_sources else 0` |
| **Aggregation** | `Rate = Σ hit / N` über alle Fragen |
| **Quelle** | Standard in IR-Benchmarks wie BEIR (Thakur et al., 2021) |

> **Hinweis:** Im CSV bleibt die Spalte `hit` für beide System-Typen identisch. Die Unterscheidung Hit@1 vs. Found Rate ist rein konzeptuell und betrifft die Interpretation, nicht die Berechnung.

### Candidate Match (Retrieval vs. Ranking)

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Wurde die erwartete Norm *irgendwo* in der Kandidatenliste gefunden — nicht nur als Primärquelle? |
| **Wann wichtig** | Alle Experimente — zeigt ob das Problem im *Finden* oder im *Priorisieren* liegt |
| **Berechnung** | `candidate_hit = 1 if (sr, eid) in all_candidates else 0` |
| **Aggregation** | `Candidate Match Rate = Σ candidate_hit / N` |
| **Verhältnis zu Hit@1** | Hit@1 ⊆ Candidate Match. Die Differenz `candidate_match - hit` zeigt Fälle, in denen das System die Norm findet aber nicht als Top-Ergebnis priorisiert. Bei graphRAG ist `candidate_match ≡ hit` (kein Ranking). |

### Norm Distance (Fehlergraduierung)

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | *Wie weit* lag das System daneben? Graduiert Fehler von «richtiger Artikel, falscher Absatz» bis «komplett falsches Rechtsgebiet» (Graded Relevance) |
| **Wann wichtig** | Alle Experimente — macht Hit = 0 differenzierbar |
| **Wertebereich** | 0–4 (ordinale Skala) |
| **Aggregation** | Verteilung pro Level (kein Mittelwert — Ordinalskala) |

| Stufe | Label | Relevanz-Score | Beispiel |
|---|---|---|---|
| 0 | Exakter Treffer | 4 | `art_19` gefunden, `art_19` erwartet |
| 1 | Gleicher Artikel, anderer Absatz | 3 | `art_19/para_2` statt `art_19/para_1` |
| 2 | Gleiches Kapitel / gleiche Sektion | 2 | `art_20` statt `art_19` (beide in Kap. 4) |
| 3 | Gleiches Gesetz, andere Sektion | 1 | `art_45` (Kap. 7) statt `art_19` (Kap. 4) |
| 4 | Anderes Rechtsgebiet | 0 | Landwirtschaftsgesetz statt Energiegesetz |

**Warum sinnvoll:** Hit@1 ist binär — ein System, das konsistent den Nachbar-Artikel findet (Stufe 2), ist qualitativ besser als eines, das in fremden Gesetzen landet (Stufe 4). Norm Distance macht diesen Unterschied sichtbar.

### nDCG@K (Normalized Discounted Cumulative Gain)

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Wie gut ist das Ranking unter Berücksichtigung abgestufter Relevanz? Belohnt ein System fair, das den Nachbar-Artikel auf Rang 1 rankt (Hit@1 = 0, aber nDCG > 0) |
| **Wann wichtig** | Vektor-RAG (Micro + Macro) — ergänzt Hit@K um Relevanz-Gewichtung |
| **Berechnung** | Relevanz-Scores aus Norm Distance (siehe oben). $\text{DCG@K} = \sum_{i=1}^{K} \frac{rel_i}{\log_2(i+1)}$, normalisiert durch ideales Ranking |
| **Wertebereich** | 0.0 – 1.0 (1.0 = perfektes Ranking) |
| **Aggregation** | Mittelwert über alle Fragen, pro Sprachlevel |
| **Quelle** | Standard für Graded Relevance in IR (Järvelin & Kekäläinen, 2002) |

### Context Recall (Subsumtions-Vollständigkeit)

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Wie viel Prozent der benötigten Gesetze wurden gefunden? |
| **Wann wichtig** | Datensatz 2 (Cross-Law / Multi-Hop, Level D) |
| **Berechnung** | `recall = |expected_norms ∩ retrieved_norms| / |expected_norms|` |
| **Beispiel** | Level D verlangt EnG, OR und StromVG. Gefunden: EnG und StromVG → Recall = 0.66 |
| **Aggregation** | Mittelwert über alle Cross-Law-Fragen |
| **Quelle** | Spezifisch für Multi-Hop-Szenarien (Tang et al., 2024) |

### Context Precision

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Welcher Anteil der zurückgegebenen Quellen ist tatsächlich relevant? Erfasst das «Rauschen» — irrelevante Kandidaten, die das System zusätzlich zur Ground Truth liefert |
| **Wann wichtig** | Alle Experimente, insbesondere Graph-RAG (gibt oft mehr Quellen zurück als Vektor-RAG) |
| **Berechnung** | `precision = |retrieved ∩ expected| / |retrieved|` |
| **Beispiel** | System liefert 8 Quellen, davon 3 korrekt → Precision = 0.375 |
| **Aggregation** | Mittelwert über alle Fragen |

Context Precision wird auf **zwei Granularitätsebenen** gemessen:

| Ebene | Match-Kriterium | Was es zeigt |
|---|---|---|
| **Law-Level** (SR-Match) | `retrieved_sr == expected_sr` | Wurde das richtige *Gesetz* gefunden? |
| **Article-Level** (eid-Match) | `(retrieved_sr, retrieved_eid) == (expected_sr, expected_eid)` | Wurde der richtige *Artikel* im richtigen Gesetz gefunden? |

**Warum zwei Ebenen?** Ein System kann das richtige Gesetz finden (Law-Level Hit), aber den falschen Artikel zitieren (Article-Level Miss). Diese Unterscheidung zeigt, ob das Problem im Gesetz-Retrieval oder in der Artikel-Navigation liegt.

### Geltungsstatus-Rate

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Welcher Anteil der zitierten Quellen ist aktuell in Kraft? Ein aufgehobener Artikel als Antwort ist juristisch wertlos — schlimmer als gar kein Treffer |
| **Wann wichtig** | Alle Experimente — insbesondere Macro (Fedlex enthält historische Fassungen) |
| **Berechnung** | `in_force_rate = |sources mit in_force == "in Kraft"| / |retrieved_sources|` |
| **Aggregation** | Mittelwert über alle Fragen |
| **Erkenntnis** | Graph-RAG kann via JOLux-Metadaten den Geltungsstatus prüfen; Vektor-RAG hat keinen Zugriff darauf und zitiert potenziell aufgehobene Normen |

### MRR (Mean Reciprocal Rank)

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Auf welcher Position steht die erste relevante Norm im Ranking? Bestraft Systeme, bei denen die Norm weit unten steht |
| **Wann wichtig** | Vektor-RAG (Micro + Macro) — Standardmetrik für Dense Retrieval |
| **Berechnung** | `RR = 1 / rank_of_expected` pro Frage, `MRR = Σ RR / N` |
| **Beispiel** | Norm auf Rang 1 → RR = 1.0; Rang 3 → RR = 0.33; Rang 50 → RR = 0.02 |
| **Wertebereich** | 0.0 – 1.0 (höher = besser) |
| **Verhältnis zu Hit@1** | Hit@1 = binär (gefunden/nicht gefunden), MRR = gewichtet (wie schnell gefunden). MRR ≥ Hit@1 ist immer wahr |
| **Quelle** | Standard in IR-Benchmarks (Voorhees, 1999) |

### Hit@K-Kurve (vRAG-Retrieval-Tiefe)

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Ab welchem Rank K taucht die erwartete Norm in der Vektorsuche auf? |
| **Wann wichtig** | Vektor-RAG (Micro + Macro) — zeigt, ob die Norm im Embedding-Raum überhaupt erreichbar ist |
| **Berechnung** | `hit_at_k = 1 if rank_of_expected <= K else 0` für K ∈ {1, 5, 10, 50, 100} |
| **Aggregation** | `Hit@K = Σ hit_at_k / N` — ergibt kumulative Kurve |
| **Zusätzlich erhoben** | `rank` (exakte Position), `cosine_similarity` (Ähnlichkeit zum Ziel-Chunk) |

**Warum sinnvoll:** Hit@1 allein zeigt nicht, ob die Norm *knapp* verfehlt (Rank 2) oder *hoffnungslos* weit weg ist (Rank 500+). Die Kurve zeigt das Retrieval-Potenzial: Steigt Hit@K schnell auf 100%, ist das Top-K-Problem lösbar durch besseres Reranking. Bleibt sie flach, ist das Embedding-Modell für diese Domäne ungeeignet.

### Document-Level Retrieval Mismatch (DRM)

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Ruft das System ein Dokument aus dem völlig falschen Gesetz ab? (z.B. Landwirtschaftsgesetz statt Energiegesetz) |
| **Wann wichtig** | Skalierungsvergleich Micro vs. Macro |
| **Berechnung** | `drm = |retrieved_sr - expected_sr| / |retrieved_sources|` (Anteil Fehlzugriffe) |
| **Erkenntnis** | Zeigt, dass Vektorsuchen im Macro-Bereich durch irrelevantes Rauschen abgelenkt werden, der Graph-Agent dank JOLux-Navigation aber nicht |
| **Quelle** | Spezifisch für juristisches RAG (Reuter et al., 2025) |

---

## Dimension 2: Retrieval-Robustheit bei Sprachvarianz

Der Stresstest – findet das System die gleichen Normen, wenn die Frage umgangssprachlich statt juristisch formuliert ist?

### Semantic Gap Degradation (Δ Hit Rate)

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Den prozentualen Leistungsabfall von Sprachlevel A (exakte Fachbegriffe) zu Level C (umgangssprachlich) |
| **Berechnung** | `Δ = (Hit@1_A - Hit@1_C) / Hit@1_A × 100%` |
| **Erkenntnis** | Vektorsuchen scheitern an Laiensprache (Lexical Bias, Thakur et al., 2021), während der Agenten-Planner die umgangssprachliche Frage durch Reasoning korrekt übersetzt und das System stabil bleibt |
| **Datengrundlage** | Gleiche 30 Fragen in 4 Sprachlevels (Q1–Q4) |

#### Sprachlevel-Definition

| Level | Bezeichnung | Beispiel |
|---|---|---|
| A | Formal-juristisch | «Einspeisevergütungssystem gemäss Art. 19 EnG» |
| B | Neutral-sachlich | «Vergütung für eingespeisten Strom nach Energiegesetz» |
| C | Umgangssprachlich | «Geld für Solarstrom vom Dach» |
| D | Tippfehler / Slang | «Vergüttung solastrom enrgiegesez» |

---

## Dimension 3: Retrieval-Kosten & Effizienz

Der Preis der Präzision – was kostet das *Finden* der richtigen Norm?

### Total Token Consumption (TTC)

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Wie viele LLM-Tokens wurden für die reine Suche verbrannt? |
| **Berechnung** | `total_tokens` aus Pipeline-Output, aufgeschlüsselt nach `usage_by_agent` |
| **Vergleich** | Vektor-RAG ≈ 0 (nur Embeddings); Graph-RAG = Zehntausende (XML-Texte + Agenten-Kommunikation) |
| **Aufschlüsselung** | `input_tokens`, `output_tokens`, pro Agent (Planner, Norm-Finder, Rule-Extractor, Context-Agent, Scope-Agent, Synthesizer, Evaluator) |

### End-to-End Latency

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Die Dauer in Sekunden von Frageeingang bis Antwortausgabe |
| **Berechnung** | `total_duration_s` aus Pipeline-Output |
| **Vergleich** | Vektor-RAG = Millisekunden; Graph-RAG = 30–120 Sekunden |

**Aggregationsregel für Dimension 3:** TTC (Tokens) und Latenz werden ausschliesslich über **erfolgreiche** (nicht-gecrashte) Runs aggregiert. Ein API-Timeout nach 2 Sekunden mit 0 Tokens darf den Durchschnitt nicht künstlich nach unten ziehen — sonst erscheint ein instabiles System «billiger und schneller». Die Pipeline-Fehlerrate (unten) erfasst die Stabilität separat.

### Agentic Effort (Tool-Calls & Critique-Loops)

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Wie oft musste der Agent JOLux/AKN-Tools aufrufen? Wie oft hat der Evaluator-Agent einen Re-Loop erzwungen (`passed=false`)? |
| **Berechnung** | `total_tool_calls`, `loops` (Critique-Runden), `tool_log` mit Details pro Aufruf |
| **Erkenntnis** | Macht die «harte kognitive Arbeit» sichtbar, die das System leistet, um Fehler bei schwierigen Fragen (Level C & D) zu vermeiden |

### Pipeline-Fehlerrate (Stabilität)

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Wie oft crasht die Pipeline oder liefert kein Ergebnis? (Timeout, API-Fehler, leere Antwort) |
| **Wann wichtig** | Alle Experimente — insbesondere Level D (Tippfehler) und Cross-Law (komplexe Navigations-Ketten) |
| **Berechnung** | `error_rate = |errors| / N` |
| **Aggregation** | Pro Sprachlevel und pro System |
| **Erkenntnis** | Ein System mit Hit@1 = 0.90 aber error_rate = 0.20 ist real nur 0.72 zuverlässig. Fehlerhafte Runs werden als Hit = 0 gewertet, nicht ausgeschlossen |

---

## Dimension 4: Retrieval-Reproduzierbarkeit

Wie stabil sind die Retrieval-Ergebnisse über mehrere Durchläufe?

LLMs sind nicht-deterministisch (temperature > 0, Sampling). Auch bei `temperature=0` können API-seitige Variationen auftreten. Ohne Varianz-Messung sind alle Metriken nur Momentaufnahmen.

### Run-Varianz

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Wie stark schwanken die Ergebnisse zwischen identischen Durchläufen? |
| **Protokoll** | n = 5 Runs pro Experiment (bereits vorhanden: `stress_run_1..5`) |
| **Berechnung** | Standardabweichung σ und Konfidenzintervall (95%) über Runs |
| **Aggregation** | Pro Metrik: `Hit@1 = μ ± σ`, z.B. `0.80 ± 0.05` |

#### Frage-Level Flip Rate

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Wie oft ändert sich das Ergebnis einer *einzelnen Frage* zwischen Runs? (Hit → Miss oder umgekehrt) |
| **Berechnung** | `flip_rate_q = |runs_with_different_result| / n_runs` pro Frage |
| **Erkenntnis** | Identifiziert «fragile» Fragen, bei denen das System an der Kippe steht — vs. stabile Treffer/Fehler |

#### Berichtsformat

Alle Metriken werden berichtet als:
```
Metrik = μ ± σ  (n = 5 Runs)
```

---

## Dimension 5: Statistische Signifikanz der Retrieval-Unterschiede

Wann ist ein Retrieval-Unterschied zwischen Systemen *echt* und nicht nur Zufall?

### Gepaarter t-Test

| Eigenschaft | Wert |
|---|---|
| **Was er testet** | Ob der Leistungsunterschied zwischen zwei Systemen auf denselben Fragen statistisch signifikant ist |
| **Methode** | `scipy.stats.ttest_rel` (gepaart, weil beide Systeme exakt dieselben 30 Fragen beantworten) |
| **Signifikanzniveau** | α = 0.05 |
| **Mehrfachvergleiche** | Bonferroni-Korrektur bei Vergleichen über 4 Sprachlevel: α_korrigiert = 0.05 / 4 = 0.0125 |
| **Anwendung** | Paarweiser Vergleich der Systeme pro Experiment (z.B. micro-vRAG vs. micro-graphRAG auf DS 1 Level A) |

### Effektstärke (Cohen’s d)

| Eigenschaft | Wert |
|---|---|
| **Was es misst** | Wie *gross* ist der Unterschied in der Praxis? Ein p-Wert sagt nur *dass* ein Unterschied besteht, nicht *wie relevant* er ist |
| **Berechnung** | $d = \frac{\bar{x}_1 - \bar{x}_2}{s_{\text{pooled}}}$ |
| **Interpretation** | d < 0.2 = vernachlässigbar, 0.2–0.5 = klein, 0.5–0.8 = mittel, > 0.8 = gross |
| **Erkenntnis** | Verhindert «statistisch signifikant aber praktisch irrelevant»-Aussagen |

### Berichtsformat für Systemvergleiche

```
Vergleich: System A vs. System B
  Hit@1:  0.83 vs. 0.67  (Δ = 0.16, p = 0.003, d = 0.72 [mittel])
  Recall: 0.71 vs. 0.45  (Δ = 0.26, p < 0.001, d = 1.14 [gross])
```

Ein Unterschied wird nur als «System A ist besser als System B» reportiert, wenn sowohl p < α (signifikant) als auch d ≥ 0.2 (praktisch relevant).

---

## Experiment-Matrix

Die Experimente variieren entlang **drei Achsen**: Skalierung (Micro/Macro), Datensatz (DS 1/DS 2) und **Modell** (Gemini 3 Flash / Flash Lite).

### Achse 1: Skalierung × Datensatz

| Experiment | Setup (Skalierung) | Datensatz | Fokus-Metriken | Wissenschaftliche Erkenntnis |
|---|---|---|---|---|
| **EXP 1** | Micro (nur EnG) | DS 1 (Lvl A/B/C/D) | Hit@1, Tokens, Latenz, Δ Hit Rate | Wie gut sind die Systeme bei isolierten, optimalen Bedingungen? |
| **EXP 2** | Macro (Ganz Fedlex) | DS 1 (Lvl A/B/C/D) | DRM (Fehlerrate), Hit@1 | Was passiert, wenn 7000 andere Gesetze das Vektor-RAG ablenken? |
| **EXP 3** | Macro (Ganz Fedlex) | DS 2 (Cross-Law D) | Context Recall, Context Precision, Tool-Calls | Können die Systeme juristische Querverweise (Multi-Hop) verknüpfen? |
| **EXP 4** | Micro (nur EnG) | DS 2 (Cross-Law D) | Context Recall = 0?, Error Rate | **Negativkontrolle**: Cross-Law-Fragen erfordern per Definition mehrere Gesetze — ein Micro-System (nur EnG) *muss* scheitern. Quantifiziert die Obergrenze eines Single-Law-Systems und den Mehrwert der Macro-Skalierung |

### Achse 2: Modellvergleich

Jedes Experiment (EXP 1–4) wird mit **zwei LLM-Varianten** durchgeführt:

| Modell | Rolle | Kosten | Erwartung |
|---|---|---|---|
| **Gemini 3 Flash** | Baseline | Höher | Volles Reasoning, bessere Tool-Steuerung |
| **Gemini 3 Flash Lite** | Vergleich | Niedriger | Schwächeres Reasoning — reicht es für die Agenten-Pipeline? |

**Warum dieser Vergleich wichtig ist:**

| System-Typ | Erwarteter Modell-Effekt |
|---|---|
| **Vektor-RAG** | Gering — Retrieval ist identisch (gleiche Embeddings), nur Antwortformulierung ändert sich. Messbar über Δ Hit Rate |
| **Graph-RAG** | Hoch — das LLM steuert Tool-Auswahl, Navigation und Critique. Ein schwächeres Modell könnte: (1) mehr Loops brauchen, (2) falsche Tools wählen, (3) inkorrekt navigieren. Messbar über Hit@1, Tool-Calls, Loops, TTC |

**Ergibt die Kosten-Qualitäts-Frage:** Wenn Hit@1 nur 5% sinkt aber TTC 50% fällt — lohnt sich Flash Lite für den Produktionseinsatz?

#### Vollständige Experiment-Kombinationen

| | Gemini 3 Flash | Gemini 3 Flash Lite |
|---|---|---|
| EXP 1 (Micro / DS 1) | Baseline | Vergleich |
| EXP 2 (Macro / DS 1) | Baseline | Vergleich |
| EXP 3 (Macro / DS 2) | Baseline | Vergleich |
| EXP 4 (Micro / DS 2) | Baseline | Vergleich |

**Wichtig:** Das Embedding-Modell (`gemini-embedding-001`) bleibt konstant. Nur das Reasoning-/Generations-LLM wird variiert, um den Effekt sauber zu isolieren.

### Systemübersicht

| System | Typ | Skalierung | Beschreibung |
|---|---|---|---|
| micro-vRAG | Vektor-RAG | Micro (EnG) | ChromaDB + Embedding-Suche, Top-K Chunks |
| micro-graphRAG | Graph-RAG (1 Agent) | Micro (EnG) | AKN Navigation (lokale XML) |
| macro-vRAG | Vektor-RAG | Macro (Fedlex) | ChromaDB + Embedding-Suche, Top-K Chunks |
| macro-graphRAG | Graph-RAG (7 Agenten) | Macro (Fedlex) | Pipeline mit Critique-Loop, JOLux + AKN |

### Modelle

| Modell | Kennung | Typ | Verwendung |
|---|---|---|---|
| Gemini 3 Flash | `gemini-3-flash-preview` | Reasoning-LLM | Agenten-Steuerung, Antwort-Generation |
| Gemini 3.1 Flash Lite | `gemini-3.1-flash-lite-preview` | Leichtgewicht-LLM | Gleiche Rolle, geringere Kosten |
| Gemini Embedding | `gemini-embedding-001` | Embedding | Vektorisierung (konstant, nicht variiert) |

### Datensätze

| Datensatz | Dateien | Fragen | Level | Zweck |
|---|---|---|---|---|
| **DS 1** (enG) | `evaluation/question/enG/questions_{1..4}.json` | 30 × 4 Sprachlevel | A, B, C, D | Single-Hop Retrieval + Robustheit |
| **DS 2** (Cross-Law) | `evaluation/question/cross_law/questions.json` | 3 Fragen (Stufe 2–6) | D | Multi-Hop Cross-Law |

---

## Erhobene Rohdaten pro Frage

Jede Frage-Antwort-Kombination liefert folgende Rohdaten:

```
Retrieval:
  - retrieved_sources: [{sr, eid, eli, in_force}]
  - verified_sources:  [{sr, eid, eli, in_force}]  (nur Graph-RAG)

Matching gegen Ground Truth:
  - hit:              bool    (eid + sr stimmen überein)
  - candidate_match:  bool    (eid + sr irgendwo in Kandidatenliste)
  - norm_distance:    int     (0–4: Fehlergraduierung, 0=exakt, 4=falsches Rechtsgebiet)
  - norm_distance_label: str  ("exakter Treffer" / "anderer Absatz" / ... / "anderes Rechtsgebiet")
  - matched_norms:    [{law, sr, eid}]  (Cross-Law: welche expected_norms gefunden)
  - recall:           float   (Cross-Law: Anteil gefundener Normen)
  - precision_law:    float   (Anteil retrieved mit korrektem SR)
  - precision_art:    float   (Anteil retrieved mit korrektem SR + eid)
  - extra_sources:    int     (Anzahl zurückgegebener Quellen ohne Match)

vRAG-Retrieval-Tiefe:
  - rank:             int     (Position des Ziel-Chunks im Ranking, 1-basiert)
  - cosine_similarity: float  (Ähnlichkeit zum Ziel-Chunk)
  - hit_at_k:         {1: bool, 5: bool, 10: bool, 50: bool, 100: bool}
  - top_5:            [{rank, sr, eid, similarity}]

Ökonomie:
  - total_tokens:     int
  - input_tokens:     int
  - output_tokens:    int
  - usage_by_agent:   {agent_name: {input, output, total}}
  - total_duration_s: float
  - total_tool_calls: int
  - loops:            int     (Critique-Runden)
  - tool_log:         [{tool, arguments, cached, result_chars, duration_s}]

Geltungsstatus:
  - in_force:         str     (pro Quelle: "in Kraft" / "aufgehoben" / "")
  - in_force_rate:    float   (Anteil Quellen mit "in Kraft")

Stabilität:
  - error:            bool    (Pipeline-Crash / Timeout / leere Antwort)
  - error_message:    str     (Fehlerbeschreibung, falls error=true)
```
