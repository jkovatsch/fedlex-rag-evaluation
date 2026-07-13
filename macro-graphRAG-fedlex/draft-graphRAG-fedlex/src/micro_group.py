"""
micro_group.py – Micro-Agent Group: Parallele Hierarchie-Traversierung
========================================================================
Baut die Gesetzeshierarchie deterministisch auf (via Präambel-Analyse)
und durchsucht alle Ebenen parallel mit unabhängigen Micro-Findern.

Beispiel: Frage zu HKSV (SR 730.010.1)
  → Ebene 0: HKSV durchsuchen
  → Ebene 1: EnV (SR 730.01) durchsuchen  (aus Präambel)
  → Ebene 2: EnG (SR 730.0) durchsuchen   (aus Präambel)
  → STOP: EnG verweist auf BV (SR 101)

Die Hierarchie wird OHNE LLM aufgebaut (get_preamble + search_law).
Nur die Artikel-Suche pro Gesetz verwendet einen LLM-Agent (Micro-Finder).

Input:  Frage + ELI-URI + XML-URL
Output: {"output", "tool_calls", "hierarchy_depth", "sub_agent_calls"}
"""

import re
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from google import genai
from src.tools_micro import get_preamble
from src.tools_macro import get_law_by_sr, get_law_metadata, find_sibling_laws
from src import micro_finder

MAX_HIERARCHY_DEPTH = 4


# ═══════════════════════════════════════════
# Hierarchie-Kette aufbauen (deterministisch)
# ═══════════════════════════════════════════

def _resolve_legal_base(base: dict) -> dict | None:
    """Löst eine einzelne Rechtsgrundlage zu ELI-URI + XML-URL auf.

    Strategie:
    1. Wenn target ein ELI-URI ist → get_law_metadata direkt
    2. Sonst: SR-Nummer extrahieren → exakte SPARQL-Suche
    """
    target = base.get("target", "")
    text = base.get("text", "")

    # BV überspringen
    if "SR 101" in text:
        return None

    # Strategie 1: Direkter ELI-Link
    if "/eli/cc/" in target:
        meta = get_law_metadata(target)
        if meta and meta.get("xml_url"):
            return meta

    # Strategie 2: SR-Nummer extrahieren → exakte Suche
    m = re.search(r'SR\s+([\d.]+)', text)
    if m:
        sr = m.group(1)
        if sr == "101":
            return None
        meta = get_law_by_sr(sr)
        if meta:
            return meta

    return None


