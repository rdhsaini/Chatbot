import streamlit as st
from io import BytesIO
from datetime import datetime

st.set_page_config(page_title="Business Case Generator", page_icon="📄")
st.title("📄 dnata Cargo — Market Intelligence Business Case Generator")
st.caption("Fill in the fields below and download a ready-to-present Word document")

# ── SECTION 1: DOCUMENT SETTINGS ─────────────────────────────────────────────
st.subheader("Step 1: Document Settings")

col1, col2 = st.columns(2)
with col1:
    airport_scope = st.selectbox(
        "Airport Scope",
        ["DXB (Dubai International)", "DWC (Al Maktoum)", "DXB + DWC", "Middle East Region"]
    )
    prepared_for = st.text_input("Prepared For (Role)", value="Senior Vice President, Commercial Operations")
    prepared_by  = st.text_input("Prepared By (Team)", value="Commercial Advisory Team")

with col2:
    doc_date     = st.text_input("Document Date", value="March 2026")
    doc_version  = st.text_input("Version", value="Version 1.0 — First Draft for Review")
    classification = st.selectbox("Classification", ["Confidential — Internal Use Only", "Internal Use Only", "Restricted"])

# ── SECTION 2: INVESTMENT & BUDGET ───────────────────────────────────────────
st.subheader("Step 2: Investment & Budget Parameters")

col3, col4 = st.columns(2)
with col3:
    budget_low  = st.number_input("Budget Lower Bound (AED)", value=500000, step=50000)
    budget_high = st.number_input("Budget Upper Bound (AED)", value=1000000, step=50000)
    mid_budget  = st.number_input("Mid-range Annual Estimate (AED)", value=750000, step=50000)

with col4:
    payback     = st.text_input("Estimated Payback Period", value="~11 months")
    roi_12m     = st.text_input("ROI at 12 Months", value="~106%")
    roi_18m     = st.text_input("ROI at 18 Months", value="~155%")

# ── SECTION 3: CARGO PRODUCTS ─────────────────────────────────────────────────
st.subheader("Step 3: Cargo Products in Scope")

products_selected = st.multiselect(
    "Select cargo product verticals",
    ["General Cargo", "E-commerce", "Perishables", "Pharma / Temperature-Controlled",
     "Valuables", "Fashion", "Sea-Air", "AVI (Live Animals)", "Aerospace", "Automotive"],
    default=["General Cargo", "E-commerce", "Perishables", "Pharma / Temperature-Controlled",
             "Valuables", "Fashion", "Sea-Air", "AVI (Live Animals)", "Aerospace", "Automotive"]
)

# ── SECTION 4: VENDORS ────────────────────────────────────────────────────────
st.subheader("Step 4: Vendors to Assess")

vendors_selected = st.multiselect(
    "Select vendors for the assessment",
    ["Rotate", "WorldACD", "Xeneta", "IATA Cargo iQ", "Statista", "CargoLogicAir"],
    default=["Rotate", "WorldACD", "Xeneta", "IATA Cargo iQ", "Statista", "CargoLogicAir"]
)

rotate_flag = st.checkbox(
    "⚠️ Flag Rotate data accuracy concern (capacity figures appeared lower than known actuals)",
    value=True
)

# ── SECTION 5: KEY RISKS ──────────────────────────────────────────────────────
st.subheader("Step 5: Key Risks to Include")

risk_accuracy   = st.checkbox("Data accuracy / capacity validation risk", value=True)
risk_forecast   = st.checkbox("Forecast accuracy threshold risk", value=True)
risk_gdpr       = st.checkbox("GDPR non-compliance risk (EU carrier data)", value=True)
risk_change     = st.checkbox("Organisational change resistance", value=True)
risk_lockin     = st.checkbox("Vendor lock-in risk", value=True)
risk_budget     = st.checkbox("Budget overrun risk", value=True)

# ── SECTION 6: CUSTOM NOTES ───────────────────────────────────────────────────
st.subheader("Step 6: Additional Notes for Executive Summary (optional)")

custom_notes = st.text_area(
    "Any additional context or custom notes to include in the Executive Summary:",
    height=100,
    placeholder="e.g. This investment aligns with our 2026 commercial strategy to grow pharma volumes by 20%..."
)

