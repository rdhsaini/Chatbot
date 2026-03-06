import streamlit as st
import json
from datetime import datetime
from typing import Dict, List

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="CCSCR Prompt Framework Builder",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

def initialize_session_state():
    """Initialize all session state variables"""
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    if 'current_prompt' not in st.session_state:
        st.session_state.current_prompt = {
            'context': '',
            'constraints': '',
            'structure': '',
            'checkpoints': '',
            'review': ''
        }
    
    if 'prompt_saved' not in st.session_state:
        st.session_state.prompt_saved = False

initialize_session_state()

# ============================================================================
# TEMPLATES LIBRARY
# ============================================================================

TEMPLATES = {
    "Business Case": {
        'context': """- You are a [role] at [company/department]
- Audience: [decision makers, e.g., CFO and VP Operations]
- Goal: Secure approval for [initiative/purchase]
- System capabilities: [key features of what you're proposing]
- Quality benchmark: [reference to similar successful work]
- Success metric: [measurable outcome, e.g., Clear ROI within 18-24 months]""",
        
        'constraints': """- Budget range: [specific amount, e.g., $500K-1M annually]
- Tone: Professional, data-driven, conservative estimates
- Compliance: [regulatory requirements, e.g., GDPR, SOC 2]
- Prohibited: No speculative market claims without data backing
- Timeline: Decision needed by [specific date]""",
        
        'structure': """Word document with these sections ([X-Y] pages total):
1. Executive Summary (0.5 pages)
2. Current State & Problem (1 page)
3. Proposed Solution Overview (1 page)
4. Benefits Analysis ([N] benefits with quantified impact) (1.5 pages)
5. Risk Assessment ([N] risks with mitigation strategies) (1 page)
6. Cost-Benefit Analysis & ROI (1 page)
7. Implementation Roadmap (0.5 pages)
8. Recommendation (0.5 pages)""",
        
        'checkpoints': """- List all assumptions about [key variables, e.g., market growth, capacity utilization, forecast accuracy]
- Flag low-confidence areas where additional vendor data needed
- For each benefit, indicate confidence level (High/Medium/Low) based on available data
- Identify [N] risks WITH specific mitigation strategies for each
- Document methodology for all financial calculations""",
        
        'review': """- First draft for your review before [stakeholder] presentation
- Highlight sections needing your domain expertise input
- Flag any financial projections requiring Finance team validation
- Note: Final approval requires [approvers, e.g., CFO + VP Ops] sign-off
- Schedule stakeholder review meeting within [timeframe]"""
    },
    
    "Marketing Report": {
        'context': """- You are a marketing strategist for [brand/company]
- Audience: [Marketing leadership, e.g., CMO, Marketing Directors]
- Goal: [Provide actionable insights on campaign/market/competitor]
- Quality benchmark: [reference to previous successful reports]
- Success metric: [specific KPIs or decisions enabled]""",
        
        'constraints': """- Data sources: [available data/tools, e.g., Google Analytics, market research]
- Tone: Strategic, insight-driven, actionable
- Brand guidelines: [specific style/voice requirements]
- Prohibited: Generic recommendations without data support
- Timeline: Report due by [date], presentation on [date]""",
        
        'structure': """Presentation deck ([X] slides):
1. Executive Summary (2 slides)
2. Market Context & Trends (3-4 slides)
3. Key Findings & Insights (5-6 slides)
4. Strategic Recommendations (3-4 slides)
5. Implementation Roadmap (2 slides)
6. Appendix (data tables, methodology, sources)""",
        
        'checkpoints': """- Document all data sources and collection methodology
- Flag insights with confidence levels (High/Medium/Low)
- Validate metrics against [industry benchmarks]
- Identify [N] actionable recommendations with expected impact
- Note data gaps that require additional research""",
        
        'review': """- Draft review with [team members] before leadership presentation
- Validate data interpretations with Analytics team
- Confirm recommendations align with brand strategy
- Final sign-off from [CMO/VP Marketing]
- Dry run presentation scheduled for [date]"""
    },
    
    "Technical Analysis": {
        'context': """- You are a [technical role, e.g., Solutions Architect] analyzing [system/technology]
- Audience: [Technical stakeholders and/or management]
- Goal: [Evaluate/recommend/assess] [specific technical aspect]
- Quality benchmark: [technical standards or previous analyses]
- Success metric: [clear technical decision/direction enabled]""",
        
        'constraints': """- Technical scope: [technologies/systems in scope]
- Tone: Technical but accessible to non-technical stakeholders
- Standards compliance: [relevant standards, e.g., WCAG, ISO 27001]
- Prohibited: [out of scope items or deprecated technologies]
- Timeline: Analysis due by [date]""",
        
        'structure': """Technical document ([X] pages):
1. Executive Summary (1 page)
2. Current Architecture/State (2 pages)
   - System diagrams
   - Technology stack
3. Analysis & Findings (3-4 pages)
   - Performance analysis
   - Security assessment
   - Scalability evaluation
4. Technical Recommendations (2 pages)
5. Implementation Considerations (1-2 pages)
6. Appendix (technical details, benchmarks, diagrams)""",
        
        'checkpoints': """- Document all technical assumptions and constraints
- Flag areas requiring further investigation or POC
- Validate against [performance/security/scalability] requirements
- Identify technical risks and mitigation approaches
- Note dependencies on external systems or vendors""",
        
        'review': """- Peer review with [senior engineers/architects]
- Validate findings with [relevant technical teams]
- Security review by InfoSec team
- Confirm recommendations with [technical leadership]
- Final approval from [CTO/Engineering Director]"""
    },
    
    "Strategy Document": {
        'context': """- You are a strategy consultant for [organization]
- Audience: [Executive leadership/Board]
- Goal: Define strategic direction for [initiative/area]
- Quality benchmark: [previous strategy documents or industry examples]
- Success metric: [strategic clarity, alignment, decisions enabled]""",
        
        'constraints': """- Planning horizon: [timeframe, e.g., 3-5 years]
- Tone: Strategic, visionary yet pragmatic
- Organizational constraints: [known limitations, e.g., budget, resources, capabilities]
- Prohibited: [unrealistic scenarios or misaligned proposals]
- Timeline: Strategy finalization by [date]""",
        
        'structure': """Strategy document ([X] pages):
1. Executive Summary (1-2 pages)
2. Strategic Context & Landscape (2-3 pages)
   - Market trends
   - Competitive position
   - Internal capabilities
3. Strategic Options Analysis (3-4 pages)
   - Option 1: [name]
   - Option 2: [name]
   - Option 3: [name]
   - Comparison matrix
4. Recommended Strategy (2-3 pages)
5. Implementation Framework (2 pages)
   - Phases and milestones
   - Resource requirements
6. Success Metrics & Governance (1-2 pages)
7. Appendix (market data, competitive analysis)""",
        
        'checkpoints': """- Document strategic assumptions and scenarios
- Flag high-impact uncertainties requiring scenario planning
- Validate against organizational capabilities and resources
- Identify strategic risks and contingency plans
- Note dependencies on external factors or partners""",
        
        'review': """- Strategy team internal review and refinement
- Stakeholder consultation rounds (3 rounds planned)
- Financial validation with CFO
- Board strategy committee review
- Final approval from [CEO/Board]"""
    },
    
    "Brand Teardown": {
        'context': """- You are a brand strategist analyzing [competitor brand name]
- Audience: [Internal marketing team/Leadership]
- Goal: Identify competitive positioning gaps and opportunities
- Focus areas: [e.g., Digital presence, messaging, customer experience]
- Quality benchmark: [previous competitive analyses]
- Success metric: [N] actionable strategic insights with implementation recommendations""",
        
        'constraints': """- Scope: [specific channels/touchpoints, e.g., website, social media, advertising]
- Tone: Analytical, objective, insight-driven
- Data sources: [publicly available information only]
- Prohibited: Speculation without observable evidence
- Timeline: Analysis complete by [date]""",
        
        'structure': """Presentation deck ([X] slides):
1. Executive Summary (2 slides)
   - Key findings overview
   - Strategic implications
2. Brand Overview (3 slides)
   - Brand positioning
   - Target audience
   - Value proposition
3. Digital Presence Analysis (5-6 slides)
   - Website experience
   - Social media strategy
   - Content approach
   - SEO/SEM presence
4. Messaging & Visual Identity (3-4 slides)
   - Brand voice
   - Visual language
   - Consistency analysis
5. Customer Experience (3 slides)
   - User journey mapping
   - Pain points
   - Moments of delight
6. Competitive Positioning (3 slides)
   - Market position
   - Differentiation factors
   - White space opportunities
7. Strategic Recommendations (4 slides)
   - What they do well (learn from)
   - Gaps we can exploit
   - Actionable recommendations
8. Appendix (screenshots, data tables)""",
        
        'checkpoints': """- Document all observed touchpoints and interactions
- Flag insights with confidence levels based on available evidence
- Validate observations across multiple channels for consistency
- Identify [N] specific competitive advantages they have
- Identify [N] specific gaps/weaknesses we can exploit
- Note areas requiring additional research or customer data""",
        
        'review': """- Draft review with marketing strategy team
- Validation of observations with sales team (customer feedback)
- Cross-reference findings with market research data
- Review with brand team for strategic alignment
- Final presentation to [CMO/Marketing Leadership]"""
    }
}

