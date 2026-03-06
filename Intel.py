import streamlit as st

st.set_page_config(page_title="Cargo Market Intel", page_icon="✈️")
st.title("✈️ dnata Cargo — Market Intelligence Prompt Builder")
st.caption("Build structured cargo intel prompts using the CCSCR framework")

# ── SECTION 1: CCSCR FRAMEWORK ──────────────────────────────────────────────
st.subheader("Step 1: Enter your CCSCR Framework")

context = st.selectbox(
    "Context — Airport & Market Focus",
    ["DXB (Dubai International)", "DWC (Al Maktoum)", "DXB + DWC", "Middle East Region"]
)

constraints = st.text_area(
    "Constraints",
    value="Budget: AED 500K–1M annually; Audience: SVP / CFO / VP Operations; Use conservative estimates; Flag data accuracy issues"
)

structure = st.selectbox(
    "Structure — Report Type",
    [
        "Market Trend Analysis",
        "Vendor Comparison (WorldACD vs Xeneta vs Rotate)",
        "ROI Business Case",
        "Competitive Positioning",
        "Cargo Product Opportunity Assessment",
        "Strategic Outlook (12-month)",
    ]
)

checkpoints = st.multiselect(
    "Checkpoints — Cargo Product Focus",
    ["General Cargo", "E-commerce", "Perishables", "Pharma", "Valuables",
     "Fashion", "Sea-Air", "AVI", "Aerospace", "Automotive"],
    default=["E-commerce", "Pharma", "Perishables"]
)

review = st.selectbox(
    "Review — Timeframe",
    ["Current (2025–2026)", "Near-term (12 months)", "Strategic (2–5 years)", "Historical comparison"]
)

# ── SECTION 2: CUSTOM QUESTION ───────────────────────────────────────────────
st.subheader("Step 2: Paste your cargo intel question or draft")

draft = st.text_area(
    "Your question / draft prompt:",
    height=140,
    placeholder="e.g. What are the growth opportunities for pharma cargo at DXB in 2025-2026?"
)

# ── SECTION 3: GENERATE ──────────────────────────────────────────────────────
if st.button("🚀 Build Cargo Intel Prompt"):
    if not draft.strip():
        st.error("Please enter a cargo intel question before building.")
    else:
        products = ", ".join(checkpoints) if checkpoints else "All Products"

        enhanced = f"""You are the Senior Market Intelligence Advisor for dnata cargo, a leading air cargo ground handler at {context}.

CONTEXT:
- Airport / Market: {context}
- Timeframe: {review}
- Cargo Products in scope: {products}

CONSTRAINTS:
{constraints}

STRUCTURE REQUIRED:
Deliver a {structure} with the following sections:
1. Executive Summary (3–5 bullet points, key commercial insight first)
2. Market Analysis (data-informed, cite sources or flag where estimates are used)
3. Competitive / Vendor Landscape (where applicable)
4. Financial Impact / ROI (conservative estimates, confidence levels: HIGH / MEDIUM / LOW)
5. Risk Assessment (top 3 risks + mitigation strategies)
6. Recommendations (2–3 actionable steps for the dnata commercial team)

CHECKPOINTS:
- Validate all capacity data against operational actuals — flag discrepancies vs tools like Rotate or WorldACD
- Ensure GDPR compliance for any EU carrier data referenced
- Use conservative projections aligned with CFO-level scrutiny
- Note any assumptions clearly

TASK:
{draft.strip()}"""

        st.subheader("✅ Your Structured Cargo Intel Prompt")
        st.text_area("Copy this into Claude, ChatGPT, or your AI tool:", value=enhanced, height=420)
        st.success("Prompt built! Paste it into Claude.ai or your preferred AI tool to get your analysis.")

        # Quick reference panel
        st.markdown("---")
        st.subheader("📋 Quick Reference — Suggested Follow-up Questions")

        follow_ups = {
            "Market Trend Analysis": [
                "How is DXB positioned vs DOH and AUH for cargo volumes?",
                "What trade lanes are growing fastest through Dubai?",
            ],
            "Vendor Comparison (WorldACD vs Xeneta vs Rotate)": [
                "Which tool has the most accurate capacity data for ME routes?",
                "How do pricing tiers compare for a ground handler budget?",
            ],
            "ROI Business Case": [
                "What revenue uplift can we project from better lane targeting?",
                "What's a realistic payback period at AED 750K investment?",
            ],
            "Competitive Positioning": [
                "What differentiators should dnata emphasise vs Menzies?",
                "Which new airline contracts are most winnable in 2025?",
            ],
            "Cargo Product Opportunity Assessment": [
                "Which product vertical has the highest growth potential at DWC?",
                "What infrastructure is needed to grow pharma cold chain volumes?",
            ],
            "Strategic Outlook (12-month)": [
                "What macro risks should the commercial team monitor in H2 2026?",
                "How will geopolitical shifts affect Middle East cargo demand?",
            ],
        }

        suggestions = follow_ups.get(structure, [])
        for q in suggestions:
            st.markdown(f"→ {q}")