def _build_hierarchy_chain(eli_uri: str, xml_url: str, sr_number: str = "?",
                           verbose: bool = False, label: str = "") -> list[dict]:
    """
    Baut die Gesetzeshierarchie deterministisch auf.
    Liest den Ingress jeder Ebene und folgt den Rechtsgrundlagen.
    Wenn die Kette bei der BV endet (Top-Level-Bundesgesetz), werden
    Geschwister-Gesetze über die SR-Taxonomie entdeckt.

    Returns: Liste von {eli, xml_url, sr_number, depth, sibling}
    """
    chain = [{"eli": eli_uri, "xml_url": xml_url, "sr_number": sr_number, "depth": 0, "sibling": False}]
    visited = {eli_uri}

    current_eli = eli_uri
    current_xml = xml_url
    reached_bv = False

    for depth in range(1, MAX_HIERARCHY_DEPTH + 1):
        try:
            preamble = get_preamble(current_eli, current_xml)
        except Exception:
            break

        legal_bases = preamble.get("legal_bases", [])
        if not legal_bases:
            break

        # Prüfe ob eine der Rechtsgrundlagen die BV ist
        for base in legal_bases:
            text = base.get("text", "")
            if "SR 101" in text or "Bundesverfassung" in text:
                reached_bv = True
                break

        # Erstes auflösbares übergeordnetes Gesetz nehmen
        parent_meta = None
        for base in legal_bases:
            parent_meta = _resolve_legal_base(base)
            if parent_meta and parent_meta["eli"] not in visited:
                break
            parent_meta = None

        if not parent_meta:
            break

        visited.add(parent_meta["eli"])
        chain.append({
            "eli": parent_meta["eli"],
            "xml_url": parent_meta["xml_url"],
            "sr_number": parent_meta.get("sr_number", "?"),
            "depth": depth,
            "sibling": False,
        })

        current_eli = parent_meta["eli"]
        current_xml = parent_meta["xml_url"]

    # Geschwister-Suche: Nur wenn die Kette nur 1 Element hat (Top-Level-Bundesgesetz
    # direkt unter BV). Dann hat der Macro-Finder evtl. das falsche Gesetz im selben
    # Rechtsgebiet gefunden (z.B. StromVG statt EnG). Bei Verordnungen (Kette > 1)
    # ist das übergeordnete Gesetz bereits in der Kette → keine Geschwister nötig.
    if reached_bv and len(chain) == 1:
        top_law = chain[0]
        siblings = find_sibling_laws(top_law["eli"])
        for sib in siblings:
            if sib["eli"] not in visited:
                visited.add(sib["eli"])
                chain.append({
                    "eli": sib["eli"],
                    "xml_url": sib["xml_url"],
                    "sr_number": sib.get("sr_number", "?"),
                    "depth": 0,  # Gleiche Tiefe wie das Top-Gesetz
                    "sibling": True,
                })
                if verbose:
                    _lbl = f"\033[2m{label}\033[0m " if label else ""
                    print(f"        {_lbl}\033[2m+ Sibling: SR {sib.get('sr_number', '?')}\033[0m")

    return chain


# ═══════════════════════════════════════════
# Micro-Finder parallel ausführen
# ═══════════════════════════════════════════

def _build_micro_prompt(question: str, law: dict) -> str:
    """Baut den Prompt für einen einzelnen Micro-Finder."""
    return (
        f"{question}\n\n"
        f"Gesetz: SR {law['sr_number']}\n"
        f"ELI-URI: {law['eli']}\n"
        f"XML-URL: {law['xml_url']}"
    )