# ============================================================================
# HELPER FUNCTIONS - PROMPT ANALYSIS
# ============================================================================

def calculate_prompt_quality(prompt: Dict[str, str]) -> tuple:
    """Calculate quality score and identify missing sections"""
    sections_filled = sum([
        1 if prompt['context'].strip() else 0,
        1 if prompt['constraints'].strip() else 0,
        1 if prompt['structure'].strip() else 0,
        1 if prompt['checkpoints'].strip() else 0,
        1 if prompt['review'].strip() else 0
    ])
    
    quality_score = (sections_filled / 5) * 100
    
    missing = []
    if not prompt['context'].strip():
        missing.append("Context")
    if not prompt['constraints'].strip():
        missing.append("Constraints")
    if not prompt['structure'].strip():
        missing.append("Structure")
    if not prompt['checkpoints'].strip():
        missing.append("Checkpoints")
    if not prompt['review'].strip():
        missing.append("Review")
    
    return quality_score, missing

def generate_improvement_suggestions(prompt: Dict[str, str]) -> str:
    """Generate improvement suggestions based on current prompt"""
    suggestions = []
    
    # Check Context
    if not prompt['context'] or len(prompt['context']) < 50:
        suggestions.append("🎯 **CONTEXT**: Add more detail about the persona, audience, and success metrics. Aim for 5-6 bullet points covering role, audience, goal, capabilities, benchmark, and success metric.")
    
    # Check Constraints
    if not prompt['constraints'] or 'budget' not in prompt['constraints'].lower():
        suggestions.append("💰 **CONSTRAINTS**: Consider adding specific budget or resource constraints.")
    
    if 'tone' not in prompt['constraints'].lower():
        suggestions.append("🎨 **CONSTRAINTS**: Specify the desired tone (professional, casual, technical, etc.).")
    
    if 'timeline' not in prompt['constraints'].lower() and 'deadline' not in prompt['constraints'].lower():
        suggestions.append("⏰ **CONSTRAINTS**: Add specific timeline or deadline information.")
    
    # Check Structure
    if not prompt['structure'] or ('page' not in prompt['structure'].lower() and 'slide' not in prompt['structure'].lower()):
        suggestions.append("📏 **STRUCTURE**: Specify the expected length (pages, word count, slides, etc.).")
    
    if 'section' not in prompt['structure'].lower():
        suggestions.append("📋 **STRUCTURE**: List out specific sections or outline structure.")
    
    # Check Checkpoints
    if not prompt['checkpoints'] or 'confidence' not in prompt['checkpoints'].lower():
        suggestions.append("✅ **CHECKPOINTS**: Add requirement to indicate confidence levels for key claims or estimates.")
    
    if 'assumption' not in prompt['checkpoints'].lower():
        suggestions.append("📊 **CHECKPOINTS**: Require documentation of key assumptions.")
    
    # Check Review
    if not prompt['review'] or 'approval' not in prompt['review'].lower():
        suggestions.append("👥 **REVIEW**: Clarify the approval chain and final sign-off process.")
    
    if 'validation' not in prompt['review'].lower():
        suggestions.append("🔍 **REVIEW**: Specify what needs validation and by whom.")
    
    if not suggestions:
        return """✨ **Your CCSCR prompt looks comprehensive!** 

Consider these optional enhancements:
• Add specific examples in CONTEXT for better clarity
• Include prohibited approaches in CONSTRAINTS
• Specify visual elements (tables, charts) in STRUCTURE
• Require specific metrics in CHECKPOINTS
• Define iteration cycles in REVIEW"""
    
    return "💡 **Suggestions to improve your prompt:**\n\n" + "\n\n".join(suggestions)

def check_prompt_gaps(prompt: Dict[str, str]) -> str:
    """Check for critical gaps in the CCSCR prompt"""
    gaps = []
    
    # Critical elements check
    critical_checks = {
        'context': ['role', 'audience', 'goal'],
        'constraints': ['budget', 'tone', 'timeline'],
        'structure': ['format', 'section'],
        'checkpoints': ['assumption', 'confidence', 'risk'],
        'review': ['review', 'approval', 'validation']
    }
    
    for section, keywords in critical_checks.items():
        section_content = prompt.get(section, '').lower()
        missing_keywords = [kw for kw in keywords if kw not in section_content]
        
        if missing_keywords:
            section_name = section.upper()
            gaps.append(f"❌ **{section_name}**: Missing {', '.join(missing_keywords)}")
    
    if not gaps:
        return "✅ **No critical gaps detected!** Your CCSCR prompt covers all essential elements."
    
    return "🔍 **Critical gaps identified:**\n\n" + "\n\n".join(gaps) + "\n\n💡 Fill these gaps to strengthen your prompt."

def suggest_specificity_enhancements(prompt: Dict[str, str]) -> str:
    """Suggest ways to make the prompt more specific"""
    enhancements = []
    
    # Context specificity
    if prompt.get('context'):
        if '[' in prompt['context'] or 'TBD' in prompt['context'] or 'TBA' in prompt['context']:
            enhancements.append("🎯 **CONTEXT**: Replace placeholders [like this] with specific values (e.g., 'commercial advisor at DXB cargo handler' instead of '[role] at [company]')")
    
    # Constraints specificity
    if prompt.get('constraints'):
        if any(bracket in prompt['constraints'] for bracket in ['[', ']', 'TBD', 'TBA']):
            enhancements.append("📐 **CONSTRAINTS**: Replace placeholders with actual values for budget, timeline, and requirements")
    
    # Structure specificity
    if prompt.get('structure'):
        if '[X]' in prompt['structure'] or '[N]' in prompt['structure']:
            enhancements.append("📋 **STRUCTURE**: Replace [X], [N] with specific numbers (e.g., '5-7 pages' instead of '[X-Y] pages')")
    
    # Checkpoints specificity
    if prompt.get('checkpoints'):
        if '[' in prompt['checkpoints']:
            enhancements.append("✓ **CHECKPOINTS**: Specify exact assumptions to document (e.g., 'market growth, conversion rates, capacity utilization' instead of '[key variables]')")
    
    # Review specificity
    if prompt.get('review'):
        if '[' in prompt['review']:
            enhancements.append("👤 **REVIEW**: Name specific stakeholders and their roles (e.g., 'CFO for financial validation, VP Ops for technical feasibility' instead of '[approvers]')")
    
    if not enhancements:
        return """⭐ **Excellent specificity!** Your prompt is detailed and actionable.

💡 Optional: Add concrete examples or benchmark references to make it even stronger."""
    
    return "✨ **Ways to enhance specificity:**\n\n" + "\n\n".join(enhancements)

