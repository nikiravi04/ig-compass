"""
FHIR Implementation Guide catalog.
Each entry is keyed by a stable slug. Add new IGs here as coverage expands.
"""

IG_CATALOG: dict[str, dict] = {
    "us-core": {
        "name": "US Core",
        "version": "7.0.0",
        "url": "https://hl7.org/fhir/us/core/",
        "plain_description": (
            "The baseline profile for US patient data exchange. "
            "Required by nearly every other US health tech IG. "
            "If you're building anything that touches patient data in the US, start here."
        ),
        "applies_to": ["clinical data", "ehr integration", "patient-facing app", "care coordination",
                       "population health", "remote monitoring", "ai clinical documentation"],
        "dependencies": [],
        "complexity": "M",
        "workgroup": "HL7 US Realm Steering Committee",
    },
    "smart-on-fhir": {
        "name": "SMART on FHIR",
        "version": "2.0.0",
        "url": "https://hl7.org/fhir/smart-app-launch/",
        "plain_description": (
            "The authorization framework for FHIR applications. "
            "Defines how apps request and receive scoped access to FHIR data on behalf of users. "
            "Required for any app that connects to an EHR or accesses patient data through a payer portal."
        ),
        "applies_to": ["patient-facing app", "ehr integration", "clinical decision support",
                       "ai clinical documentation"],
        "dependencies": [],
        "complexity": "S",
        "workgroup": "HL7 SMART Health IT",
    },
    "davinci-pas": {
        "name": "Da Vinci PAS (Prior Authorization Support)",
        "version": "2.0.1",
        "url": "https://hl7.org/fhir/us/davinci-pas/",
        "plain_description": (
            "Defines the FHIR-based workflow for submitting and adjudicating prior authorization requests "
            "between providers and payers. Covers request structure, response formats, and decision timeframes."
        ),
        "applies_to": ["prior authorization", "payer data exchange", "revenue cycle"],
        "dependencies": ["us-core"],
        "complexity": "L",
        "workgroup": "Da Vinci Project",
    },
    "davinci-pdex": {
        "name": "Da Vinci PDex (Payer Data Exchange)",
        "version": "2.0.0",
        "url": "https://hl7.org/fhir/us/davinci-pdex/",
        "plain_description": (
            "Enables payers to share member clinical and claims history with other payers and authorized apps. "
            "Covers member attribution, longitudinal data exchange, and provider-facing data access."
        ),
        "applies_to": ["payer data exchange", "population health", "care coordination"],
        "dependencies": ["us-core", "smart-on-fhir"],
        "complexity": "L",
        "workgroup": "Da Vinci Project",
    },
    "davinci-cdex": {
        "name": "Da Vinci CDex (Clinical Data Exchange)",
        "version": "2.1.0",
        "url": "https://hl7.org/fhir/us/davinci-cdex/",
        "plain_description": (
            "Defines how payers request clinical documents and structured data from providers. "
            "Used to support claims adjudication, audits, and prior authorization decisions."
        ),
        "applies_to": ["prior authorization", "payer data exchange", "revenue cycle"],
        "dependencies": ["us-core"],
        "complexity": "M",
        "workgroup": "Da Vinci Project",
    },
    "davinci-hrex": {
        "name": "Da Vinci HRex (Health Record Exchange)",
        "version": "1.0.0",
        "url": "https://hl7.org/fhir/us/davinci-hrex/",
        "plain_description": (
            "The foundational framework shared across all Da Vinci IGs. "
            "Defines common patterns for member consent, provider directories, and payer-provider connectivity. "
            "You implement this indirectly whenever you implement any other Da Vinci IG."
        ),
        "applies_to": ["prior authorization", "payer data exchange", "care coordination"],
        "dependencies": ["us-core"],
        "complexity": "S",
        "workgroup": "Da Vinci Project",
    },
    "bulk-fhir": {
        "name": "FHIR Bulk Data Access",
        "version": "2.0.0",
        "url": "https://hl7.org/fhir/uv/bulkdata/",
        "plain_description": (
            "Defines how to export large volumes of FHIR data asynchronously for population-level use cases. "
            "The standard approach for analytics pipelines, data migrations, and reporting workflows."
        ),
        "applies_to": ["population health", "payer data exchange", "analytics"],
        "dependencies": ["smart-on-fhir"],
        "complexity": "M",
        "workgroup": "HL7 FHIR Infrastructure",
    },
    "fhir-subscriptions": {
        "name": "FHIR Subscriptions R5 Backport",
        "version": "1.1.0",
        "url": "https://hl7.org/fhir/uv/subscriptions-backport/",
        "plain_description": (
            "Enables real-time event-driven notifications when FHIR resources change. "
            "Used for alerting, care gap notifications, and triggered workflows without polling."
        ),
        "applies_to": ["care coordination", "remote monitoring", "clinical decision support"],
        "dependencies": ["us-core"],
        "complexity": "M",
        "workgroup": "HL7 FHIR Infrastructure",
    },
    "mcode": {
        "name": "mCODE (Minimal Common Oncology Data Elements)",
        "version": "3.0.0",
        "url": "https://hl7.org/fhir/us/mcode/",
        "plain_description": (
            "Standardizes how cancer diagnoses, treatments, staging, and outcomes are captured in FHIR. "
            "Required for any product that needs to exchange oncology data across systems."
        ),
        "applies_to": ["clinical data", "oncology", "population health"],
        "dependencies": ["us-core"],
        "complexity": "M",
        "workgroup": "CodeX / HL7 Clinical Interoperability Council",
    },
    "ipa": {
        "name": "International Patient Access (IPA)",
        "version": "1.0.0",
        "url": "https://hl7.org/fhir/uv/ipa/",
        "plain_description": (
            "Defines a globally applicable baseline for patient-facing apps to access their own health data. "
            "Relevant if your product targets international markets or needs cross-border data portability."
        ),
        "applies_to": ["patient-facing app", "ehr integration"],
        "dependencies": ["smart-on-fhir"],
        "complexity": "S",
        "workgroup": "HL7 Patient Empowerment",
    },
    "carin-bb": {
        "name": "CARIN Blue Button",
        "version": "2.0.0",
        "url": "https://hl7.org/fhir/us/carin-bb/",
        "plain_description": (
            "Defines how health plans expose claims and EOB data to members and their authorized apps. "
            "The consumer-facing claims data standard. Required for payer patient access APIs."
        ),
        "applies_to": ["payer data exchange", "patient-facing app", "revenue cycle"],
        "dependencies": ["us-core"],
        "complexity": "M",
        "workgroup": "CARIN Alliance",
    },
    "ndh": {
        "name": "National Directory of Healthcare Providers (NDH)",
        "version": "1.0.0",
        "url": "https://hl7.org/fhir/us/ndh/",
        "plain_description": (
            "Standardizes provider and organization directory data in FHIR. "
            "Relevant for any product that maintains or consumes provider network information."
        ),
        "applies_to": ["payer data exchange", "care coordination", "prior authorization"],
        "dependencies": ["us-core"],
        "complexity": "M",
        "workgroup": "HL7 Patient Administration",
    },
    "sdoh-cc": {
        "name": "SDOH Clinical Care",
        "version": "2.2.0",
        "url": "https://hl7.org/fhir/us/sdoh-clinicalcare/",
        "plain_description": (
            "Defines how social determinants of health data (housing, food, transportation) "
            "are captured and exchanged in FHIR. Relevant for care management and whole-person care products."
        ),
        "applies_to": ["care coordination", "population health", "clinical data"],
        "dependencies": ["us-core"],
        "complexity": "M",
        "workgroup": "HL7 Patient Care / Gravity Project",
    },
    "cds-hooks": {
        "name": "CDS Hooks",
        "version": "2.0",
        "url": "https://cds-hooks.hl7.org/",
        "plain_description": (
            "A standard for embedding clinical decision support into EHR workflows in real time. "
            "Your system gets called at specific clinical moments and can return guidance cards, "
            "suggested orders, or alerts directly in the clinician's workflow."
        ),
        "applies_to": ["clinical decision support", "ehr integration", "ai clinical documentation"],
        "dependencies": ["smart-on-fhir"],
        "complexity": "M",
        "workgroup": "HL7 Clinical Decision Support",
    },
    "us-drug-formulary": {
        "name": "DaVinci Payer Data Exchange US Drug Formulary",
        "version": "2.0.1",
        "url": "https://hl7.org/fhir/us/davinci-drug-formulary/",
        "plain_description": (
            "Defines how health plans publish drug formulary and coverage data in FHIR. "
            "Relevant for pharmacy benefit products, formulary lookup tools, and prior auth for medications."
        ),
        "applies_to": ["payer data exchange", "prior authorization", "patient-facing app"],
        "dependencies": ["us-core"],
        "complexity": "S",
        "workgroup": "Da Vinci Project",
    },
}
