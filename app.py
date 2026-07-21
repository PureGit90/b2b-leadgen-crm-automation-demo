import json
import os
import random

import pandas as pd
import streamlit as st

st.set_page_config(page_title="B2B Lead Gen & CRM Automation", page_icon="🎯", layout="wide")

TARGET_INDUSTRIES = {"Logistics & Supply Chain", "Manufacturing", "Healthcare Services", "SaaS / Software"}
SIZE_SCORE = {
    "1-10": 20,
    "11-50": 55,
    "51-200": 90,
    "201-500": 100,
    "501-1000": 75,
}
TITLES = ["VP of Operations", "Director of Sales", "Head of Growth", "COO", "VP of Marketing"]
FIRST_NAMES = ["Jordan", "Casey", "Morgan", "Taylor", "Riley", "Avery", "Drew", "Sam", "Reese", "Quinn", "Cameron", "Skyler"]
LAST_NAMES = ["Whitfield", "Marchetti", "Osei", "Delacroix", "Novak", "Kwon", "Bellweather", "Faraday", "Nakamura", "Alvez", "Ostrander", "Yun"]


def load_leads(file) -> pd.DataFrame:
    return pd.read_csv(file)


def enrich_leads(df: pd.DataFrame) -> pd.DataFrame:
    """Mock Clay/Apollo-style enrichment: decision maker, size score, ICP score."""
    rng = random.Random(42)
    enriched = []
    for _, row in df.iterrows():
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        title = rng.choice(TITLES)
        email = f"{first.lower()}.{last.lower()}@{row['domain']}"

        industry_score = 100 if row["industry"] in TARGET_INDUSTRIES else 30
        size_score = SIZE_SCORE.get(row["employee_count_range"], 40)
        title_score = 100 if title in ("VP of Operations", "COO", "Director of Sales") else 70

        icp_score = round(industry_score * 0.4 + size_score * 0.4 + title_score * 0.2)

        enriched.append(
            {
                **row.to_dict(),
                "decision_maker_name": f"{first} {last}",
                "decision_maker_title": title,
                "decision_maker_email": email,
                "icp_score": icp_score,
            }
        )
    result = pd.DataFrame(enriched)
    result["segment"] = result["icp_score"].apply(
        lambda s: "🔴 Hot" if s >= 80 else ("🟡 Warm" if s >= 50 else "⚪ Cold")
    )
    return result.sort_values("icp_score", ascending=False)


def _mock_summary(stats: dict) -> str:
    return (
        f"**Executive Summary (mock — no ANTHROPIC_API_KEY set)**\n\n"
        f"Out of {stats['total']} raw leads pulled from Apollo and Clay, {stats['hot']} score as Hot "
        f"(80+, ICP fit on industry, company size, and decision-maker seniority), {stats['warm']} as Warm, "
        f"and {stats['cold']} as Cold.\n\n"
        f"The routing workflow tags each contact in GoHighLevel by segment: Hot leads get an immediate "
        f"call task assigned to a rep and a Slack ping to #new-leads, Warm leads get enrolled in a "
        f"5-touch nurture sequence, and Cold leads go straight to a low-frequency newsletter list so reps "
        f"aren't wasting calls on poor-fit accounts.\n\n"
        f"**Recommended next step:** point this at your actual Clay/Apollo export and GHL sub-account, "
        f"and the same scoring plus routing logic runs automatically on every new batch."
    )


def generate_summary(stats: dict) -> str:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return _mock_summary(stats)
    try:
        import anthropic

        client = anthropic.Anthropic(api_key=api_key)
        prompt = (
            "Write a 150-200 word executive summary for a non-technical business owner about a B2B lead "
            f"enrichment and routing run. {stats['total']} leads processed: {stats['hot']} Hot, "
            f"{stats['warm']} Warm, {stats['cold']} Cold, scored on industry fit, company size, and "
            "decision-maker seniority. Hot leads get an immediate call task in GoHighLevel plus a Slack "
            "alert, Warm leads get a 5-touch nurture sequence, Cold leads go to a newsletter list. "
            "End with one recommended next step."
        )
        message = client.messages.create(
            model="claude-sonnet-5", max_tokens=400, messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text
    except Exception as exc:  # pragma: no cover
        return _mock_summary(stats) + f"\n\n_(Claude API call failed: {exc})_"


def main():
    st.title("🎯 B2B Lead Gen & CRM Automation")
    st.caption(
        "Upload a raw Apollo/Clay lead export — get each lead enriched with a decision-maker contact, "
        "scored against your ICP, segmented Hot/Warm/Cold, and routed straight into a GoHighLevel "
        "workflow with the right follow-up cadence per segment."
    )

    with st.sidebar:
        st.header("Data Source")
        leads_file = st.file_uploader("Raw lead export (CSV)", type="csv")
        use_sample = st.checkbox("Use sample data", value=not leads_file)
        st.divider()
        st.markdown("**ICP definition (this demo):**")
        st.caption(f"Target industries: {', '.join(sorted(TARGET_INDUSTRIES))}")
        st.caption("Target size: 51-500 employees. Senior titles score highest.")
        st.divider()
        st.caption(
            "Set `ANTHROPIC_API_KEY` for a live Claude-generated executive summary. Without it, the "
            "demo shows a realistic mock summary."
        )

    if use_sample:
        leads_file = "sample_data/raw_leads_sample.csv"

    if not leads_file:
        st.info("Upload a lead CSV or check 'Use sample data' in the sidebar.")
        return

    raw = load_leads(leads_file)
    enriched = enrich_leads(raw)

    stats = {
        "total": len(enriched),
        "hot": (enriched["segment"] == "🔴 Hot").sum(),
        "warm": (enriched["segment"] == "🟡 Warm").sum(),
        "cold": (enriched["segment"] == "⚪ Cold").sum(),
    }

    st.subheader("Enrichment + Scoring Results")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total leads processed", stats["total"])
    c2.metric("🔴 Hot (80+)", stats["hot"])
    c3.metric("🟡 Warm (50-79)", stats["warm"])
    c4.metric("⚪ Cold (<50)", stats["cold"])

    st.divider()
    st.subheader("Executive Summary")
    with st.spinner("Generating summary..."):
        summary = generate_summary(stats)
    st.markdown(summary)

    st.divider()
    tab1, tab2 = st.tabs(["📋 Enriched Lead List", "🔀 GHL Routing Workflow"])

    with tab1:
        st.write("Each lead enriched with a decision-maker contact and scored against the ICP above.")
        display_cols = [
            "company_name", "domain", "industry", "employee_count_range",
            "decision_maker_name", "decision_maker_title", "decision_maker_email",
            "icp_score", "segment",
        ]
        st.dataframe(enriched[display_cols], use_container_width=True)
        csv = enriched[display_cols].to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download enriched leads (ready for GHL import)", csv, "enriched_leads.csv", "text/csv")

    with tab2:
        st.write(
            "This is the n8n workflow that takes the enrichment webhook, scores each lead into a "
            "segment, and routes it into GoHighLevel with the matching follow-up cadence."
        )
        with open("ghl_routing_workflow.json") as f:
            workflow = f.read()
        st.download_button("⬇️ Download ghl_routing_workflow.json", workflow, "ghl_routing_workflow.json", "application/json")
        with st.expander("View workflow JSON", expanded=True):
            st.code(workflow, language="json")

    st.divider()
    st.caption(
        "This is an MVP demo built against sample data before applying. Production version: live Clay/"
        "Apollo API pulls, real GoHighLevel sub-account connection, and a scheduled daily enrichment run."
    )


if __name__ == "__main__":
    main()