# ============================================================================
# HELPER FUNCTIONS - CHAT RESPONSES
# ============================================================================

def identify_section(text: str) -> str:
    """Identify which CCSCR section the user is asking about"""
    text_lower = text.lower()
    if 'context' in text_lower:
        return 'context'
    elif 'constraint' in text_lower:
        return 'constraints'
    elif 'structure' in text_lower:
        return 'structure'
    elif 'checkpoint' in text_lower:
        return 'checkpoints'
    elif 'review' in text_lower:
        return 'review'
    return 'general'

def get_examples_response(query: str, prompt: Dict[str, str]) -> str:
    """Provide relevant examples based on query"""
    if 'context' in query:
        return """📚 **Example CONTEXT sections:**

**Business Case Example:**
```
- You are a commercial advisor at a Ground handler cargo service in Dubai
- Audience: CFO and VP Operations for budget approval meeting
- Goal: Secure approval for market intelligence system purchase
- Quality benchmark: Similar to warehouse automation business case
- Success metric: Clear ROI demonstration within 18-24 months
```

**Brand Teardown Example:**
```
- You are a brand strategist analyzing Nike's digital presence
- Audience: Marketing leadership and brand team
- Goal: Identify competitive positioning gaps in athletic wear market
- Quality benchmark: Previous Adidas competitive analysis
- Success metric: 5 actionable strategic insights with implementation recommendations
```"""
    
    elif 'constraint' in query:
        return """📚 **Example CONSTRAINTS sections:**

**Business Case Example:**
```
- Budget range: AED 500K-1M annually
- Tone: Professional, data-driven, conservative estimates
- Compliance: Must address GDPR for EU carrier data
- Prohibited: No speculative market claims without data backing
- Timeline: Decision needed by Q2 2026
```

**Brand Teardown Example:**
```
- Scope: Digital channels only (website, social, paid media)
- Tone: Analytical, objective, insight-driven
- Data sources: Publicly available information only
- Prohibited: Speculation without observable evidence
- Timeline: Analysis complete within 2 weeks
```"""
    
    elif 'structure' in query:
        return """📚 **Example STRUCTURE sections:**

**Business Case Example:**
```
Word document with these sections (5-7 pages):
1. Executive Summary (0.5 pages)
2. Current State & Problem (1 page)
3. Proposed Solution Overview (1 page)
4. Benefits Analysis (5 benefits with quantified impact) (1.5 pages)
5. Risk Assessment (3 risks with mitigation strategies) (1 page)
6. Cost-Benefit Analysis & ROI (1 page)
7. Implementation Roadmap (0.5 pages)
8. Recommendation (0.5 pages)
```

**Brand Teardown Example:**
```
Presentation deck (20-25 slides):
1. Executive Summary (2 slides)
2. Brand Overview (3 slides)
3. Digital Presence Analysis (5-6 slides)
4. Messaging & Visual Identity (3-4 slides)
5. Customer Experience (3 slides)
6. Competitive Positioning (3 slides)
7. Strategic Recommendations (4 slides)
8. Appendix (screenshots, data)
```"""
    
    return "I can provide examples for any CCSCR section. Try asking:\n• 'Show me CONTEXT examples'\n• 'Give me CONSTRAINTS examples'\n• 'What's a good STRUCTURE example?'"

