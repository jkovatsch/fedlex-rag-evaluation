# 📖 ansV Tool Rulebook: Stateless API-Architektur (JOLux | AKN)

**Status:** Ground Truth Blueprint  
**Ziel:** Zwei stateless Tool-Sets für Fedlex-Daten: **JOLux-Tools** (SPARQL → Metadaten, Historie, FRBR) und **AKN-Tools** (XML → Dokumentenstruktur, Volltext). Keine Datenbank, keine permanente Speicherung. Alle Daten werden on-demand von den offiziellen Fedlex-APIs abgerufen.

## 1. Architektur-Prinzipien

> **⚠️ Wichtige Abgrenzung:** JOLUX (SPARQL) enthält **keine Gesetzestexte** — keine Artikel, Absätze, Aufzählungen oder Wortlaute. JOLUX bildet ausschliesslich **Metadaten** ab (Titel, SR-Nummern, Inkrafttreten, Impacts, Zitationen, FRBR-Hierarchie). Für den vollständigen **inhaltlichen** Zugang zu Gesetzesartikeln (Paragraphen, Absätze, Aufzählungen) sind zwingend die **AKN-XML-Dateien** erforderlich.
>
> **⚠️ Unvollständigkeit der JOLUX-Subdivisions:** JOLUX enthält **nicht alle Artikel** eines Gesetzes als Metadaten. Es sind nur diejenigen Artikel als Subdivisions erfasst, die mindestens einmal durch einen **Impact (Änderungserlass)** betroffen waren. Artikel, die seit der Originalfassung nie geändert wurden, existieren in JOLUX nicht. Die **vollständige Artikelliste** eines Gesetzes ist ausschliesslich über die **AKN-XML-Datei** verfügbar (via `get_document_structure()` oder `get_readable_document()`).

1. **Stateless & On-Demand:**
    *   Keine Neo4j-Instanzen, kein Docker, kein persistenter State.
    *   **JOLux-Tools** rufen die Fedlex SPARQL-API (`https://fedlex.data.admin.ch/sparqlendpoint`) on-demand ab → **nur Metadaten**, kein Gesetzestext.
    *   **AKN-Tools** laden XML-Dateien on-demand von den Fedlex Filestore-URLs und parsen sie in-memory → **Gesetzesinhalt** (Volltext, Struktur, Artikel, Absätze).
2. **URI is King (Der gemeinsame Schlüssel):**
    *   Beide Tool-Sets verwenden die offizielle **ELI-URI** als gemeinsamen Schlüssel.
    *   Für Subdivisions wird dieselbe **eId-Normalisierung** verwendet (z.B. `art_14_a` → `art_14a`).
    *   Agenten können über die URI cross-tool Abfragen koordinieren.
3. **Agenten-Architektur:**
    *   **JOLux-Agenten:** Nutzen SPARQL-Tools (Wer hat wann was geändert? Welche Zitationen existieren? Welche SR-Nummer?)
    *   **AKN-Agenten:** Nutzen XML-Tools (Was steht im Text? Wie ist das Dokument strukturiert? Welche Inline-Refs gibt es?)
    *   Beide Gruppen kommunizieren über URIs als gemeinsame Sprache.

---

## 2. Das URI-Alignment (Der Klebstoff zwischen den Tools)

Beide Tool-Sets verwenden dieselbe Normalisierung, damit URIs 1:1 matchen.

**Die Regel für Textbausteine (Subdivisions):**

*   **XML Roh-Daten:**
    *   Basis-Gesetz (ELI): `https://fedlex.data.admin.ch/eli/cc/2017/762`
    *   XML-Tag: `<article eId="art_14_a">`
*   **Normalisierung (Pflicht):**
    *   Unterstriche vor isolierten Buchstaben (Suffixen) werden entfernt (Regex: `_([a-z])($|/)` $\rightarrow$ `\1\2`).
    *   Ergebnis: `art_14_a` $\rightarrow$ `art_14a`
*   **Resultierende URI:**
    *   `https://fedlex.data.admin.ch/eli/cc/2017/762/art_14a`

*(Effekt: Wenn ein JOLux-Agent einen Impact auf `.../art_14a` findet, kann er die URI an den AKN-Agent weitergeben, der sofort den Text dieses Artikels abruft.)*

---

## 3. JOLux-Tools (SPARQL-basiert)

Alle Daten live von `https://fedlex.data.admin.ch/sparqlendpoint`. Kein State.

### 3.1 Verfügbare Tools

