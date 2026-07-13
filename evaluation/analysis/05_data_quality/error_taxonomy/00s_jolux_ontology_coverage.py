"""00s — JOLux-Ontologie-Coverage der 12 Werkzeuge (Macro-Graph-RAG).

Forschungsfrage:
  Wie selektiv ist die in dieser Arbeit gewaehlte JOLux-Werkzeugschicht
  gegenueber dem publizierten JOLux-Vokabular?

Drei Sichten (alle empirisch, nicht-zirkulaer):

  (S1) Vokabular-Inventar via SPARQL gegen den Fedlex-Endpoint.
       Wir fragen die *Ontologie-Deklarationen* (nicht die Instanz-Triples,
       die Query waere zu schwer):
         - owl:Class im jolux-Namespace
         - owl:ObjectProperty im jolux-Namespace
         - owl:DatatypeProperty im jolux-Namespace
       Damit erhalten wir die offiziell deklarierte Maechtigkeit der
       JOLux-Ontologie als Bezugsmenge.

  (S2) Werkzeug-Referenzen via Regex-Scan ueber jolux_tools.py:
       Welche jolux-Klassen und -Properties tauchen in den SPARQL-Queries
       der 12 Werkzeuge auf? Klassifikation per Konvention:
       PascalCase => Klasse, camelCase => Property.

  (S3) Coverage = |Werkzeug-Referenzen| / |Vokabular-Inventar|.

Asserts pruefen *Richtungen*, keine exakten Punktwerte:
  (A1) jolux_tools.py referenziert >= 10 jolux-Klassen.
  (A2) jolux_tools.py referenziert >= 30 jolux-Properties.
  (A3) Property-Coverage < 20%: die Werkzeugschicht nutzt eine *schmale*
       Auswahl der publizierten Properties. Damit ist der Befund
       "gezielte Kuration statt Vollabdeckung" empirisch unterlegt.
  (A4) jolux_tools.py implementiert genau 12 oeffentliche Werkzeuge
       (per AST), passend zur Beschreibung "12 JOLux-Tools" in Kapitel 4.

Quellen (Live, keine lokalen Caches):
  - https://fedlex.data.admin.ch/sparqlendpoint
  - macro-graphRAG-fedlex/src/backend/jolux_tools.py
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

import requests

HERE = Path(__file__).resolve()
FEDLEX_RAG_EVAL = HERE.parents[4]
JOLUX_TOOLS = (
    FEDLEX_RAG_EVAL
    / "macro-graphRAG-fedlex"
    / "src"
    / "backend"
    / "jolux_tools.py"
)

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
JOLUX_NS = "http://data.legilux.public.lu/resource/ontology/jolux#"

OWL_CLASS = "http://www.w3.org/2002/07/owl#Class"
OWL_OBJ_PROP = "http://www.w3.org/2002/07/owl#ObjectProperty"
OWL_DATA_PROP = "http://www.w3.org/2002/07/owl#DatatypeProperty"


def _sparql(query: str, timeout: int = 60) -> list[dict]:
    headers = {
        "Accept": "application/sparql-results+json",
        "User-Agent": "ansV-research/1.0",
    }
    res = requests.post(
        SPARQL_ENDPOINT,
        data={"query": query},
        headers=headers,
        timeout=timeout,
    )
    res.raise_for_status()
    return res.json().get("results", {}).get("bindings", [])


def fetch_uris(rdf_type: str) -> set[str]:
    query = (
        f"SELECT DISTINCT ?x WHERE {{ ?x a <{rdf_type}> . "
        f'FILTER(STRSTARTS(STR(?x), "{JOLUX_NS}")) }}'
    )
    rows = _sparql(query)
    return {b["x"]["value"].split("#")[-1] for b in rows}


def parse_tool_references() -> tuple[set[str], set[str], list[str]]:
    """Scan jolux_tools.py for `jolux:Foo` tokens and public function names."""
    text = JOLUX_TOOLS.read_text()
    tokens = set(re.findall(r"jolux:([A-Za-z][A-Za-z0-9_]*)", text))
    classes = {t for t in tokens if t[0].isupper()}
    props = {t for t in tokens if t[0].islower()}

    tree = ast.parse(text)
    pub_funcs = sorted(
        node.name
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and not node.name.startswith("_")
    )
    return classes, props, pub_funcs


def main() -> None:
    print("=" * 72)
    print("(S1) JOLux-Vokabular live vom SPARQL-Endpunkt (Ontologie-Deklarationen)")
    print("=" * 72)
    try:
        all_classes = fetch_uris(OWL_CLASS)
        all_obj_props = fetch_uris(OWL_OBJ_PROP)
        all_data_props = fetch_uris(OWL_DATA_PROP)
    except Exception as exc:  # noqa: BLE001
        print(f"FEHLER: SPARQL-Abruf fehlgeschlagen: {exc}", file=sys.stderr)
        sys.exit(2)

    all_props = all_obj_props | all_data_props
    print(f"  owl:Class            : {len(all_classes)}")
    print(f"  owl:ObjectProperty   : {len(all_obj_props)}")
    print(f"  owl:DatatypeProperty : {len(all_data_props)}")
    print(f"  Properties (Union)   : {len(all_props)}")

    print()
    print("=" * 72)
    print("(S2) Referenzen in macro-graphRAG-fedlex/src/backend/jolux_tools.py")
    print("=" * 72)
    used_classes, used_props, pub_funcs = parse_tool_references()
    print(f"  oeffentliche Werkzeug-Funktionen: {len(pub_funcs)}")
    for fn in pub_funcs:
        print(f"    - {fn}()")
    print(f"  referenzierte jolux-Klassen ({len(used_classes)}):")
    print(f"    {sorted(used_classes)}")
    print(f"  referenzierte jolux-Properties ({len(used_props)}):")
    print(f"    {sorted(used_props)}")

    print()
    print("=" * 72)
    print("(S3) Coverage")
    print("=" * 72)
    cov_classes = (
        len(used_classes & all_classes) / len(all_classes) if all_classes else 0.0
    )
    cov_props = (
        len(used_props & all_props) / len(all_props) if all_props else 0.0
    )
    print(
        f"  Klassen-Coverage:    "
        f"{len(used_classes & all_classes)}/{len(all_classes)} "
        f"({cov_classes:.1%})"
    )
    print(
        f"  Property-Coverage:   "
        f"{len(used_props & all_props)}/{len(all_props)} "
        f"({cov_props:.1%})"
    )
    miss_c = sorted(used_classes - all_classes)
    miss_p = sorted(used_props - all_props)
    if miss_c:
        print(
            f"  Hinweis: {len(miss_c)} referenzierte Klasse(n) "
            f"nicht in owl:Class deklariert: {miss_c}"
        )
    if miss_p:
        print(
            f"  Hinweis: {len(miss_p)} referenzierte Property(s) "
            f"nicht als owl:Object/DatatypeProperty deklariert: {miss_p}"
        )

    print()
    print("=" * 72)
    print("Asserts")
    print("=" * 72)

    assert len(used_classes) >= 10, (
        f"(A1) erwartet >= 10 jolux-Klassen in jolux_tools.py, "
        f"gefunden {len(used_classes)}"
    )
    print(f"  (A1) used_classes >= 10          ... OK ({len(used_classes)})")

    assert len(used_props) >= 30, (
        f"(A2) erwartet >= 30 jolux-Properties in jolux_tools.py, "
        f"gefunden {len(used_props)}"
    )
    print(f"  (A2) used_props   >= 30          ... OK ({len(used_props)})")

    assert cov_props < 0.20, (
        f"(A3) erwartet Property-Coverage < 20% (gezielte Kuration), "
        f"gefunden {cov_props:.1%}"
    )
    print(f"  (A3) prop-coverage < 20%         ... OK ({cov_props:.1%})")

    assert len(pub_funcs) == 12, (
        f"(A4) erwartet genau 12 oeffentliche Werkzeuge in jolux_tools.py, "
        f"gefunden {len(pub_funcs)}"
    )
    print(f"  (A4) public tools  == 12         ... OK ({len(pub_funcs)})")

    print()
    print("Alle Asserts erfuellt.")


if __name__ == "__main__":
    main()