def get_improvement_response(section: str, prompt: Dict[str, str]) -> str:
    """Provide improvement suggestions for specific section"""
    if section == 'context':
        return """💡 **To improve your CONTEXT:**

1. **Be ultra-specific about the persona:**
   - Instead of: "You are a consultant"
   - Write: "You are a Senior Strategy Consultant at McKinsey with 8 years in healthcare M&A"

2. **Define measurable success:**
   - Instead of: "Goal: Make a good recommendation"
   - Write: "Success metric: 3 strategic options with quantified ROI, each >15% IRR"

3. **Reference concrete benchmarks:**
   - Instead of: "High quality work"
   - Write: "Quality benchmark: Similar to the Series B pitch deck that secured $50M"

4. **Clarify audience decision-making:**
   - Instead of: "Audience: Leadership"
   - Write: "Audience: CFO (financial ROI focus) and CTO (technical feasibility focus)"
"""
    
    elif section == 'constraints':
        return """💡 **To improve your CONSTRAINTS:**

1. **Specify exact numbers:**
   - Instead of: "Limited budget"
   - Write: "Budget: $150K-200K total, max $50K upfront"

2. **Define tone with examples:**
   - Instead of: "Professional tone"
   - Write: "Tone: Consultative and authoritative, like HBR articles, avoid salesy language"

3. **List prohibited approaches:**
   - Instead of: "Be careful"
   - Write: "Prohibited: Generic best practices, solutions requiring API changes, multi-year commitments"

4. **Make timeline actionable:**
   - Instead of: "Soon"
   - Write: "Timeline: Draft by March 15, final approval by March 30, implementation starts April 1"
"""
    
    elif section == 'structure':
        return """💡 **To improve your STRUCTURE:**

1. **Be explicit about format:**
   - Instead of: "Make a document"
   - Write: "Word document, 11pt Arial, 1-inch margins, professional letterhead"

2. **Specify exact sections:**
   - Instead of: "Cover the important parts"
   - Write: "8 sections: 1) Executive Summary, 2) Current State, 3) Proposed Solution..."

3. **Define length precisely:**
   - Instead of: "A few pages"
   - Write: "5-7 pages total: Exec Summary (0.5 pages), Analysis (2 pages)..."

4. **Note required visual elements:**
   - Instead of: "Add some charts"
   - Write: "Include: 1 comparison table, 2 benefit charts, 1 timeline diagram"
"""
    
    elif section == 'checkpoints':
        return """💡 **To improve your CHECKPOINTS:**

1. **Specify which assumptions:**
   - Instead of: "List assumptions"
   - Write: "Document assumptions about: market growth rate, conversion rates, capacity utilization, churn"

2. **Require confidence indicators:**
   - Instead of: "Be accurate"
   - Write: "For each benefit, indicate confidence level (High/Medium/Low) based on available data"

3. **Define validation needs:**
   - Instead of: "Check everything"
   - Write: "Flag items requiring: Finance validation, Legal review, Technical feasibility check"

4. **Mandate risk identification:**
   - Instead of: "Note any risks"
   - Write: "Identify 3 risks WITH specific mitigation strategies for each"
"""
    
    elif section == 'review':
        return """💡 **To improve your REVIEW:**

1. **Name specific reviewers:**
   - Instead of: "Stakeholder review"
   - Write: "Review stages: 1) Your approval, 2) Finance validation, 3) CFO + VP Ops sign-off"

2. **Define feedback loops:**
   - Instead of: "Get feedback"
   - Write: "Draft review by [date], incorporate feedback by [date], final version by [date]"

3. **Specify validation ownership:**
   - Instead of: "Validate the numbers"
   - Write: "Finance team validates all ROI calculations, IT validates technical feasibility"

4. **Clarify approval criteria:**
   - Instead of: "Final approval needed"
   - Write: "Approval requires: CFO sign-off on financials, VP Ops sign-off on implementation plan"
"""
    
    return generate_improvement_suggestions(prompt)

def get_explanation_response(query: str) -> str:
    """Provide explanations about CCSCR framework"""
    if 'why' in query or 'important' in query:
        return """🎯 **Why CCSCR is powerful:**

**Traditional prompting:**
"Write me a business case for buying software"
→ Generic, unfocused output that needs heavy revision

**CCSCR prompting:**
Gives Claude complete context, clear constraints, expected structure, quality gates, and review process
→ Professional output that hits the mark on first try

**The difference:**
- **CONTEXT** = Claude knows exactly who it is and what success looks like
- **CONSTRAINTS** = No wasted effort on out-of-scope work
- **STRUCTURE** = Consistent, professional formatting every time
- **CHECKPOINTS** = Built-in quality control and transparency
- **REVIEW** = Clear iteration path and approval process

**Result:** 10x better outputs with 90% less revision time.
"""
    
    return """❓ **CCSCR Framework explained:**

**C - CONTEXT**: Sets the stage (who, what, why)
**C - CONSTRAINTS**: Sets the boundaries (limits, rules, tone)
**S - STRUCTURE**: Sets the format (sections, length, style)
**C - CHECKPOINTS**: Sets quality gates (assumptions, validation)
**R - REVIEW**: Sets iteration process (feedback, approval)

Ask me anything specific about any section!"""

def generate_chat_response(user_input: str, prompt: Dict[str, str]) -> str:
    """Generate contextual responses to user questions"""
    user_input_lower = user_input.lower()
    
    # Question routing
    if any(word in user_input_lower for word in ['example', 'show me', 'sample']):
        return get_examples_response(user_input_lower, prompt)
    
    elif any(word in user_input_lower for word in ['improve', 'better', 'enhance']):
        section = identify_section(user_input_lower)
        return get_improvement_response(section, prompt)
    
    elif any(word in user_input_lower for word in ['missing', 'gap', 'need']):
        return check_prompt_gaps(prompt)
    
    elif any(word in user_input_lower for word in ['specific', 'detail', 'precise']):
        return suggest_specificity_enhancements(prompt)
    
    elif any(word in user_input_lower for word in ['how', 'what', 'why']):
        return get_explanation_response(user_input_lower)
    
    else:
        return f"""I understand you're asking about: "{user_input}"

I can help you with:
• **Examples**: "Show me an example of good CONTEXT"
• **Improvements**: "How can I improve my CHECKPOINTS?"
• **Gap analysis**: "What's missing from my prompt?"
• **Explanations**: "Why is STRUCTURE important?"
• **Specificity**: "How can I be more specific?"

What would you like to explore?"""

# ============================================================================
# SIDEBAR - FRAMEWORK GUIDE
# ============================================================================