def run(question: str, eli_uri: str, xml_url: str, client: genai.Client,
        sr_number: str = "?", verbose: bool = False, label: str = "") -> dict:
    """
    Führt die Micro-Agent Group aus:
    1. Hierarchie deterministisch aufbauen (get_preamble + SPARQL)
    2. Micro-Finder parallel für jede Ebene starten
    3. Ergebnisse gesammelt zurückgeben

    Returns:
        {
            "output": str,            # Alle Ergebnisse formatiert
            "tool_calls": int,        # Total Tool-Calls über alle Micro-Finder
            "hierarchy_depth": int,   # Anzahl Ebenen in der Hierarchie
            "sub_agent_calls": list,  # Log aller Micro-Finder-Aufrufe
        }
    """
    # 0. Sicherstellen dass wir die aktuelle (in Kraft) Version verwenden
    #    Der Orchestrator kann über get_law_versions() eine alte URL wählen.
    if sr_number and sr_number != "?":
        meta = get_law_by_sr(sr_number)
        if meta and meta.get("xml_url") and meta["xml_url"] != xml_url:
            if verbose:
                _lbl = f"\033[2m{label}\033[0m " if label else ""
                print(f"        {_lbl}\033[2mURL-Korrektur: {sr_number} \u2192 aktuelle Version\033[0m")
            xml_url = meta["xml_url"]
            eli_uri = meta.get("eli", eli_uri)
    else:
        meta = get_law_metadata(eli_uri)
        if meta and meta.get("xml_url") and meta["xml_url"] != xml_url:
            if verbose:
                _lbl = f"\033[2m{label}\033[0m " if label else ""
                print(f"        {_lbl}\033[2mURL-Korrektur: {eli_uri[-30:]} \u2192 aktuelle Version\033[0m")
            xml_url = meta["xml_url"]

    # 1. Hierarchie aufbauen
    chain = _build_hierarchy_chain(eli_uri, xml_url, sr_number, verbose=verbose, label=label)

    if verbose:
        _lbl = f"\033[2m{label}\033[0m " if label else ""
        for law in chain:
            if law.get("sibling"):
                pass  # already printed above
            else:
                print(f"        {_lbl}\033[2mDepth {law['depth']}: SR {law['sr_number']}\033[0m")

    # 2. Micro-Finder parallel für jede Ebene starten
    results = []
    total_tool_calls = 0
    total_input_tokens = 0
    total_output_tokens = 0
    sub_agent_calls = []

    if len(chain) == 1:
        # Nur ein Gesetz (Bundesgesetz) → direkt aufrufen
        prompt = _build_micro_prompt(question, chain[0])
        result = micro_finder.run(prompt, client)
        total_tool_calls += result["tool_calls"]
        usage = result.get("usage", {})
        total_input_tokens += usage.get("input_tokens", 0)
        total_output_tokens += usage.get("output_tokens", 0)
        sub_agent_calls.append({
            "agent": "micro",
            "law": f"SR {chain[0]['sr_number']}",
            "depth": 0,
            "input": prompt,
            "output": result["output"],
            "tool_calls": result["tool_calls"],
            "tool_log": result.get("tool_log", []),
        })
        results.append({"depth": 0, "law": chain[0], "result": result})
    else:
        # Mehrere Ebenen → parallel durchsuchen
        with ThreadPoolExecutor(max_workers=len(chain)) as pool:
            futures = {}
            for law in chain:
                prompt = _build_micro_prompt(question, law)
                future = pool.submit(micro_finder.run, prompt, client)
                futures[future] = {"law": law, "prompt": prompt}

            for future in as_completed(futures):
                meta = futures[future]
                law = meta["law"]
                try:
                    result = future.result()
                except Exception as e:
                    result = {"interaction_id": "", "output": f"⚠️ Fehler: {e}", "tool_calls": 0}

                total_tool_calls += result["tool_calls"]
                usage = result.get("usage", {})
                total_input_tokens += usage.get("input_tokens", 0)
                total_output_tokens += usage.get("output_tokens", 0)
                sub_agent_calls.append({
                    "agent": "micro",
                    "law": f"SR {law['sr_number']}",
                    "depth": law["depth"],
                    "input": meta["prompt"],
                    "output": result["output"],
                    "tool_calls": result["tool_calls"],
                    "tool_log": result.get("tool_log", []),
                })
                results.append({"depth": law["depth"], "law": law, "result": result})

    # 3. Ergebnisse nach Tiefe sortieren und formatieren
    results.sort(key=lambda r: r["depth"])

    output_parts = []
    if len(results) == 1:
        output_parts.append(results[0]["result"]["output"])
    else:
        sibling_count = sum(1 for r in results if r["law"].get("sibling"))
        depth_count = len(results) - sibling_count
        label = f"Hierarchie-Suche über {depth_count} Ebenen"
        if sibling_count:
            label += f" + {sibling_count} Geschwister-Gesetze"
        output_parts.append(f"{label}:\n")
        for r in results:
            law = r["law"]
            if law.get("sibling"):
                prefix = "Geschwister"
            else:
                prefix = f"Ebene {r['depth']}"
            output_parts.append(
                f"--- {prefix}: SR {law['sr_number']} ---\n"
                f"{r['result']['output']}\n"
            )

    return {
        "output": "\n".join(output_parts),
        "tool_calls": total_tool_calls,
        "hierarchy_depth": len(chain),
        "sub_agent_calls": sub_agent_calls,
        "usage": {"input_tokens": total_input_tokens, "output_tokens": total_output_tokens, "total_tokens": total_input_tokens + total_output_tokens},
    }
