"""
compare_cross_law.py – Vergleich vRAG vs. graphRAG auf Cross-Law Fragen
=========================================================================
Liest die Ergebnis-JSONs beider Systeme und gibt eine Side-by-Side-Tabelle aus.

Verwendung:
    python compare_cross_law.py                         # beide Systeme
    python compare_cross_law.py --vrag-only             # nur vRAG (mit Server-Antwort)
    python compare_cross_law.py --graphrag-only         # nur graphRAG
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # Fedlex-RAG-Evaluation
VRAG_RESULTS = ROOT / "evaluation" / "question_analyse" / "vRAG" / "macro" / "cross_law"
GRAPHRAG_RESULTS = ROOT / "evaluation" / "question_analyse" / "graphRag" / "macro" / "cross_law"

# ── Laden ──────────────────────────────────────────────────────────────

def load_vrag() -> dict | None:
    """Lädt vRAG-Ergebnisse (bevorzugt full, dann retrieval)."""
    for name in ["cross_law_full_results.json", "cross_law_retrieval_results.json"]:
        path = VRAG_RESULTS / name
        if path.exists():
            data = json.loads(path.read_text())
            data["_file"] = name
            return data
    return None


def load_graphrag() -> dict | None:
    for name in ["questions_results.json", "cross_law_all_results.json"]:
        path = GRAPHRAG_RESULTS / name
        if path.exists():
            data = json.loads(path.read_text())
            data["_file"] = name
            return data
    return None


# ── Norm-Vergleich ─────────────────────────────────────────────────────

def _norm_key(nr: dict) -> str:
    """Eindeutiger Schlüssel pro Norm."""
    sr = nr.get("sr", "")
    eid = nr.get("eId", nr.get("eid", ""))
    return f"{sr}:{eid}".lower()


def compare_norms(vrag_result: dict, graphrag_result: dict) -> list[dict]:
    """Vergleicht Norm-Ergebnisse beider Systeme für eine Frage."""
    # vRAG Normen indexieren
    vrag_norms = {}
    for nr in vrag_result.get("norm_results", []):
        key = _norm_key(nr)
        vrag_norms[key] = nr

    # graphRAG Normen indexieren
    graphrag_norms = {}
    for nr in graphrag_result.get("norm_results", []):
        key = _norm_key(nr)
        graphrag_norms[key] = nr

    # Alle Keys sammeln
    all_keys = list(dict.fromkeys(list(vrag_norms.keys()) + list(graphrag_norms.keys())))

    rows = []
    for key in all_keys:
        vn = vrag_norms.get(key, {})
        gn = graphrag_norms.get(key, {})
        gesetz = vn.get("gesetz", gn.get("law", ""))
        artikel = vn.get("artikel", gn.get("article", ""))

        rows.append({
            "key": key,
            "gesetz": gesetz,
            "artikel": artikel,
            # vRAG
            "vrag_rank": vn.get("best_rank"),
            "vrag_sim": vn.get("best_similarity"),
            "vrag_top100": vn.get("in_top_100", False),
            "vrag_top_docs": vn.get("in_top_docs", False),
            "vrag_in_answer": vn.get("found_in_answer"),
            # graphRAG
            "graphrag_found": gn.get("found", False),
        })
    return rows


# ── Ausgabe ────────────────────────────────────────────────────────────

def print_comparison(vrag: dict, graphrag: dict):
    """Side-by-Side Vergleich."""
    vrag_results = {r["id"]: r for r in vrag.get("results", [])}
    graphrag_results = {r["id"]: r for r in graphrag.get("results", [])}
    all_ids = list(dict.fromkeys(list(vrag_results.keys()) + list(graphrag_results.keys())))

    print()
    print("╔══════════════════════════════════════════════════════════════════════════════════════════╗")
    print("║                         CROSS-LAW VERGLEICH: vRAG vs. graphRAG                         ║")
    print("╚══════════════════════════════════════════════════════════════════════════════════════════╝")
    print()
    print(f"vRAG-Datei:     {vrag.get('_file', '?')}")
    print(f"graphRAG-Datei: {graphrag.get('_file', '?')}")
    print()

    # ── Übersicht pro Frage ──
    print("┌─────────────────────────────────────────────────────────────────────────────────────────┐")
    print(f"│ {'ID':<14} {'Kat':<28} │ {'vRAG':^20} │ {'graphRAG':^18} │")
    print(f"│ {'':14} {'':28} │ {'Top100':>7} {'TopDoc':>7} {'Ans':>5} │ {'Found':>7} {'Recall':>10} │")
    print("├─────────────────────────────────────────────────────────────────────────────────────────┤")

    sum_v_top100 = sum_v_topdocs = sum_v_answer = 0
    sum_g_found = 0
    sum_expected = 0
    sum_v_time = 0.0
    sum_g_time = 0.0
    sum_g_tools = 0
    sum_g_tokens = 0

    for qid in all_ids:
        vr = vrag_results.get(qid, {})
        gr = graphrag_results.get(qid, {})
        kat = vr.get("kategorie", gr.get("category", ""))[:28]
        n_exp = vr.get("n_expected", gr.get("n_expected", 0))

        v_top100 = f"{vr.get('n_in_top100', '?')}/{n_exp}"
        v_topdocs = f"{vr.get('n_in_top_docs', '?')}/{n_exp}"
        v_answer = f"{vr.get('n_in_answer', '?')}/{n_exp}" if vr.get("n_in_answer") is not None else "—"
        g_found = f"{gr.get('n_found', '?')}/{n_exp}"
        g_recall = f"{gr.get('recall', 0):.0%}" if gr else "—"

        # Status-Symbol
        v_ok = "✓" if vr.get("n_in_top100", 0) == n_exp else "△" if vr.get("n_in_top100", 0) > 0 else "✗"
        g_ok = "✓" if gr.get("all_found") else "△" if gr.get("n_found", 0) > 0 else "✗"

        print(f"│ {qid:<14} {kat:<28} │ {v_top100:>7} {v_topdocs:>7} {v_answer:>5} │ {g_found:>7} {g_recall:>10}  │")

        sum_v_top100 += vr.get("n_in_top100", 0)
        sum_v_topdocs += vr.get("n_in_top_docs", 0)
        sum_v_answer += vr.get("n_in_answer", 0)
        sum_g_found += gr.get("n_found", 0)
        sum_expected += n_exp
        sum_v_time += vr.get("retrieval_analysis_s", 0)
        sum_g_time += gr.get("duration_s", 0)
        sum_g_tools += gr.get("total_tool_calls", 0)
        sum_g_tokens += gr.get("total_tokens", 0)

    print("├─────────────────────────────────────────────────────────────────────────────────────────┤")
    v_top100_pct = f"{100*sum_v_top100/sum_expected:.0f}%" if sum_expected else "—"
    v_topdocs_pct = f"{100*sum_v_topdocs/sum_expected:.0f}%" if sum_expected else "—"
    v_answer_pct = f"{100*sum_v_answer/sum_expected:.0f}%" if sum_expected else "—"
    g_found_pct = f"{100*sum_g_found/sum_expected:.0f}%" if sum_expected else "—"
    print(f"│ {'TOTAL':<14} {'':28} │ {v_top100_pct:>7} {v_topdocs_pct:>7} {v_answer_pct:>5} │ {g_found_pct:>7} {'':>10}  │")
    print("└─────────────────────────────────────────────────────────────────────────────────────────┘")

    # ── Norm-Detail ──
    print()
    print("── Norm-Detail (Side-by-Side) ──")
    print()
    for qid in all_ids:
        vr = vrag_results.get(qid, {})
        gr = graphrag_results.get(qid, {})
        kat = vr.get("kategorie", gr.get("category", ""))
        print(f"  {qid} ({kat}):")
        print(f"    {'Norm':<28} │ {'vRAG':^32} │ {'graphRAG':^12} │")
        print(f"    {'':28} │ {'Rang':>8} {'Sim':>8} {'Top100':>7} {'TopDoc':>7} │ {'Gefunden':>12} │")
        print(f"    {'─'*28}─┼─{'─'*32}─┼─{'─'*12}─┤")

        # Synchronisiere Normen
        vrag_norms = {_norm_key(nr): nr for nr in vr.get("norm_results", [])}
        graphrag_norms = {_norm_key(nr): nr for nr in gr.get("norm_results", [])}
        all_norm_keys = list(dict.fromkeys(list(vrag_norms.keys()) + list(graphrag_norms.keys())))

        for nk in all_norm_keys:
            vn = vrag_norms.get(nk, {})
            gn = graphrag_norms.get(nk, {})
            gesetz = vn.get("gesetz", gn.get("law", ""))
            artikel = vn.get("artikel", gn.get("article", ""))
            label = f"{gesetz} {artikel}"[:28]

            v_rank = f"{vn['best_rank']:,}" if vn.get("best_rank") else "—"
            v_sim = f"{vn['best_similarity']:.4f}" if vn.get("best_similarity") is not None else "—"
            v_top100 = "✓" if vn.get("in_top_100") else "✗" if vn else "—"
            v_topdocs = "✓" if vn.get("in_top_docs") else "✗" if vn else "—"
            g_found = "✓" if gn.get("found") else "✗" if gn else "—"

            print(f"    {label:<28} │ {v_rank:>8} {v_sim:>8} {v_top100:>7} {v_topdocs:>7} │ {g_found:>12} │")

        print()

    # ── Kosten/Performance ──
    print("── Performance ──")
    print()
    n = len(all_ids)

    print(f"  {'Metrik':<35} {'vRAG':>15} {'graphRAG':>15}")
    print(f"  {'─'*35} {'─'*15} {'─'*15}")
    print(f"  {'Normen gefunden':35} {sum_v_top100}/{sum_expected} ({v_top100_pct}){'':<4} {sum_g_found}/{sum_expected} ({g_found_pct})")

    v_time_str = f"{sum_v_time:.1f}s"
    g_time_str = f"{sum_g_time:.0f}s" if sum_g_time else "—"
    print(f"  {'Gesamtzeit':35} {v_time_str:>15} {g_time_str:>15}")

    v_avg_time = f"{sum_v_time/n:.1f}s" if n else "—"
    g_avg_time = f"{sum_g_time/n:.0f}s" if n and sum_g_time else "—"
    print(f"  {'Ø Zeit pro Frage':35} {v_avg_time:>15} {g_avg_time:>15}")

    g_tools_str = f"{sum_g_tools}" if sum_g_tools else "—"
    print(f"  {'API Tool-Calls (total)':35} {'—':>15} {g_tools_str:>15}")

    g_tokens_str = f"{sum_g_tokens:,}" if sum_g_tokens else "—"
    print(f"  {'Tokens (total)':35} {'~3k (embed)':>15} {g_tokens_str:>15}")

    if n and sum_g_tools:
        print(f"  {'Ø Tool-Calls pro Frage':35} {'—':>15} {sum_g_tools/n:>15.1f}")

    # ── graphRAG Candidates ──
    if any(gr.get("candidates") for gr in graphrag_results.values()):
        print()
        print("── graphRAG Candidates (was gefunden wurde) ──")
        for qid in all_ids:
            gr = graphrag_results.get(qid, {})
            cands = gr.get("candidates", [])
            if cands:
                print(f"  {qid}:")
                for c in cands[:8]:
                    heading = c.get("heading", "")
                    print(f"    SR {c['sr']}  {c['eid']:<20} {heading}")
            else:
                print(f"  {qid}: keine Candidates")

    print()


def print_single(data: dict, system: str):
    """Gibt Ergebnisse eines einzelnen Systems aus."""
    print(f"\n{'='*70}")
    print(f"  {system} Cross-Law Ergebnisse")
    print(f"{'='*70}")
    print(f"  Datei: {data.get('_file', '?')}")
    print(f"  Fragen: {data.get('total_questions', len(data.get('results', [])))}")
    print(f"  Normen: {data.get('total_norms', '?')}")

    if system == "vRAG":
        print(f"  Top-100: {data.get('norms_in_top100', '?')}/{data.get('total_norms', '?')}")
        print(f"  Top-Docs: {data.get('norms_in_top_docs', '?')}/{data.get('total_norms', '?')}")
        if data.get("norms_in_answer"):
            print(f"  In Antwort: {data['norms_in_answer']}/{data['total_norms']}")
    else:
        print(f"  Gefunden: {data.get('norms_found', '?')}/{data.get('total_norms', '?')}")
        print(f"  Alle korrekt: {data.get('all_correct', '?')}/{data.get('total_questions', '?')}")

    for r in data.get("results", []):
        print(f"\n  {r.get('id', '?')}: ", end="")
        if system == "vRAG":
            print(f"Top100={r.get('n_in_top100', '?')}/{r.get('n_expected', '?')}  "
                  f"TopDocs={r.get('n_in_top_docs', '?')}/{r.get('n_expected', '?')}")
        else:
            print(f"Found={r.get('n_found', '?')}/{r.get('n_expected', '?')}  "
                  f"Tools={r.get('total_tool_calls', '?')}  "
                  f"Time={r.get('duration_s', '?')}s")

        for nr in r.get("norm_results", []):
            gesetz = nr.get("gesetz", nr.get("law", ""))
            artikel = nr.get("artikel", nr.get("article", ""))
            if system == "vRAG":
                rank = nr.get("best_rank", "—")
                sim = f"{nr['best_similarity']:.4f}" if nr.get("best_similarity") is not None else "—"
                top100 = "✓" if nr.get("in_top_100") else "✗"
                topdocs = "✓" if nr.get("in_top_docs") else "✗"
                print(f"    {gesetz:<8} {artikel:<20} Rang={rank:<6} Sim={sim} Top100:{top100} TopDoc:{topdocs}")
            else:
                found = "✓" if nr.get("found") else "✗"
                print(f"    {gesetz:<8} {artikel:<20} {found}")


def main():
    flags = [a for a in sys.argv[1:] if a.startswith("--")]
    vrag_only = "--vrag-only" in flags
    graphrag_only = "--graphrag-only" in flags

    vrag = load_vrag()
    graphrag = load_graphrag()

    if vrag_only or not graphrag:
        if vrag:
            print_single(vrag, "vRAG")
        else:
            print("FEHLER: Keine vRAG-Ergebnisse gefunden")
        return

    if graphrag_only or not vrag:
        if graphrag:
            print_single(graphrag, "graphRAG")
        else:
            print("FEHLER: Keine graphRAG-Ergebnisse gefunden")
        return

    # Beide vorhanden → Vergleich
    print_comparison(vrag, graphrag)


if __name__ == "__main__":
    main()