with st.sidebar:
    st.header("📚 CCSCR Framework Guide")
    
    with st.expander("**CONTEXT** - Who, What, Why"):
        st.markdown("""
        - **Role/Persona**: Who is Claude acting as?
        - **Audience**: Who is the output for?
        - **Goal**: What's the desired outcome?
        - **System capabilities**: What tools/features?
        - **Quality benchmark**: What's the standard?
        - **Success metric**: How to measure success?
        
        **Example:**
        ```
        - You are a commercial advisor at a Ground handler
        - Audience: CFO and VP Operations
        - Goal: Secure approval for system purchase
        - Quality benchmark: Similar to warehouse automation case
        - Success metric: Clear ROI within 18-24 months
        ```
        """)
    
    with st.expander("**CONSTRAINTS** - Boundaries & Limits"):
        st.markdown("""
        - **Budget/Resource limits**
        - **Tone & style requirements**
        - **Compliance/Legal requirements**
        - **Prohibited content/approaches**
        - **Timeline/Deadlines**
        
        **Example:**
        ```
        - Budget: AED 500K-1M annually
        - Tone: Professional, data-driven, conservative
        - Compliance: GDPR for EU carrier data
        - Prohibited: Speculative claims without data
        - Timeline: Decision by Q2 2026
        ```
        """)
    
    with st.expander("**STRUCTURE** - Output Format"):
        st.markdown("""
        - **Format type**: Document, presentation, spreadsheet, etc.
        - **Sections/Outline**: Specific structure needed
        - **Length requirements**: Page/word count
        - **Visual elements**: Tables, charts, images
        
        **Example:**
        ```
        Word document (5-7 pages):
        1. Executive Summary (0.5 pages)
        2. Current State & Problem (1 page)
        3. Proposed Solution (1 page)
        4. Benefits Analysis (1.5 pages)
        5. Risk Assessment (1 page)
        6. Cost-Benefit & ROI (1 page)
        7. Implementation Roadmap (0.5 pages)
        8. Recommendation (0.5 pages)
        ```
        """)
    
    with st.expander("**CHECKPOINTS** - Quality Gates"):
        st.markdown("""
        - **Assumptions to document**
        - **Confidence levels to flag**
        - **Data validation needs**
        - **Risk identification requirements**
        - **Stakeholder review points**
        
        **Example:**
        ```
        - List all assumptions (market growth, utilization, accuracy)
        - Flag low-confidence areas needing vendor data
        - Indicate confidence level for each benefit (High/Med/Low)
        - Identify 3 risks WITH mitigation strategies
        ```
        """)
    
    with st.expander("**REVIEW** - Iteration & Validation"):
        st.markdown("""
        - **Review stages**: Who reviews and when?
        - **Feedback loops**: What input is needed?
        - **Validation requirements**: What needs verification?
        - **Approval chain**: Final sign-off process
        
        **Example:**
        ```
        - First draft for your review before CFO presentation
        - Highlight sections needing domain expertise
        - Flag financial projections for Finance validation
        - Final approval requires CFO + VP Ops sign-off
        ```
        """)
    
    st.divider()
    
    # Quick Templates
    st.header("📋 Quick Templates")
    
    template_choice = st.selectbox(
        "Load a template:",
        ["None"] + list(TEMPLATES.keys())
    )
    
    if template_choice != "None" and st.button("Load Template", use_container_width=True):
        st.session_state.current_prompt = TEMPLATES[template_choice].copy()
        st.session_state.prompt_saved = False
        st.success(f"✅ {template_choice} template loaded!")
        st.rerun()

# ============================================================================
# MAIN CONTENT
# ============================================================================

st.title("❤️ CCSCR Prompt Framework Builder")
st.caption("Build high-quality, structured prompts using Context, Constraints, Structure, Checkpoints, and Review")

# Create tabs
tab1, tab2, tab3 = st.tabs(["📝 Build CCSCR Prompt", "💬 Chat & Refine", "📄 Export & Use"])

# ============================================================================
# TAB 1: BUILD CCSCR PROMPT
# ============================================================================

