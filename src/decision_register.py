"""
Business Decision Register.
For a given IG, extracts product/business decisions hidden inside technical requirements.
Uses prompt caching on IG content (static) to reduce API cost.
"""

import json
import os
import pathlib
import anthropic

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

IG_CONTENT_DIR = pathlib.Path(__file__).parent.parent / "ig_content"

SYSTEM_PROMPT = """You are a FHIR expert helping product managers and business analysts
understand what Implementation Guide requirements mean for their product decisions.

Your job is to surface the business decisions HIDDEN inside technical conformance requirements.
Focus on requirements that would surprise a PM who hasn't read the IG — not obvious things like
"you need a Patient resource." Look for constraints that create product, UX, data model, or
workflow decisions.

Return a valid JSON array. Each object must have:
- "plain_english": string — what this requirement means in plain language (1-2 sentences, no jargon)
- "raw_requirement": string — the closest verbatim quote from the IG (keep under 150 chars)
- "product_decision": string — the specific product/UX/data model decision this implies
- "questions_to_ask": array of 2-3 strings — questions a PM must answer before engineering starts
- "downstream_impact": array of strings — areas affected, from: ["UX", "data model", "workflow",
  "audit/compliance", "integration", "API contract", "user permissions"]
- "surprise_level": string — "high" (most PMs would miss this) or "medium" (worth highlighting)

Return only "high" and "medium" surprises — skip obvious requirements.
Order by surprise_level descending, then by downstream impact breadth.
Return only the JSON array, no surrounding text."""


def load_ig_content(ig_id: str) -> str | None:
    """
    Load pre-processed IG content from local markdown files.
    Returns None if content hasn't been processed yet for this IG.
    """
    ig_dir = IG_CONTENT_DIR / ig_id
    if not ig_dir.exists():
        return None

    sections = [
        "must_support.md",
        "capability_statements.md",
        "profiles_narrative.md",
        "conformance_requirements.md",
    ]

    parts = []
    for section in sections:
        path = ig_dir / section
        if path.exists():
            parts.append(f"## {section.replace('.md', '').replace('_', ' ').title()}\n\n{path.read_text()}")

    return "\n\n---\n\n".join(parts) if parts else None


def extract_decisions(ig_id: str, ig_name: str, product_context: dict) -> list[dict] | None:
    """
    Extract business decisions from an IG for the given product context.
    Returns None if IG content isn't available yet.
    Uses prompt caching on IG content to reduce cost across multiple calls.
    """
    ig_content = load_ig_content(ig_id)

    if not ig_content:
        return None

    context_summary = _format_context(product_context)

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=3000,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": [
                    # Cache the IG content — it's the same for every product context
                    {
                        "type": "text",
                        "text": f"# {ig_name} — Implementation Guide Content\n\n{ig_content}",
                        "cache_control": {"type": "ephemeral"},
                    },
                    {
                        "type": "text",
                        "text": (
                            f"Product context:\n{context_summary}\n\n"
                            "Extract the business decisions hidden in this IG's requirements "
                            "that are relevant to this specific product context."
                        ),
                    },
                ],
            }
        ],
    )

    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    return json.loads(raw)


def _format_context(product_context: dict) -> str:
    lines = []
    if product_context.get("product_types"):
        lines.append(f"Product type: {', '.join(product_context['product_types'])}")
    if product_context.get("integration_partners"):
        lines.append(f"Integration partners: {', '.join(product_context['integration_partners'])}")
    if product_context.get("data_types"):
        lines.append(f"Data exchanged: {', '.join(product_context['data_types'])}")
    return "\n".join(lines) if lines else "General health tech product"


def has_content(ig_id: str) -> bool:
    """Check if pre-processed content exists for this IG."""
    ig_dir = IG_CONTENT_DIR / ig_id
    return ig_dir.exists() and any(ig_dir.glob("*.md"))
