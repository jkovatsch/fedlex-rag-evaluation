# Fedlex-RAG-Evaluation

Dieses Repository ist das technische Begleitartefakt der Masterarbeit. Es dient der Evaluation eines Multi-Agent-Graph-RAG-Systems für das gesetzesübergreifende Norm-Retrieval im Schweizer Bundesrecht. Das Artefakt ist online unter fedlex.ansv.ch erreichbar. Für eine lokale Laufumgebung siehe [`macro-graphRAG-fedlex/README.md`](macro-graphRAG-fedlex/README.md).

Das Artefakt wurde methodisch im Rahmen des **Design Science Research (DSR)** entwickelt und folgt dem **CRISP-DM-Prozess** sowie einem kontrollierten **$2 \times 2 \times 2$-faktoriellen Experimentdesign**.

## 🚀 Schnellstart (Reproduktion der Ergebnisse)

Um die in der Thesis dokumentierten Ergebnisse (4.920 Datenpunkte) ohne API-Kosten zu reproduzieren:

```bash
# 0. Repository klonen und ins Verzeichnis wechseln
git clone <repo-url> Fedlex-RAG-Evaluation
cd Fedlex-RAG-Evaluation

# 1. Umgebung einrichten (Python 3.10+ erforderlich)
make setup

# 2. Optionaler Sanity-Check (kein API-Key noetig)
make smoke

# 3. Komplette Auswertung & Plot-Generierung starten
make reproduce-all
```
*Die Ergebnisse (Metriken, statistische Analysen, Grafiken) werden unter `evaluation/results/analysis/` abgelegt.*

**Hinweis:** Für `make reproduce-all` ist **kein** `GOOGLE_API_KEY` nötig – alle Analysen
laufen gegen die bereits committete Datei `evaluation/results/runs/all_results.csv`.
Erst Live-Experimente (`make run-all`, `make test-run`, `make build-vectors`,
`make build-micro-db`, `make health-check`) benötigen einen API-Key in `.env`
(Vorlage: `.env.example`).

## 🧪 Das Experimentdesign ($2 \times 2 \times 2$)

Die Evaluation vergleicht acht Systemkonfigurationen, um kausale Rückschlüsse auf die Leistungsfähigkeit des DSR-Artefakts zu ziehen (vgl. Kapitel 3.1.1).

| Faktor | Stufen | Fokus der Untersuchung |
| :--- | :--- | :--- |
| **Architektur** | Graph-RAG vs. Vektor-RAG | Symbolische Navigation (Graph) vs. semantische Distanz (Vektor) |
| **Korpus-Scope** | Micro vs. Macro | Einzelgesetz (EnG) vs. Gesamter Bundesrechtsbestand (Cross-Law) |
| **LLM-Qualität** | Flash vs. Lite | Sensitivität gegenüber Reasoning-Fähigkeiten (`gemini-3-flash` vs. `lite`) |

## 📂 Repository-Struktur & CRISP-DM

Das Repository ist entlang der CRISP-DM-Phasen strukturiert, wie in Tabelle 3.1 der Arbeit beschrieben:

| Phase | Bereich im Repository | Inhalt / Funktion |
| :--- | :--- | :--- |
| **1. Business Understanding** | Masterarbeit, Kapitel 3 (Methodik) — verfügbar nach der Notenveröffentlichung (ab 06.08.2026) | Problemdefinition und Forschungsdesign. |
| **2. Data Understanding** | `data_understanding/` | Systematische Analyse von Jolux (RDF) und Akoma Ntoso (XML). |
| **3. Data Preparation** | `micro-vRAG-fedlex/1_chunk_and_index.py` | Indexierung, Chunking und XML-Transformationen für Baseline. |
| **4. Modeling** | `macro-graphRAG-fedlex/src/agents/` | Agenten-Architektur und **17 Kern-Werkzeuge** (DSR-Artefakt). |
| **5. Evaluation** | `evaluation/analysis/` | Metriken, Signifikanztests und Plot-Generierung. |

## 🛠️ Wichtigste Make-Targets

Das `Makefile` stellt den operativen Pfad für Reviewer bereit:

- `make setup`: Erstellt das Virtual Environment und installiert alle Abhängigkeiten.
- `make health-check`: Prüft die Konnektivität zur Gemini-API und die Integrität der Datenquellen.
- **`make reproduce-all`**: Führt den vollständigen Analyse-Pfad über die gespeicherten Experiment-Runs aus (**keine API-Kosten**).
- `make build-data`: Baut die komplette Daten-Pipeline von Grund auf (siehe unten).
- `make metrics`: Berechnet das Norm-Matching und die ordinale Norm-Distanz (Ground-Truth-Abgleich).
- `make plots`: Generiert alle Abbildungen für Kapitel 4 der Masterarbeit.

## 🗄️ Daten-Pipeline (Datenbank von Grund auf aufbauen)

Die Vektor-Datenbanken können vollständig aus öffentlichen Quellen reproduziert werden. Voraussetzungen:

- Python 3.10+, `make setup` ausgeführt
- `.env` mit `GOOGLE_API_KEY` (für Embedding-Schritte, erzeugt geringe API-Kosten)
- Internetzugang zum SPARQL-Endpoint `fedlex.data.admin.ch`

### Komplette Pipeline (empfohlen)

```bash
make build-data
```

Dieser Befehl führt die folgenden Schritte der Reihe nach aus:

### Einzelschritte