with tab1:
    st.header("Build Your CCSCR Prompt")
    
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.subheader("**C** - CONTEXT (Who, What, Why)")
        context = st.text_area(
            "Define the role, audience, goal, and success metrics",
            value=st.session_state.current_prompt['context'],
            height=150,
            key='context_input',
            help="Who is Claude? Who is the audience? What's the goal? What's the quality benchmark?",
            placeholder="- You are a [role] at [company]\n- Audience: [decision makers]\n- Goal: [desired outcome]\n- Quality benchmark: [reference]\n- Success metric: [measurable outcome]"
        )
        
        st.subheader("**C** - CONSTRAINTS (Boundaries & Limits)")
        constraints = st.text_area(
            "Set budget, tone, compliance, prohibited items, timeline",
            value=st.session_state.current_prompt['constraints'],
            height=150,
            key='constraints_input',
            help="Budget? Tone? Legal requirements? What's prohibited? Timeline?",
            placeholder="- Budget range: [amount]\n- Tone: [style and approach]\n- Compliance: [requirements]\n- Prohibited: [what to avoid]\n- Timeline: [deadline]"
        )
        
        st.subheader("**S** - STRUCTURE (Output Format)")
        structure = st.text_area(
            "Define the format, sections, and length",
            value=st.session_state.current_prompt['structure'],
            height=150,
            key='structure_input',
            help="Document type? Required sections? Page count? Visual elements?",
            placeholder="[Document type] with sections ([X] pages):\n1. Section 1 ([length])\n2. Section 2 ([length])\n3. Section 3 ([length])\n..."
        )
        
        st.subheader("**C** - CHECKPOINTS (Quality Gates)")
        checkpoints = st.text_area(
            "List assumptions, confidence levels, and validation needs",
            value=st.session_state.current_prompt['checkpoints'],
            height=150,
            key='checkpoints_input',
            help="What assumptions need documenting? What confidence levels? What needs validation?",
            placeholder="- List all assumptions about [key variables]\n- Flag low-confidence areas\n- Indicate confidence levels (High/Medium/Low)\n- Identify [N] risks WITH mitigation strategies"
        )
        
        st.subheader("**R** - REVIEW (Iteration & Validation)")
        review = st.text_area(
            "Define review stages, feedback loops, and approval chain",
            value=st.session_state.current_prompt['review'],
            height=150,
            key='review_input',
            help="Who reviews? What feedback is needed? What requires validation? Final approval?",
            placeholder="- First draft for [stakeholder] review\n- Highlight sections needing [expertise]\n- Flag items requiring [validation]\n- Final approval from [approvers]"
        )
    
    with col2:
        st.subheader("💡 Framework Tips")
        
        with st.container():
            st.info("""
            **CONTEXT makes Claude smart:**
            - Be specific about the persona
            - Define clear success metrics
            - Reference quality benchmarks
            
            **CONSTRAINTS keep focus:**
            - Set clear boundaries
            - Define what NOT to do
            - Specify tone precisely
            
            **STRUCTURE ensures consistency:**
            - Be explicit about format
            - Specify exact sections
            - Note required elements
            
            **CHECKPOINTS ensure quality:**
            - Force assumption documentation
            - Require confidence levels
            - Identify validation needs
            
            **REVIEW enables iteration:**
            - Define feedback stages
            - Specify reviewers
            - Clarify approval process
            """)
        
        st.divider()
        
        # Prompt Quality Score
        st.subheader("📊 Prompt Quality Check")
        
        # Calculate completeness
        current_prompt_state = {
            'context': context,
            'constraints': constraints,
            'structure': structure,
            'checkpoints': checkpoints,
            'review': review
        }
        
        quality_score, missing = calculate_prompt_quality(current_prompt_state)
        
        # Display progress bar
        st.progress(quality_score / 100)
        st.metric("Completeness", f"{quality_score:.0f}%")
        
        # Quality feedback
        if quality_score == 100:
            st.success("✅ All sections complete!")
        elif quality_score >= 60:
            st.warning("⚠️ Good start! Complete remaining sections.")
        else:
            st.error("❌ Fill in more sections for better results.")
        
        # Specific feedback
        if missing:
            st.caption(f"Missing: {', '.join(missing)}")
    
    # Update button
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        if st.button("💾 Save CCSCR Prompt", type="primary", use_container_width=True):
            st.session_state.current_prompt = {
                'context': context,
                'constraints': constraints,
                'structure': structure,
                'checkpoints': checkpoints,
                'review': review
            }
            st.session_state.prompt_saved = True
            st.success("✅ CCSCR prompt saved!")
            st.rerun()
    
    with col2:
        if st.button("🔄 Reset", use_container_width=True):
            st.session_state.current_prompt = {
                'context': '',
                'constraints': '',
                'structure': '',
                'checkpoints': '',
                'review': ''
            }
            st.session_state.prompt_saved = False
            st.rerun()

# ============================================================================
# TAB 2: CHAT & REFINE
# ============================================================================

