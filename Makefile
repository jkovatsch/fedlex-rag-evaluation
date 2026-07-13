# ==============================================================================
# Fedlex-RAG-Evaluation - Reproduktions-Pipeline fuer die Masterarbeit
# ==============================================================================

# Farben fuer Konsolenausgaben
GREEN  := \033[0;32m
YELLOW := \033[0;33m
RED    := \033[0;31m
RESET  := \033[0m

# Lokales Virtual Environment
VENV := .venv
PYTHON := $(VENV)/bin/python
PIP := $(PYTHON) -m pip

# Erzwingt das Root-Verzeichnis im PYTHONPATH fuer Modul-Imports (config.py)
RUN_PY := PYTHONPATH="$(shell pwd)" $(PYTHON)

# Installationsquellen (pro Sub-System eigene requirements.txt)
REQUIREMENTS_FILES := \
	requirements.txt \
	macro-graphRAG-fedlex/requirements.txt \
	micro-graphRAG-fedlex/requirements.txt \
	macro-vRAG-fedlex/requirements.txt \
	micro-vRAG-fedlex/requirements.txt \
	macro-graphRAG-fedlex/fedlex-jolux/requirements.txt

# Gemeinsame Pakete fuer Evaluation und Analyse (Top-Level-Analyse-Stack)
SHARED_PACKAGES := pandas numpy scipy matplotlib seaborn rich python-dotenv pydantic ragas tqdm openpyxl chromadb google-genai

.PHONY: help setup check-python check-env check-data health-check smoke \
        download-xml build-chunks build-vectors build-micro-db build-data \
        clone-jolux \
        metrics analyze plots reproduce-all test-run run-all clean distclean

.DEFAULT_GOAL := help

help:
	@echo "$(GREEN)========================================================================$(RESET)"
	@echo "$(GREEN) Fedlex-RAG-Evaluation - Steuerung des DSR-Artefakts$(RESET)"
	@echo "$(GREEN)========================================================================$(RESET)"
	@echo " $(YELLOW)1. Setup & Diagnose:$(RESET)"
	@echo "   make setup           - VENV erstellen & alle Abhaengigkeiten installieren"
	@echo "   make smoke           - Schneller Sanity-Check ohne API-Key (Imports + Daten)"
	@echo "   make health-check    - API-Konnektivitaet und Datenverzeichnisse pruefen (API-Key noetig)"
	@echo ""
	@echo " $(YELLOW)2. Daten-Pipeline (Datenbank von Grund auf aufbauen):$(RESET)"
	@echo "   make build-data      - Komplette Pipeline: Download + Chunk + Embed (Empfohlen)"
	@echo "   make clone-jolux     - JOLux-Ontologie von GitHub klonen"
	@echo "   make download-xml    - XML-Korpora von Fedlex herunterladen (~18k Dateien)"
	@echo "   make build-chunks    - XML → Chunks (lokal, kostenfrei)"
	@echo "   make build-vectors   - Chunks → ChromaDB Vektordatenbank (Gemini API)"
	@echo "   make build-micro-db  - EnG-XML herunterladen & micro-vRAG indexieren (API)"
	@echo ""
	@echo " $(YELLOW)3. Reproduktion (Kostenfrei - nutzt gespeicherte Experiment-Runs):$(RESET)"
	@echo "   make reproduce-all   - Fuehrt Metriken, Analysen und Plots aus (Empfohlen)"
	@echo "   make metrics         - Norm-Matching & Ground-Truth Abgleich (all_results.csv)"
	@echo "   make analyze         - Statistische Auswertung (Signifikanz, Kosten, Fehler)"
	@echo "   make plots           - Alle Thesis-Abbildungen (Kapitel 4) generieren"
	@echo ""
	@echo " $(YELLOW)4. Live-Experimente (Achtung: Erzeugt API-Kosten & dauert lange):$(RESET)"
	@echo "   make test-run        - Smoke-Test fuer das Haupt-Artefakt (Macro-GraphRAG)"
	@echo "   make run-all         - Komplette Evaluation starten (4.920 Datenpunkte)"
	@echo ""
	@echo " $(YELLOW)5. Reinigung:$(RESET)"
	@echo "   make clean           - Python-Caches loeschen"
	@echo "   make distclean       - VENV und Caches loeschen (Vollstaendiger Reset)"
	@echo "$(GREEN)========================================================================$(RESET)"

# --- 1. SETUP & DIAGNOSE ---

check-python:
	@echo "$(YELLOW)--> Pruefe Python Version...$(RESET)"
	@python3 -c 'import sys; sys.exit(1) if sys.version_info < (3, 10) else sys.exit(0)' || \
		(echo "$(RED)FEHLER: Python 3.10 oder neuer erforderlich.$(RESET)"; exit 1)
	@echo "$(GREEN)✓ Python Version ist OK.$(RESET)"

$(VENV)/bin/activate: check-python
	@echo "$(YELLOW)--> Erstelle isolierte Python-Umgebung (.venv)...$(RESET)"
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip

setup: $(VENV)/bin/activate
	@echo "$(YELLOW)--> Installiere Abhaengigkeiten...$(RESET)"
	@for req in $(REQUIREMENTS_FILES); do \
		if [ -f $$req ]; then \
			echo "   -> $$req"; \
			$(PIP) install -r "$$req"; \
		fi; \
	done
	@echo "   -> Shared evaluation packages (ragas, chromadb, etc.)"
	$(PIP) install $(SHARED_PACKAGES)
	@echo "$(GREEN)✓ Installation erfolgreich abgeschlossen.$(RESET)"

check-env:
	@if [ ! -f .env ]; then \
		echo "$(RED)FEHLER: Keine .env Datei gefunden.$(RESET)"; \
		if [ -f .env.example ]; then \
			cp .env.example .env; \
			echo "$(YELLOW)--> .env aus .env.example erstellt. Bitte GOOGLE_API_KEY eintragen.$(RESET)"; \
		else \
			echo "GOOGLE_API_KEY=API_KEY_HIER_EINTRAGEN" > .env; \
			echo "$(YELLOW)--> Template .env erstellt. Bitte GOOGLE_API_KEY eintragen.$(RESET)"; \
		fi; \
		exit 1; \
	fi
	@if ! grep -qE '^GOOGLE_API_KEY=.+' .env || grep -qE '^GOOGLE_API_KEY=(API_KEY_HIER_EINTRAGEN)?$$' .env; then \
		echo "$(RED)FEHLER: GOOGLE_API_KEY ist in .env nicht gesetzt.$(RESET)"; \
		exit 1; \
	fi

check-data:
	@if [ ! -f evaluation/results/runs/all_results.csv ]; then \
		echo "$(RED)FEHLER: Gespeicherte Runs (all_results.csv) fehlen.$(RESET)"; \
		echo "Bitte stellen Sie die Daten bereit oder fuehren Sie ein Experiment aus."; \
		exit 1; \
	fi

smoke: setup check-data
	@echo "$(YELLOW)--> Smoke-Test: Pruefe Imports und Datenintegritaet...$(RESET)"
	@$(RUN_PY) -c "import pandas, numpy, scipy, matplotlib, chromadb, google.genai; print('  [OK] Kernpakete importierbar')"
	@$(RUN_PY) -c "import pandas as pd; df = pd.read_csv('evaluation/results/runs/all_results.csv'); print(f'  [OK] all_results.csv: {len(df)} Zeilen, {len(df.columns)} Spalten')"
	@echo "$(GREEN)\u2713 Smoke-Test erfolgreich. 'make reproduce-all' kann gestartet werden.$(RESET)"

health-check: setup check-env
	@echo "$(YELLOW)--> Starte System-Diagnose (Health-Check)...$(RESET)"
	$(RUN_PY) evaluation/experiment/health_check.py

# --- Daten-Pipeline (Datenbank von Grund auf aufbauen) ---

clone-jolux:
	@echo "$(YELLOW)--> Klone swiss/fedlex-jolux Ontologie...$(RESET)"
	@if [ ! -d data_understanding/jolux/fedlex-jolux/.git ]; then \
		git clone https://github.com/swiss/fedlex-jolux.git data_understanding/jolux/fedlex-jolux; \
	else \
		echo "$(GREEN)✓ data_understanding/jolux/fedlex-jolux existiert bereits.$(RESET)"; \
	fi
	@if [ ! -d macro-graphRAG-fedlex/fedlex-jolux/.git ]; then \
		git clone https://github.com/swiss/fedlex-jolux.git macro-graphRAG-fedlex/fedlex-jolux; \
	else \
		echo "$(GREEN)✓ macro-graphRAG-fedlex/fedlex-jolux existiert bereits.$(RESET)"; \
	fi

download-xml: setup
	@echo "$(YELLOW)--> Lade XML-Korpora von Fedlex herunter (~18.000 Dateien, ~3.5 GB)...$(RESET)"
	@echo "   Quelle: SPARQL-Endpoint fedlex.data.admin.ch (kostenfrei)"
	$(RUN_PY) macro-vRAG-fedlex/0_download_xml.py

build-chunks: setup
	@echo "$(YELLOW)--> Erzeuge Chunks aus XML-Korpus (lokal, keine API-Kosten)...$(RESET)"
	@if [ ! -d macro-vRAG-fedlex/data/xml/cc ]; then \
		echo "$(RED)FEHLER: XML-Korpus fehlt. Zuerst 'make download-xml' ausfuehren.$(RESET)"; \
		exit 1; \
	fi
	$(RUN_PY) macro-vRAG-fedlex/data/chunks/chunk_strategie/1_chunk.py

build-vectors: setup check-env
	@echo "$(YELLOW)--> Erzeuge Vektor-Datenbank (Gemini Embedding API - erzeugt Kosten)...$(RESET)"
	@if [ ! -f macro-vRAG-fedlex/data/chunks/chunks.jsonl ]; then \
		echo "$(RED)FEHLER: chunks.jsonl fehlt. Zuerst 'make build-chunks' ausfuehren.$(RESET)"; \
		exit 1; \
	fi
	$(RUN_PY) macro-vRAG-fedlex/data/chunks/chunk_strategie/2_embed.py

build-micro-db: setup check-env
	@echo "$(YELLOW)--> Lade EnG-XML und baue micro-vRAG ChromaDB auf (API-Kosten)...$(RESET)"
	$(RUN_PY) micro-vRAG-fedlex/_update_xml.py
	$(RUN_PY) micro-vRAG-fedlex/1_chunk_and_index.py

build-data: clone-jolux download-xml build-chunks build-vectors build-micro-db
	@echo "$(GREEN)========================================================================$(RESET)"
	@echo "$(GREEN)✓ Komplette Daten-Pipeline abgeschlossen.$(RESET)"
	@echo "$(GREEN)  Macro-vRAG:  macro-vRAG-fedlex/data/vector_db/$(RESET)"
	@echo "$(GREEN)  Micro-vRAG:  micro-vRAG-fedlex/data/chroma_db/$(RESET)"
	@echo "$(GREEN)========================================================================$(RESET)"

# --- 2. REPRODUKTION (ANALYSE OHNE API-KOSTEN) ---

metrics: setup check-data
	@echo "$(YELLOW)--> Phase 5 (Evaluation): Ground-Truth-Abgleich...$(RESET)"
	$(RUN_PY) evaluation/analysis/metrics.py

analyze: metrics
	@echo "$(YELLOW)--> Berechne statistische Analysen...$(RESET)"
	$(RUN_PY) evaluation/analysis/analyze.py
	$(RUN_PY) evaluation/analysis/01_retrieval_effectiveness/recall_by_level.py
	$(RUN_PY) evaluation/analysis/02_retrieval_robustness/recall_by_formulation.py
	$(RUN_PY) evaluation/analysis/03_cost_efficiency/token_latency.py
	$(RUN_PY) evaluation/analysis/04_reproducibility/significance.py
	$(RUN_PY) evaluation/analysis/05_data_quality/error_analysis.py

plots: analyze
	@echo "$(YELLOW)--> Generiere Abbildungen fuer die Thesis...$(RESET)"
	$(RUN_PY) evaluation/analysis/plots/plots.py

reproduce-all: plots
	@echo "$(GREEN)========================================================================$(RESET)"
	@echo "$(GREEN)✓ Reproduktionspfad erfolgreich abgeschlossen.$(RESET)"
	@echo "$(GREEN)  Ergebnisse liegen unter: evaluation/results/analysis/$(RESET)"
	@echo "$(GREEN)========================================================================$(RESET)"

# --- 3. LIVE-EXPERIMENTE (MIT API-KOSTEN) ---

test-run: setup check-env
	@echo "$(YELLOW)--> Starte Smoke-Tests fuer das Haupt-Artefakt (Macro-GraphRAG)...$(RESET)"
	$(RUN_PY) evaluation/experiment/macro_graphRAG/test_run_cross_law.py
	$(RUN_PY) evaluation/experiment/macro_graphRAG/test_run_enG.py

run-all: setup check-env
	@echo "$(RED)--> WARNUNG: Starte komplette Evaluationspipeline (Dauer ~2 Tage).$(RESET)"
	@printf "Moechten Sie wirklich fortfahren? (y/N) "; read ans; \
	if [ "$$ans" = "y" ] || [ "$$ans" = "Y" ]; then \
		$(RUN_PY) evaluation/experiment/run.py; \
	else \
		echo "Abbruch."; \
	fi

# --- 4. CLEANUP ---

clean:
	@echo "$(YELLOW)--> Raeume Python-Cache auf...$(RESET)"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

distclean: clean
	@echo "$(YELLOW)--> Entferne Virtual Environment...$(RESET)"
	rm -rf $(VENV)
