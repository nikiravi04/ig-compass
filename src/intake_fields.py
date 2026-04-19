"""
Intake form field definitions.
Maps display labels to normalized tags used by the discovery engine.
"""

PRODUCT_TYPES: list[tuple[str, str]] = [
    ("EHR integration / clinical data exchange", "ehr integration"),
    ("Patient-facing app (mobile or web)", "patient-facing app"),
    ("Prior authorization automation", "prior authorization"),
    ("Care coordination / care management", "care coordination"),
    ("Population health analytics", "population health"),
    ("Remote patient monitoring", "remote monitoring"),
    ("AI clinical documentation (ambient / scribe)", "ai clinical documentation"),
    ("Payer data exchange / member data portability", "payer data exchange"),
    ("Clinical decision support", "clinical decision support"),
    ("Revenue cycle / claims processing", "revenue cycle"),
    ("Oncology-specific platform", "oncology"),
    ("Pharmacy / drug formulary", "pharmacy"),
]

INTEGRATION_PARTNERS: list[tuple[str, str]] = [
    ("Health systems / hospitals", "health system"),
    ("Ambulatory / clinic EHRs", "ehr"),
    ("Health plans / payers", "payer"),
    ("Pharmacy / PBM", "pharmacy"),
    ("Laboratories", "lab"),
    ("Patients directly (no EHR intermediary)", "patient direct"),
    ("Other health tech platforms", "health tech platform"),
    ("Government programs (Medicare / Medicaid)", "government"),
]

DATA_TYPES: list[tuple[str, str]] = [
    ("Clinical data — diagnoses, medications, labs, vitals", "clinical data"),
    ("Clinical documents — notes, reports, discharge summaries", "clinical documents"),
    ("Claims and EOB (Explanation of Benefits)", "claims"),
    ("Insurance coverage and eligibility", "coverage"),
    ("Prescriptions and medication orders", "prescriptions"),
    ("Device / remote monitoring data", "device data"),
    ("Scheduling and appointments", "scheduling"),
    ("Social determinants of health (SDOH)", "sdoh"),
    ("Provider and organization directory data", "provider directory"),
    ("Drug formulary / pharmacy benefit data", "drug formulary"),
]

REGULATORY_CONTEXT: list[tuple[str, str]] = [
    ("Medicare / Medicare Advantage", "medicare"),
    ("Medicaid / CHIP", "medicaid"),
    ("Commercial insurance / employer-sponsored", "commercial"),
    ("Provider-only (no payer involvement)", "provider only"),
    ("Direct-to-consumer (no payer or provider intermediary)", "direct to consumer"),
    ("Multi-country / international market", "international"),
]

TEAM_ROLE: list[tuple[str, str]] = [
    ("Product Manager", "pm"),
    ("Business Analyst", "ba"),
    ("Engineering Lead / Architect", "engineer"),
    ("Clinical Informaticist", "clinical"),
    ("Executive / CTO / VP", "executive"),
]


def normalize_selections(selections: list[str], field_map: list[tuple[str, str]]) -> list[str]:
    """Convert display labels to normalized tags."""
    label_to_tag = {label: tag for label, tag in field_map}
    return [label_to_tag[s] for s in selections if s in label_to_tag]
