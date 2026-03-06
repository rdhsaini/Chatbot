"""
dnata Cargo — Market Intelligence Hub
A comprehensive Streamlit app for answering cargo market intel questions
using Claude AI (claude-sonnet-4-6) via the Anthropic API.

Run with: streamlit run cargo_intel_app.py
Requirements: pip install streamlit anthropic plotly pandas
"""

import streamlit as st
import anthropic
import json
import re
from datetime import datetime

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="dnata Cargo — Market Intelligence Hub",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# CUSTOM CSS — Professional dark cargo theme
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Import font */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Main background */
.stApp {
    background: linear-gradient(135deg, #0a0f1e 0%, #0d1b2a 50%, #0a1628 100%);
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1b2a 0%, #0a1628 100%);
    border-right: 1px solid #1e3a5f;
}

/* Header banner */
.hero-banner {
    background: linear-gradient(90deg, #003d7a 0%, #0066cc 50%, #0099ff 100%);
    padding: 24px 32px;
    border-radius: 12px;
    margin-bottom: 24px;
    border: 1px solid #0066cc;
    box-shadow: 0 4px 24px rgba(0,102,204,0.3);
}
.hero-banner h1 {
    color: #ffffff;
    font-size: 2rem;
    font-weight: 700;
    margin: 0 0 4px 0;
}
.hero-banner p {
    color: #b3d9ff;
    font-size: 1rem;
    margin: 0;
}

/* Metric cards */
.metric-card {
    background: linear-gradient(135deg, #0d1f35 0%, #0a1628 100%);
    border: 1px solid #1e3a5f;
    border-radius: 10px;
    padding: 18px 20px;
    text-align: center;
}
.metric-card .metric-value {
    font-size: 1.8rem;
    font-weight: 700;
    color: #0099ff;
}
.metric-card .metric-label {
    font-size: 0.78rem;
    color: #7eaed4;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

/* Category buttons */
.stButton > button {
    background: linear-gradient(135deg, #0d2a4a 0%, #0a1f3a 100%);
    color: #7ecfff;
    border: 1px solid #1e4a7a;
    border-radius: 8px;
    font-weight: 500;
    transition: all 0.2s;
    width: 100%;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #0066cc 0%, #0099ff 100%);
    color: #ffffff;
    border-color: #0099ff;
    box-shadow: 0 0 12px rgba(0,153,255,0.4);
}

/* Chat messages */
.chat-user {
    background: linear-gradient(135deg, #0d2a4a 0%, #0a2240 100%);
    border: 1px solid #1e4a7a;
    border-radius: 12px 12px 4px 12px;
    padding: 14px 18px;
    margin: 8px 0 8px 40px;
    color: #cce6ff;
}
.chat-ai {
    background: linear-gradient(135deg, #061428 0%, #081020 100%);
    border: 1px solid #0a3060;
    border-radius: 4px 12px 12px 12px;
    padding: 14px 18px;
    margin: 8px 40px 8px 0;
    color: #e6f4ff;
    border-left: 3px solid #0066cc;
}
.chat-label {
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 6px;
}
.chat-user .chat-label { color: #4da6ff; }
.chat-ai .chat-label { color: #00aaff; }

/* Section headers */
.section-header {
    color: #4da6ff;
    font-size: 0.85rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    padding: 6px 0;
    border-bottom: 1px solid #1e3a5f;
    margin-bottom: 14px;
}

/* Tags/chips */
.tag {
    display: inline-block;
    background: #0d2a4a;
    color: #4da6ff;
    border: 1px solid #1e4a7a;
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.75rem;
    margin: 3px;
    cursor: pointer;
}
.tag:hover { background: #0066cc; color: #fff; }

/* Input fields */
.stTextArea textarea, .stTextInput input, .stSelectbox select {
    background: #0d1f35 !important;
    border: 1px solid #1e3a5f !important;
    color: #cce6ff !important;
    border-radius: 8px !important;
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: #0066cc !important;
    box-shadow: 0 0 0 2px rgba(0,102,204,0.2) !important;
}

/* Divider */
hr { border-color: #1e3a5f !important; }

/* Expander */
.streamlit-expanderHeader {
    background: #0d1f35 !important;
    color: #7ecfff !important;
    border: 1px solid #1e3a5f !important;
    border-radius: 8px !important;
}

/* Scrollable chat container */
.chat-container {
    max-height: 520px;
    overflow-y: auto;
    padding-right: 6px;
}

/* Status pill */
.status-live {
    display: inline-block;
    background: #0d2a1a;
    color: #00cc66;
    border: 1px solid #00cc66;
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 0.72rem;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# SESSION STATE INIT
# ─────────────────────────────────────────────────────────────────────────────
def init_session():
    defaults = {
        "messages": [],
        "selected_category": None,
        "selected_question": None,
        "api_key_set": False,
        "context_airport": "DXB",
        "context_product": "All Products",
        "context_timeframe": "Current",
        "query_count": 0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_session()


# ─────────────────────────────────────────────────────────────────────────────
# CARGO INTEL CATEGORIES & QUESTIONS
# ─────────────────────────────────────────────────────────────────────────────
INTEL_CATEGORIES = {
    "🌍 Market Trends": {
        "icon": "🌍",
        "color": "#0066cc",
        "questions": [
            "What are the current global air cargo volume trends and how is DXB positioned?",
            "How are air cargo yields trending in the Middle East & Africa region?",
            "What's driving the growth in Asia-Dubai-Europe air cargo corridors?",
            "How is sea-air cargo trending through Dubai vs Singapore?",
            "What are the post-pandemic air cargo demand patterns for 2025-2026?",
        ],
    },
    "📦 Product Intelligence": {
        "icon": "📦",
        "color": "#7b2ff7",
        "questions": [
            "What's the growth outlook for pharma cold chain cargo through DXB?",
            "How competitive is DXB for e-commerce volumes vs AUH and DOH?",
            "What's the market potential for perishables (fresh food) at DWC?",
            "Analyze the high-value cargo (valuables/fashion) opportunity at Dubai airports.",
            "What's the current state of live animals (AVI) cargo market in the Gulf?",
        ],
    },
    "✈️ Carrier & Capacity": {
        "icon": "✈️",
        "color": "#0099cc",
        "questions": [
            "Which airlines are expanding belly cargo capacity through DXB in 2025?",
            "How is Emirates SkyCargo's market share evolving vs freighter-only carriers?",
            "What new freighter routes are being launched in the Middle East?",
            "How should we assess carrier capacity data from tools like Rotate vs WorldACD?",
            "Which carriers present the biggest ground handling opportunity at DWC?",
        ],
    },
    "🏆 Competitive Analysis": {
        "icon": "🏆",
        "color": "#cc6600",
        "questions": [
            "How does dnata cargo compare to Menzies and Swissport at DXB?",
            "What ground handlers are expanding in the Middle East region?",
            "How are competitors positioning on digital cargo services?",
            "What differentiators should dnata emphasize to win new airline contracts?",
            "Benchmark dnata's product portfolio vs key competitors.",
        ],
    },
    "📈 Commercial Strategy": {
        "icon": "📈",
        "color": "#00aa66",
        "questions": [
            "Which trade lanes should dnata prioritize for commercial development?",
            "What's the case for investing in market intelligence tools (WorldACD, Xeneta, Rotate)?",
            "How should we structure ROI projections for a market intel tool investment?",
            "What KPIs should the commercial team track for market intelligence?",
            "How can seasonal forecasting improve revenue yield for ground handlers?",
        ],
    },
    "🔮 Forecasting & Outlook": {
        "icon": "🔮",
        "color": "#cc0066",
        "questions": [
            "What's the 12-month outlook for air cargo volumes at Middle East hubs?",
            "How will economic headwinds affect cargo demand in H2 2026?",
            "What growth scenarios exist for DWC as a major cargo hub?",
            "How will AI and automation shape the cargo ground handling industry?",
            "What are the risks and opportunities from geopolitical shifts for Middle East cargo?",
        ],
    },
}

CARGO_PRODUCTS = [
    "All Products", "General Cargo", "E-commerce", "Perishables", 
    "Pharma / Temperature-Controlled", "Valuables", "Fashion", 
    "Sea-Air", "AVI (Live Animals)", "Aerospace", "Automotive",
]


# ─────────────────────────────────────────────────────────────────────────────
# AI ENGINE
# ─────────────────────────────────────────────────────────────────────────────
def build_system_prompt(airport: str, product: str, timeframe: str) -> str:
    return f"""You are the Senior Market Intelligence Advisor for dnata cargo, one of the world's leading air cargo ground handlers operating at Dubai International Airport (DXB) and Al Maktoum International Airport (DWC).

**Your expertise covers:**
- Air cargo market trends, yields, volumes, and lane analysis
- Middle East & Africa air cargo market dynamics
- Ground handling competitive landscape (dnata vs Menzies, Swissport, others)
- Carrier capacity planning and freighter network analysis  
- Cargo product verticals: General Cargo, E-commerce, Perishables, Pharma, Valuables, Fashion, Sea-Air, AVI, Aerospace, Automotive
- Market intelligence platforms: WorldACD, Xeneta, Rotate, IATA Cargo iQ, Statista, CargoLogicAir
- Commercial strategy for ground handlers: contract targeting, lane development, revenue optimization
- ROI modelling for commercial tools and technology investments
- GDPR compliance for EU carrier data

**Current context for this session:**
- Primary Airport Focus: {airport}
- Cargo Product Focus: {product}  
- Timeframe: {timeframe}
- Today's date: {datetime.now().strftime("%B %d, %Y")}

**Your response style:**
1. Lead with the key commercial insight (what matters to the dnata commercial team)
2. Provide structured, data-informed analysis (use headers, bullet points, tables in markdown)
3. Include specific metrics, percentages, or benchmarks where available
4. Flag data limitations honestly — distinguish between known facts vs estimates
5. End with 2-3 actionable recommendations tailored to dnata's commercial context
6. Keep responses focused and commercially relevant — avoid generic filler

When discussing market intelligence tools, always emphasize data accuracy validation (the critical success factor identified in dnata's evaluation process), particularly flagging capacity data that may not align with operational actuals.

Respond in professional, executive-level language appropriate for a commercial team at a major aviation services company."""


def get_ai_response(messages: list, airport: str, product: str, timeframe: str) -> str:
    """Call Claude API and return streamed response."""
    api_key = st.session_state.get("anthropic_api_key", "")
    if not api_key:
        return "⚠️ Please enter your Anthropic API key in the sidebar to enable AI responses."
    
    try:
        client = anthropic.Anthropic(api_key=api_key)
        system = build_system_prompt(airport, product, timeframe)
        
        # Convert messages to API format
        api_messages = [
            {"role": m["role"], "content": m["content"]}
            for m in messages
        ]
        
        response_text = ""
        with client.messages.stream(
            model="claude-sonnet-4-6",
            max_tokens=1800,
            system=system,
            messages=api_messages,
        ) as stream:
            for text in stream.text_stream:
                response_text += text
        
        return response_text
    
    except anthropic.AuthenticationError:
        return "⚠️ Invalid API key. Please check your Anthropic API key in the sidebar."
    except anthropic.RateLimitError:
        return "⚠️ Rate limit reached. Please wait a moment and try again."
    except Exception as e:
        return f"⚠️ Error connecting to AI: {str(e)}"


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 12px 0 20px 0;">
        <div style="font-size:2.4rem;">✈️</div>
        <div style="color:#4da6ff; font-size:1rem; font-weight:700; letter-spacing:0.05em;">dnata CARGO</div>
        <div style="color:#7eaed4; font-size:0.72rem; text-transform:uppercase; letter-spacing:0.12em;">Market Intelligence Hub</div>
        <div style="margin-top:8px;"><span class="status-live">● AI POWERED</span></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-header">🔑 API Configuration</div>', unsafe_allow_html=True)
    api_key_input = st.text_input(
        "Anthropic API Key",
        type="password",
        placeholder="sk-ant-...",
        help="Get your key from console.anthropic.com",
        key="anthropic_api_key",
    )
    if api_key_input:
        st.success("✓ API key loaded")
    else:
        st.info("Enter API key to enable AI responses")
    
    st.markdown("---")
    st.markdown('<div class="section-header">🎯 Session Context</div>', unsafe_allow_html=True)
    
    st.session_state.context_airport = st.selectbox(
        "Airport Focus",
        ["DXB", "DWC", "DXB + DWC", "Middle East Region"],
        index=0,
    )
    
    st.session_state.context_product = st.selectbox(
        "Cargo Product",
        CARGO_PRODUCTS,
        index=0,
    )
    
    st.session_state.context_timeframe = st.selectbox(
        "Timeframe",
        ["Current (2025-2026)", "Near-term (12 months)", "Strategic (2-5 years)", "Historical comparison"],
        index=0,
    )
    
    st.markdown("---")
    st.markdown('<div class="section-header">📊 Session Stats</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Queries", st.session_state.query_count)
    with col2:
        st.metric("Messages", len(st.session_state.messages))
    
    st.markdown("---")
    
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.selected_category = None
        st.session_state.selected_question = None
        st.rerun()
    
    st.markdown("---")
    st.markdown("""
    <div style="color:#3a6a9a; font-size:0.7rem; text-align:center; line-height:1.6;">
        <strong style="color:#4da6ff;">Powered by Claude Sonnet 4.6</strong><br>
        dnata Cargo Commercial Team<br>
        DXB | DWC | Ground Handling Excellence
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# MAIN CONTENT
# ─────────────────────────────────────────────────────────────────────────────

# Hero Banner
st.markdown(f"""
<div class="hero-banner">
    <h1>✈️ Cargo Market Intelligence Hub</h1>
    <p>AI-powered commercial insights for dnata cargo • {st.session_state.context_airport} • {st.session_state.context_product}</p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["💬 Intel Chat", "🗂️ Question Library", "📋 Analysis Templates"])


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — INTEL CHAT
# ═══════════════════════════════════════════════════════════════════════════════
with tab1:
    
    # Pre-fill question if selected from library
    prefill_text = ""
    if st.session_state.selected_question:
        prefill_text = st.session_state.selected_question
        st.session_state.selected_question = None

    # Display conversation history
    if st.session_state.messages:
        st.markdown("---")
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.markdown(f"""
                <div class="chat-user">
                    <div class="chat-label">You</div>
                    {msg["content"]}
                </div>
                """, unsafe_allow_html=True)
            else:
                # Render AI response as markdown
                with st.container():
                    st.markdown(f"""
                    <div class="chat-ai">
                        <div class="chat-label">🤖 Market Intelligence Advisor</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.markdown(msg["content"])
        st.markdown("---")
    else:
        # Welcome state
        st.markdown("""
        <div style="text-align:center; padding:40px 20px; color:#3a6a9a;">
            <div style="font-size:3rem; margin-bottom:16px;">🧠</div>
            <div style="color:#4da6ff; font-size:1.2rem; font-weight:600; margin-bottom:8px;">
                Your AI Market Intelligence Advisor is ready
            </div>
            <div style="color:#7eaed4; font-size:0.9rem; max-width:500px; margin:0 auto; line-height:1.7;">
                Ask any question about air cargo market trends, carrier capacity, 
                competitive positioning, product intelligence, or commercial strategy.
                Use the Question Library tab for curated prompts.
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Input area
    st.markdown('<div class="section-header">✏️ Ask Your Question</div>', unsafe_allow_html=True)
    
    user_input = st.text_area(
        "Your question:",
        value=prefill_text,
        height=100,
        placeholder="e.g. What are the growth opportunities for pharma cargo at DXB in 2025-2026?",
        label_visibility="collapsed",
    )
    
    col_send, col_clear, col_hint = st.columns([2, 1, 3])
    
    with col_send:
        send_btn = st.button("🚀 Get Intel", type="primary", use_container_width=True)
    
    with col_clear:
        if st.button("↩️ Clear", use_container_width=True):
            st.rerun()
    
    with col_hint:
        st.markdown("""
        <div style="color:#3a6a9a; font-size:0.75rem; padding-top:10px;">
            💡 Tip: Use the Question Library tab for curated cargo intel questions
        </div>
        """, unsafe_allow_html=True)

    # Process send
    if send_btn and user_input.strip():
        st.session_state.messages.append({"role": "user", "content": user_input.strip()})
        st.session_state.query_count += 1
        
        with st.spinner("🔍 Analysing market intelligence..."):
            response = get_ai_response(
                st.session_state.messages,
                st.session_state.context_airport,
                st.session_state.context_product,
                st.session_state.context_timeframe,
            )
        
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()
    
    elif send_btn and not user_input.strip():
        st.error("Please enter a question before sending.")


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — QUESTION LIBRARY
# ═══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown("### 🗂️ Curated Market Intelligence Questions")
    st.markdown(
        "<span style='color:#7eaed4; font-size:0.85rem;'>Click any question to auto-load it into the chat tab</span>",
        unsafe_allow_html=True,
    )
    st.markdown("")
    
    for category, data in INTEL_CATEGORIES.items():
        with st.expander(f"{category}  ({len(data['questions'])} questions)", expanded=False):
            for q in data["questions"]:
                col_q, col_btn = st.columns([5, 1])
                with col_q:
                    st.markdown(f"<span style='color:#cce6ff; font-size:0.87rem;'>→ {q}</span>", unsafe_allow_html=True)
                with col_btn:
                    btn_key = f"btn_{hash(q)}"
                    if st.button("Ask", key=btn_key, use_container_width=True):
                        st.session_state.selected_question = q
                        st.session_state.messages.append({"role": "user", "content": q})
                        st.session_state.query_count += 1
                        with st.spinner("🔍 Analysing..."):
                            response = get_ai_response(
                                st.session_state.messages,
                                st.session_state.context_airport,
                                st.session_state.context_product,
                                st.session_state.context_timeframe,
                            )
                        st.session_state.messages.append({"role": "assistant", "content": response})
                        # Switch to chat tab hint
                        st.success("✓ Response added to Chat tab!")
                        st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — ANALYSIS TEMPLATES
# ═══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("### 📋 Executive Analysis Templates")
    st.markdown(
        "<span style='color:#7eaed4; font-size:0.85rem;'>One-click structured analyses for common commercial needs</span>",
        unsafe_allow_html=True,
    )
    
    TEMPLATES = {
        "🏆 Vendor Comparison: Market Intel Tools": {
            "desc": "Compare WorldACD, Xeneta, Rotate, and IATA Cargo iQ for dnata's commercial team",
            "prompt": """Provide a structured executive comparison of the top market intelligence tools for air cargo ground handlers. Evaluate WorldACD, Xeneta, Rotate, and IATA Cargo iQ on: (1) data accuracy and coverage for Middle East routes, (2) real-time vs historical data capabilities, (3) pricing benchmarking features, (4) carrier capacity data reliability, (5) ease of use for commercial teams, and (6) typical annual cost range. Format as a comparison matrix followed by a recommendation for dnata cargo operating at DXB and DWC. Flag any known data accuracy issues, particularly around capacity figures.""",
        },
        "📈 DXB Cargo Opportunity Assessment": {
            "desc": "Identify top commercial growth opportunities for dnata at Dubai International",
            "prompt": f"""Conduct an opportunity assessment for dnata cargo's commercial team at Dubai International Airport (DXB). For each of the top 5 cargo product verticals (prioritise E-commerce, Pharma, Perishables, Sea-Air, and High-Value), provide: current market size estimate, growth trajectory, key airline carriers to target, competitive intensity, and a commercial priority score (High/Medium/Low). Context: {st.session_state.context_timeframe}. End with a strategic recommendation matrix.""",
        },
        "💰 ROI Model: Market Intel Investment": {
            "desc": "Build a conservative ROI case for a market intelligence tool (AED 500K–1M budget)",
            "prompt": """Build a conservative ROI business case for a market intelligence tool investment for a cargo ground handler at Dubai airports (DXB + DWC). Budget range: AED 500,000–1,000,000 annually. Structure the analysis as: (1) Quantified benefits with confidence levels — revenue uplift from better lane targeting, yield improvement from pricing intelligence, time savings from automated reporting; (2) Cost analysis including implementation and training; (3) ROI calculation at 12, 18, and 24 months; (4) Risk factors with mitigation; (5) Go/No-Go recommendation. Use conservative estimates aligned with a CFO audience. Flag all assumptions clearly.""",
        },
        "🔮 Middle East Air Cargo Outlook 2026": {
            "desc": "Strategic outlook report for Middle East air cargo market",
            "prompt": """Produce an executive strategic outlook for the Middle East air cargo market covering 2025-2026. Structure: (1) Global context and macro drivers; (2) Dubai hub performance vs Abu Dhabi and Doha; (3) Top 3 growth corridors (lanes) by volume potential; (4) Capacity trends — belly cargo vs dedicated freighters; (5) Key risks (geopolitical, economic, fuel); (6) Implications for ground handlers like dnata. Target audience: SVP and commercial leadership team. Tone: authoritative, data-driven, executive-level.""",
        },
        "🎯 Competitive Positioning: dnata vs Rivals": {
            "desc": "Assess dnata's competitive position vs Menzies, Swissport, and others",
            "prompt": """Provide an objective competitive positioning analysis of dnata cargo versus its main ground handling competitors at Middle East airports (focus on DXB). Compare against Menzies Aviation, Swissport, and other relevant handlers on: (1) Market share estimates; (2) Airline customer base; (3) Cargo product specialisations; (4) Digital/technology capabilities; (5) Key differentiators and weaknesses. Then recommend 3 specific commercial strategies dnata could deploy to strengthen market position and win new airline contracts in 2025-2026.""",
        },
    }
    
    st.markdown("")
    
    for template_name, template_data in TEMPLATES.items():
        with st.container():
            col_info, col_btn = st.columns([5, 1])
            with col_info:
                st.markdown(f"""
                <div style="background:#0d1f35; border:1px solid #1e3a5f; border-radius:10px; padding:14px 18px; margin:6px 0;">
                    <div style="color:#4da6ff; font-weight:600; font-size:0.95rem;">{template_name}</div>
                    <div style="color:#7eaed4; font-size:0.8rem; margin-top:4px;">{template_data['desc']}</div>
                </div>
                """, unsafe_allow_html=True)
            with col_btn:
                st.markdown("<div style='padding-top:14px;'></div>", unsafe_allow_html=True)
                btn_key = f"tpl_{hash(template_name)}"
                if st.button("▶ Run", key=btn_key, use_container_width=True):
                    prompt = template_data["prompt"]
                    st.session_state.messages.append({"role": "user", "content": prompt})
                    st.session_state.query_count += 1
                    with st.spinner(f"🔍 Running: {template_name}..."):
                        response = get_ai_response(
                            st.session_state.messages,
                            st.session_state.context_airport,
                            st.session_state.context_product,
                            st.session_state.context_timeframe,
                        )
                    st.session_state.messages.append({"role": "assistant", "content": response})
                    st.success(f"✓ Analysis complete — view in Chat tab")
                    st.rerun()
    
    st.markdown("---")
    st.markdown("""
    <div style="color:#3a6a9a; font-size:0.78rem; text-align:center; padding:8px 0;">
        All templates are pre-optimised with dnata cargo context (DXB, DWC, commercial team focus)
    </div>
    """, unsafe_allow_html=True)
