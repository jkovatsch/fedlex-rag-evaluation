"""
JOLux Audit – Prüft die Abdeckung von jolux_tools.py
======================================================
Vergleicht die offizielle JOLux-Ontologie (aus fedlex-jolux/doc/reference.md)
mit den Prädikaten/Klassen die in jolux_tools.py genutzt werden.

Zusätzlich: Sampling von echten Gesetzen um zu sehen, welche Prädikate
tatsächlich auf CC-Gesetzen vorkommen und ob wir sie abdecken.

Aufruf:
    python src/data_crisp/jolux/audit_jolux_coverage.py
"""

import requests

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
JOLUX_NS = "http://data.legilux.public.lu/resource/ontology/jolux#"

# Beispiel-Gesetze zum Samplen
SAMPLE_LAWS = [
    "https://fedlex.data.admin.ch/eli/cc/2017/762",   # Energiegesetz
    "https://fedlex.data.admin.ch/eli/cc/24/233_245_233",  # ZGB
    "https://fedlex.data.admin.ch/eli/cc/27/317_321_377",  # OR
]


def sparql(query: str, timeout: int = 30) -> list[dict]:
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "ansV-audit/1.0"}
    res = requests.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers, timeout=timeout)
    res.raise_for_status()
    return res.json().get("results", {}).get("bindings", [])


def val(b: dict, key: str) -> str:
    return b.get(key, {}).get("value", "")


# ──────────────────────────────────────────────
# Offizielle JOLux-Ontologie (aus reference.md)
# ──────────────────────────────────────────────

ONTOLOGY_CLASSES = {
    "Act", "Citation", "Consolidation", "ConsolidationAbstract",
    "Consultation", "ConsultationTask", "ConsultationPhase", "ConsultationPreparation",
    "Draft", "Expression", "LegalResourceImpact", "LegalResourceSubdivision",
    "Manifestation", "PositionStatementPublication", "ResultOfAConsultationPublication",
    "TaskForTreaty", "TreatyDocument", "TreatyProcess", "Work",
}

ONTOLOGY_DATATYPE_PROPERTIES = {
    # Dates
    "dateApplicability", "dateDocument", "dateEndApplicability", "dateEntryInForce",
    "dateNoLongerInForce", "eventEndDate", "eventStartDate",
    "legalResourceImpactHasDateEntryInForce", "publicationDate",
    # Others
    "bilateral", "draftId", "impactToLegalResourceComment", "parliamentDraftId",
    "sequenceInTheYearOfPublication", "treatySignatureDate", "treatySignaturePlace",
    "titleTreaty",
}

ONTOLOGY_OBJECT_PROPERTIES = {
    # Link to vocabulary entries
    "classifiedByTaxonomyEntry", "consultationStatus", "foreseenImpactToLegalResource",
    "historicalTypeDocument", "inForceStatus", "informationSource",
    "institutionInChargeOfTheEvent", "institutionInChargeOfTheEventLevel2",
    "isOpinionOf", "legalResourceFamilyType", "legalResourceGenre",
    "legalResourceImpactHasType", "legalResourcePublicationCompleteness",
    "legalResourceSubdivisionType", "processType", "responsibilityOf",
    "treatyPartyCountry", "treatySubject", "treatyType", "typeDocument", "userFormat",
    # Link to individuals
    "approbationAct", "basicAct", "citationFromLegalResource", "citationToLegalResource",
    "draftHasLegislativeTask", "opinionHasDraftRelatedDocument", "opinionIsAboutDraftDocument",
    "hasResultingLegalResource", "hasSubTask", "impactConsolidatedBy",
    "impactFromLegalResource", "impactToLegalResource",
    "isEmbodiedBy", "isExemplifiedBy", "isMemberOf", "isPartOf", "isRealizedBy",
    "legalResourceSubdivisionIsPartOf", "legalResourceWasPublishedByPublicationProcess",
    "treatyProcessHasResultingTreatyDocument", "treatyProcessHasTask",
}

