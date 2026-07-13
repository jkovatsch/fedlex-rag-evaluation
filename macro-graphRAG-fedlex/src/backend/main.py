"""
ansV Fedlex API – Dünne REST-Schicht über den JOLux/AKN Tools
================================================================
Exponiert alle Tools als REST-Endpoints für Agent-Consumption.
Kein State, keine Datenbank.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import json as _json
import queue
import threading

import src.backend.jolux_tools as jolux
import src.backend.akn_tools as akn
from src.agents import pipeline

app = FastAPI(
    title="ansV Fedlex Tool API",
    description="Stateless API für JOLux (SPARQL) und AKN (XML) Operationen",
)

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)


# ==========================================
# JOLUX ENDPOINTS (Metadaten-Agenten)
# ==========================================

@app.get("/api/jolux/metadata")
def jolux_metadata(eli: str = Query(..., description="ELI-URI des Gesetzes")):
    """Holt SR-Nummer, Titel, BasicAct und XML-URL für ein Gesetz."""
    result = jolux.get_law_metadata(eli)
    if not result:
        raise HTTPException(404, f"Keine JOLux-Daten für {eli}")
    return result


@app.get("/api/jolux/impacts")
def jolux_impacts(eli: str = Query(..., description="ELI-URI des Gesetzes")):
    """Holt alle Änderungs-Impacts (Historie) für ein Gesetz."""
    return {"eli": eli, "impacts": jolux.get_impacts(eli)}


@app.get("/api/jolux/article-history")
def jolux_article_history(uri: str = Query(..., description="URI des Artikels")):
    """Holt die komplette Änderungshistorie eines Artikels."""
    return {"article": uri, "history": jolux.get_article_history(uri)}


@app.get("/api/jolux/citations")
def jolux_citations(eli: str = Query(..., description="ELI-URI des Gesetzes")):
    """Holt alle formellen Zitationen die ein Gesetz betreffen."""
    return {"eli": eli, "citations": jolux.get_citations(eli)}


@app.get("/api/jolux/subdivisions")
def jolux_subdivisions(eli: str = Query(..., description="ELI-URI des Gesetzes")):
    """Holt die in JOLux erfassten Subdivisions (nur Artikel mit Impacts, nicht vollständig!)."""
    return {"eli": eli, "subdivisions": jolux.get_subdivisions(eli)}


@app.get("/api/jolux/explore")
def jolux_explore(uri: str = Query(..., description="Beliebige Fedlex-URI")):
    """Generischer Triple-Explorer: alle JOLux-Relationen einer URI."""
    return jolux.explore_triples(uri)


@app.get("/api/jolux/search")
def jolux_search(
    q: str = Query(..., description="Suchbegriff (Titel, Abkürzung oder SR-Nummer)"),
    limit: int = Query(20, description="Max. Resultate"),
):
    """Sucht Gesetze nach Name, Abkürzung (EnG, OR) oder SR-Nummer."""
    results = jolux.search_law(q, limit)
    return {"query": q, "total": len(results), "results": results}


@app.get("/api/jolux/relations-tree")
def jolux_relations_tree(eli: str = Query(..., description="ELI-URI des Gesetzes")):
    """Baut einen Beziehungsbaum: Grundakt, ändernde Erlasse, Verweise."""
    result = jolux.get_relations_tree(eli)
    if not result:
        raise HTTPException(404, f"Keine Daten für {eli}")
    return result


@app.get("/api/jolux/consultations")
def jolux_consultations(eli: str = Query(..., description="ELI-URI des Gesetzes")):
    """Holt Vernehmlassungs-Daten (Phasen, Stellungnahmen, Status)."""
    return {"eli": eli, "consultations": jolux.get_consultations(eli)}


@app.get("/api/jolux/drafts")
def jolux_drafts(eli: str = Query(..., description="ELI-URI des Gesetzes")):
    """Holt Entwürfe und parlamentarische Geschäftsnummern."""
    return {"eli": eli, "drafts": jolux.get_drafts(eli)}


@app.get("/api/jolux/oc-details")
def jolux_oc_details(eli: str = Query(..., description="ELI-URI des Gesetzes")):
    """Holt Details zur amtlichen Veröffentlichung (AS/OC)."""
    return {"eli": eli, "oc_details": jolux.get_oc_details(eli)}


@app.get("/api/jolux/treaty")
def jolux_treaty(eli: str = Query(..., description="ELI-URI des Gesetzes")):
    """Holt Staatsvertrags-Informationen (Parteien, Typ, Unterzeichnung)."""
    return {"eli": eli, "treaty": jolux.get_treaty_info(eli)}


# ==========================================
# AKN ENDPOINTS (Dokumenten-Agenten)
# ==========================================

@app.get("/api/akn/structure")
def akn_structure(
    eli: str = Query(..., description="ELI-URI des Gesetzes"),
    xml_url: str = Query(..., description="XML-Download-URL"),
):
    """Holt die komplette Dokumentenstruktur (Baum) aus dem XML."""
    return akn.get_document_structure(eli, xml_url)


@app.get("/api/akn/article")
def akn_article(
    eli: str = Query(..., description="ELI-URI des Gesetzes"),
    xml_url: str = Query(..., description="XML-Download-URL"),
    eid: str = Query(..., description="eId des Artikels (z.B. art_14 oder art_14_a)"),
):
    """Holt den Text eines bestimmten Artikels/Abschnitts."""
    result = akn.get_article_text(eli, xml_url, eid)
    if not result:
        # Fallback: LLM may produce art_11_para_2 but XML uses art_11/para_2;
        # try article-level eId (art_11) which includes all paragraphs
        import re
        art_base = re.match(r'(art_\d+[a-z]?)', eid)
        if art_base and art_base.group(1) != eid:
            result = akn.get_article_text(eli, xml_url, art_base.group(1))
    if not result:
        raise HTTPException(404, f"Kein Element mit eId '{eid}' gefunden")
    return result


@app.get("/api/akn/references")
def akn_references(
    eli: str = Query(..., description="ELI-URI des Gesetzes"),
    xml_url: str = Query(..., description="XML-Download-URL"),
):
    """Extrahiert alle Inline-Referenzen (Hyperlinks) aus dem Dokument."""
    refs = akn.get_all_references(eli, xml_url)
    return {"eli": eli, "total_refs": len(refs), "references": refs}


@app.get("/api/akn/search")
def akn_search(
    eli: str = Query(..., description="ELI-URI des Gesetzes"),
    xml_url: str = Query(..., description="XML-Download-URL"),
    q: str = Query(..., description="Suchbegriff"),
):
    """Volltextsuche im Gesetzestext."""
    results = akn.search_text(eli, xml_url, q)
    return {"eli": eli, "query": q, "total_hits": len(results), "hits": results}


@app.get("/api/akn/document")
def akn_document(
    eli: str = Query(..., description="ELI-URI des Gesetzes"),
    xml_url: str = Query(..., description="XML-Download-URL"),
):
    """Gibt das Gesetz als lesbares, hierarchisch gegliedertes Dokument zurück."""
    return akn.get_readable_document(eli, xml_url)


# ==========================================
# CONVENIENCE: Kombinierte Workflows
# ==========================================

@app.get("/api/law/overview")
def law_overview(eli: str = Query(..., description="ELI-URI des Gesetzes")):
    """
    Kombiniert JOLux-Metadaten + AKN-Strukturübersicht in einem Call.
    Ideal als Einstiegspunkt für Agenten.
    """
    meta = jolux.get_law_metadata(eli)
    if not meta:
        raise HTTPException(404, f"Gesetz {eli} nicht gefunden")

    structure_summary = None
    if meta["xml_url"]:
        structure = akn.get_document_structure(eli, meta["xml_url"])
        tag_counts = {}
        for n in structure["nodes"]:
            tag_counts[n["tag"]] = tag_counts.get(n["tag"], 0) + 1
        structure_summary = {
            "total_nodes": structure["total_nodes"],
            "tag_counts": tag_counts,
        }

    return {**meta, "structure_summary": structure_summary}


@app.get("/api/health")
def health():
    """Prüft ob die Fedlex SPARQL-API erreichbar ist."""
    try:
        jolux._sparql("SELECT ?s WHERE { ?s ?p ?o } LIMIT 1")
        return {"status": "ok", "sparql": "reachable"}
    except Exception as e:
        return {"status": "error", "sparql": str(e)}


# ==========================================
# AGENT PIPELINE
# ==========================================

class AgentQuery(BaseModel):
    frage: str


@app.post("/api/agent/query")
def agent_query(body: AgentQuery):
    """Führt die Multi-Agent-Pipeline für eine Rechtsfrage aus.

    Nimmt eine juristische Frage entgegen, durchläuft Planner → Norm-Finder →
    Rule Extractor → Context Agent → Scope Agent → Synthesizer → Evaluator
    mit bis zu 3 Critique-Loops und gibt einen juristischen Syllogismus zurück.
    """
    try:
        result = pipeline.run(body.frage, verbose=False)
        # history enthält dataclass-Objekte → nicht serialisierbar; entfernen
        return {
            "frage": result["frage"],
            "syllogismus": result["syllogismus"],
            "evaluation": result["evaluation"],
            "passed": result["passed"],
            "loops": result["loops"],
            "total_tool_calls": result["total_tool_calls"],
            "total_duration_s": result["total_duration_s"],
            "cache_entries": result.get("cache_entries", 0),
            "verified_sources": result.get("verified_sources", []),
        }
    except Exception as e:
        raise HTTPException(500, f"Pipeline-Fehler: {e}")


@app.post("/api/agent/query/stream")
def agent_query_stream(body: AgentQuery):
    """SSE-Stream der Pipeline: sendet Fortschritts-Events und am Ende das Ergebnis.

    Event-Typen:
        loop_start  – Neuer Durchlauf startet
        step_start  – Agent startet (mit prompt_preview, prompt_chars)
        tool_call   – Agent ruft ein Tool auf (tool, args_preview, call_number)
        tool_result – Tool-Ergebnis (tool, result_preview, result_chars)
        step_done   – Agent fertig (duration_s, tool_calls, output_preview, output_chars)
        result      – Endergebnis (syllogismus, evaluation, passed, ...)
        error       – Fehler aufgetreten
    """
    q: queue.Queue = queue.Queue()

    def on_event(event: dict):
        q.put(event)

    def _run():
        try:
            result = pipeline.run(body.frage, verbose=False, on_event=on_event)
            q.put({
                "type": "result",
                "frage": result["frage"],
                "syllogismus": result["syllogismus"],
                "evaluation": result["evaluation"],
                "passed": result["passed"],
                "loops": result["loops"],
                "total_tool_calls": result["total_tool_calls"],
                "total_duration_s": result["total_duration_s"],
                "cache_entries": result.get("cache_entries", 0),
                "verified_sources": result.get("verified_sources", []),
            })
        except Exception as e:
            q.put({"type": "error", "message": str(e)})
        finally:
            q.put(None)  # sentinel

    threading.Thread(target=_run, daemon=True).start()

    def event_stream():
        while True:
            try:
                event = q.get(timeout=300)  # 5 min timeout per event
            except queue.Empty:
                yield f"data: {_json.dumps({'type': 'error', 'message': 'Pipeline-Timeout: 5 Minuten ohne Event'}, ensure_ascii=False)}\n\n"
                break
            if event is None:
                break
            yield f"data: {_json.dumps(event, ensure_ascii=False)}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")