"""Beweis [2]: Alle 218 abgebrochenen Runs (error=1) sind Latenz-Abbrueche.

Aussage:
  Die in der CSV protokollierten 218 error=1-Zeilen tragen ausschliesslich
  Fehlermeldungen aus dem Latenz-Spektrum: globaler Pipeline-Timeout
  (Framework-Cap 360s), Sub-Agent-Timeout (Gemini-API antwortet nicht
  innerhalb von 120s) oder DEADLINE_EXCEEDED (Server-seitiger 504er).
  Es kommen keine inhaltlichen Fehler (z.B. KeyError, Parsing,
  ChromaDB-Down) vor. Damit ist die Begruendung im Thesis-Kapitel
  "Auswertungsbasis" - dass Abbrueche pipeline-exogen sind und das
  Filtern aus Recall/Precision content-blind ist - belastbar.

Vorgehen (nicht-zirkulaer):
  Wir definieren drei *konzeptuelle* Latenz-Klassen ueber Regex auf
  Schluessel-Tokens (TIMEOUT, "nicht geantwortet", DEADLINE_EXCEEDED).
  Diese Tokens entstammen dem Latenz-Wortfeld, nicht einer hardcodierten
  Liste der vorhandenen Meldungen. Anschliessend pruefen wir:
   (a) Jede vorkommende Meldung passt auf genau eine Klasse.
   (b) Die Summen der Klassen-Treffer ergeben exakt n(error=1).
   (c) Keine Meldung bleibt uebrig.
  Die ausgewiesene Klassentabelle ist das Resultat dieser Klassifikation,
  kein vorgegebenes Soll.

Quelle:
  - Fedlex-RAG-Evaluation/evaluation/results/runs/all_results.csv
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve()
FEDLEX_RAG_EVAL = HERE.parents[4]
CSV = FEDLEX_RAG_EVAL / "evaluation" / "results" / "runs" / "all_results.csv"
assert CSV.exists(), CSV

# Latenz-Klassen ueber konzeptuelle Token. Die Patterns sprechen ueber
# Latenz-Symptome (Pipeline-Cap, ausbleibende API-Antwort, Server-
# Deadline), nicht ueber konkrete Meldungstexte aus der Datei.
LATENCY_CLASSES: list[tuple[str, re.Pattern[str]]] = [
    ("pipeline_timeout (Framework-Cap)",
     re.compile(r"^TIMEOUT nach \d+s$", re.IGNORECASE)),
    ("agent_timeout (Gemini-API antwortet nicht)",
     re.compile(r"nicht geantwortet", re.IGNORECASE)),
    ("server_deadline (HTTP 504 DEADLINE_EXCEEDED)",
     re.compile(r"DEADLINE_EXCEEDED|\b504\b", re.IGNORECASE)),
]

df = pd.read_csv(CSV)
err = df[df["error"] == 1].copy()
n_err = len(err)
print(f"error=1-Zeilen in CSV: {n_err}")
print(f"unique error_message: {err['error_message'].nunique()}")
print()

# Klassifikation
def classify(msg: str) -> list[str]:
    hits = [name for name, pat in LATENCY_CLASSES if pat.search(msg or "")]
    return hits

err["classes"] = err["error_message"].fillna("").map(classify)

# (a) Eindeutigkeit: jede Meldung trifft genau eine Klasse
multi = err[err["classes"].map(len) > 1]
none_ = err[err["classes"].map(len) == 0]

# Klassen-Auszaehlung
counts: dict[str, int] = {name: 0 for name, _ in LATENCY_CLASSES}
for cls_list in err["classes"]:
    for c in cls_list:
        counts[c] += 1

print("Klassentabelle (rein durch Regex auf Latenz-Token gewonnen):")
for name in counts:
    print(f"  {counts[name]:4d}  {name}")
print(f"  ----")
print(f"  {sum(counts.values()):4d}  Summe")
print()

# Detail je Meldung
print("Pro distinct error_message:")
g = (err.groupby("error_message")
        .agg(n=("error_message", "size"),
             classes=("classes", lambda s: sorted({c for cl in s for c in cl}))))
for msg, row in g.iterrows():
    cls = row["classes"]
    label = cls[0] if len(cls) == 1 else ("MEHRDEUTIG" if cls else "UNGEMATCHT")
    short = (msg[:75] + "...") if len(str(msg)) > 78 else msg
    print(f"  [{label}]  n={row['n']}  msg={short!r}")

# Asserts
failures: list[str] = []
if len(multi):
    failures.append(f"{len(multi)} Meldungen passen auf >1 Klasse (Patterns nicht disjunkt).")
if len(none_):
    failures.append(f"{len(none_)} Meldungen fallen aus dem Latenz-Schema heraus.")
    for msg, n in none_["error_message"].value_counts().items():
        failures.append(f"   - n={n}: {msg!r}")
if sum(counts.values()) != n_err:
    failures.append(
        f"Summe der Klassen ({sum(counts.values())}) != n(error=1) ({n_err})."
    )

print()
print("=" * 70)
if failures:
    print("FEHLGESCHLAGEN:")
    for f in failures:
        print(f"  - {f}")
    sys.exit(1)

print(f"OK - alle {n_err} error=1-Zeilen sind eindeutig einer Latenz-Klasse")
print(f"     zugeordnet (Pipeline-Cap / Agent-Antwort-Ausbleiben / 504).")
print(f"     Keine inhaltliche Exception in der Stichprobe.")
print(f"     Folgerung: das Filtern von error=1 aus Recall/Precision ist")
print(f"     content-blind und pipeline-exogen.")
