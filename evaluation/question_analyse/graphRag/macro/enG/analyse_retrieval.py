"""
analyse_retrieval.py – GraphRAG Retrieval-Qualität pro Frage
=============================================================
Für jede Frage in questions_{1..4}.json:
  1. Frage durch 7-Agent-Pipeline (Planner → Norm-Finder → Rule-Extractor → …)
  2. Vergleich: gefundene SR + eId vs. erwartete SR + eId
  3. Ausgabe: Tabelle + JSON-Ergebnisse

Verwendung:
    python analyse_retrieval.py [questions_2.json]
"""

import json
import os
import re
import sys
import time
from pathlib import Path

import chromadb
from google.genai import types as embed_types

# ── Pfade ──────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parents[5]  # Fedlex-RAG-Evaluation
GRAPHRAG_ROOT = ROOT / "macro-graphRAG-fedlex"
QUESTIONS_DIR = ROOT / "evaluation" / "question" / "enG"
OUTPUT_DIR = Path(__file__).parent

sys.path.insert(0, str(GRAPHRAG_ROOT))

from dotenv import load_dotenv
load_dotenv(ROOT / ".env")
load_dotenv(GRAPHRAG_ROOT / ".env")

from google import genai
from src.agents.pipeline import run as pipeline_run
import src.backend.jolux_tools as jolux


def get_client() -> genai.Client:
    api_key = os.environ.get("GOOGLE_API_KEY", "")
    if not api_key:
        for env_path in [ROOT / ".env", GRAPHRAG_ROOT / ".env"]:
            if env_path.exists():
                for line in env_path.read_text().splitlines():
                    if line.startswith("GOOGLE_API_KEY="):
                        api_key = line.split("=", 1)[1].strip()
                if api_key:
                    break
    if not api_key:
        print("FEHLER: GOOGLE_API_KEY nicht gefunden")
        sys.exit(1)
    return genai.Client(api_key=api_key)


# ── ELI → SR Mapping ──────────────────────────────────────────────────
_eli_sr_cache: dict[str, str] = {}

def eli_to_sr(eli: str) -> str:
    """Konvertiert eine ELI-URI zu einer SR-Nummer via SPARQL."""
    if eli in _eli_sr_cache:
        return _eli_sr_cache[eli]
    try:
        meta = jolux.get_law_metadata(eli)
        sr = meta.get("sr_number", "") if meta else ""
    except Exception:
        sr = ""
    _eli_sr_cache[eli] = sr
    return sr


def _build_candidates(result: dict) -> list[dict]:
    """Baut Candidates-Liste aus verified_sources + quellen."""
    seen = set()
    candidates = []
    # verified_sources: von Tools tatsächlich abgerufene Quellen
    for vs in result.get("verified_sources", []):
        eli = vs.get("eli", "")
        eid = vs.get("eid", "").strip().lower()
        sr = eli_to_sr(eli) if eli else ""
        key = f"{sr}:{eid}"
        if key not in seen and (sr or eid):
            seen.add(key)
            candidates.append({"sr": sr, "eid": eid, "eli": eli, "heading": vs.get("heading", "")})
    # quellen aus Syllogismus: vom LLM beanspruchte Quellen
    syl = result.get("syllogismus") or {}
    for q in syl.get("quellen", []):
        eli = q.get("eli", "")
        eid = q.get("eid", "").strip().lower()
        sr = eli_to_sr(eli) if eli else ""
        key = f"{sr}:{eid}"
        if key not in seen and (sr or eid):
            seen.add(key)
            candidates.append({"sr": sr, "eid": eid, "eli": eli})
    return candidates


# ── Semantische Ähnlichkeit (ChromaDB) ────────────────────────────────
CHROMA_DIR = ROOT / "macro-vRAG-fedlex" / "data" / "vector_db"
EMBEDDING_MODEL = "gemini-embedding-001"
N_RESULTS = 100  # Top-K für Ranking

def _get_chroma_collection():
    """Gibt die ChromaDB-Collection zurück."""
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_collection("fedlex")

