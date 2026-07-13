# evaluation/analysis/

Analyse-Skripte, gegliedert nach den fünf Evaluationsdimensionen der Thesis.

## Struktur

```
analysis/
├── metrics.py                     # Zentrale Lade-/Pfad-Logik (Hub)
├── analyze.py                     # Komplett-Analyse (ruft metrics.py auf)
├── plots/                         # Visualisierungen
│
├── 01_retrieval_effectiveness/    # D1: Recall, Hit-Rate, MRR, nDCG
│   ├── recall_by_level.py
│   ├── recall_by_level_vrag.py
│   ├── vrag_ranking.py
│   ├── vrag_question_overview.py
│   └── chunk_rank_finder.py
│
├── 02_retrieval_robustness/       # D2: Formulierungsvarianz, DRM
│   ├── recall_by_formulation.py
│   └── drm.py
│
├── 03_cost_efficiency/            # D3: Token-Verbrauch, Latenz, Agent-Kosten
│   ├── token_latency.py
│   └── agent_cost_breakdown.py
│
├── 04_reproducibility/            # D4: Statistische Signifikanz
│   └── significance.py
│
└── 05_data_quality/               # D5: Fehler, Geltungsstatus, Cross-Law
    ├── error_analysis.py
    ├── graphrag_failures.py
    ├── geltungsstatus.py
    ├── norm_retrieval.py
    ├── cross_law_analysis.py
    ├── cross_law_source_variation.py
    └── eid_ambiguity_check.py
```

## Verwendung

Alle Skripte haben ein `--scope` Argument (`test` oder `runs`):

```bash
python evaluation/analysis/01_retrieval_effectiveness/recall_by_level.py --scope runs
python evaluation/analysis/02_retrieval_robustness/drm.py --scope test
```

Output landet jeweils in `evaluation/results/analysis/{scope}/`.
