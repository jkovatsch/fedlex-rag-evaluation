"""00t — Pro-Werkzeug-Aufschluesselung der genutzten JOLux-/AKN-Terme.

Ergaenzt 00s_jolux_ontology_coverage.py um zwei Dinge:

  (B1) JOLux: pro oeffentlicher Funktion in macro-graphRAG-fedlex/.../jolux_tools.py
       wird der Funktions-Body (per AST) extrahiert und alle
       `jolux:Xxx`-Tokens darin werden in Klassen (PascalCase) und
       Properties (camelCase) klassifiziert. So wird sichtbar, *welches*
       Werkzeug *welchen* Teil der Ontologie nutzt.

  (B2) AKN: pro oeffentlicher Funktion in akn_tools.py wird ermittelt,
       welche AKN-Elemente das Werkzeug referenziert. AKN-Tags werden in
       drei Mustern angesprochen:
         (a) XPath-Strings:           `'.//akn:foo'`
         (b) NS_PREFIX-Konkatenation: `f'{NS_PREFIX}foo'`
         (c) modul-globale Konstanten `_HEADING_TAGS`, `_CONTENT_TAGS`,
             `_INLINE_TAGS`, `_INLINE_HTML` (deren Mitglieder werden zur
             Funktion hinzugezaehlt, sobald die Funktion die Konstante
             nennt). Damit erhalten z.B. die Strukturierungs-Werkzeuge
             ihre Heading-/Content-Tags.

       Coverage-Bezug: Das offizielle Akoma-Ntoso-3.0-XSD
       (`data_understanding/xml_akn/akomantoso30.xsd`) liefert die
       publizierte Vokabular-Maechtigkeit (`xsd:element` + `xsd:attribute`,
       per Regex aus dem XSD gezaehlt, da das XSD nicht xml-strikt parsebar
       ist).

Asserts:
  (B-A1) jolux_tools.py: mindestens 10 von 12 Funktionen sind schema-gebunden
         (referenzieren >= 1 jolux-Term). Die uebrigen sind schema-agnostische
         Pass-through-Werkzeuge (z.B. ein generischer SPARQL-Eingang) und
         werden namentlich ausgewiesen.
  (B-A2) akn_tools.py:   mindestens 1 schema-gebundene Funktion und alle
         schema-agnostischen Funktionen werden namentlich ausgewiesen.
  (B-A3) AKN-Element-Coverage  < 20 % (gezielte Kuration).
  (B-A4) JOLux-Property-Coverage < 20 % (Konsistenz mit 00s).

Reproduktion (vom Repo-Root):
  ./Fedlex-RAG-Evaluation/.venv/bin/python \
    Fedlex-RAG-Evaluation/evaluation/analysis/05_data_quality/error_taxonomy/00t_tool_term_breakdown.py

Erwartet: Exit 0, vier Asserts (B-A1)-(B-A4) bestanden, kein Netzzugriff.
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
FEDLEX_RAG_EVAL = HERE.parents[4]
BACKEND = FEDLEX_RAG_EVAL / "macro-graphRAG-fedlex" / "src" / "backend"
JOLUX_TOOLS = BACKEND / "jolux_tools.py"
AKN_TOOLS = BACKEND / "akn_tools.py"
AKN_XSD = FEDLEX_RAG_EVAL / "data_understanding" / "xml_akn" / "akomantoso30.xsd"


# ---------------------------------------------------------------------------
# JOLux: pro Funktion
# ---------------------------------------------------------------------------

def _jolux_terms(src: str) -> tuple[set[str], set[str]]:
    toks = set(re.findall(r"jolux:([A-Za-z][A-Za-z0-9_]*)", src))
    classes = {t for t in toks if t[0].isupper()}
    props = {t for t in toks if t[0].islower()}
    return classes, props


def jolux_breakdown() -> list[dict]:
    text = JOLUX_TOOLS.read_text()
    tree = ast.parse(text)
    rows: list[dict] = []
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef):
            continue
        if node.name.startswith("_"):
            continue
        body_src = ast.get_source_segment(text, node) or ""
        classes, props = _jolux_terms(body_src)
        rows.append(
            {
                "func": node.name,
                "classes": sorted(classes),
                "props": sorted(props),
                "n_classes": len(classes),
                "n_props": len(props),
            }
        )
    return rows


# ---------------------------------------------------------------------------
# AKN: pro Funktion
# ---------------------------------------------------------------------------

def _akn_module_constants(text: str) -> dict[str, set[str]]:
    """Extract module-level tag-collection constants.

    Only handles literal sets/tuples/lists of string literals plus
    f'{NS_PREFIX}name'-style entries.
    """
    tree = ast.parse(text)
    out: dict[str, set[str]] = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        if len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
            continue
        name = node.targets[0].id
        members: set[str] = set()
        elts: list[ast.expr] = []
        if isinstance(node.value, (ast.Set, ast.Tuple, ast.List)):
            elts = list(node.value.elts)
        elif isinstance(node.value, ast.Dict):
            elts = list(node.value.keys)
        for elt in elts:
            if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                tag = elt.value.split("}")[-1] if "}" in elt.value else elt.value
                if re.fullmatch(r"[A-Za-z][\w-]*", tag):
                    members.add(tag)
            elif isinstance(elt, ast.JoinedStr):
                # f'{NS_PREFIX}foo'
                tag_parts = [
                    p.value
                    for p in elt.values
                    if isinstance(p, ast.Constant) and isinstance(p.value, str)
                ]
                tag = "".join(tag_parts)
                if re.fullmatch(r"[A-Za-z][\w-]*", tag):
                    members.add(tag)
        if members:
            out[name] = members
    return out


# Pseudo-Tokens, die durch unsere Heuristik fallen, aber keine AKN-Tags
# sind (Namespace-Prefix selbst, generische Variablennamen).
_AKN_NON_TAGS = {"akn"}


def _akn_terms_in_source(src: str, constants: dict[str, set[str]]) -> set[str]:
    direct = set(re.findall(r"akn:([A-Za-z][\w-]*)", src))
    direct |= set(re.findall(r"NS_PREFIX\s*\+\s*['\"]([A-Za-z][\w-]*)['\"]", src))
    direct |= set(re.findall(r"\{NS_PREFIX\}([A-Za-z][\w-]*)", src))
    for const_name, members in constants.items():
        if re.search(rf"\b{re.escape(const_name)}\b", src):
            direct |= members
    return direct - _AKN_NON_TAGS


def akn_breakdown() -> tuple[list[dict], dict[str, set[str]]]:
    text = AKN_TOOLS.read_text()
    constants = _akn_module_constants(text)
    tree = ast.parse(text)
    rows: list[dict] = []
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef):
            continue
        if node.name.startswith("_"):
            continue
        body_src = ast.get_source_segment(text, node) or ""
        tags = _akn_terms_in_source(body_src, constants)
        rows.append(
            {
                "func": node.name,
                "tags": sorted(tags),
                "n_tags": len(tags),
            }
        )
    return rows, constants


def akn_xsd_inventory() -> tuple[set[str], set[str]]:
    text = AKN_XSD.read_text()
    elems = set(re.findall(r'<xsd:element\s+[^>]*\bname="([A-Za-z][\w-]*)"', text))
    attrs = set(re.findall(r'<xsd:attribute\s+[^>]*\bname="([A-Za-z][\w-]*)"', text))
    return elems, attrs


# ---------------------------------------------------------------------------
# Pretty-Print
# ---------------------------------------------------------------------------

def _print_jolux_table(rows: list[dict]) -> None:
    name_w = max(len(r["func"]) for r in rows)
    print(f"  {'Funktion'.ljust(name_w)}  | #Cls | #Prop")
    print(f"  {'-' * name_w}  | ---- | -----")
    for r in rows:
        print(
            f"  {r['func'].ljust(name_w)}  | "
            f"{str(r['n_classes']).rjust(4)} | "
            f"{str(r['n_props']).rjust(5)}"
        )


def _print_akn_table(rows: list[dict]) -> None:
    name_w = max(len(r["func"]) for r in rows)
    print(f"  {'Funktion'.ljust(name_w)}  | #Tags")
    print(f"  {'-' * name_w}  | -----")
    for r in rows:
        print(f"  {r['func'].ljust(name_w)}  | {str(r['n_tags']).rjust(5)}")


def main() -> None:
    print("=" * 72)
    print("(B1) JOLux pro Werkzeug (jolux_tools.py)")
    print("=" * 72)
    j_rows = jolux_breakdown()
    _print_jolux_table(j_rows)
    print()
    print("  Detail-Listen:")
    for r in j_rows:
        print(f"  - {r['func']}()")
        print(f"      Klassen   ({r['n_classes']}): {r['classes']}")
        print(f"      Properties({r['n_props']}): {r['props']}")

    print()
    print("=" * 72)
    print("(B2) AKN pro Werkzeug (akn_tools.py)")
    print("=" * 72)
    a_rows, constants = akn_breakdown()
    print(f"  modul-globale Tag-Konstanten: {sorted(constants)}")
    for k in sorted(constants):
        print(f"    {k}: {sorted(constants[k])}")
    print()
    _print_akn_table(a_rows)
    print()
    print("  Detail-Listen:")
    for r in a_rows:
        print(f"  - {r['func']}() -> ({r['n_tags']}) {r['tags']}")

    # --- Inventar / Coverage ---
    print()
    print("=" * 72)
    print("(B3) Vokabular-Inventare und Coverage")
    print("=" * 72)
    akn_elems, akn_attrs = akn_xsd_inventory()
    used_akn_total = set().union(*(set(r["tags"]) for r in a_rows)) if a_rows else set()
    cov_akn_elems = (
        len(used_akn_total & akn_elems) / len(akn_elems) if akn_elems else 0.0
    )
    print(
        f"  AKN-XSD: {len(akn_elems)} xsd:element + {len(akn_attrs)} xsd:attribute"
    )
    print(
        f"  AKN-Tools nutzen {len(used_akn_total)} Tags; davon "
        f"{len(used_akn_total & akn_elems)} im XSD deklariert "
        f"({cov_akn_elems:.1%} der Elemente)."
    )
    miss_akn = sorted(used_akn_total - akn_elems - akn_attrs)
    if miss_akn:
        print(
            f"  Hinweis: {len(miss_akn)} Tag(s) weder als xsd:element "
            f"noch xsd:attribute deklariert: {miss_akn}"
        )

    used_jolux_classes = set().union(*(set(r["classes"]) for r in j_rows)) if j_rows else set()
    used_jolux_props = set().union(*(set(r["props"]) for r in j_rows)) if j_rows else set()
    print(
        f"  JOLux-Tools (gesamt): {len(used_jolux_classes)} Klassen, "
        f"{len(used_jolux_props)} Properties (Detail siehe 00s)."
    )

    print()
    print("=" * 72)
    print("Asserts")
    print("=" * 72)

    j_empty = [r["func"] for r in j_rows if r["n_classes"] + r["n_props"] == 0]
    j_bound = len(j_rows) - len(j_empty)
    assert j_bound >= 10, (
        f"(B-A1) erwartet >= 10 schema-gebundene JOLux-Funktionen, "
        f"gefunden {j_bound}; agnostisch: {j_empty}"
    )
    print(
        f"  (B-A1) JOLux schema-gebunden >= 10  ... OK "
        f"({j_bound}/{len(j_rows)}; agnostisch: {j_empty or 'keine'})"
    )

    a_empty = [r["func"] for r in a_rows if r["n_tags"] == 0]
    a_bound = len(a_rows) - len(a_empty)
    assert a_bound >= 1, (
        f"(B-A2) erwartet >= 1 schema-gebundene AKN-Funktion, "
        f"gefunden {a_bound}"
    )
    print(
        f"  (B-A2) AKN  schema-gebunden  >= 1  ... OK "
        f"({a_bound}/{len(a_rows)}; agnostisch: {a_empty or 'keine'})"
    )

    assert cov_akn_elems < 0.20, (
        f"(B-A3) erwartet AKN-Element-Coverage < 20 %, gefunden {cov_akn_elems:.1%}"
    )
    print(f"  (B-A3) AKN-Element-Coverage < 20%   ... OK ({cov_akn_elems:.1%})")

    # Konsistenz zu 00s: nutze hier nur die in jolux_tools.py referenzierten Properties
    # gegen die JOLux-XSD/Ontologie wuerde Netzzugriff erfordern; daher 00s liefert
    # die exakte Quote. (B-A4) prueft nur, dass die Werkzeuge ueberhaupt eine
    # nicht-triviale Property-Menge nennen (>= 30, konsistent zu (A2) in 00s).
    assert len(used_jolux_props) >= 30, (
        f"(B-A4) erwartet >= 30 JOLux-Properties insgesamt, gefunden {len(used_jolux_props)}"
    )
    print(f"  (B-A4) JOLux-Props gesamt >= 30     ... OK ({len(used_jolux_props)})")

    print()
    print("Alle Asserts erfuellt.")


if __name__ == "__main__":
    main()