def compute_vrag_baseline(questions: list[dict], client: genai.Client) -> list[dict]:
    """
    Berechnet für jede Frage die semantische Ähnlichkeit und das Ranking
    des erwarteten Chunks in der ChromaDB (vRAG-Baseline).

    Returns:
        Liste von dicts mit {sim, rank, top_k_chunks} pro Frage.
    """
    col = _get_chroma_collection()
    results = []

    # Batch-Embedding aller Fragen
    texts = [q["question"] for q in questions]
    batch_size = 20
    all_embeddings = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i+batch_size]
        resp = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=batch,
            config=embed_types.EmbedContentConfig(
                task_type="RETRIEVAL_QUERY",
                output_dimensionality=768,
            ),
        )
        all_embeddings.extend([e.values for e in resp.embeddings])

    for i, q in enumerate(questions):
        expected_sr = q["expected_sr"]
        expected_eid = q["expected_eid"].strip().lower()
        # Normalisiere: art_27a → art_27_a (wie in auditor._normalize_eid)
        expected_eid_norm = re.sub(r'(art_\d+)([a-z])', r'\1_\2', expected_eid)

        # Query ChromaDB mit dem Embedding
        query_result = col.query(
            query_embeddings=[all_embeddings[i]],
            n_results=N_RESULTS,
            include=["metadatas", "distances"],
        )

        ids = query_result["ids"][0]
        metas = query_result["metadatas"][0]
        dists = query_result["distances"][0]

        # Rank und Similarity des erwarteten Chunks finden
        rank = None
        sim = None
        top_k = []
        for j, (doc_id, meta, dist) in enumerate(zip(ids, metas, dists)):
            chunk_sr = meta.get("sr_number", "")
            chunk_eid = meta.get("eid", "").strip().lower()
            chunk_eid_norm = re.sub(r'(art_\d+)([a-z])', r'\1_\2', chunk_eid)
            chunk_sim = round(1 - dist, 4)  # cosine distance → similarity
            top_k.append({
                "rank": j + 1,
                "sr": chunk_sr,
                "eid": chunk_eid,
                "sim": chunk_sim,
                "heading": meta.get("heading", "")[:60],
            })
            if chunk_sr == expected_sr and chunk_eid_norm == expected_eid_norm and rank is None:
                rank = j + 1
                sim = chunk_sim

        results.append({
            "sim": sim,
            "rank": rank,
            "top_5": top_k[:5],
        })

    return results


def analyse_question(q: dict, client: genai.Client) -> dict:
    """Analysiert eine einzelne Frage via 7-Agent-Pipeline."""
    question = q["question"]
    expected_sr = q["expected_sr"]
    expected_eid = q["expected_eid"]

    result = pipeline_run(question, client=client, verbose=True)

    # Candidates aus verified_sources + quellen
    candidates = _build_candidates(result)

    # Primary: erste Quelle aus dem Syllogismus (oder erster Candidate)
    found_sr = ""
    found_eid = ""
    syl = result.get("syllogismus") or {}
    quellen = syl.get("quellen", [])
    if quellen:
        q0 = quellen[0]
        found_eid = q0.get("eid", "").strip().lower()
        found_sr = eli_to_sr(q0.get("eli", ""))
    elif candidates:
        found_sr = candidates[0]["sr"]
        found_eid = candidates[0]["eid"]

    # SR-Normalisierung
    found_sr = re.sub(r'\s*\(.*\)$', '', found_sr)
    found_sr = found_sr.strip('* ')
    found_sr = re.sub(r'^SR\s+', '', found_sr)
    exp_eid = expected_eid.strip().lower()

    sr_match = found_sr == expected_sr
    eid_match = found_eid == exp_eid

    # Candidate-Check: erwartete SR+eId irgendwo gefunden?
    candidate_match = sr_match and eid_match
    if not candidate_match:
        for c in candidates:
            c_sr = c.get("sr", "").strip()
            c_eid = c.get("eid", "").strip().lower()
            if c_sr == expected_sr and c_eid == exp_eid:
                candidate_match = True
                break

    return {
        "id": q["id"],
        "level": q.get("level", ""),
        "question": question,
        "expected_sr": expected_sr,
        "expected_eid": expected_eid,
        "found_sr": found_sr,
        "found_eid": found_eid,
        "sr_match": sr_match,
        "eid_match": eid_match,
        "full_match": sr_match and eid_match,
        "candidate_match": candidate_match,
        "candidates": candidates,
        "total_tool_calls": result.get("total_tool_calls", 0),
        "duration_s": result.get("total_duration_s", 0),
        "total_tokens": result.get("total_tokens", 0),
        "input_tokens": result.get("input_tokens", 0),
        "output_tokens": result.get("output_tokens", 0),
        "usage_by_agent": result.get("usage_by_agent", {}),
        "tool_log": result.get("tool_log", []),
        "passed": result.get("passed", False),
        "loops": result.get("loops", 0),
        "verified_sources": result.get("verified_sources", []),
    }


