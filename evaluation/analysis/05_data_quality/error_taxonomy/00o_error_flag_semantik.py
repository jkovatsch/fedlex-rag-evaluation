"""Beweis [1]: error=1 markiert abgebrochene Runs; alle Metriken in
solchen Zeilen sind synthetische Defaults, keine Messungen.

Aussage:
  Wenn beim Aufruf eines RAG-Systems eine Exception auftritt (Timeout,
  API-Fehler, Code-Bug), faengt run.py den Fehler ab und schreibt eine
  Zeile mit error=1 und festen Default-Werten fuer alle Metriken
  (recall=0.0, precision_*=0.0, hit=0, candidate_match=0,
  norm_distance=4, *_tokens=0, total_tool_calls=0, loops=0) in CSV+JSON.
  Im JSON wird zusaetzlich sources=[], answer="" und ein traceback-Feld
  geschrieben. Damit gilt: error=1 ist KEINE niedrige Performance-
  Messung, sondern fehlende Messung. Recall- und Precision-Auswertungen
  muessen error=0 voraussetzen.

Beweis erfolgt in drei unabhaengigen Spuren ueber dieselbe Aussage:
  (A) AST-Lesung von run.py liest die Defaults DIREKT aus dem
      except-Zweig - kein hardcodiertes Spiegeln.
  (B) all_results.csv: jede Zeile mit error=1 hat exakt die in (A)
      extrahierten Werte; jede Zeile mit error=0 hat NICHT durchgaengig
      Defaults (echte Verteilung).
  (C) Stichprobe der JSONs: error=1 -> sources leer, answer leer,
      traceback vorhanden; error=0 -> sources nicht leer.

Quellen:
  - Fedlex-RAG-Evaluation/evaluation/experiment/run.py (except-Block)
  - Fedlex-RAG-Evaluation/evaluation/results/runs/all_results.csv
  - Fedlex-RAG-Evaluation/evaluation/results/runs/**/*.json
"""
from __future__ import annotations

import ast
import json
import random
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve()
FEDLEX_RAG_EVAL = HERE.parents[4]
RUN_PY = FEDLEX_RAG_EVAL / "evaluation" / "experiment" / "run.py"
CSV    = FEDLEX_RAG_EVAL / "evaluation" / "results" / "runs" / "all_results.csv"
RUNS   = FEDLEX_RAG_EVAL / "evaluation" / "results" / "runs"

assert RUN_PY.exists(), RUN_PY
assert CSV.exists(),    CSV
assert RUNS.exists(),   RUNS


# =============================================================
# (A) AST-Lesung: Defaults direkt aus dem except-Zweig extrahieren
# =============================================================
print("=" * 70)
print("(A) Code-Beweis: AST-Lesung von run.py")
print("=" * 70)

tree = ast.parse(RUN_PY.read_text())


def _literal(node: ast.AST):
    """Versucht, einen AST-Knoten in seinen Python-Literalwert aufzuloesen."""
    try:
        return ast.literal_eval(node)
    except Exception:
        return None


def _find_except_blocks(node: ast.AST):
    for sub in ast.walk(node):
        if isinstance(sub, ast.ExceptHandler):
            yield sub


synthetic: dict[str, object] = {}
extra_keys: set[str] = set()
except_lineno: int | None = None

for handler in _find_except_blocks(tree):
    # row.update({...}) im except-Block suchen
    for stmt in ast.walk(handler):
        if (
            isinstance(stmt, ast.Call)
            and isinstance(stmt.func, ast.Attribute)
            and stmt.func.attr == "update"
            and isinstance(stmt.func.value, ast.Name)
            and stmt.func.value.id == "row"
            and stmt.args
            and isinstance(stmt.args[0], ast.Dict)
        ):
            d = stmt.args[0]
            for k_node, v_node in zip(d.keys, d.values):
                if not isinstance(k_node, ast.Constant):
                    continue
                key = k_node.value
                val = _literal(v_node)
                if val is not None or isinstance(v_node, ast.Constant):
                    synthetic[key] = val
                else:
                    extra_keys.add(key)
            except_lineno = handler.lineno

assert synthetic, "Konnte row.update({...}) im except-Block nicht finden."
assert "error" in synthetic and synthetic["error"] == 1, (
    f"except-Block setzt error nicht auf 1: {synthetic.get('error')!r}"
)

print(f"except-Block in run.py:Z.{except_lineno}")
print(f"Synthetische Defaults aus dem AST extrahiert ({len(synthetic)} Felder):")
for k, v in synthetic.items():
    print(f"  {k:24s} = {v!r}")
if extra_keys:
    print(f"Felder mit dynamischem Wert (uebersprungen): {sorted(extra_keys)}")