# ── GENERATE BUTTON ───────────────────────────────────────────────────────────
st.markdown("---")
if st.button("📥 Generate Business Case Document"):

    try:
        from docx import Document # type: ignore
        from docx.shared import Pt, RGBColor, Inches, Cm # type: ignore
        from docx.enum.text import WD_ALIGN_PARAGRAPH # type: ignore
        from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL # type: ignore
        from docx.oxml.ns import qn # pyright: ignore[reportMissingImports]
        from docx.oxml import OxmlElement # pyright: ignore[reportMissingImports]
        import copy
    except ImportError:
        st.error("Missing dependency: run  pip install python-docx  then restart the app.")
        st.stop()

    # ── Helpers ───────────────────────────────────────────────────────────────
    BLUE    = RGBColor(0x00, 0x30, 0x87)
    MIDBLUE = RGBColor(0x00, 0x66, 0xCC)
    RED     = RGBColor(0xCC, 0x00, 0x00)
    GREY    = RGBColor(0x55, 0x55, 0x55)

    def set_cell_bg(cell, hex_color):
        tc   = cell._tc
        tcPr = tc.get_or_add_tcPr()
        shd  = OxmlElement('w:shd')
        shd.set(qn('w:val'),   'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'),  hex_color)
        tcPr.append(shd)

    def add_heading(doc, text, level=1):
        p = doc.add_heading(text, level=level)
        for run in p.runs:
            run.font.color.rgb = BLUE if level <= 2 else MIDBLUE
        return p

    def add_para(doc, text, bold=False, italic=False, color=None, size=11):
        p   = doc.add_paragraph()
        run = p.add_run(text)
        run.bold        = bold
        run.italic      = italic
        run.font.size   = Pt(size)
        if color:
            run.font.color.rgb = color
        return p

    def add_bullet(doc, text, bold_prefix=""):
        p = doc.add_paragraph(style='List Bullet')
        if bold_prefix:
            r = p.add_run(bold_prefix + " ")
            r.bold = True
            r.font.size = Pt(11)
        r2 = p.add_run(text)
        r2.font.size = Pt(11)
        return p

    def set_col_width(table, col_idx, width_cm):
        for row in table.rows:
            row.cells[col_idx].width = Cm(width_cm)

    def style_header_row(table, bg="D5E3F0"):
        row = table.rows[0]
        for cell in row.cells:
            set_cell_bg(cell, bg)
            for para in cell.paragraphs:
                for run in para.runs:
                    run.bold = True
                    run.font.color.rgb = BLUE
                    run.font.size = Pt(10)

    # ── Build document ────────────────────────────────────────────────────────
    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin    = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin   = Cm(2.5)
        section.right_margin  = Cm(2.5)

    # Default font
    doc.styles['Normal'].font.name = 'Arial'
    doc.styles['Normal'].font.size = Pt(11)

    products_str = ", ".join(products_selected) if products_selected else "All Products"
    vendors_str  = ", ".join(vendors_selected)  if vendors_selected  else "Rotate, WorldACD, Xeneta"
    budget_str   = f"AED {budget_low:,} – {budget_high:,}"

    # ── COVER PAGE ────────────────────────────────────────────────────────────
    doc.add_paragraph("")
    doc.add_paragraph("")
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("dnata Cargo")
    r.bold = True; r.font.size = Pt(28); r.font.color.rgb = BLUE

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = sub.add_run("MARKET INTELLIGENCE SYSTEM")
    r2.font.size = Pt(18); r2.font.color.rgb = MIDBLUE

    doc.add_paragraph("")
    line = doc.add_paragraph()
    line.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = line.add_run("Executive Business Case")
    r3.bold = True; r3.font.size = Pt(16); r3.font.color.rgb = BLUE

    doc.add_paragraph("")
    for label, value in [
        ("Prepared for:", prepared_for),
        ("Prepared by:",  prepared_by),
        ("Airport Scope:", airport_scope),
        ("Date:",         doc_date),
        ("Version:",      doc_version),
        ("Classification:", classification),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_l = p.add_run(label + "  ")
        r_l.bold = True; r_l.font.size = Pt(11); r_l.font.color.rgb = BLUE
        r_v = p.add_run(value)
        r_v.font.size = Pt(11); r_v.font.color.rgb = GREY

    doc.add_page_break()

    # ── 1. EXECUTIVE SUMMARY ─────────────────────────────────────────────────
    add_heading(doc, "1. Executive Summary", 1)
    add_heading(doc, "Strategic Imperative", 2)
    add_para(doc,
        "The air cargo industry operates in an increasingly dynamic environment characterised by volatile "
        "demand patterns, rapid capacity adjustments, and shifting competitive landscapes. dnata Cargo currently "
        "relies on manual, time-intensive processes to track market trends and competitor activities, resulting "
        f"in visibility gaps that impact our ability to optimise operations and capture available cargo capacity at {airport_scope}."
    )

    if custom_notes.strip():
        doc.add_paragraph("")
        add_para(doc, "Additional Context:", bold=True)
        add_para(doc, custom_notes.strip())

    add_heading(doc, "Business Case Summary", 2)
    add_para(doc, "A market intelligence system will enable the Commercial team to:", bold=True)
    add_bullet(doc, "Validate internal volume forecasts against real-time carrier market intelligence, reducing forecast errors from unexpected airline schedule changes and capacity adjustments.")
    add_bullet(doc, "Optimise resource scheduling, equipment planning, and warehouse space allocation — minimising emergency overtime costs and capacity constraint losses.")
    add_bullet(doc, f"Identify untapped cargo opportunities by product type across: {products_str}.")
    add_bullet(doc, "Benchmark pricing, service levels, and performance metrics competitively across the Dubai cargo handling market.")

    add_heading(doc, "Investment Summary", 2)
    tbl = doc.add_table(rows=2, cols=3)
    tbl.style = 'Table Grid'
    headers = ["Investment Range (Annual)", "Target Payback Period", "Decision Timeline"]
    values  = [budget_str, payback, "Q2 2026 Vendor Selection"]
    for i, (h, v) in enumerate(zip(headers, values)):
        tbl.rows[0].cells[i].text = h
        tbl.rows[1].cells[i].text = v
    style_header_row(tbl)
    doc.add_paragraph("")

    doc.add_page_break()

    # ── 2. CURRENT STATE ─────────────────────────────────────────────────────
    add_heading(doc, "2. Current State Assessment", 1)
    add_heading(doc, "2.1 Operational Challenges", 2)
    add_bullet(doc, "Manual Data Collection: Market trend information is gathered through time-intensive manual processes.", "")
    add_bullet(doc, "Carrier Capacity Blind Spots: No systematic tracking of real-time carrier schedule changes or aircraft type swaps at " + airport_scope + ".")
    add_bullet(doc, "Product-Specific Intelligence Deficiency: Insufficient tracking of commodity-specific trends across specialised cargo segments.")
    add_bullet(doc, "Competitive Benchmarking Limitations: Limited access to pricing, service level, and performance metrics across the Dubai ground handling market.")
    add_bullet(doc, "Seasonal Pattern Analysis: Inability to systematically access seasonal trends and peak demand patterns for accurate capacity planning.")

    add_heading(doc, "2.2 Pilot Assessment: Rotate Platform", 2)
    if rotate_flag:
        p = doc.add_paragraph(style='List Bullet')
        r_b = p.add_run("Data Accuracy Concern: ")
        r_b.bold = True; r_b.font.color.rgb = RED; r_b.font.size = Pt(11)
        r_t = p.add_run(
            "Capacity figures presented by Rotate appeared lower than known operational actuals for the past year at "
            + airport_scope + ". Formal validation against dnata operational actuals is mandatory before any vendor commitment."
        )
        r_t.font.size = Pt(11)
    else:
        add_para(doc, "Rotate platform evaluation is ongoing. Results to be documented upon completion.")

    doc.add_page_break()

    # ── 3. FUNCTIONAL REQUIREMENTS ───────────────────────────────────────────
    add_heading(doc, "3. Functional Requirements", 1)
    req_data = [
        ["#", "Capability Area", "Specific Requirement", "Priority"],
        ["1",  "Real-Time Capacity Intelligence",  "Live tracking of carrier schedule changes, frequency adjustments, aircraft type swaps at " + airport_scope, "Critical"],
        ["2",  "Actual Tonnage Validation",         "Cross-validate capacity data against known operational actuals — mandatory given Rotate pilot finding", "Critical"],
        ["3",  "Product-Wise Analytics",            "Disaggregated data by cargo vertical: " + products_str, "Critical"],
        ["4",  "Airline Network Intelligence",      "Carrier-level analysis: route profitability, capacity utilisation, new route launches", "High"],
        ["5",  "Multi-Modal / Sea-Air",             "Dubai sea-air corridor data: feeder routing, dwell times, competitive positioning vs Singapore", "High"],
        ["6",  "Seasonal Trend Forecasting",        "Historical and predictive seasonal trend analysis by product category and trade lane", "High"],
        ["7",  "Regional Market Dynamics",          "Middle East & Africa dynamics: yield trends, volume shifts, ground handler performance at DXB, DWC, AUH, DOH", "High"],
        ["8",  "Competitive Benchmarking",          "Pricing benchmarks, service level comparisons, and market share analysis", "Medium"],
        ["9",  "Industry Alerts",                   "Automated alerts for airline entries, route suspensions, freighter additions, regulatory changes", "Medium"],
        ["10", "Reporting & Export",                "Customisable dashboards, scheduled reports, data export for internal planning tools", "Medium"],
        ["11", "GDPR Compliance",                   "Full GDPR compliance for EU carrier data; documented data governance and DPA from vendor", "Critical"],
    ]
    tbl2 = doc.add_table(rows=len(req_data), cols=4)
    tbl2.style = 'Table Grid'
    for i, row in enumerate(req_data):
        for j, val in enumerate(row):
            cell = tbl2.rows[i].cells[j]
            cell.text = val
            for para in cell.paragraphs:
                for run in para.runs:
                    run.font.size = Pt(10)
                    if i == 0:
                        run.bold = True
                        run.font.color.rgb = BLUE
                    if j == 3 and i > 0:
                        run.bold = True
                        if val == "Critical": run.font.color.rgb = RED
                        elif val == "High":   run.font.color.rgb = MIDBLUE
    style_header_row(tbl2)
    doc.add_paragraph("")
    doc.add_page_break()

    # ── 4. VENDOR ASSESSMENT ─────────────────────────────────────────────────
    add_heading(doc, "4. Vendor Assessment Framework", 1)
    add_heading(doc, "4.1 Evaluation Criteria & Weightings", 2)
    criteria = [
        ["Evaluation Criterion",              "Weighting", "Rationale"],
        ["Data Accuracy & Validation",        "30%",       "Critical given Rotate pilot discrepancy — must validate against actuals"],
        ["Regional Coverage (ME/DXB/DWC)",    "25%",       "Must have granular Middle East coverage at airport level"],
        ["Product-Level Analytics Depth",     "20%",       "Ability to disaggregate by all selected cargo product verticals"],
        ["System Integration & Usability",    "15%",       "Ease of adoption; API/export capability"],
        ["Cost-Benefit & Vendor Stability",   "10%",       f"Transparent pricing within {budget_str}; long-term viability"],
    ]
    tbl3 = doc.add_table(rows=len(criteria), cols=3)
    tbl3.style = 'Table Grid'
    for i, row in enumerate(criteria):
        for j, val in enumerate(row):
            tbl3.rows[i].cells[j].text = val
            for para in tbl3.rows[i].cells[j].paragraphs:
                for run in para.runs:
                    run.font.size = Pt(10)
    style_header_row(tbl3)

    doc.add_paragraph("")
    add_heading(doc, "4.2 Shortlisted Vendors", 2)
    add_para(doc, f"Vendors selected for formal assessment: {vendors_str}", bold=True)
    if rotate_flag and "Rotate" in vendors_selected:
        add_para(doc,
            "Note: Rotate requires mandatory data accuracy revalidation before scoring can be finalised. "
            "Capacity figures must be validated against DXB/DWC operational actuals.",
            color=RED
        )

    doc.add_page_break()

    # ── 5. ROI & FINANCIAL CASE ───────────────────────────────────────────────
    add_heading(doc, "5. Financial Case & ROI", 1)
    add_heading(doc, "5.1 Investment Costs", 2)
    costs = [
        ["Cost Item",                        "Year 1 (AED)",            "Ongoing Annual (AED)"],
        ["Platform Licence (mid-range)",     f"{mid_budget:,}",         f"{mid_budget:,}"],
        ["Implementation & Onboarding",      "75,000",                  "—"],
        ["Training & Change Management",     "50,000",                  "25,000"],
        ["IT Integration & Support",         "50,000",                  "25,000"],
        ["Total Investment",                 f"{mid_budget + 175000:,}", f"{mid_budget + 25000:,}"],
    ]
    tbl4 = doc.add_table(rows=len(costs), cols=3)
    tbl4.style = 'Table Grid'
    for i, row in enumerate(costs):
        for j, val in enumerate(row):
            tbl4.rows[i].cells[j].text = val
            for para in tbl4.rows[i].cells[j].paragraphs:
                for run in para.runs:
                    run.font.size = Pt(10)
                    if i == len(costs) - 1:
                        run.bold = True
    style_header_row(tbl4)
    set_cell_bg(tbl4.rows[len(costs)-1].cells[0], "D5E3F0")
    set_cell_bg(tbl4.rows[len(costs)-1].cells[1], "D5E3F0")
    set_cell_bg(tbl4.rows[len(costs)-1].cells[2], "D5E3F0")

    doc.add_paragraph("")
    add_heading(doc, "5.2 Quantified Benefits (Conservative)", 2)
    benefits = [
        ["Benefit",                                          "Annual Value (AED)", "Confidence"],
        ["Revenue uplift from untapped lane targeting",      "550,000",            "MEDIUM"],
        ["Yield improvement via pricing intelligence",       "400,000",            "MEDIUM"],
        ["Resource optimisation (overtime reduction)",       "300,000",            "HIGH"],
        ["Forecast accuracy improvement",                    "350,000",            "MEDIUM"],
        ["Commercial team productivity saving",              "200,000",            "HIGH"],
        ["Total Estimated Annual Benefit",                   "1,800,000",          "MEDIUM"],
    ]
    tbl5 = doc.add_table(rows=len(benefits), cols=3)
    tbl5.style = 'Table Grid'
    for i, row in enumerate(benefits):
        for j, val in enumerate(row):
            tbl5.rows[i].cells[j].text = val
            for para in tbl5.rows[i].cells[j].paragraphs:
                for run in para.runs:
                    run.font.size = Pt(10)
                    if i == len(benefits) - 1:
                        run.bold = True
                    if j == 2 and i > 0:
                        run.bold = True
                        if val == "HIGH":   run.font.color.rgb = RGBColor(0x00, 0x66, 0x00)
                        elif val == "MEDIUM": run.font.color.rgb = RGBColor(0xCC, 0x66, 0x00)
    style_header_row(tbl5)

    doc.add_paragraph("")
    add_heading(doc, "5.3 ROI Summary", 2)
    roi_rows = [
        ["Metric",               "Value",   "Note"],
        ["ROI at 12 Months",     roi_12m,   "Conservative estimate"],
        ["ROI at 18 Months",     roi_18m,   "Conservative estimate"],
        ["Payback Period",       payback,   f"Based on mid-range investment of AED {mid_budget:,}"],
    ]
    tbl6 = doc.add_table(rows=len(roi_rows), cols=3)
    tbl6.style = 'Table Grid'
    for i, row in enumerate(roi_rows):
        for j, val in enumerate(row):
            tbl6.rows[i].cells[j].text = val
            for para in tbl6.rows[i].cells[j].paragraphs:
                for run in para.runs:
                    run.font.size = Pt(10)
                    if j == 1 and i > 0:
                        run.bold = True; run.font.color.rgb = MIDBLUE
    style_header_row(tbl6)
    doc.add_page_break()

    # ── 6. RISK ASSESSMENT ────────────────────────────────────────────────────
    add_heading(doc, "6. Risk Assessment", 1)
    risk_rows = [["Risk", "Likelihood", "Impact", "Mitigation Strategy"]]
    if risk_accuracy:
        risk_rows.append(["Data accuracy / capacity validation not aligned with actuals", "HIGH", "HIGH", "Mandatory validation phase for all vendors; accuracy SLA in contract"])
    if risk_forecast:
        risk_rows.append(["Forecast accuracy falls below threshold post-implementation", "MEDIUM", "HIGH", "Define ±10% accuracy KPI; 6-month review with exit option"])
    if risk_gdpr:
        risk_rows.append(["GDPR non-compliance for EU carrier data", "LOW", "HIGH", "Require vendor GDPR certification and signed DPA before contract execution"])
    if risk_change:
        risk_rows.append(["Organisational change resistance", "MEDIUM", "MEDIUM", "Structured change management; 2 commercial team champions; phased rollout"])
    if risk_lockin:
        risk_rows.append(["Vendor lock-in / limited flexibility", "MEDIUM", "MEDIUM", "Annual renewal terms; data portability rights in contract"])
    if risk_budget:
        risk_rows.append(["Budget overrun beyond AED 1M threshold", "LOW", "MEDIUM", "Cap evaluation at in-budget vendors; obtain 3 competitive quotes"])

    tbl7 = doc.add_table(rows=len(risk_rows), cols=4)
    tbl7.style = 'Table Grid'
    for i, row in enumerate(risk_rows):
        for j, val in enumerate(row):
            tbl7.rows[i].cells[j].text = val
            for para in tbl7.rows[i].cells[j].paragraphs:
                for run in para.runs:
                    run.font.size = Pt(10)
                    if i > 0 and j in [1, 2]:
                        run.bold = True
                        if val == "HIGH":   run.font.color.rgb = RED
                        elif val == "MEDIUM": run.font.color.rgb = RGBColor(0xCC, 0x66, 0x00)
                        elif val == "LOW":  run.font.color.rgb = RGBColor(0x00, 0x66, 0x00)
    style_header_row(tbl7)
    doc.add_page_break()

    # ── 7. IMPLEMENTATION ROADMAP ─────────────────────────────────────────────
    add_heading(doc, "7. Implementation Roadmap", 1)
    phases = [
        ["Phase",   "Timeline",        "Key Activities",                                                                 "Owner"],
        ["Phase 1", "Apr – May 2026",  "Issue RFP; vendor demos; data accuracy validation against " + airport_scope + " actuals; score against weighted criteria", "Commercial Advisory + IT"],
        ["Phase 2", "May – Jun 2026",  "Final vendor scoring; commercial negotiation; Legal/GDPR review; contract execution; SVP approval",                         "SVP Commercial + Legal"],
        ["Phase 3", "Jul – Aug 2026",  "Platform onboarding; API integration; user training; data validation QA",                                                    "IT + Commercial Team"],
        ["Phase 4", "Sep – Oct 2026",  "Controlled pilot across 3 key trade lanes; accuracy benchmarking; user feedback",                                            "Commercial Team"],
        ["Phase 5", "Nov 2026+",       "Full commercial team deployment; dashboard customisation per product vertical",                                               "Head of Commercial"],
        ["Phase 6", "Mar 2027 Review", "Formal 6-month ROI review; vendor renewal decision; capability expansion assessment",                                         "SVP Commercial + CFO"],
    ]
    tbl8 = doc.add_table(rows=len(phases), cols=4)
    tbl8.style = 'Table Grid'
    for i, row in enumerate(phases):
        for j, val in enumerate(row):
            tbl8.rows[i].cells[j].text = val
            for para in tbl8.rows[i].cells[j].paragraphs:
                for run in para.runs:
                    run.font.size = Pt(10)
                    if j == 0 and i > 0:
                        run.bold = True
    style_header_row(tbl8)

    doc.add_paragraph("")
    add_heading(doc, "Success Criteria (6-Month Review)", 2)
    add_bullet(doc, "Forecast accuracy: minimum 15% reduction in capacity forecast variance vs. pre-implementation baseline.")
    add_bullet(doc, "Time saving: minimum 6 hours per week per commercial analyst saved on manual research.")
    add_bullet(doc, "New opportunities: minimum 3 actionable lane or product vertical opportunities identified within 6 months.")
    add_bullet(doc, "Data accuracy: all capacity figures validated within ±10% of known operational actuals.")
    add_bullet(doc, "User adoption: minimum 80% active usage rate within 90 days of deployment.")
    doc.add_page_break()

    # ── 8. ASSUMPTIONS ────────────────────────────────────────────────────────
    add_heading(doc, "8. Assumptions & Caveats", 1)
    add_heading(doc, "Data & Coverage", 2)
    add_bullet(doc, "All vendors can provide data at both DXB and DWC as discrete airport-level entities.")
    add_bullet(doc, "Market data covers a minimum of 36 months of historical data for trend analysis.")
    add_bullet(doc, "Carrier-level capacity data is available at route/lane level, not only aggregated hub level.")

    add_heading(doc, "Financial Assumptions", 2)
    add_bullet(doc, f"ROI projections are conservative and based on a mid-range annual investment of AED {mid_budget:,}.")
    add_bullet(doc, "Benefit estimates carry MEDIUM confidence and require Finance team validation before final board submission.")
    add_bullet(doc, "All financial projections are stated in AED and exclude currency fluctuation risk.")

    add_heading(doc, "Vendor-Specific Flags", 2)
    if rotate_flag and "Rotate" in vendors_selected:
        add_bullet(doc, "Rotate: Capacity data accuracy concern requires formal revalidation. Must not be shortlisted without resolving the discrepancy identified in the pilot assessment.", "⚠️")
    add_bullet(doc, "WorldACD: Strong data reputation but pricing may approach the upper budget range — confirm pricing early.")
    add_bullet(doc, "Xeneta: Primarily pricing benchmarking; verify suitability for ground handler market intelligence during demo phase.")
    add_bullet(doc, "GDPR: All EU carrier data handling must be covered by vendor DPAs executed prior to any data access.")

    # ── 9. NEXT STEPS ─────────────────────────────────────────────────────────
    add_heading(doc, "9. Next Steps", 1)
    steps = [
        ["#",  "Action",                                                          "Owner",                        "Deadline"],
        ["1",  "SVP review and approval of this executive brief",                 "SVP Commercial Operations",    "Apr 2026"],
        ["2",  f"CFO budget confirmation ({budget_str} envelope)",                "CFO / Finance",                "Apr 2026"],
        ["3",  f"Issue RFP to: {vendors_str}",                                   "Commercial Advisory",          "May 2026"],
        ["4",  "Vendor demo sessions with data accuracy validation test",         "Commercial + IT",              "May 2026"],
        ["5",  "Final vendor scoring and contract negotiation",                   "Commercial Advisory + Legal",  "Jun 2026"],
        ["6",  "Contract execution and onboarding commencement",                  "IT + Commercial Team",         "Jul 2026"],
    ]
    tbl9 = doc.add_table(rows=len(steps), cols=4)
    tbl9.style = 'Table Grid'
    for i, row in enumerate(steps):
        for j, val in enumerate(row):
            tbl9.rows[i].cells[j].text = val
            for para in tbl9.rows[i].cells[j].paragraphs:
                for run in para.runs:
                    run.font.size = Pt(10)
                    if j == 0 and i > 0:
                        run.bold = True
    style_header_row(tbl9)

    doc.add_paragraph("")
    doc.add_paragraph("")
    footer_p = doc.add_paragraph()
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_f = footer_p.add_run(f"{doc_version}  |  {doc_date}  |  {classification}")
    r_f.font.size = Pt(9); r_f.font.color.rgb = GREY

    # ── Export to BytesIO ─────────────────────────────────────────────────────
    buf = BytesIO()
    doc.save(buf)
    buf.seek(0)

    st.success("✅ Business case generated successfully!")
    st.download_button(
        label="📥 Download Business Case (.docx)",
        data=buf,
        file_name=f"dnata_cargo_market_intel_business_case_{datetime.now().strftime('%Y%m%d')}.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )