"""
IG Compass — main Streamlit application.
Helps product managers and business analysts find and understand
the FHIR Implementation Guides relevant to their product.
"""

import streamlit as st
from src.intake_fields import (
    PRODUCT_TYPES,
    INTEGRATION_PARTNERS,
    DATA_TYPES,
    REGULATORY_CONTEXT,
    TEAM_ROLE,
    normalize_selections,
)
from src.discovery import match_igs, group_by_priority
from src.decision_register import extract_decisions, has_content

# ── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="IG Compass",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Header ────────────────────────────────────────────────────────────────────

st.title("🧭 IG Compass")
st.markdown(
    "**Find the FHIR Implementation Guides that apply to your product — "
    "and understand what they mean for your decisions.**"
)
st.caption(
    "Built for product managers and business analysts. No FHIR expertise required."
)
st.divider()

# ── Intake form ───────────────────────────────────────────────────────────────

with st.form("intake_form"):
    st.subheader("Tell us about your product")
    st.caption(
        "Answer as many as apply. More context = more precise IG matches."
    )

    col1, col2 = st.columns(2)

    with col1:
        product_type_labels = st.multiselect(
            "What type of product are you building?",
            options=[label for label, _ in PRODUCT_TYPES],
            max_selections=4,
            help="Select all that apply. If your product spans multiple types, select all of them.",
        )
        integration_partner_labels = st.multiselect(
            "Who are your integration partners?",
            options=[label for label, _ in INTEGRATION_PARTNERS],
        )

    with col2:
        data_type_labels = st.multiselect(
            "What data does your product need to exchange?",
            options=[label for label, _ in DATA_TYPES],
        )
        regulatory_context_labels = st.multiselect(
            "What regulatory or program context applies?",
            options=[label for label, _ in REGULATORY_CONTEXT],
        )

    role_label = st.selectbox(
        "Your role (shapes how results are presented)",
        options=[label for label, _ in TEAM_ROLE],
        index=0,
    )

    submitted = st.form_submit_button(
        "Find my Implementation Guides →",
        type="primary",
        use_container_width=True,
    )

# ── Results ───────────────────────────────────────────────────────────────────

if submitted:
    if not any([product_type_labels, integration_partner_labels, data_type_labels]):
        st.warning("Please fill in at least one field to get meaningful results.")
        st.stop()

    # Normalize display labels → tags
    intake = {
        "product_types": normalize_selections(product_type_labels, PRODUCT_TYPES),
        "integration_partners": normalize_selections(integration_partner_labels, INTEGRATION_PARTNERS),
        "data_types": normalize_selections(data_type_labels, DATA_TYPES),
        "regulatory_context": normalize_selections(regulatory_context_labels, REGULATORY_CONTEXT),
        "role": normalize_selections([role_label], TEAM_ROLE)[0] if role_label else "pm",
    }

    with st.spinner("Mapping your product to FHIR Implementation Guides..."):
        try:
            matches = match_igs(intake)
        except Exception as e:
            st.error(f"Something went wrong during IG matching: {e}")
            st.stop()

    if not matches:
        st.info("No IGs matched your intake. Try selecting more options.")
        st.stop()

    grouped = group_by_priority(matches)
    total = len(matches)

    st.success(f"Found **{total} relevant Implementation Guide{'s' if total != 1 else ''}** for your product.")
    st.divider()

    # Priority tier display
    tier_config = {
        "must": {
            "label": "🔴 Must Implement",
            "description": "Your product cannot be compliant or achieve core integration without these.",
            "color": "#ff4b4b",
        },
        "should": {
            "label": "🟡 Should Implement",
            "description": "Significantly expands your interoperability surface for this use case.",
            "color": "#ffa500",
        },
        "worth_knowing": {
            "label": "🟢 Worth Knowing",
            "description": "May become relevant as your product grows. Good to understand now.",
            "color": "#21c354",
        },
    }

    for tier, config in tier_config.items():
        tier_matches = grouped.get(tier, [])
        if not tier_matches:
            continue

        st.subheader(config["label"])
        st.caption(config["description"])

        for match in tier_matches:
            ig = match["ig"]
            ig_id = match["ig_id"]

            with st.expander(
                f"**{ig['name']}** (v{ig['version']}) — Complexity: {ig['complexity']}"
            ):
                # Core info
                st.markdown(f"**Why this applies to your product:**  \n{match['rationale']}")
                st.markdown(f"**Key thing to know:**  \n{match['key_implication']}")
                st.markdown(f"**Start here:**  \n{match['first_thing_to_read']}")

                if ig["dependencies"]:
                    from src.ig_catalog import IG_CATALOG
                    dep_names = [IG_CATALOG[d]["name"] for d in ig["dependencies"] if d in IG_CATALOG]
                    st.caption(f"⚠️ Depends on: {', '.join(dep_names)}")

                col_link, col_btn = st.columns([1, 2])
                with col_link:
                    st.link_button("View full IG ↗", ig["url"])

                # Business decision register
                with col_btn:
                    btn_key = f"decisions_{ig_id}"
                    if st.button(
                        f"Show product decisions hidden in this IG",
                        key=btn_key,
                        help="Surfaces business and UX decisions embedded in technical requirements.",
                    ):
                        st.session_state[f"show_decisions_{ig_id}"] = True

                if st.session_state.get(f"show_decisions_{ig_id}"):
                    if not has_content(ig_id):
                        st.info(
                            f"📋 IG content for **{ig['name']}** hasn't been processed yet. "
                            f"Run `python scripts/fetch_ig.py {ig_id}` to add it. "
                            f"[Track progress on GitHub](https://github.com/nixie04/ig-compass/issues)"
                        )
                    else:
                        with st.spinner(f"Extracting product decisions from {ig['name']}..."):
                            decisions = extract_decisions(ig_id, ig["name"], intake)

                        if not decisions:
                            st.info("No high-surprise decisions found for this IG + product context.")
                        else:
                            st.markdown("#### Business Decisions in This IG")
                            st.caption(
                                "These are product, UX, and data model decisions embedded in "
                                "technical requirements — things your team needs to decide "
                                "**before** engineering starts."
                            )

                            for i, decision in enumerate(decisions, 1):
                                surprise_badge = "🔴 High surprise" if decision.get("surprise_level") == "high" else "🟡 Worth noting"
                                st.markdown(f"**{i}. {decision['plain_english']}** {surprise_badge}")

                                with st.expander("Details + questions to answer first"):
                                    st.markdown(f"*From the IG:* _{decision['raw_requirement']}_")
                                    st.markdown(f"**Product decision:** {decision['product_decision']}")
                                    st.markdown("**Questions to answer before engineering starts:**")
                                    for q in decision.get("questions_to_ask", []):
                                        st.markdown(f"- {q}")
                                    impacts = ", ".join(decision.get("downstream_impact", []))
                                    st.caption(f"Impacts: {impacts}")

        st.divider()

    # Footer
    st.caption(
        "IG Compass is built by [Nikita Ravindran](https://medium.com/@ravindran.nikita) · "
        "[GitHub](https://github.com/nixie04/ig-compass) · "
        "Powered by Claude"
    )