# Nicht in reference.md dokumentiert, aber in SPARQL/Daten auftauchend
ONTOLOGY_EXTRA = {
    "title", "titleShort", "historicalLegalId", "language", "descriptionFrom",
}

ALL_ONTOLOGY_PREDICATES = ONTOLOGY_DATATYPE_PROPERTIES | ONTOLOGY_OBJECT_PROPERTIES | ONTOLOGY_EXTRA


# ──────────────────────────────────────────────
# Was jolux_tools.py bereits abdeckt
# ──────────────────────────────────────────────

COVERED_PREDICATES = {
    # Tool 1: get_law_metadata
    "isMemberOf", "isRealizedBy", "historicalLegalId", "basicAct",
    "language", "title", "isEmbodiedBy", "isExemplifiedBy",
    "dateEntryInForce", "dateDocument", "dateApplicability",
    "dateEndApplicability", "dateNoLongerInForce", "publicationDate",
    "inForceStatus", "classifiedByTaxonomyEntry", "typeDocument",
    "historicalTypeDocument", "legalResourceGenre", "responsibilityOf",
    "legalResourceFamilyType",
    # Tool 2: get_impacts
    "legalResourceSubdivisionIsPartOf", "impactToLegalResource",
    "impactFromLegalResource", "legalResourceImpactHasDateEntryInForce",
    "legalResourceImpactHasType", "impactConsolidatedBy",
    "impactToLegalResourceComment", "foreseenImpactToLegalResource",
    # Tool 4: get_citations
    "citationFromLegalResource", "citationToLegalResource", "descriptionFrom",
    # Tool 5: get_subdivisions
    "legalResourceSubdivisionType", "isPartOf",
    # Tool 7: search_law
    "titleShort",
    # Tool 9: get_consultations
    "consultationStatus", "eventStartDate", "eventEndDate",
    "institutionInChargeOfTheEvent", "institutionInChargeOfTheEventLevel2",
    "isOpinionOf", "opinionIsAboutDraftDocument", "opinionHasDraftRelatedDocument",
    "hasSubTask",
    # Tool 10: get_drafts
    "draftId", "parliamentDraftId", "draftHasLegislativeTask",
    "processType", "hasResultingLegalResource", "informationSource",
    # Tool 11: get_oc_details
    "sequenceInTheYearOfPublication", "legalResourcePublicationCompleteness",
    "userFormat", "legalResourceWasPublishedByPublicationProcess",
    # Tool 12: get_treaty_info
    "titleTreaty", "treatySignatureDate", "treatySignaturePlace", "bilateral",
    "treatyType", "treatySubject", "treatyPartyCountry", "approbationAct",
    "treatyProcessHasResultingTreatyDocument", "treatyProcessHasTask",
}

COVERED_CLASSES = {
    "LegalResourceImpact",              # Tool 2, 3
    "Citation",                          # Tool 4, 8
    "ConsolidationAbstract",             # Tool 7
    "LegalResourceSubdivision",          # Tool 5
    "Consultation",                      # Tool 9
    "ConsultationTask",                  # Tool 9
    "ConsultationPhase",                 # Tool 9
    "ConsultationPreparation",           # Tool 9
    "PositionStatementPublication",      # Tool 9
    "ResultOfAConsultationPublication",  # Tool 9
    "Draft",                             # Tool 10
    "Act",                               # Tool 11
    "Consolidation",                     # Tool 1
    "Expression",                        # Tool 1
    "Manifestation",                     # Tool 1
    "Work",                              # Tool 1
    "TaskForTreaty",                     # Tool 12
    "TreatyDocument",                    # Tool 12
    "TreatyProcess",                     # Tool 12
}

TOOL_MAP = {
    "isMemberOf": "Tool 1 (Metadata)",
    "isRealizedBy": "Tool 1 + mehrere",
    "historicalLegalId": "Tool 1 + Tool 7",
    "basicAct": "Tool 1 + Tool 8",
    "language": "Tool 1 + mehrere",
    "title": "Tool 1 + mehrere",
    "isEmbodiedBy": "Tool 1 (Metadata)",
    "isExemplifiedBy": "Tool 1 (Metadata)",
    "dateEntryInForce": "Tool 1 (Metadata)",
    "dateDocument": "Tool 1 (Metadata)",
    "dateApplicability": "Tool 1 (Metadata)",
    "dateEndApplicability": "Tool 1 (Metadata)",
    "dateNoLongerInForce": "Tool 1 (Metadata)",
    "publicationDate": "Tool 1 + Tool 11",
    "inForceStatus": "Tool 1 (Metadata)",
    "classifiedByTaxonomyEntry": "Tool 1 (Metadata)",
    "typeDocument": "Tool 1 + Tool 8",
    "historicalTypeDocument": "Tool 1 (Metadata)",
    "legalResourceGenre": "Tool 1 (Metadata)",
    "responsibilityOf": "Tool 1 (Metadata)",
    "legalResourceFamilyType": "Tool 1 + Tool 11",
    "legalResourceSubdivisionIsPartOf": "Tool 2 + Tool 5 + Tool 8",
    "impactToLegalResource": "Tool 2 + Tool 3",
    "impactFromLegalResource": "Tool 2 + Tool 3",
    "legalResourceImpactHasDateEntryInForce": "Tool 2 (Impacts)",
    "legalResourceImpactHasType": "Tool 2 (Impacts)",
    "impactConsolidatedBy": "Tool 2 (Impacts)",
    "impactToLegalResourceComment": "Tool 2 (Impacts)",
    "foreseenImpactToLegalResource": "Tool 2 (Impacts)",
    "citationFromLegalResource": "Tool 4 + Tool 8",
    "citationToLegalResource": "Tool 4 + Tool 8",
    "descriptionFrom": "Tool 4 (Citations)",
    "legalResourceSubdivisionType": "Tool 5 (Subdivisions)",
    "isPartOf": "Tool 5 (Subdivisions)",
    "titleShort": "Tool 7 (Search)",
    "consultationStatus": "Tool 9 (Consultations)",
    "eventStartDate": "Tool 9 (Consultations)",
    "eventEndDate": "Tool 9 (Consultations)",
    "institutionInChargeOfTheEvent": "Tool 9 (Consultations)",
    "institutionInChargeOfTheEventLevel2": "Tool 9 (Consultations)",
    "isOpinionOf": "Tool 9 (Consultations)",
    "opinionIsAboutDraftDocument": "Tool 9 (Consultations)",
    "opinionHasDraftRelatedDocument": "Tool 9 (Consultations)",
    "hasSubTask": "Tool 9 + Tool 10",
    "draftId": "Tool 10 (Drafts)",
    "parliamentDraftId": "Tool 10 (Drafts)",
    "draftHasLegislativeTask": "Tool 10 (Drafts)",
    "processType": "Tool 10 (Drafts)",
    "hasResultingLegalResource": "Tool 10 (Drafts)",
    "informationSource": "Tool 10 (Drafts)",
    "sequenceInTheYearOfPublication": "Tool 11 (OC/AS)",
    "legalResourcePublicationCompleteness": "Tool 11 (OC/AS)",
    "userFormat": "Tool 11 (OC/AS)",
    "legalResourceWasPublishedByPublicationProcess": "Tool 11 (OC/AS)",
    "titleTreaty": "Tool 12 (Treaties)",
    "treatySignatureDate": "Tool 12 (Treaties)",
    "treatySignaturePlace": "Tool 12 (Treaties)",
    "bilateral": "Tool 12 (Treaties)",
    "treatyType": "Tool 12 (Treaties)",
    "treatySubject": "Tool 12 (Treaties)",
    "treatyPartyCountry": "Tool 12 (Treaties)",
    "approbationAct": "Tool 12 (Treaties)",
    "treatyProcessHasResultingTreatyDocument": "Tool 12 (Treaties)",
    "treatyProcessHasTask": "Tool 12 (Treaties)",
    "LegalResourceImpact": "Tool 2 (Impacts)",
    "Citation": "Tool 4 (Citations)",
    "ConsolidationAbstract": "Tool 7 (Search)",
    "LegalResourceSubdivision": "Tool 5 (Subdivisions)",
    "Consultation": "Tool 9 (Consultations)",
    "ConsultationTask": "Tool 9 (Consultations)",
    "ConsultationPhase": "Tool 9 (Consultations)",
    "ConsultationPreparation": "Tool 9 (Consultations)",
    "PositionStatementPublication": "Tool 9 (Consultations)",
    "ResultOfAConsultationPublication": "Tool 9 (Consultations)",
    "Draft": "Tool 10 (Drafts)",
    "Act": "Tool 11 (OC/AS)",
    "Consolidation": "Tool 1 (Metadata)",
    "Expression": "Tool 1 (Metadata)",
    "Manifestation": "Tool 1 (Metadata)",
    "Work": "Tool 1 (Metadata)",
    "TaskForTreaty": "Tool 12 (Treaties)",
    "TreatyDocument": "Tool 12 (Treaties)",
    "TreatyProcess": "Tool 12 (Treaties)",
}


# ──────────────────────────────────────────────
# Thematische Gruppierung der Ontologie
# ──────────────────────────────────────────────

DOMAINS = {
    "CC-Kern (Klassifizierte Sammlung)": {
        "predicates": {"isMemberOf", "isRealizedBy", "historicalLegalId", "basicAct",
                       "language", "title", "titleShort", "isEmbodiedBy", "isExemplifiedBy",
                       "typeDocument", "historicalTypeDocument", "dateApplicability",
                       "dateDocument", "dateEntryInForce", "dateEndApplicability",
                       "dateNoLongerInForce", "inForceStatus", "classifiedByTaxonomyEntry",
                       "legalResourceGenre", "responsibilityOf"},
        "classes": {"ConsolidationAbstract", "Consolidation", "Expression", "Manifestation", "Work"},
    },
    "Änderungen (Impacts)": {
        "predicates": {"impactToLegalResource", "impactFromLegalResource",
                       "legalResourceImpactHasDateEntryInForce", "legalResourceImpactHasType",
                       "impactConsolidatedBy", "impactToLegalResourceComment",
                       "foreseenImpactToLegalResource"},
        "classes": {"LegalResourceImpact"},
    },
    "Subdivisions": {
        "predicates": {"legalResourceSubdivisionIsPartOf", "legalResourceSubdivisionType",
                       "isPartOf"},
        "classes": {"LegalResourceSubdivision"},
    },
    "Zitationen": {
        "predicates": {"citationFromLegalResource", "citationToLegalResource", "descriptionFrom"},
        "classes": {"Citation"},
    },
    "Vernehmlassungen (Consultations)": {
        "predicates": {"consultationStatus", "isOpinionOf", "opinionHasDraftRelatedDocument",
                       "opinionIsAboutDraftDocument", "eventStartDate", "eventEndDate",
                       "institutionInChargeOfTheEvent", "institutionInChargeOfTheEventLevel2"},
        "classes": {"Consultation", "ConsultationTask", "ConsultationPhase",
                    "ConsultationPreparation", "PositionStatementPublication",
                    "ResultOfAConsultationPublication"},
    },
    "Entwürfe (Drafts)": {
        "predicates": {"draftId", "parliamentDraftId", "draftHasLegislativeTask",
                       "hasSubTask", "processType", "hasResultingLegalResource",
                       "informationSource"},
        "classes": {"Draft"},
    },
    "Amtliche Sammlung (OC/AS)": {
        "predicates": {"publicationDate", "sequenceInTheYearOfPublication",
                       "legalResourcePublicationCompleteness", "userFormat",
                       "legalResourceFamilyType", "legalResourceWasPublishedByPublicationProcess"},
        "classes": {"Act"},
    },
    "Staatsverträge (Treaties)": {
        "predicates": {"approbationAct", "bilateral", "treatySignatureDate",
                       "treatySignaturePlace", "titleTreaty", "treatyPartyCountry",
                       "treatySubject", "treatyType",
                       "treatyProcessHasResultingTreatyDocument", "treatyProcessHasTask"},
        "classes": {"TaskForTreaty", "TreatyDocument", "TreatyProcess"},
    },
}


