"""
IG Discovery engine.
Maps a product intake to a prioritized list of relevant FHIR IGs using Claude.
"""

import json
import os
import anthropic
from .ig_catalog import IG_CATALOG

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are an expert in FHIR Implementation Guides with deep knowledge of
US health tech interoperability standards. Your job is to match a product team's use case
to the relevant FHIR IGs they need to implement, and explain why each one applies.

Always return a valid JSON array. Each object must have exactly these fields:
- "ig_id": string — must be an exact key from the provided catalog
- "priority": string — one of "must", "should", or "worth_knowing"
  * "must": cannot claim compliance or achieve core integration without this IG
  * "should": significantly expands interoperability surface for this use case
  * "worth_knowing": may become relevant as the product grows; good to understand now
- "rationale": string — 2-3 sentences explaining why this IG applies, specific to the intake answers
- "key_implication": string — the single most important thing a non-technical PM needs to know about
  this IG for their specific product context
- "first_thing_to_read": string — the specific section or page of this IG a PM should read first
  (not "read the whole thing" — be specific)

Only include IGs from the provided catalog. Do not invent IGs.
Order results: must → should → worth_knowing, then by specificity within each tier.
Return only the JSON array, no surrounding text."""


def build_intake_summary(intake: dict) -> str:
    lines = ["Product intake summary:"]
    if intake.get("product_types"):
        lines.append(f"- Product type(s): {', '.join(intake['product_types'])}")
    if intake.get("integration_partners"):
        lines.append(f"- Integration partners: {', '.join(intake['integration_partners'])}")
    if intake.get("data_types"):
        lines.append(f"- Data exchanged: {', '.join(intake['data_types'])}")
    if intake.get("regulatory_context"):
        lines.append(f"- Regulatory context: {', '.join(intake['regulatory_context'])}")
    if intake.get("role"):
        lines.append(f"- User role: {intake['role']}")
    return "\n".join(lines)


def build_catalog_summary() -> str:
    lines = ["Available IGs (use exact ig_id values):"]
    for ig_id, ig in IG_CATALOG.items():
        deps = f" | depends on: {', '.join(ig['dependencies'])}" if ig["dependencies"] else ""
        lines.append(f"- {ig_id}: {ig['name']} v{ig['version']} — {ig['plain_description'][:100]}...{deps}")
    return "\n".join(lines)


def match_igs(intake: dict) -> list[dict]:
    """
    Takes structured intake (normalized tags), returns prioritized IG matches.
    Each match includes rationale and key implication for a non-technical reader.
    """
    intake_summary = build_intake_summary(intake)
    catalog_summary = build_catalog_summary()

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2500,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"{intake_summary}\n\n{catalog_summary}\n\nReturn the prioritized IG list as JSON.",
            }
        ],
    )

    raw = response.content[0].text.strip()

    # Strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    matches = json.loads(raw)

    # Enrich with full catalog data
    enriched = []
    for match in matches:
        ig_id = match.get("ig_id")
        if ig_id and ig_id in IG_CATALOG:
            enriched.append({**match, "ig": IG_CATALOG[ig_id]})

    return enriched


def group_by_priority(matches: list[dict]) -> dict[str, list[dict]]:
    """Group match results into priority tiers for display."""
    groups: dict[str, list[dict]] = {"must": [], "should": [], "worth_knowing": []}
    for match in matches:
        tier = match.get("priority", "worth_knowing")
        if tier in groups:
            groups[tier].append(match)
    return groups