def print_table(results: list[dict], vrag_baseline: list[dict] | None = None):
    """Gibt die Ergebnistabelle aus."""
    has_vrag = vrag_baseline is not None
    print()
    header = f"{'ID':<10} {'Lvl':<4} {'Stat':<5} {'SR✓':<5} {'eId✓':<6} {'Cand✓':<6} {'Erw. eId':<14} {'Gef. eId':<14} {'Tools':<6} {'Tok(k)':<8} {'s':<6}"
    if has_vrag:
        header += f"  {'vSim':>5} {'vRnk':>5}"
    print(header)
    sep_len = 100 + (14 if has_vrag else 0)
    print("─" * sep_len)

    sr_ok = 0
    eid_ok = 0
    full_ok = 0
    cand_ok = 0
    not_found = 0
    total_tools = 0
    total_time = 0.0
    total_tokens = 0
    agent_tokens_agg = {}

    for r in results:
        if r.get("not_found") or r.get("error"):
            status = "ERR"
            not_found += 1
        elif r["full_match"]:
            status = " ✓ "
        elif r.get("candidate_match"):
            status = "CND"
        else:
            status = " ✗ "
        sr_sym = "✓" if r["sr_match"] else "✗"
        eid_sym = "✓" if r["eid_match"] else "✗"
        cand_sym = "✓" if r.get("candidate_match") else "✗"
        tok_k = r.get("total_tokens", 0) / 1000
        found_display = r['found_eid'] or '—'
        # Bei CND/✗: passenden Kandidaten anzeigen
        cand_info = ""
        if not r["full_match"] and r.get("candidates"):
            exp_sr = r["expected_sr"]
            exp_eid = r["expected_eid"].strip().lower()
            matching = [c for c in r["candidates"] if c.get("sr","").strip() == exp_sr and c.get("eid","").strip().lower() == exp_eid]
            if matching:
                cand_info = f" (cand: {matching[0]['sr']}:{matching[0]['eid']})"
            else:
                other = [f"{c['sr']}:{c['eid']}" for c in r["candidates"][:3]]
                if other:
                    cand_info = f" [{', '.join(other)}]"
        print(f"{r['id']:<10} {r['level']:<4} {status:<5} {sr_sym:<5} {eid_sym:<6} {cand_sym:<6} {r['expected_eid']:<14} {found_display:<14} {r['total_tool_calls']:<6} {tok_k:<8.1f} {r['duration_s']:<6}", end="")
        if has_vrag:
            vb = vrag_baseline[results.index(r)]
            v_sim = f"{vb['sim']:.3f}" if vb.get('sim') is not None else "—"
            v_rank = str(vb['rank']) if vb.get('rank') is not None else ">100"
            print(f"  {v_sim:>5} {v_rank:>5}", end="")
        print(f"{cand_info}")
        sr_ok += r["sr_match"]
        eid_ok += r["eid_match"]
        full_ok += r["full_match"]
        cand_ok += r.get("candidate_match", False)
        total_tools += r["total_tool_calls"]
        total_time += r["duration_s"]
        total_tokens += r.get("total_tokens", 0)
        for agent, usage in r.get("usage_by_agent", {}).items():
            if agent not in agent_tokens_agg:
                agent_tokens_agg[agent] = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
            for k in ("input_tokens", "output_tokens", "total_tokens"):
                agent_tokens_agg[agent][k] += usage.get(k, 0)

    n = len(results)
    n_run = n - not_found  # tatsächlich ausgeführte Fragen
    print("─" * sep_len)
    print(f"Ausgeführt:            {n_run}/{n}  (Fehler/nicht gefunden: {not_found})")
    if n_run:
        print(f"SR korrekt (primär):   {sr_ok}/{n_run} ({100*sr_ok/n_run:.0f}%)")
        print(f"eId korrekt (primär):  {eid_ok}/{n_run} ({100*eid_ok/n_run:.0f}%)")
        print(f"Voll korrekt (primär): {full_ok}/{n_run} ({100*full_ok/n_run:.0f}%)")
        print(f"In Candidates:         {cand_ok}/{n_run} ({100*cand_ok/n_run:.0f}%)")
        print(f"Ø Tool-Calls:          {total_tools/n_run:.1f}")
        print(f"Ø Dauer:               {total_time/n_run:.1f}s")
        print(f"Gesamt:                {total_time:.0f}s")

    if has_vrag:
        sims = [vb["sim"] for vb in vrag_baseline if vb.get("sim") is not None]
        ranks = [vb["rank"] for vb in vrag_baseline if vb.get("rank") is not None]
        found_in_top = {k: sum(1 for r in ranks if r <= k) for k in [1, 3, 5, 10, 50, 100]}
        print()
        print("── vRAG-Baseline (ChromaDB) ──")
        if sims:
            print(f"Ø Similarity:          {sum(sims)/len(sims):.4f}")
            print(f"Min/Max Similarity:    {min(sims):.4f} / {max(sims):.4f}")
        if ranks:
            print(f"Ø Rank:                {sum(ranks)/len(ranks):.1f}")
            print(f"Gefunden in Top-K:     ", end="")
            print("  ".join(f"@{k}: {found_in_top[k]}/{n}" for k in [1, 5, 10, 50, 100]))
    print()
    print("── Token-Verbrauch ──")
    print(f"Total:                 {total_tokens:,} ({total_tokens/1000:.1f}k)")
    if n_run:
        print(f"Ø pro Frage:           {total_tokens/n_run:,.0f} ({total_tokens/n_run/1000:.1f}k)")
    if agent_tokens_agg:
        print(f"  {'Agent':<20} {'Input':>10} {'Output':>10} {'Total':>10}  {'%':>5}")
        for agent, u in sorted(agent_tokens_agg.items(), key=lambda x: -x[1]['total_tokens']):
            pct = 100 * u['total_tokens'] / total_tokens if total_tokens else 0
            print(f"  {agent:<20} {u['input_tokens']:>10,} {u['output_tokens']:>10,} {u['total_tokens']:>10,}  {pct:>5.1f}%")