| Tool | Input | Output | Beschreibung |
| :--- | :--- | :--- | :--- |
| `search_law(query, limit)` | Suchbegriff | `[{eli, title, sr_number}]` | Gesetz suchen (Name, Abkürzung, SR-Nr.) |
| `get_law_metadata(eli)` | ELI-URI | `{eli, sr_number, title, basic_act, xml_url}` | SR-Nummer, Titel, BasicAct, XML-Download-URL |
| `get_impacts(eli)` | ELI-URI | `[{impact, type, date, from_law, to_sub}]` | Alle Änderungs-Impacts (Historie) |
| `get_article_history(uri)` | Artikel-URI | `[{impact, type, date, source_law}]` | Komplette Änderungshistorie eines Artikels |
| `get_citations(eli)` | ELI-URI | `[{citation, from_sub, to_sub, description}]` | Formelle Zitationen |
| `get_subdivisions(eli)` | ELI-URI | `[{uri, type}]` | Alle bekannten Subdivisions (transitiv) |
| `explore_triples(uri)` | Beliebige URI | `{outgoing: [...], incoming: [...]}` | Generischer Triple-Explorer |
| `get_relations_tree(eli)` | ELI-URI | `{basic_act, modifiers, citations, drafts, ...}` | Beziehungsbaum (Grundakt, Modifier, Zitationen) |
| `get_consultations(eli)` | ELI-URI | `[{consultation, status, start_date, institution}]` | Vernehmlassungen (Phasen, Stellungnahmen) |
| `get_drafts(eli)` | ELI-URI | `[{draft, draft_id, parliament_draft_id, process_type}]` | Parlamentarische Entwürfe (Geschäftsnummern) |
| `get_oc_details(eli)` | ELI-URI | `{act, publication_date, sequence_in_year, completeness}` | Amtliche Sammlung (AS/OC) Details |
| `get_treaty_info(eli)` | ELI-URI | `{process, treaty_doc, sig_date, type, countries}` | Staatsvertrags-Informationen |

### 3.2 JOLux-Datenmodell (FRBR)

Das JOLux-Ontologie folgt dem FRBR-Modell:

*   **Work** → Abstrakter Überbegriff eines Gesetzes (ELI-URI). Hat SR-Nummer, Kurztitel.
*   **Expression** → Sprachspezifische Version (Work-URI + `/de`). Hat vollständigen Titel.
*   **Manifestation** → Physische Datei (Expression-URI + `/xml`). Hat `download_url`.
*   **LegalResourceImpact** → Änderungs-Ereignis. Verknüpft Quellgesetz → Ziel-Subdivision.
*   **Citation** → Formelle Zitation zwischen Subdivisions.
*   **LegalResourceSubdivision** → Referenz auf einen Textbaustein (Artikel, Absatz etc.).

---

## 4. AKN-Tools (XML-basiert)

Alle Daten on-demand von Fedlex-Filestore-URLs geladen und in-memory geparst. Kein State.

### 4.1 Verfügbare Tools

| Tool | Input | Output | Beschreibung |
| :--- | :--- | :--- | :--- |
| `get_document_structure(eli, xml_url)` | ELI + XML-URL | `{nodes: [...], total_nodes}` | Kompletter Dokumentenbaum |
| `get_article_text(eli, xml_url, eid)` | ELI + XML-URL + eId | `{eid, norm_eid, uri, tag, text, children}` | Text eines bestimmten Elements |
| `get_all_references(eli, xml_url)` | ELI + XML-URL | `[{source_eid, href, text}]` | Alle Inline-Referenzen extrahieren |
| `search_text(eli, xml_url, query)` | ELI + XML-URL + Suchbegriff | `[{eid, uri, tag, snippet}]` | Volltextsuche im Gesetzestext |
| `get_readable_document(eli, xml_url)` | ELI + XML-URL | `{title, structure: [...]}` | Lesbarer, hierarchisch strukturierter Volltext |

### 4.2 AKN-Verarbeitungskonzepte

*   **Hollowing:** XML-Elemente mit Kindern werden "ausgehöhlt" – Kinder werden durch `<!-- CHILD: {eId} -->` Platzhalter ersetzt. So erhält jedes Element nur seinen eigenen Lauftext.
*   **eId-Normalisierung:** Identisch zur JOLux-Normalisierung (siehe §2). Ermöglicht URI-Matching.
*   **Namespace-Handling:** Akoma Ntoso verwendet `http://docs.oasis-open.org/legaldocml/ns/akn/3.0` als Default-Namespace.

---

## 5. REST-API Endpoints

Dünne FastAPI-Schicht über den Tools. Kein State, kein Caching.

