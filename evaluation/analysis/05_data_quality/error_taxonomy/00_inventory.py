"""00 — Inventur (read-only, wertungsfrei).

Zaehlt, was im Run-Verzeichnis liegt. Keine Klassifikation, keine Bewertung.
"""
import json
import re
from pathlib import Path
from collections import Counter

from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[4]  # Fedlex-RAG-Evaluation/
RUNS = ROOT / "evaluation" / "results" / "runs"

console = Console()


def load() -> list[dict]:
    out: list[dict] = []
    for f in RUNS.rglob("*.json"):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        out.append(d)
    return out


def level_of(rid: str) -> str:
    if "cross_law" in rid:
        return "cross_law"
    if "enG" in rid:
        return "enG"
    return "?"


def main() -> None:
    records = load()
    console.rule(f"[bold]Inventur[/bold]  {RUNS.relative_to(ROOT)}")
    console.print(f"JSON-Dateien insgesamt: [bold]{len(records)}[/bold]")

    has_qid = [r for r in records if r.get("question_id")]
    no_qid = [r for r in records if not r.get("question_id")]
    console.print(f"  Frage-Datensätze (question_id gesetzt): [bold]{len(has_qid)}[/bold]")
    console.print(f"  Aggregat/Sonstige (kein question_id):   [bold]{len(no_qid)}[/bold]\n")

    # System × Modell × Level
    sml = Counter(
        (r.get("system", "?"), r.get("model", "?"), level_of(r.get("run_id", "")))
        for r in has_qid
    )
    t = Table(title="Frage-Datensätze pro System × Modell × Level")
    t.add_column("System")
    t.add_column("Modell")
    t.add_column("Level")
    t.add_column("n", justify="right")
    for (s, m, lvl), n in sorted(sml.items()):
        t.add_row(s, m, lvl, str(n))
    console.print(t)

    # Vorhandene Run-Nummern
    runs_per: dict[tuple, set[int]] = {}
    for r in has_qid:
        rid = r.get("run_id", "")
        m = re.search(r"_r(\d+)$", rid)
        if not m:
            continue
        key = (r.get("system", "?"), r.get("model", "?"), level_of(rid))
        runs_per.setdefault(key, set()).add(int(m.group(1)))

    t2 = Table(title="Vorhandene Run-Nummern pro System × Modell × Level")
    t2.add_column("System")
    t2.add_column("Modell")
    t2.add_column("Level")
    t2.add_column("Runs")
    t2.add_column("#", justify="right")
    for k in sorted(runs_per):
        rs = sorted(runs_per[k])
        t2.add_row(k[0], k[1], k[2], ",".join(map(str, rs)), str(len(rs)))
    console.print(t2)

    # Distinkte question_id pro System × Level
    qids: dict[tuple, set[str]] = {}
    for r in has_qid:
        key = (r.get("system", "?"), level_of(r.get("run_id", "")))
        qids.setdefault(key, set()).add(r.get("question_id"))

    t3 = Table(title="Distinkte question_id pro System × Level")
    t3.add_column("System")
    t3.add_column("Level")
    t3.add_column("# question_ids", justify="right")
    for k in sorted(qids):
        t3.add_row(k[0], k[1], str(len(qids[k])))
    console.print(t3)

    # Feld-Belegung
    keycount: Counter[str] = Counter()
    for r in has_qid:
        keycount.update(r.keys())
    n = max(len(has_qid), 1)
    t4 = Table(title="Feld-Belegung in Frage-Datensätzen (Top 25)")
    t4.add_column("Key")
    t4.add_column("Belegt in n", justify="right")
    t4.add_column("Quote", justify="right")
    for k, c in keycount.most_common(25):
        t4.add_row(k, str(c), f"{c / n:.0%}")
    console.print(t4)

    # Schema-Konsistenz: alle Frage-Datensätze gleiche Keys?
    keysets = {frozenset(r.keys()) for r in has_qid}
    console.rule("[bold]Schema-Konsistenz")
    if len(keysets) == 1:
        console.print("[green]Alle Frage-Datensätze haben identisches Key-Set.[/green]")
    else:
        console.print(f"[yellow]{len(keysets)} unterschiedliche Key-Sets gefunden.[/yellow]")
        ref = max(keysets, key=len)
        for ks in keysets:
            if ks == ref:
                continue
            missing = ref - ks
            extra = ks - ref
            console.print(f"  Δ vs. größtes Set: -{sorted(missing)}  +{sorted(extra)}")

    # Legende
    legend = {
        "run_id":              ("Eindeutige Run-Kennung", "experiment/run.py CSV_COLUMNS"),
        "experiment":          ("Name der YAML-Konfiguration", "experiments/*.yaml"),
        "system":              ("RAG-System (micro-/macro- × vRAG/graphRAG)", "experiment/run.py SYSTEMS"),
        "model":               ("flash | lite", "experiment/run.py MODELS"),
        "model_name":          ("Voller Modell-ID (gemini-3-flash-preview …)", "config.py LLM_PRIMARY/LLM_LITE"),
        "questions_file":      ("Pfad zum Fragenkatalog", "question/*.json"),
        "question_id":         ("ID der Frage (z. B. CL-S2-01, Q-04-A)", "question/*.json"),
        "level":               ("Schwierigkeits-/Sprachniveau (A/B/C/D)", "question/*.json"),
        "question":            ("Frage-Text", "question/*.json"),
        "hit":                 ("1 wenn Ground-Truth vollständig getroffen", "experiment/run.py _evaluate"),
        "candidate_match":     ("1 wenn mind. eine GT-Norm gefunden", "experiment/run.py _evaluate"),
        "norm_distance":       ("Ordinale Distanz {0,1,3,4} zur GT", "experiment/run.py _evaluate"),
        "recall":              ("matched/expected GT-Normen", "experiment/run.py _evaluate"),
        "precision_law":       ("Anteil korrekter Erlasse in Quellen", "experiment/run.py _evaluate"),
        "precision_art":       ("Anteil korrekter (sr,eid)-Paare", "experiment/run.py _evaluate"),
        "matched_norms":       ("Liste der getroffenen GT-Normen (JSON)", "experiment/run.py _evaluate"),
        "expected_norms_count":("Anzahl GT-Normen", "experiment/run.py _evaluate"),
        "rank":                ("vRAG: Rang der ersten relevanten Norm", "experiment/run.py vRAG-Pfad"),
        "cosine_similarity":   ("vRAG: Kosinus-Ähnlichkeit Top-1", "experiment/run.py vRAG-Pfad"),
        "hit_at_k":            ("vRAG: 1 wenn GT in Top-k", "experiment/run.py vRAG-Pfad"),
        "total_tokens":        ("Gesamt-Tokenverbrauch", "google-genai usage"),
        "input_tokens":        ("Input-Tokens", "google-genai usage"),
        "output_tokens":       ("Output-Tokens", "google-genai usage"),
        "total_duration_s":    ("Wanduhr-Dauer der Frage", "experiment/run.py timing"),
        "total_tool_calls":    ("Anzahl Tool-Aufrufe (Agent)", "Agenten-Pipeline"),
        "loops":               ("Anzahl Reasoning-Loops", "Agenten-Pipeline"),
        "error":               ("0 = ok, 1 = Pipeline-Abbruch", "experiment/run.py except-Branch"),
        "error_message":       ("Freitext-Fehlermeldung (TIMEOUT/Exception)", "experiment/run.py except-Branch"),
        "timestamp":           ("ISO-Zeitstempel", "experiment/run.py"),
        "sources":             ("Liste {sr, eid, heading, eli, in_force}", "Agenten-Output / Retriever"),
        "ground_truth":        ("Erwartete Normen aus Fragenkatalog", "question/*.json"),
        "answer":              ("Generierte Antwort des Modells", "Agenten-Output"),
        "tool_log":            ("Trace der Tool-Aufrufe", "Agenten-Output"),
        "usage_by_agent":      ("Tokenverbrauch pro Sub-Agent", "Agenten-Output"),
    }
    t5 = Table(title="Legende — Feld → Bedeutung → Quelle")
    t5.add_column("Key")
    t5.add_column("Bedeutung")
    t5.add_column("Quelle")
    for k in sorted(keycount):
        bed, src = legend.get(k, ("(nicht dokumentiert)", "—"))
        t5.add_row(k, bed, src)
    console.print(t5)


if __name__ == "__main__":
    main()

