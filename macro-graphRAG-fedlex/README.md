# 🚀 ansV Fedlex – Lokaler Live-Betrieb

> **Hinweis für Reviewer:** Zur **Reproduktion der Thesis-Ergebnisse** ist dieses Script
> **nicht** erforderlich. Folge stattdessen der Anleitung im Root-[README.md](../README.md)
> (`make setup && make reproduce-all`). Diese Anleitung hier startet nur das interaktive
> Web-UI (Backend + Frontend) für Live-Queries an das Fedlex-System.

## Voraussetzungen

- Python 3.10+
- Node.js 18+
- Git
- `.env` mit gültigem `GOOGLE_API_KEY` im **Root-Verzeichnis** des Repos

## Virtual Environment

Dieses Projekt nutzt **ein einziges, zentrales Virtual Environment** im Repo-Root
(`.venv/`). Es wird von `make setup` angelegt und von allen Sub-Systemen
(macro-graphRAG, macro-vRAG, micro-graphRAG, micro-vRAG, evaluation) gemeinsam
verwendet. Bitte **kein** separates venv in diesem Unterordner erstellen.

## 1. Python-Backend starten

```bash
# Einmalig: zentrales venv und alle Dependencies im Repo-Root installieren
cd <repo-root>
make setup

# In dieses Verzeichnis wechseln und venv aktivieren
cd macro-graphRAG-fedlex
source ../.venv/bin/activate

# Backend starten (aus diesem Verzeichnis!)
uvicorn src.backend.main:app --reload --port 8000
```

Das Backend läuft jetzt auf **http://localhost:8000**.
API-Docs (Swagger UI): **http://localhost:8000/docs**

## 2. React-Frontend starten

In einem **zweiten Terminal**:

```bash
cd macro-graphRAG-fedlex/src/frontend

# Dependencies installieren (einmalig)
npm install

# Dev-Server starten
npm run dev
```

Das Frontend läuft jetzt auf **http://localhost:5173**.

## 3. Im Browser öffnen

| Was | URL |
|---|---|
| **Frontend (UI)** | http://localhost:5173 |
| **API Docs (Swagger)** | http://localhost:8000/docs |
| **Health Check** | http://localhost:8000/api/health |

## Alternativ: Ein-Klick-Start via `start.py`

```bash
cd macro-graphRAG-fedlex
source ../.venv/bin/activate
python start.py
```

Dieses Script installiert fehlende Abhängigkeiten, startet Backend und Frontend
und öffnet den Browser.

## Kurzanleitung UI

1. ELI-URI oben eingeben (z.B. `https://fedlex.data.admin.ch/eli/cc/2017/762`)
2. **Laden** klicken → Übersicht mit Metadaten + Strukturzusammenfassung
3. **JOLux**-Tab → SPARQL-Tools (Metadata, Impacts, Citations, Subdivisions, Explore)
4. **AKN**-Tab → XML-Tools (Dokumentenstruktur, Inline-Referenzen)
5. Terminal-Sidebar rechts loggt alle API-Calls mit

## Architektur

```
Browser (React)  →  FastAPI (:8000)  →  Fedlex SPARQL API / XML Filestore
                                         (kein State, kein Docker, keine DB)

Gemini Agents    →  Tools (Python)   →  Fedlex SPARQL API / XML Filestore
                    (Function Calling)
```

Keine Datenbank nötig. Alle Daten werden live von den offiziellen Fedlex-APIs abgerufen.

## 4. Gemini Test-Agents

Die Agents nutzen die Gemini Interactions API mit Function Calling um die Tools autonom zu testen.

**Voraussetzung:** `GOOGLE_API_KEY` in `.env` im Repo-Root setzen (Vorlage: `.env.example`).

```bash
# JOLux Agent (SPARQL-Tools: Metadaten, Impacts, Zitationen, Vernehmlassungen, ...)
python src/agents/test_jolux_agent.py                    # Default-Test
python src/agents/test_jolux_agent.py --all              # Alle 12 Tests
python src/agents/test_jolux_agent.py 'Freie Frage'      # Freie Eingabe

# AKN Agent (XML-Tools: Struktur, Artikeltext, Suche, Referenzen)
python src/agents/test_akn_agent.py                      # Default-Test
python src/agents/test_akn_agent.py --all                # Alle 8 Tests
python src/agents/test_akn_agent.py 'Freie Frage'        # Freie Eingabe
```