| Endpoint | Methode | Parameter | Tool |
| :--- | :--- | :--- | :--- |
| `/api/jolux/metadata` | GET | `eli` | `get_law_metadata` |
| `/api/jolux/impacts` | GET | `eli` | `get_impacts` |
| `/api/jolux/article-history` | GET | `uri` | `get_article_history` |
| `/api/jolux/citations` | GET | `eli` | `get_citations` |
| `/api/jolux/subdivisions` | GET | `eli` | `get_subdivisions` |
| `/api/jolux/explore` | GET | `uri` | `explore_triples` |
| `/api/akn/structure` | GET | `eli`, `xml_url` | `get_document_structure` |
| `/api/akn/article` | GET | `eli`, `xml_url`, `eid` | `get_article_text` |
| `/api/akn/references` | GET | `eli`, `xml_url` | `get_all_references` |
| `/api/akn/search` | GET | `eli`, `xml_url`, `q` | `search_text` |
| `/api/law/overview` | GET | `eli` | Kombiniert Metadata + Struktur |
| `/api/health` | GET | — | SPARQL-Erreichbarkeit prüfen |

---

## 6. Cross-Tool Kommunikation (Agenten-Protokoll)

Die Brücke zwischen den Tools ist die **URI**. Beispiel-Workflows:

**AKN → JOLux:**
1. **AKN-Agent** findet einen `<ref href="...eli/oc/2022/729...">` im XML
2. **AKN-Agent** gibt diese URI an den **JOLux-Agent** weiter
3. **JOLux-Agent** ruft `get_law_metadata(eli)` auf → SR-Nummer, Titel
4. **JOLux-Agent** gibt die Metadaten zurück

**JOLux → AKN:**
1. **JOLux-Agent** findet via `get_impacts(eli)` einen Impact der auf `.../art_14a` zielt
2. **JOLux-Agent** gibt diese URI an den **AKN-Agent** weiter
3. **AKN-Agent** ruft `get_article_text(eli, xml_url, "art_14a")` auf → Volltext

**Kombinierter Einstieg:**
1. Agent ruft `/api/law/overview?eli=...` auf → Metadaten + Strukturübersicht in einem Call
2. Von dort gezielt in die Detail-Tools verzweigen

---

## 7. Gemini Test-Agents (Interactions API)

Zwei autonome KI-Agents, die über die **Gemini Interactions API** mit Function Calling die Tools testen. Jeder Agent bekommt die Tool-Definitionen als Functions und kann sie autonom aufrufen.

### 7.1 Technischer Stack

| Komponente | Wert |
| :--- | :--- |
| SDK | `google-genai` (Python, >= 1.55.0) |
| API | Interactions API (`client.interactions.create()`) |
| Model | `gemini-3-flash-preview` |
| State | Server-side via `previous_interaction_id` |
| API Key | `.env` → `GOOGLE_API_KEY` (via `python-dotenv`) |

### 7.2 JOLux Agent

**Datei:** `src/agents/test_jolux_agent.py`

Hat Zugang zu allen 12 JOLux-Tools. Kann autonom Schweizer Gesetze suchen, Metadaten abrufen, Änderungshistorien analysieren, Beziehungsbäume aufbauen, Vernehmlassungen und parlamentarische Entwürfe abfragen.

```bash
python src/agents/test_jolux_agent.py                    # Default-Test
python src/agents/test_jolux_agent.py 8                  # Test-Case Nr. 8
python src/agents/test_jolux_agent.py --all              # Alle 12 Tests
python src/agents/test_jolux_agent.py 'Freie Frage'      # Freie Eingabe
```

### 7.3 AKN Agent

**Datei:** `src/agents/test_akn_agent.py`

Hat Zugang zu allen 5 AKN-Tools + 2 JOLux-Bridge-Tools (`search_law`, `get_law_metadata`) um XML-URLs aufzulösen. Kann autonom Gesetzestexte analysieren, durchsuchen, strukturieren und einzelne Artikel lesen.

```bash
python src/agents/test_akn_agent.py                      # Default-Test
python src/agents/test_akn_agent.py 3                    # Test-Case Nr. 3
python src/agents/test_akn_agent.py --all                # Alle 8 Tests
python src/agents/test_akn_agent.py 'Freie Frage'        # Freie Eingabe
```

### 7.4 Function-Calling-Loop

Beide Agents verwenden denselben Loop:

1. `interactions.create(model, input, tools, system_instruction)` → Interaction
2. Prüfe `outputs` auf `function_call` Einträge
3. Ja → Lokal ausführen → `function_result` mit `call_id` zurücksenden via `previous_interaction_id`
4. Nein → Finale Textantwort ausgeben

### 7.5 Test-Coverage

| Agent | Tools | Test-Queries | Getestet |
| :--- | :--- | :--- | :--- |
| JOLux | 12 | 13 (inkl. Multi-Tool) | ✅ |
| AKN | 7 (5 AKN + 2 Bridge) | 8 (inkl. Multi-Tool + Edge Cases) | ✅ |