# =============================================================
# (B) Empirischer Beweis: CSV
# =============================================================
print()
print("=" * 70)
print("(B) Daten-Beweis: all_results.csv")
print("=" * 70)

df = pd.read_csv(CSV)
n_total = len(df)
n_err = int((df["error"] == 1).sum())
n_ok  = int((df["error"] == 0).sum())
print(f"Gesamt: {n_total}   error=1: {n_err}   error=0: {n_ok}")

# Nur literale, statische Defaults aus (A) gegen die CSV pruefen
checkable = {
    k: v for k, v in synthetic.items()
    if k in df.columns and isinstance(v, (int, float, str)) and k != "error_message"
}
err_rows = df[df["error"] == 1]
ok_rows  = df[df["error"] == 0]

failures: list[str] = []
print()
print("Pruefung pro Feld (alle error=1 Zeilen muessen Default tragen):")
for k, v in checkable.items():
    col = err_rows[k]
    if col.dtype.kind in "fi":
        match = (col == v).all()
    else:
        match = (col.astype(str) == str(v)).all()
    n_uniq = col.nunique(dropna=False)
    status = "OK" if match else "FEHLT"
    print(f"  {status:5s}  {k:24s} default={v!r:>10}  unique-in-error={n_uniq}")
    if not match:
        failures.append(f"error=1 hat nicht durchgaengig {k}={v}")

# Gegenprobe: error=0 darf NICHT durchgaengig dieselben Defaults haben
print()
print("Gegenprobe (error=0 darf NICHT konstant Defaults sein):")
for k in ("recall", "total_tokens", "total_duration_s"):
    if k in ok_rows.columns:
        n_uniq = ok_rows[k].nunique(dropna=False)
        ok = n_uniq > 1
        print(f"  {'OK' if ok else 'FEHLT':5s}  {k:24s} unique-in-ok={n_uniq}")
        if not ok:
            failures.append(f"error=0 zeigt keine Variation in {k}")


# =============================================================
# (C) Stichprobe: JSONs
# =============================================================
print()
print("=" * 70)
print("(C) JSON-Stichprobe")
print("=" * 70)

all_jsons = list(RUNS.rglob("*.json"))
random.seed(0)
sample_err: list[Path] = []
sample_ok:  list[Path] = []
for p in random.sample(all_jsons, min(len(all_jsons), 400)):
    try:
        d = json.loads(p.read_text())
    except Exception:
        continue
    if d.get("error") == 1 and len(sample_err) < 5:
        sample_err.append(p)
    elif d.get("error") == 0 and len(sample_ok) < 5:
        sample_ok.append(p)
    if len(sample_err) >= 5 and len(sample_ok) >= 5:
        break

print(f"Stichprobe error=1: {len(sample_err)}   error=0: {len(sample_ok)}")
print()

for p in sample_err:
    d = json.loads(p.read_text())
    has_tb     = "traceback" in d
    src_empty  = d.get("sources", None) == []
    ans_empty  = d.get("answer", None) == ""
    rel = p.relative_to(FEDLEX_RAG_EVAL)
    ok = has_tb and src_empty and ans_empty
    print(f"  {'OK' if ok else 'FEHLT':5s}  {rel}")
    print(f"         traceback={has_tb}  sources==[]:{src_empty}  answer=='':{ans_empty}")
    print(f"         error_message={d.get('error_message','')[:80]!r}")
    if not ok:
        failures.append(f"JSON {rel} verletzt error=1-Schema")

print()
for p in sample_ok:
    d = json.loads(p.read_text())
    src_nonempty = isinstance(d.get("sources"), list) and len(d["sources"]) > 0
    no_tb        = "traceback" not in d
    rel = p.relative_to(FEDLEX_RAG_EVAL)
    ok = src_nonempty and no_tb
    print(f"  {'OK' if ok else 'FEHLT':5s}  {rel}")
    print(f"         sources={len(d.get('sources') or [])}  traceback-absent={no_tb}")
    if not ok:
        failures.append(f"JSON {rel} verletzt error=0-Schema")


# =============================================================
# Resultat
# =============================================================
print()
print("=" * 70)
if failures:
    print(f"FEHLGESCHLAGEN ({len(failures)} Befund(e)):")
    for f in failures:
        print(f"  - {f}")
    sys.exit(1)

print("OK - error=1 ist konsequent als 'kein Messwert, synthetische Defaults'")
print("     implementiert (Code A), in der CSV durchgaengig durchgesetzt (B)")
print("     und in den JSONs durch sources=[]/answer=''/traceback ergaenzt (C).")
print("     Folgerung: Recall- und Precision-Auswertungen muessen error=0")
print("     voraussetzen, sonst werden Abbrueche als 0-Performance miszaehlt.")