def main():
    questions_file = sys.argv[1] if len(sys.argv) > 1 else "questions_1.json"
    questions_path = QUESTIONS_DIR / questions_file

    if not questions_path.exists():
        print(f"FEHLER: {questions_path} nicht gefunden")
        sys.exit(1)

    questions = json.loads(questions_path.read_text())
    print(f"GraphRAG Pipeline-Analyse: {questions_file} ({len(questions)} Fragen)")
    print(f"{'='*60}\n")

    client = get_client()
    results = []

    # Sequenziell: Pipeline nutzt globalen State (Cache, verified_sources)
    for i, q in enumerate(questions):
        print(f"\n[{i+1}/{len(questions)}] START {q['id']}: {q['question'][:80]}...")
        try:
            r = analyse_question(q, client)
            status = "✓" if r["full_match"] else ("△" if r["sr_match"] else "✗")
            print(f"  → {status}  {q['id']}  SR: {r['found_sr']}  eId: {r['found_eid']}  ({r['total_tool_calls']} calls, {r['duration_s']}s)")
            results.append(r)
        except Exception as e:
            print(f"  → FEHLER {q['id']}: {e}")
            import traceback; traceback.print_exc()
            results.append({
                "id": q["id"],
                "level": q.get("level", ""),
                "question": q["question"],
                "expected_sr": q["expected_sr"],
                "expected_eid": q["expected_eid"],
                "found_sr": "",
                "found_eid": "",
                "sr_match": False,
                "eid_match": False,
                "full_match": False,
                "candidate_match": False,
                "candidates": [],
                "not_found": True,
                "total_tool_calls": 0,
                "duration_s": 0,
                "total_tokens": 0,
                "input_tokens": 0,
                "output_tokens": 0,
                "usage_by_agent": {},
                "error": str(e),
            })

    # vRAG-Baseline berechnen
    print("\nBerechne vRAG-Baseline (semantische Ähnlichkeit)...")
    vrag_baseline = compute_vrag_baseline(questions, client)
    for i, vb in enumerate(vrag_baseline):
        results[i]["vrag_sim"] = vb["sim"]
        results[i]["vrag_rank"] = vb["rank"]
        results[i]["vrag_top_5"] = vb["top_5"]

    # Tabelle
    print_table(results, vrag_baseline)

    # JSON speichern
    output_stem = Path(questions_file).stem
    output_path = OUTPUT_DIR / f"{output_stem}_results.json"
    output_data = {
        "source": questions_file,
        "total_questions": len(questions),
        "not_found": sum(1 for r in results if r.get("not_found") or r.get("error")),
        "sr_correct": sum(1 for r in results if r.get("sr_match")),
        "eid_correct": sum(1 for r in results if r.get("eid_match")),
        "full_correct": sum(1 for r in results if r.get("full_match")),
        "candidate_correct": sum(1 for r in results if r.get("candidate_match")),
        "results": results,
    }
    output_path.write_text(json.dumps(output_data, ensure_ascii=False, indent=2))
    print(f"\nErgebnisse gespeichert: {output_path}")


if __name__ == "__main__":
    main()