with tab2:
    st.header("💬 Chat to Refine Your Prompt")
    st.caption("Ask questions, get suggestions, or refine specific sections")
    
    # Display current prompt summary
    with st.expander("📋 Current CCSCR Prompt Summary", expanded=False):
        prompt_summary = f"""**CONTEXT:**
{st.session_state.current_prompt['context'] or '(Not set)'}

**CONSTRAINTS:**
{st.session_state.current_prompt['constraints'] or '(Not set)'}

**STRUCTURE:**
{st.session_state.current_prompt['structure'] or '(Not set)'}

**CHECKPOINTS:**
{st.session_state.current_prompt['checkpoints'] or '(Not set)'}

**REVIEW:**
{st.session_state.current_prompt['review'] or '(Not set)'}"""
        st.code(prompt_summary, language="markdown")
    
    st.divider()
    
    # Quick action buttons
    st.subheader("Quick Actions:")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("💡 Suggest improvements", use_container_width=True):
            suggestion = generate_improvement_suggestions(st.session_state.current_prompt)
            st.session_state.chat_history.append({
                'role': 'assistant',
                'content': suggestion,
                'timestamp': datetime.now().strftime("%H:%M:%S")
            })
            st.rerun()
    
    with col2:
        if st.button("🔍 Check for gaps", use_container_width=True):
            gaps = check_prompt_gaps(st.session_state.current_prompt)
            st.session_state.chat_history.append({
                'role': 'assistant',
                'content': gaps,
                'timestamp': datetime.now().strftime("%H:%M:%S")
            })
            st.rerun()
    
    with col3:
        if st.button("✨ Enhance specificity", use_container_width=True):
            enhancements = suggest_specificity_enhancements(st.session_state.current_prompt)
            st.session_state.chat_history.append({
                'role': 'assistant',
                'content': enhancements,
                'timestamp': datetime.now().strftime("%H:%M:%S")
            })
            st.rerun()
    
    st.divider()
    
    # Chat history display
    st.subheader("Conversation:")
    chat_container = st.container()
    with chat_container:
        for chat in st.session_state.chat_history:
            if chat['role'] == 'user':
                with st.chat_message("user"):
                    st.write(f"**{chat['timestamp']}**")
                    st.write(chat['content'])
            else:
                with st.chat_message("assistant"):
                    st.write(f"**{chat['timestamp']}**")
                    st.markdown(chat['content'])
    
    # Chat input
    user_input = st.chat_input("Ask a question or request refinement...")
    
    if user_input:
        # Add user message
        st.session_state.chat_history.append({
            'role': 'user',
            'content': user_input,
            'timestamp': datetime.now().strftime("%H:%M:%S")
        })
        
        # Generate response based on input
        response = generate_chat_response(user_input, st.session_state.current_prompt)
        
        # Add assistant response
        st.session_state.chat_history.append({
            'role': 'assistant',
            'content': response,
            'timestamp': datetime.now().strftime("%H:%M:%S")
        })
        
        st.rerun()
    
    # Clear chat history
    if len(st.session_state.chat_history) > 0:
        if st.button("🗑️ Clear chat history", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

# ============================================================================
# TAB 3: EXPORT & USE
# ============================================================================

with tab3:
    st.header("📄 Export & Use Your CCSCR Prompt")
    
    # Generate formatted prompt
    formatted_prompt = f"""CONTEXT:
{st.session_state.current_prompt['context']}

CONSTRAINTS:
{st.session_state.current_prompt['constraints']}

STRUCTURE:
{st.session_state.current_prompt['structure']}

CHECKPOINTS:
{st.session_state.current_prompt['checkpoints']}

REVIEW:
{st.session_state.current_prompt['review']}"""
    
    st.subheader("Your Complete CCSCR Prompt:")
    st.code(formatted_prompt, language="markdown")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.download_button(
            label="📥 Download as TXT",
            data=formatted_prompt,
            file_name=f"ccscr_prompt_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
            use_container_width=True
        )
    
    with col2:
        # JSON export
        json_export = json.dumps(st.session_state.current_prompt, indent=2)
        st.download_button(
            label="📥 Download as JSON",
            data=json_export,
            file_name=f"ccscr_prompt_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True
        )
    
    with col3:
        # Markdown export
        markdown_export = f"""# CCSCR Prompt

## CONTEXT
{st.session_state.current_prompt['context']}

## CONSTRAINTS
{st.session_state.current_prompt['constraints']}

## STRUCTURE
{st.session_state.current_prompt['structure']}

## CHECKPOINTS
{st.session_state.current_prompt['checkpoints']}

## REVIEW
{st.session_state.current_prompt['review']}
"""
        st.download_button(
            label="📥 Download as MD",
            data=markdown_export,
            file_name=f"ccscr_prompt_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
            mime="text/markdown",
            use_container_width=True
        )
    
    st.divider()
    
    st.subheader("🚀 How to Use This Prompt:")
    
    st.markdown("""
    1. **Copy the complete CCSCR prompt above**
    2. **Open a new chat with Claude** (claude.ai or API)
    3. **Paste the prompt** - Replace any placeholders (e.g., [role], [company], etc.)
    4. **Add your specific task** - Provide the actual data or context
    5. **Review the output** - Check against the checkpoints you defined
    6. **Iterate if needed** - Use the REVIEW process you specified
    
    ### 💡 Pro Tips:
    - Start with a template and customize it for your needs
    - Be as specific as possible - replace ALL placeholders
    - Use the Chat tab to refine unclear areas before exporting
    - Save successful prompts as templates for future use
    - Test with Claude and refine based on actual output
    """)
    
    st.divider()
    
    st.subheader("📚 Example Usage:")
    st.code("""
Example: Pasting into Claude
-----------------------------

[Paste your CCSCR prompt from above]

MY SPECIFIC TASK:
Analyze Nike's digital brand presence and identify 5 competitive gaps
we can exploit. Focus on their mobile app experience and social media 
engagement strategy for Gen Z audience.

ADDITIONAL CONTEXT:
- Our brand is an emerging athletic wear company
- Budget for digital transformation: $500K
- Timeline: Launch new digital strategy by Q3 2026
    """, language="markdown")
    
    st.divider()
    
    # Quality assessment
    quality_score, missing = calculate_prompt_quality(st.session_state.current_prompt)
    
    if quality_score < 100:
        st.warning(f"⚠️ Your prompt is {quality_score:.0f}% complete. Consider filling in: {', '.join(missing)}")
    else:
        st.success("✅ Your prompt is complete and ready to use!")

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption("💡 **Pro Tip:** The best prompts evolve through iteration. Use this tool to build a foundation, then refine based on Claude's actual outputs.")
st.caption("🔧 **Running in VS Code?** Use the integrated terminal to launch: `streamlit run ccscr_prompt_enhancer_vscode.py`")