| Schritt | Make-Target | Beschreibung | Kosten |
| :---: | :--- | :--- | :--- |
| 0 | `make clone-jolux` | JOLux-Ontologie (RDF-Vokabular) von GitHub klonen | Keine |
| 1 | `make download-xml` | ~18.000 AKN-3.0 XML-Dokumente via SPARQL + HTTP herunterladen (~3.5 GB) | Keine |
| 2 | `make build-chunks` | XML-Korpus in Chunks zerlegen (`chunks.jsonl`) | Keine |
| 3 | `make build-vectors` | Chunks mit `gemini-embedding-001` vektorisieren → ChromaDB | Gemini API |
| 4 | `make build-micro-db` | EnG-XML (SR 730.0) herunterladen, chunken und indexieren | Gemini API |

**Hinweis**: Der Macro-GraphRAG-Ansatz benötigt keine vorab aufgebaute Datenbank — er navigiert live über den SPARQL-Endpoint und extrahiert Normen zur Laufzeit.

## 📖 Lesepfad für Reviewer

Für eine methodische Nachvollziehbarkeit wird folgender Lesepfad empfohlen:

1. **Methodisches Fundament**: Kapitel 3 der Masterarbeit (DSR & Faktoren) — verfügbar nach der Notenveröffentlichung (ab 06.08.2026).
2. **Daten-Analyse**: [`data_understanding/README.md`](data_understanding/README.md) (Grundlage für die Navigationsregeln).
3. **Artefakt-Logik**: `macro-graphRAG-fedlex/src/agents/tool_definitions.py` (ReAct-Implementierung der **17 Kern-Werkzeuge**, organisiert in 3 funktionale Klassen).
4. **Evaluations-Strategie**: `evaluation/analysis/metrics.py` (Logik des fehlertoleranten Norm-Matchings).
5. **Ergebnisse**: `evaluation/results/analysis/plots/` (Visualisierung der Performanz-Lücken).

## 📦 Nicht enthaltene Grossartefakte

Um das Repository unter den GitHub-Limits zu halten, sind folgende **regenerierbare**
Artefakte nicht enthalten (Aufbau via Make-Targets, siehe unten):

| Artefakt | Grösse | Regeneration |
| :--- | :--- | :--- |
| `macro-vRAG-fedlex/data/xml/` (AKN-Korpus, 18'000+ Dateien) | ~0.6 GB | `make download-xml` |
| `macro-vRAG-fedlex/data/chunks/chunks.jsonl` | ~0.4 GB | `make build-chunks` |
| `macro-vRAG-fedlex/data/vector_db/` (ChromaDB) | ~2.7 GB | `make build-vectors` (Gemini API) |
| `evaluation/results/analysis/**/f10_distances*.json` | 3 × 127 MB | Distanz-Analyse über die Vektor-DB (nur für Plot F10 nötig) |

Die Reproduktion der publizierten Ergebnisse (`make reproduce-all`) benötigt **keines**
dieser Artefakte — sie läuft vollständig gegen die committeten Runs
(`evaluation/results/runs/all_results.csv`), ohne API-Key.

## 🧭 Dokumentations-Landkarte

Jedes Sub-System dokumentiert sich in seinem eigenen `README.md`:

| Ordner | Inhalt |
| :--- | :--- |
| [`macro-graphRAG-fedlex/README.md`](macro-graphRAG-fedlex/README.md) | Haupt-Artefakt: Lokales Backend + Frontend starten, Gemini-Test-Agents |
| [`macro-graphRAG-fedlex/src/README.md`](macro-graphRAG-fedlex/src/README.md) | Code-Struktur des Backend- und Agenten-Stacks |
| [`data_understanding/README.md`](data_understanding/README.md) | CRISP-DM Phase 2: JOLux- und AKN-Analyse (Übersicht) |
| [`data_understanding/jolux/README.md`](data_understanding/jolux/README.md) | JOLux-RDF-Analyse (Metadaten, SPARQL) |
| [`data_understanding/xml_akn/README.md`](data_understanding/xml_akn/README.md) | Akoma-Ntoso-Strukturanalyse |
| [`evaluation/analysis/README.md`](evaluation/analysis/README.md) | Metriken, Signifikanztests und Plot-Generierung |
| [`evaluation/docs/README.md`](evaluation/docs/README.md) | Interne Evaluations-Dokumentation |

## ⚙️ Konfiguration

Zentrale Modell-Parameter werden in `config.py` gesteuert. Ein Modellwechsel für Live-Experimente erfolgt ausschließlich dort über die Variablen:
- `LLM_PRIMARY`: `gemini-3-flash-preview`
- `LLM_LITE`: `gemini-3.1-flash-lite-preview`

## 🐍 Virtual Environment (zentral)

Das Projekt verwendet **ein einziges Virtual Environment** im Repo-Root (`.venv/`).
`make setup` legt es an und installiert alle Dependencies aller Sub-Systeme
(macro-graphRAG, macro-vRAG, micro-graphRAG, micro-vRAG, evaluation) in dieses
gemeinsame Environment. Für manuelle Skript-Läufe:

```bash
source .venv/bin/activate
```

Bitte **keine** zusätzlichen venvs in Unterordnern anlegen – die Makefile- und
Start-Skripte setzen den zentralen Pfad voraus.

---
*Hinweis: Für alle Live-Experimente (`run-all`, `test-run`, `build-micro-db`) ist eine `.env` Datei mit einem gültigen `GOOGLE_API_KEY` im Root-Verzeichnis erforderlich. Das Hauptsystem (Graph-RAG) benötigt keine vorindexierte Datenbank, da es on-demand auf die Live-Schnittstellen von Fedlex zugreift.*
