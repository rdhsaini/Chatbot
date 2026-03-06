import streamlit as st
from io import BytesIO
from datetime import datetime

# ── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="dnata Cargo — Business Case Generator",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── CUSTOM CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'IBM Plex Sans', sans-serif; }

.stApp { background: #f0f4f8; }

/* Top hero bar */
.hero {
    background: linear-gradient(135deg, #002d72 0%, #0047b3 60%, #005ce6 100%);
    border-radius: 14px;
    padding: 32px 40px;
    margin-bottom: 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 8px 32px rgba(0,47,114,0.25);
}
.hero-left h1 { color: #fff; font-size: 1.75rem; font-weight: 700; margin:0 0 4px 0; }
.hero-left p  { color: #b3d0ff; font-size: 0.88rem; margin:0; font-weight: 300; }
.hero-badge {
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.25);
    border-radius: 30px;
    padding: 8px 20px;
    color: #fff;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    font-family: 'IBM Plex Mono', monospace;
    white-space: nowrap;
}

/* Section cards */
.card {
    background: #ffffff;
    border: 1px solid #dde6f0;
    border-radius: 12px;
    padding: 24px 28px;
    margin-bottom: 20px;
    box-shadow: 0 2px 8px rgba(0,47,114,0.06);
}
.card-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 18px;
    padding-bottom: 12px;
    border-bottom: 2px solid #e8f0fb;
}
.card-step {
    background: #002d72;
    color: #fff;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    width: 28px; height: 28px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0;
}
.card-title {
    font-size: 1rem;
    font-weight: 600;
    color: #002d72;
}

/* Download button override */
.stDownloadButton > button {
    background: linear-gradient(135deg, #002d72, #0047b3) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 14px 36px !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    width: 100% !important;
    box-shadow: 0 4px 16px rgba(0,71,179,0.3) !important;
    transition: all 0.2s !important;
}
.stDownloadButton > button:hover { filter: brightness(1.1) !important; transform: translateY(-1px) !important; }

/* Generate button */
.stButton > button {
    background: linear-gradient(135deg, #002d72, #0047b3) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 14px 36px !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    width: 100% !important;
    box-shadow: 0 4px 16px rgba(0,71,179,0.3) !important;
}

/* Input fields */
.stTextInput input, .stTextArea textarea, .stNumberInput input {
    border: 1.5px solid #ccd9ee !important;
    border-radius: 8px !important;
    background: #f8fbff !important;
    color: #0d1f3c !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #0047b3 !important;
    box-shadow: 0 0 0 3px rgba(0,71,179,0.1) !important;
}

.stSelectbox > div > div {
    border: 1.5px solid #ccd9ee !important;
    border-radius: 8px !important;
    background: #f8fbff !important;
}

/* Multiselect */
.stMultiSelect > div > div {
    border: 1.5px solid #ccd9ee !important;
    border-radius: 8px !important;
    background: #f8fbff !important;
}

/* Labels */
label { color: #1a3a6b !important; font-weight: 500 !important; font-size: 0.85rem !important; }

/* Checkboxes */
.stCheckbox label { color: #2a4a7f !important; font-size: 0.88rem !important; font-weight: 400 !important; }

/* Success box */
.success-box {
    background: linear-gradient(135deg, #e6f4ea, #d0ebd6);
    border: 1.5px solid #34a853;
    border-radius: 10px;
    padding: 16px 20px;
    color: #1a5c2a;
    font-weight: 600;
    text-align: center;
    margin: 16px 0;
}

/* Preview list */
.preview-item {
    background: #f0f6ff;
    border-left: 3px solid #0047b3;
    border-radius: 0 8px 8px 0;
    padding: 8px 14px;
    margin: 6px 0;
    font-size: 0.83rem;
    color: #1a3a6b;
}

/* Divider */
hr { border: none; border-top: 1.5px solid #dde6f0 !important; margin: 24px 0 !important; }

/* Metric cards */
.metric-row { display: flex; gap: 12px; margin-bottom: 16px; }
.metric-box {
    flex: 1;
    background: #f0f6ff;
    border: 1px solid #ccd9ee;
    border-radius: 10px;
    padding: 14px 18px;
    text-align: center;
}
.metric-box .val { font-size: 1.3rem; font-weight: 700; color: #002d72; font-family: 'IBM Plex Mono', monospace; }
.metric-box .lbl { font-size: 0.72rem; color: #4a6fa5; text-transform: uppercase; letter-spacing: 0.07em; margin-top: 2px; }

/* Hide streamlit menu & footer */
#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }
header    { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── HERO BANNER ───────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-left">
    <h1>✈️ Market Intelligence Business Case Generator</h1>
    <p>dnata Cargo · Dubai International Airport (DXB) & Al Maktoum International Airport (DWC)</p>
  </div>
  <div class="hero-badge">EXECUTIVE DOCUMENT BUILDER</div>
</div>
""", unsafe_allow_html=True)

# ── LAYOUT: LEFT FORM / RIGHT PREVIEW ─────────────────────────────────────────
left_col, right_col = st.columns([3, 2], gap="large")

# ══════════════════════════════════════════════════════════════════════════════
# LEFT COLUMN — FORM
# ══════════════════════════════════════════════════════════════════════════════
with left_col:

    # ── STEP 1: DOCUMENT SETTINGS ─────────────────────────────────────────────
    st.markdown("""
    <div class="card">
      <div class="card-header">
        <div class="card-step">1</div>
        <div class="card-title">Document Settings</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        airport_scope  = st.selectbox("Airport Scope", ["DXB + DWC", "DXB (Dubai International)", "DWC (Al Maktoum)", "Middle East Region"])
        prepared_for   = st.text_input("Prepared For", value="Senior Vice President, Commercial Operations")
        prepared_by    = st.text_input("Prepared By",  value="Commercial Advisory Team")
    with c2:
        doc_date       = st.text_input("Document Date",  value="March 2026")
        doc_version    = st.text_input("Version",        value="Version 1.0 — First Draft for Review")
        classification = st.selectbox("Classification",  ["Confidential — Internal Use Only", "Internal Use Only", "Restricted"])

    # ── STEP 2: BUDGET & ROI ──────────────────────────────────────────────────
    st.markdown("""
    <div class="card">
      <div class="card-header">
        <div class="card-step">2</div>
        <div class="card-title">Budget & ROI Parameters</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    c3, c4, c5 = st.columns(3)
    with c3:
        budget_low  = st.number_input("Budget Min (AED)", value=500000, step=50000, format="%d")
    with c4:
        budget_high = st.number_input("Budget Max (AED)", value=1000000, step=50000, format="%d")
    with c5:
        mid_budget  = st.number_input("Mid Estimate (AED)", value=750000, step=50000, format="%d")

    c6, c7, c8 = st.columns(3)
    with c6:
        payback = st.text_input("Payback Period",  value="~11 months")
    with c7:
        roi_12m = st.text_input("ROI at 12 Months", value="~106%")
    with c8:
        roi_18m = st.text_input("ROI at 18 Months", value="~155%")

    # ── STEP 3: CARGO PRODUCTS ────────────────────────────────────────────────
    st.markdown("""
    <div class="card">
      <div class="card-header">
        <div class="card-step">3</div>
        <div class="card-title">Cargo Product Verticals in Scope</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    all_products = ["General Cargo","E-commerce","Perishables","Pharma / Temperature-Controlled",
                    "Valuables","Fashion","Sea-Air","AVI (Live Animals)","Aerospace","Automotive"]
    products_selected = st.multiselect("Select products", all_products, default=all_products)

    # ── STEP 4: VENDORS ───────────────────────────────────────────────────────
    st.markdown("""
    <div class="card">
      <div class="card-header">
        <div class="card-step">4</div>
        <div class="card-title">Vendors to Assess</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    all_vendors = ["WorldACD","Xeneta","Rotate","IATA Cargo iQ","Statista","CargoLogicAir"]
    vendors_selected = st.multiselect("Select vendors", all_vendors, default=all_vendors)
    rotate_flag = st.checkbox("⚠️ Flag Rotate data accuracy issue (capacity figures appeared lower than known DXB actuals)", value=True)

    # ── STEP 5: RISKS ─────────────────────────────────────────────────────────
    st.markdown("""
    <div class="card">
      <div class="card-header">
        <div class="card-step">5</div>
        <div class="card-title">Risk Factors to Include</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    rc1, rc2 = st.columns(2)
    with rc1:
        risk_accuracy = st.checkbox("Data accuracy / capacity validation", value=True)
        risk_forecast = st.checkbox("Forecast accuracy threshold", value=True)
        risk_gdpr     = st.checkbox("GDPR non-compliance (EU carrier data)", value=True)
    with rc2:
        risk_change   = st.checkbox("Organisational change resistance", value=True)
        risk_lockin   = st.checkbox("Vendor lock-in / flexibility", value=True)
        risk_budget   = st.checkbox("Budget overrun risk", value=True)

    # ── STEP 6: CUSTOM NOTES ──────────────────────────────────────────────────
    st.markdown("""
    <div class="card">
      <div class="card-header">
        <div class="card-step">6</div>
        <div class="card-title">Executive Summary — Custom Notes</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    custom_notes = st.text_area(
        "Additional context for executive summary (optional)",
        placeholder="e.g. This investment aligns with our 2026 commercial strategy to grow pharma volumes by 20%...",
        height=90,
    )

# ══════════════════════════════════════════════════════════════════════════════
# RIGHT COLUMN — LIVE PREVIEW + GENERATE
# ══════════════════════════════════════════════════════════════════════════════
with right_col:

    # Live document preview
    st.markdown("""
    <div class="card">
      <div class="card-header">
        <div class="card-step">👁</div>
        <div class="card-title">Document Preview</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    budget_str   = f"AED {budget_low:,} – {budget_high:,}"
    products_str = ", ".join(products_selected) if products_selected else "None selected"
    vendors_str  = ", ".join(vendors_selected)  if vendors_selected  else "None selected"

    st.markdown(f"""
    <div class="metric-row">
      <div class="metric-box"><div class="val">{len(products_selected)}</div><div class="lbl">Products</div></div>
      <div class="metric-box"><div class="val">{len(vendors_selected)}</div><div class="lbl">Vendors</div></div>
      <div class="metric-box"><div class="val">9</div><div class="lbl">Sections</div></div>
    </div>
    """, unsafe_allow_html=True)

    preview_items = [
        f"📍 Scope: {airport_scope}",
        f"👤 For: {prepared_for[:40]}{'…' if len(prepared_for)>40 else ''}",
        f"📅 Date: {doc_date}  |  {doc_version[:30]}",
        f"💰 Budget: {budget_str}",
        f"📦 Products: {len(products_selected)} verticals selected",
        f"🏢 Vendors: {vendors_str[:55]}{'…' if len(vendors_str)>55 else ''}",
        f"📊 ROI: {roi_12m} (12m) / {roi_18m} (18m) · Payback {payback}",
        f"⚠️ Rotate flag: {'Included' if rotate_flag and 'Rotate' in vendors_selected else 'Off'}",
    ]
    for item in preview_items:
        st.markdown(f'<div class="preview-item">{item}</div>', unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)

    # Document structure overview
    st.markdown("**Document will contain:**")
    sections = [
        "1. Cover Page",
        "2. Executive Summary",
        "3. Current State Assessment",
        "4. Functional Requirements Table",
        "5. Vendor Assessment Framework",
        "6. Financial Case & ROI",
        "7. Risk Assessment",
        "8. Implementation Roadmap",
        "9. Assumptions & Next Steps",
    ]
    for s in sections:
        st.markdown(f'<div class="preview-item">{s}</div>', unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)

    # ── GENERATE BUTTON ───────────────────────────────────────────────────────
    generate = st.button("⚙️ Generate Business Case", use_container_width=True)

    if generate:
        if not products_selected:
            st.error("Please select at least one cargo product.")
        elif not vendors_selected:
            st.error("Please select at least one vendor.")
        else:
            with st.spinner("Building your executive document…"):
                try:
                    from docx import Document as DocxDocument
                    from docx.shared import Pt, RGBColor, Inches, Cm
                    from docx.enum.text import WD_ALIGN_PARAGRAPH
                    from docx.oxml.ns import qn
                    from docx.oxml import OxmlElement
                except ImportError:
                    st.error("Run:  pip install python-docx  then restart the app.")
                    st.stop()

                # ── Colour constants ──────────────────────────────────────────
                C_BLUE   = RGBColor(0x00, 0x2D, 0x72)
                C_MID    = RGBColor(0x00, 0x66, 0xCC)
                C_RED    = RGBColor(0xCC, 0x00, 0x00)
                C_ORANGE = RGBColor(0xCC, 0x66, 0x00)
                C_GREEN  = RGBColor(0x00, 0x66, 0x00)
                C_GREY   = RGBColor(0x55, 0x55, 0x55)
                C_WHITE  = RGBColor(0xFF, 0xFF, 0xFF)

                # ── Helper functions ──────────────────────────────────────────
                def set_cell_bg(cell, hex_str):
                    tc   = cell._tc
                    tcPr = tc.get_or_add_tcPr()
                    shd  = OxmlElement("w:shd")
                    shd.set(qn("w:val"),   "clear")
                    shd.set(qn("w:color"), "auto")
                    shd.set(qn("w:fill"),  hex_str)
                    tcPr.append(shd)

                def set_cell_borders(cell):
                    tc   = cell._tc
                    tcPr = tc.get_or_add_tcPr()
                    tcBorders = OxmlElement("w:tcBorders")
                    for side in ["top","left","bottom","right"]:
                        border = OxmlElement(f"w:{side}")
                        border.set(qn("w:val"),   "single")
                        border.set(qn("w:sz"),    "4")
                        border.set(qn("w:color"), "C8D8EE")
                        tcBorders.append(border)
                    tcPr.append(tcBorders)

                def add_run(para, text, bold=False, italic=False, size=11, color=None, font="Calibri"):
                    r = para.add_run(text)
                    r.bold        = bold
                    r.italic      = italic
                    r.font.size   = Pt(size)
                    r.font.name   = font
                    if color: r.font.color.rgb = color
                    return r

                def heading(doc, text, level=1):
                    p = doc.add_heading(text, level=level)
                    for run in p.runs:
                        run.font.name  = "Calibri"
                        run.font.color.rgb = C_BLUE
                        run.font.size  = Pt(18 if level==1 else 13 if level==2 else 11)
                    return p

                def body(doc, text, bold=False, italic=False, color=None):
                    p   = doc.add_paragraph()
                    add_run(p, text, bold=bold, italic=italic, color=color)
                    p.paragraph_format.space_after = Pt(6)
                    return p

                def bullet(doc, text, prefix="", prefix_color=None):
                    p = doc.add_paragraph(style="List Bullet")
                    p.paragraph_format.space_after = Pt(4)
                    if prefix:
                        r1 = p.add_run(prefix + "  ")
                        r1.bold = True; r1.font.size = Pt(11); r1.font.name = "Calibri"
                        if prefix_color: r1.font.color.rgb = prefix_color
                    r2 = p.add_run(text)
                    r2.font.size = Pt(11); r2.font.name = "Calibri"
                    return p

                def table(doc, rows_data, col_widths_cm, header=True):
                    """rows_data: list of lists of (text, bold, color, bg_hex)"""
                    t = doc.add_table(rows=len(rows_data), cols=len(rows_data[0]))
                    t.style = "Table Grid"
                    for i, row in enumerate(rows_data):
                        for j, cell_data in enumerate(row):
                            if isinstance(cell_data, str):
                                text, bold, color, bg = cell_data, (i==0 and header), C_BLUE if (i==0 and header) else None, ("D5E3F7" if (i==0 and header) else ("F7FAFF" if i%2==0 else "FFFFFF"))
                            else:
                                text, bold, color, bg = cell_data
                            c = t.rows[i].cells[j]
                            c.text = ""
                            p = c.paragraphs[0]
                            p.paragraph_format.space_after = Pt(2)
                            add_run(p, text, bold=bold, color=color)
                            set_cell_bg(c, bg)
                            set_cell_borders(c)
                            # width
                            if j < len(col_widths_cm):
                                c.width = Cm(col_widths_cm[j])
                    return t

                # ── Build the document ────────────────────────────────────────
                doc = DocxDocument()

                # Page margins
                for sec in doc.sections:
                    sec.top_margin    = Cm(2.2)
                    sec.bottom_margin = Cm(2.2)
                    sec.left_margin   = Cm(2.8)
                    sec.right_margin  = Cm(2.8)

                doc.styles["Normal"].font.name = "Calibri"
                doc.styles["Normal"].font.size = Pt(11)

                products_str_doc = ", ".join(products_selected) if products_selected else "All Products"
                vendors_str_doc  = ", ".join(vendors_selected)  if vendors_selected  else "Rotate, WorldACD, Xeneta"
                budget_str_doc   = f"AED {budget_low:,} – {budget_high:,}"

                # ── COVER PAGE ────────────────────────────────────────────────
                for _ in range(3): doc.add_paragraph("")
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_run(p, "dnata Cargo", bold=True, size=32, color=C_BLUE)

                p2 = doc.add_paragraph()
                p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_run(p2, "Market Intelligence System", bold=False, size=20, color=C_MID)

                doc.add_paragraph("")
                p3 = doc.add_paragraph()
                p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_run(p3, "Executive Business Case", bold=True, size=15, color=C_BLUE)

                doc.add_paragraph("")
                meta = [
                    ("Prepared for:", prepared_for),
                    ("Prepared by:",  prepared_by),
                    ("Airport Scope:", airport_scope),
                    ("Date:", doc_date),
                    ("Version:", doc_version),
                    ("Classification:", classification),
                ]
                for label, val in meta:
                    pm = doc.add_paragraph()
                    pm.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    add_run(pm, label + "  ", bold=True, size=11, color=C_BLUE)
                    add_run(pm, val, size=11, color=C_GREY)

                doc.add_page_break()

                # ── 1. EXECUTIVE SUMMARY ──────────────────────────────────────
                heading(doc, "1. Executive Summary")
                heading(doc, "Strategic Imperative", 2)
                body(doc,
                    f"The air cargo industry operates in an increasingly dynamic environment. dnata Cargo currently "
                    f"relies on manual processes to track market trends at {airport_scope}, resulting in visibility "
                    f"gaps that impact commercial performance."
                )
                if custom_notes.strip():
                    body(doc, "Additional Context:", bold=True)
                    body(doc, custom_notes.strip())

                heading(doc, "Business Case Summary", 2)
                body(doc, "A market intelligence system will enable the Commercial team to:", bold=True)
                bullet(doc, "Validate internal volume forecasts against real-time carrier market intelligence.")
                bullet(doc, "Optimise resource scheduling, equipment planning, and warehouse space allocation.")
                bullet(doc, f"Identify untapped cargo opportunities across: {products_str_doc}.")
                bullet(doc, "Benchmark pricing, service levels, and performance metrics across the Dubai market.")

                heading(doc, "Investment Summary", 2)
                table(doc, [
                    ["Investment Range (Annual)", "Payback Period", "Decision Timeline"],
                    [budget_str_doc, payback, "Q2 2026 Vendor Selection"],
                 ], [6.5, 5.0, 5.0])

                doc.add_page_break()

                # ── 2. CURRENT STATE ──────────────────────────────────────────
                heading(doc, "2. Current State Assessment")
                heading(doc, "2.1 Operational Challenges", 2)
                bullet(doc, f"Manual Data Collection: Time-intensive processes limit the frequency and depth of intelligence available to the commercial team at {airport_scope}.")
                bullet(doc, "Carrier Capacity Blind Spots: No systematic tracking of real-time schedule changes, frequency reductions, or aircraft type swaps affecting belly cargo vs. freighter capacity mix.")
                bullet(doc, "Product Intelligence Deficiency: Insufficient tracking of commodity-specific intelligence for specialised segments.")
                bullet(doc, "Competitive Benchmarking Limitations: Limited access to pricing, service level, and performance metrics across the Dubai ground handling market.")
                bullet(doc, "Seasonal Pattern Analysis: Inability to systematically access seasonal trends and peak demand patterns for accurate capacity planning.")

                heading(doc, "2.2 Rotate Platform Pilot Assessment", 2)
                if rotate_flag and "Rotate" in vendors_selected:
                    p = doc.add_paragraph(style="List Bullet")
                    p.paragraph_format.space_after = Pt(4)
                    add_run(p, "Data Accuracy Concern: ", bold=True, color=C_RED)
                    add_run(p, f"Capacity figures presented by Rotate appeared lower than known operational actuals for the past year at {airport_scope}. "
                               "Formal validation against dnata operational actuals is mandatory before any vendor commitment.", size=11)
                else:
                    body(doc, "Rotate platform evaluation is ongoing. Results to be confirmed upon completion.")

                doc.add_page_break()

                # ── 3. FUNCTIONAL REQUIREMENTS ───────────────────────────────
                heading(doc, "3. Functional Requirements")
                req_rows = [
                    ["#", "Capability Area", "Specific Requirement", "Priority"],
                ]
                reqs = [
                    ("1",  "Real-Time Capacity Intelligence",
                     f"Live tracking of carrier schedule changes, frequency adjustments, aircraft type swaps at {airport_scope}",
                     "Critical", C_RED),
                    ("2",  "Actual Tonnage Validation",
                     "Cross-validate capacity data against known operational actuals — mandatory given Rotate pilot finding",
                     "Critical", C_RED),
                    ("3",  "Product-Wise Analytics",
                     f"Disaggregated data by cargo vertical: {products_str_doc}",
                     "Critical", C_RED),
                    ("4",  "Airline Network Intelligence",
                     "Carrier-level analysis: route profitability, capacity utilisation, new route launches",
                     "High", C_MID),
                    ("5",  "Multi-Modal / Sea-Air",
                     "Dubai sea-air corridor data: feeder routing, dwell times, competitive positioning vs Singapore",
                     "High", C_MID),
                    ("6",  "Seasonal Trend Forecasting",
                     "Historical and predictive seasonal trend analysis by product category and trade lane",
                     "High", C_MID),
                    ("7",  "Regional Market Dynamics",
                     "Middle East & Africa dynamics: yield trends, volume shifts, ground handler performance",
                     "High", C_MID),
                    ("8",  "Competitive Benchmarking",
                     "Pricing benchmarks, service level comparisons, and market share analysis",
                     "Medium", C_GREY),
                    ("9",  "Industry Alerts",
                     "Automated alerts for airline entries, route suspensions, freighter additions, regulatory changes",
                     "Medium", C_GREY),
                    ("10", "Reporting & Export",
                     "Customisable dashboards, scheduled reports, data export for internal planning tools",
                     "Medium", C_GREY),
                    ("11", "GDPR Compliance",
                     "Full GDPR compliance for EU carrier data; documented data governance and signed DPA from vendor",
                     "Critical", C_RED),
                ]
                tbl_data = [["#", "Capability Area", "Specific Requirement", "Priority"]]
                for num, cap, req, pri, pcolor in reqs:
                    tbl_data.append([
                        (num,  False, None,   "F7FAFF" if int(num)%2==0 else "FFFFFF"),
                        (cap,  True,  C_BLUE, "F7FAFF" if int(num)%2==0 else "FFFFFF"),
                        (req,  False, None,   "F7FAFF" if int(num)%2==0 else "FFFFFF"),
                        (pri,  True,  pcolor, "F7FAFF" if int(num)%2==0 else "FFFFFF"),
                    ])
                table(doc, tbl_data, [1.0, 3.5, 7.5, 2.5])
                doc.add_page_break()

                # ── 4. VENDOR ASSESSMENT ──────────────────────────────────────
                heading(doc, "4. Vendor Assessment Framework")
                heading(doc, "4.1 Evaluation Criteria & Weightings", 2)
                table(doc, [
                    ["Evaluation Criterion",            "Weighting", "Rationale"],
                    ["Data Accuracy & Validation",      "30%",       "Critical given Rotate pilot discrepancy — must validate against actuals"],
                    ["Regional Coverage (ME/DXB/DWC)",  "25%",       "Must have granular Middle East coverage at airport level"],
                    ["Product-Level Analytics Depth",   "20%",       "Ability to disaggregate by all selected cargo product verticals"],
                    ["System Integration & Usability",  "15%",       "Ease of adoption; API/export capability for existing tools"],
                    ["Cost-Benefit & Vendor Stability", "10%",       f"Transparent pricing within {budget_str_doc}; long-term viability"],
                ], [6.0, 2.5, 6.0])

                doc.add_paragraph("")
                heading(doc, "4.2 Shortlisted Vendors", 2)
                body(doc, f"Vendors selected for formal assessment: {vendors_str_doc}", bold=True)
                if rotate_flag and "Rotate" in vendors_selected:
                    body(doc, "⚠ Note: Rotate requires mandatory data accuracy revalidation before scoring is finalised. "
                              "Capacity figures must be validated against operational actuals prior to shortlisting.",
                         bold=False, color=C_RED)
                body(doc, "Recommended evaluation sequence: WorldACD and Xeneta as primary candidates; "
                          "IATA Cargo iQ for actuals validation; Rotate conditional on accuracy resolution; "
                          "Statista and CargoLogicAir as supplementary reference tools only.", italic=True)

                doc.add_page_break()

                # ── 5. FINANCIAL CASE & ROI ───────────────────────────────────
                heading(doc, "5. Financial Case & ROI")
                heading(doc, "5.1 Investment Costs", 2)
                table(doc, [
                    ["Cost Item",                       "Year 1 (AED)",            "Ongoing Annual (AED)"],
                    ["Platform Licence (mid-range)",    f"{mid_budget:,}",         f"{mid_budget:,}"],
                    ["Implementation & Onboarding",     "75,000",                  "—"],
                    ["Training & Change Management",    "50,000",                  "25,000"],
                    ["IT Integration & Support",        "50,000",                  "25,000"],
                    ["Total Investment",                f"{mid_budget+175000:,}",  f"{mid_budget+25000:,}"],
                ], [8.5, 4.0, 4.0])

                doc.add_paragraph("")
                heading(doc, "5.2 Quantified Benefits (Conservative)", 2)
                table(doc, [
                    ["Benefit",                                       "Annual Value (AED)", "Confidence"],
                    ["Revenue uplift from untapped lane targeting",   "550,000",            "MEDIUM"],
                    ["Yield improvement via pricing intelligence",    "400,000",            "MEDIUM"],
                    ["Resource optimisation (overtime reduction)",    "300,000",            "HIGH"],
                    ["Forecast accuracy improvement",                 "350,000",            "MEDIUM"],
                    ["Commercial team productivity saving",           "200,000",            "HIGH"],
                    ["Total Estimated Annual Benefit",                "1,800,000",          "MEDIUM"],
                ], [9.0, 4.0, 3.5])

                doc.add_paragraph("")
                heading(doc, "5.3 ROI Summary", 2)
                table(doc, [
                    ["Metric",             "Value",   "Note"],
                    ["ROI at 12 Months",   roi_12m,   "Conservative estimate"],
                    ["ROI at 18 Months",   roi_18m,   "Conservative estimate"],
                    ["Payback Period",     payback,   f"Based on mid-range investment of AED {mid_budget:,}"],
                ], [6.0, 3.0, 7.5])

                doc.add_page_break()

                # ── 6. RISK ASSESSMENT ────────────────────────────────────────
                heading(doc, "6. Risk Assessment")
                risk_rows = [["Risk", "Likelihood", "Impact", "Mitigation Strategy"]]
                active_risks = []
                if risk_accuracy: active_risks.append(["Data accuracy / capacity validation not aligned with actuals","HIGH","HIGH","Mandatory validation phase for all vendors; include accuracy SLA in contract"])
                if risk_forecast: active_risks.append(["Forecast accuracy falls below threshold post-implementation","MEDIUM","HIGH","Define ±10% accuracy KPI; 6-month performance review with exit clause"])
                if risk_gdpr:     active_risks.append(["GDPR non-compliance for EU carrier data","LOW","HIGH","Require GDPR certification and signed DPA from vendor before contract execution"])
                if risk_change:   active_risks.append(["Organisational change resistance from commercial team","MEDIUM","MEDIUM","Structured change management; 2 commercial champions; phased rollout"])
                if risk_lockin:   active_risks.append(["Vendor lock-in / limited flexibility","MEDIUM","MEDIUM","Annual renewal terms in contract; ensure data portability rights"])
                if risk_budget:   active_risks.append(["Budget overrun beyond AED 1M threshold","LOW","MEDIUM","Cap evaluation to in-budget vendors; obtain 3 competitive quotes"])

                for i, r in enumerate(active_risks):
                    bg = "F7FAFF" if i%2==0 else "FFFFFF"
                    lh_color = C_RED if r[1]=="HIGH" else (C_ORANGE if r[1]=="MEDIUM" else C_GREEN)
                    im_color = C_RED if r[2]=="HIGH" else (C_ORANGE if r[2]=="MEDIUM" else C_GREEN)
                    risk_rows.append([
                        (r[0], True,  C_BLUE,    bg),
                        (r[1], True,  lh_color,  bg),
                        (r[2], True,  im_color,  bg),
                        (r[3], False, None,       bg),
                    ])
                table(doc, risk_rows, [5.5, 2.2, 2.2, 6.6])
                doc.add_page_break()

                # ── 7. IMPLEMENTATION ROADMAP ─────────────────────────────────
                heading(doc, "7. Implementation Roadmap")
                table(doc, [
                    ["Phase",    "Timeline",        "Key Activities",                                                                     "Owner"],
                    ["Phase 1",  "Apr–May 2026",    f"Issue RFP; vendor demos; data accuracy validation against {airport_scope} actuals", "Commercial Advisory + IT"],
                    ["Phase 2",  "May–Jun 2026",    "Final scoring; contract negotiation; Legal/GDPR review; SVP approval",               "SVP Commercial + Legal"],
                    ["Phase 3",  "Jul–Aug 2026",    "Platform onboarding; API integration; user training; data validation QA",            "IT + Commercial Team"],
                    ["Phase 4",  "Sep–Oct 2026",    "Controlled pilot across 3 key trade lanes; accuracy benchmarking; user feedback",    "Commercial Team"],
                    ["Phase 5",  "Nov 2026+",       "Full commercial team deployment; dashboard customisation per product vertical",      "Head of Commercial"],
                    ["Phase 6",  "Mar 2027 Review", "Formal 6-month ROI review; vendor renewal decision; capability expansion",          "SVP Commercial + CFO"],
                ], [2.2, 2.8, 8.5, 4.5])

                doc.add_paragraph("")
                heading(doc, "Success Criteria (6-Month Review)", 2)
                bullet(doc, "Forecast accuracy: minimum 15% reduction in capacity forecast variance vs. baseline.")
                bullet(doc, "Time saving: minimum 6 hours per week per commercial analyst on manual research.")
                bullet(doc, "Opportunity identification: minimum 3 actionable lane or product vertical opportunities within 6 months.")
                bullet(doc, "Data accuracy: all capacity figures validated within ±10% of known operational actuals.")
                bullet(doc, "User adoption: minimum 80% active usage rate within 90 days of deployment.")
                doc.add_page_break()

                # ── 8. ASSUMPTIONS ────────────────────────────────────────────
                heading(doc, "8. Assumptions & Caveats")
                heading(doc, "Data & Coverage", 2)
                bullet(doc, f"All vendors can provide data at {airport_scope} as discrete airport-level entities.")
                bullet(doc, "Market data covers a minimum of 36 months of historical data for trend analysis.")
                bullet(doc, "Carrier-level capacity data is available at route/lane level, not only aggregated hub level.")

                heading(doc, "Financial Assumptions", 2)
                bullet(doc, f"ROI projections are conservative and based on a mid-range annual investment of AED {mid_budget:,}.")
                bullet(doc, "Benefit estimates carry MEDIUM confidence and require Finance team validation before final board submission.")
                bullet(doc, "All projections are stated in AED and exclude currency fluctuation risk.")

                heading(doc, "Vendor-Specific Flags", 2)
                if rotate_flag and "Rotate" in vendors_selected:
                    bullet(doc, "Rotate: Capacity data accuracy concern requires formal revalidation. Must not be shortlisted without resolving the pilot discrepancy.", "⚠️", C_RED)
                bullet(doc, "WorldACD: Strong data reputation but pricing may approach upper budget range — confirm pricing early in evaluation.")
                bullet(doc, "Xeneta: Primarily pricing benchmarking; verify ground handler suitability during demo phase.")
                bullet(doc, "GDPR: All EU carrier data handling must be covered by vendor DPAs executed prior to any data access.")

                # ── 9. NEXT STEPS ─────────────────────────────────────────────
                heading(doc, "9. Next Steps & Recommendation")
                body(doc, "RECOMMENDATION: Approve the market intelligence tool investment, subject to:", bold=True, color=C_BLUE)
                bullet(doc, "Mandatory data accuracy validation for all shortlisted vendors against known operational actuals.")
                bullet(doc, f"Budget confirmation within {budget_str_doc} from CFO prior to RFP issuance.")
                bullet(doc, "GDPR compliance confirmed via vendor DPA execution before any EU carrier data is accessed.")
                bullet(doc, "6-month performance review with defined KPIs and ROI benchmarks as a condition of contract renewal.")

                doc.add_paragraph("")
                table(doc, [
                    ["#",  "Action",                                               "Owner",                       "Deadline"],
                    ["1",  "SVP review and approval of this executive brief",      "SVP Commercial Operations",   "Apr 2026"],
                    ["2",  f"CFO budget confirmation ({budget_str_doc})",          "CFO / Finance",               "Apr 2026"],
                    ["3",  f"Issue RFP to: {vendors_str_doc[:60]}",               "Commercial Advisory",          "May 2026"],
                    ["4",  "Vendor demo sessions with data accuracy test",         "Commercial + IT",             "May 2026"],
                    ["5",  "Final vendor scoring and contract negotiation",        "Commercial Advisory + Legal", "Jun 2026"],
                    ["6",  "Contract execution and onboarding commencement",       "IT + Commercial Team",        "Jul 2026"],
                ], [1.0, 7.5, 4.5, 2.5])

                doc.add_paragraph("")
                pf = doc.add_paragraph()
                pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_run(pf, f"{doc_version}  ·  {doc_date}  ·  {classification}", size=9, color=C_GREY, italic=True)

                # ── Export ────────────────────────────────────────────────────
                buf = BytesIO()
                doc.save(buf)
                buf.seek(0)

            st.markdown('<div class="success-box">✅ Document generated successfully — click below to download</div>', unsafe_allow_html=True)

            filename = f"dnata_cargo_market_intel_business_case_{datetime.now().strftime('%Y%m%d')}.docx"
            st.download_button(
                label="📥 Download Business Case (.docx)",
                data=buf,
                file_name=filename,
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )