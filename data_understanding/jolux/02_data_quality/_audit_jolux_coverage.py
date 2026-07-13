"""
CRISP-DM Phase 2: Data Understanding
02 Data Quality – JOLux Ontologie-Audit
=========================================
Vergleicht die offizielle JOLux-Ontologie (aus fedlex-jolux/doc/reference.md)
mit den tatsächlich auf CC-Gesetzen vorkommenden Prädikaten (Live-Sampling).

Prüft:
  1. Welche Prädikate/Klassen sind dokumentiert?
  2. Welche kommen tatsächlich auf realen Gesetzen vor?
  3. Wie hoch ist die Abdeckung pro thematischer Domäne?
  4. Welche Prädikate sind undokumentiert aber real vorhanden?

Aufruf:
    python data_understanding/jolux/02_data_quality/_audit_jolux_coverage.py
"""

import requests

SPARQL_ENDPOINT = "https://fedlex.data.admin.ch/sparqlendpoint"
JOLUX_NS = "http://data.legilux.public.lu/resource/ontology/jolux#"

# Beispiel-Gesetze zum Samplen (verschiedene Rechtsgebiete und Epochen)
SAMPLE_LAWS = [
    "https://fedlex.data.admin.ch/eli/cc/2017/762",        # Energiegesetz (EnG)
    "https://fedlex.data.admin.ch/eli/cc/24/233_245_233",   # Zivilgesetzbuch (ZGB)
    "https://fedlex.data.admin.ch/eli/cc/27/317_321_377",   # Obligationenrecht (OR)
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
    "Aenderungen (Impacts)": {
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
    "Entwuerfe (Drafts)": {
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
    "Staatsvertraege (Treaties)": {
        "predicates": {"approbationAct", "bilateral", "treatySignatureDate",
                       "treatySignaturePlace", "titleTreaty", "treatyPartyCountry",
                       "treatySubject", "treatyType",
                       "treatyProcessHasResultingTreatyDocument", "treatyProcessHasTask"},
        "classes": {"TaskForTreaty", "TreatyDocument", "TreatyProcess"},
    },
}


def sample_predicates_for_law(eli: str) -> set[str]:
    """Holt alle JOLux-Praedikate die direkt auf einem Gesetz vorkommen."""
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
        print(f"    Sampling fehlgeschlagen fuer {eli}: {e}")
        return set()


def sample_consolidation_predicates(eli: str) -> set[str]:
    """Holt Praedikate auf den Consolidation-Mitgliedern eines CC-Gesetzes."""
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
    print("  JOLux Audit – Abdeckungsanalyse der Ontologie")
    print("=" * 72)
    print()

    # -- 1. Ontologie-Analyse --
    all_preds = ALL_ONTOLOGY_PREDICATES
    all_cls = ONTOLOGY_CLASSES

    total = len(all_preds) + len(all_cls)

    print(f"  Ontologie:     {len(all_preds)} Praedikate + {len(all_cls)} Klassen = {total} Eintraege")
    print()

    # -- 2. Domain-Analyse --
    print("-" * 72)
    print("  PRAEDIKATE PRO DOMAENE")
    print("-" * 72)
    print()
    for domain, spec in DOMAINS.items():
        dp = spec["predicates"]
        dc = spec["classes"]
        d_total = len(dp) + len(dc)

        print(f"  {domain} ({d_total} Eintraege)")
        for p in sorted(dp):
            print(f"      Praedikat: jolux:{p}")
        for c in sorted(dc):
            print(f"      [Klasse]   jolux:{c}")
        print()

    # -- 3. Live-Sampling --
    print("-" * 72)
    print("  LIVE-SAMPLING (Welche Praedikate tatsaechlich auf CC-Gesetzen vorkommen)")
    print("-" * 72)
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

        in_ontology = combined & all_preds
        not_in_ontology = combined - all_preds

        print(f"    {len(combined)} Praedikate gefunden")
        print(f"    {len(in_ontology)} dokumentiert, {len(not_in_ontology)} undokumentiert")
        if not_in_ontology:
            for p in sorted(not_in_ontology):
                print(f"      [undokumentiert] jolux:{p}")
        print()

    # Sampling-Zusammenfassung
    if all_found:
        print(f"  Total unique Praedikate gefunden: {len(all_found)}")
        documented = all_found & all_preds
        undocumented = all_found - all_preds
        print(f"  Davon dokumentiert: {len(documented)}")
        print(f"  Davon undokumentiert: {len(undocumented)}")
        if undocumented:
            print("\n  Undokumentierte Praedikate die real vorkommen:")
            for p in sorted(undocumented):
                print(f"    jolux:{p}")
        print()

    print("=" * 72)
    print("  Audit abgeschlossen.")
    print("=" * 72)


if __name__ == "__main__":
    run_audit()