def sample_predicates_for_law(eli: str) -> set[str]:
    """Holt alle JOLux-Prädikate die direkt auf einem Gesetz vorkommen."""
    q = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT DISTINCT ?pred WHERE {{
      <{eli}> ?pred ?o .
      FILTER(STRSTARTS(STR(?pred), "{JOLUX_NS}"))
    }}
    """
    try:
        return {val(b, "pred").replace(JOLUX_NS, "") for b in sparql(q)}
    except Exception as e:
        print(f"    ⚠ Sampling fehlgeschlagen für {eli}: {e}")
        return set()


def sample_consolidation_predicates(eli: str) -> set[str]:
    """Holt Prädikate auf den Consolidation-Mitgliedern eines CC-Gesetzes."""
    q = f"""
    PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>
    SELECT DISTINCT ?pred WHERE {{
      ?cons jolux:isMemberOf <{eli}> .
      ?cons ?pred ?o .
      FILTER(STRSTARTS(STR(?pred), "{JOLUX_NS}"))
    }} LIMIT 100
    """
    try:
        return {val(b, "pred").replace(JOLUX_NS, "") for b in sparql(q)}
    except Exception:
        return set()


def run_audit():
    print("=" * 72)
    print("  JOLux Audit – Abdeckungsanalyse von jolux_tools.py")
    print("=" * 72)
    print()

    # ── 1. Ontologie-Analyse ──
    all_preds = ALL_ONTOLOGY_PREDICATES
    all_cls = ONTOLOGY_CLASSES

    covered_p = COVERED_PREDICATES & all_preds
    missing_p = all_preds - COVERED_PREDICATES
    covered_c = COVERED_CLASSES & all_cls
    missing_c = all_cls - COVERED_CLASSES

    total = len(all_preds) + len(all_cls)
    covered = len(covered_p) + len(covered_c)
    pct = (covered / total * 100) if total else 0

    print(f"  Ontologie:     {len(all_preds)} Prädikate + {len(all_cls)} Klassen = {total} Einträge")
    print(f"  Abgedeckt:     {covered}/{total} = {pct:.1f}%")
    print(f"  ├── Prädikate: {len(covered_p)}/{len(all_preds)}")
    print(f"  └── Klassen:   {len(covered_c)}/{len(all_cls)}")
    print()

    # ── 2. Domain-Analyse ──
    print("─" * 72)
    print("  ABDECKUNG PRO DOMÄNE")
    print("─" * 72)
    print()
    for domain, spec in DOMAINS.items():
        dp = spec["predicates"]
        dc = spec["classes"]
        d_total = len(dp) + len(dc)
        d_cov = len(dp & COVERED_PREDICATES) + len(dc & COVERED_CLASSES)
        d_pct = (d_cov / d_total * 100) if d_total else 0

        bar_len = 20
        filled = round(d_pct / 100 * bar_len)
        bar = "█" * filled + "░" * (bar_len - filled)

        status = "✅" if d_pct >= 50 else ("🔶" if d_pct > 0 else "❌")
        print(f"  {status} {domain:<40s} [{bar}] {d_pct:5.1f}%  ({d_cov}/{d_total})")

        # Details zeigen
        for p in sorted(dp):
            marker = "  ✓" if p in COVERED_PREDICATES else "  ✗"
            tool = TOOL_MAP.get(p, "")
            tool_str = f"  ← {tool}" if tool else ""
            print(f"      {marker} {p}{tool_str}")
        for c in sorted(dc):
            marker = "  ✓" if c in COVERED_CLASSES else "  ✗"
            tool = TOOL_MAP.get(c, "")
            tool_str = f"  ← {tool}" if tool else ""
            print(f"      {marker} [Klasse] {c}{tool_str}")
        print()

    # ── 3. Live-Sampling ──
    print("─" * 72)
    print("  LIVE-SAMPLING (Welche Prädikate tatsächlich auf CC-Gesetzen vorkommen)")
    print("─" * 72)
    print()

    all_found: set[str] = set()
    for law in SAMPLE_LAWS:
        short = law.split("/")[-3:]
        label = "/".join(short)
        print(f"  Sampling {label}...")

        direct = sample_predicates_for_law(law)
        cons = sample_consolidation_predicates(law)
        combined = direct | cons

        all_found |= combined
        found_covered = combined & COVERED_PREDICATES
        found_missing = combined - COVERED_PREDICATES

        print(f"    {len(combined)} Prädikate gefunden, {len(found_covered)} abgedeckt, {len(found_missing)} nicht abgedeckt")
        if found_missing:
            for p in sorted(found_missing):
                print(f"      ✗ {p}")
        print()

    # Sampling-Zusammenfassung
    if all_found:
        live_covered = all_found & COVERED_PREDICATES
        live_missing = all_found - COVERED_PREDICATES
        live_pct = (len(live_covered) / len(all_found) * 100) if all_found else 0
        print(f"  Live-Abdeckung: {len(live_covered)}/{len(all_found)} Prädikate = {live_pct:.1f}%")
        print()
        if live_missing:
            print("  Nicht abgedeckte Prädikate die real vorkommen:")
            for p in sorted(live_missing):
                in_ontology = "📖 dokumentiert" if p in all_preds else "⚡ undokumentiert"
                print(f"    ✗ jolux:{p}  ({in_ontology})")
        print()

    # ── 4. Empfehlungen ──
    print("─" * 72)
    print("  EMPFEHLUNGEN")
    print("─" * 72)
    print()

    # Priorisiere basierend auf Relevanz für CC-Gesetze
    high_value = {
        "dateEntryInForce": "Inkrafttretungsdatum – sehr wichtig für Timeline",
        "dateDocument": "Dokumentdatum – Erstellungsdatum des Erlasses",
        "dateApplicability": "Anwendbarkeitsdatum",
        "dateNoLongerInForce": "Ausserkrafttretung – um aufgehobene Gesetze zu erkennen",
        "inForceStatus": "Status (in Kraft / aufgehoben) – Vocabulary-Link",
        "classifiedByTaxonomyEntry": "SR-Taxonomie (Rechtsgebiet) – für Kategorisierung",
        "responsibilityOf": "Zuständiges Departement/Amt",
        "legalResourceGenre": "Art des Erlasses (Gesetz, Verordnung etc.)",
        "impactConsolidatedBy": "Welche Consolidation hat den Impact umgesetzt",
        "legalResourceSubdivisionType": "Typ der Subdivision (Artikel, Absatz, Kapitel)",
    }

    priority = sorted(
        [(p, desc) for p, desc in high_value.items() if p not in COVERED_PREDICATES],
        key=lambda x: x[0]
    )

    if priority:
        print("  High-Value Prädikate zum Hinzufügen:")
        for p, desc in priority:
            print(f"    → jolux:{p}")
            print(f"      {desc}")
        print()

    low_priority_domains = []
    for domain, spec in DOMAINS.items():
        dp, dc = spec["predicates"], spec["classes"]
        d_cov = len(dp & COVERED_PREDICATES) + len(dc & COVERED_CLASSES)
        if d_cov == 0:
            low_priority_domains.append(domain)

    if low_priority_domains:
        print("  Komplett unabgedeckte Domänen (ggf. nicht relevant für CC):")
        for d in low_priority_domains:
            print(f"    ○ {d}")
        print()

    print("=" * 72)
    print("  Audit abgeschlossen.")
    print("=" * 72)


if __name__ == "__main__":
    run_audit()
