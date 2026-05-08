import streamlit as st
import sys
import os
import re
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from agents.model_config import (
    get_available_providers,
    get_all_model_options,
    get_default_model,
    AGENT_DEFINITIONS,
)
from ui.persistence import save_session, load_session, clear_session, has_saved_session
from tools.winston_ai_tool import check_ai_score, check_plagiarism

# ─── Page Config ───────────────────────────────────────
st.set_page_config(
    page_title="AI Research Assistant",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Professional CSS — Navy / Teal / Orange Theme ─────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp { background-color: #F8F9FA; }

    .app-header {
        background: linear-gradient(135deg, #1B2B5E 0%, #2A9D8F 100%);
        padding: 2rem 2.5rem; border-radius: 12px; margin-bottom: 1.5rem;
        display: flex; align-items: center; gap: 1rem;
    }
    .app-header h1 { color: white; font-size: 1.8rem; font-weight: 800; margin: 0; }
    .app-header p  { color: rgba(255,255,255,0.8); font-size: 0.9rem; margin: 0; }

    .card {
        background: white; border-radius: 10px; padding: 1.5rem;
        border: 1px solid #E8ECF0; margin-bottom: 1rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    }
    .card-title {
        font-size: 0.75rem; font-weight: 700; text-transform: uppercase;
        letter-spacing: 0.08em; color: #1B2B5E; margin-bottom: 0.5rem;
    }

    .section-header {
        font-size: 1rem; font-weight: 700; color: #1B2B5E;
        margin-bottom: 0.75rem; display: flex; align-items: center; gap: 0.5rem;
    }
    .section-header::before {
        content: ''; display: inline-block; width: 3px; height: 1.1em;
        background: #E76F28; border-radius: 2px; vertical-align: middle;
    }

    .metric-row { display: flex; gap: 1rem; margin-bottom: 1rem; }
    .metric-card {
        flex: 1; background: white; border-radius: 8px; padding: 1rem;
        border: 1px solid #E8ECF0; text-align: center;
    }
    .metric-card .value { font-size: 1.6rem; font-weight: 800; color: #1B2B5E; }
    .metric-card .label { font-size: 0.75rem; color: #6B7280; font-weight: 500; }

    .agent-row {
        display: flex; align-items: center; gap: 0.75rem;
        padding: 0.6rem 0.75rem; border-radius: 8px; margin-bottom: 0.4rem;
        background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.12);
    }
    .agent-row.waiting { border-left: 3px solid rgba(255,255,255,0.25); }
    .agent-row.running { border-left: 3px solid #E76F28; background: rgba(231,111,40,0.15); }
    .agent-row.done    { border-left: 3px solid #2A9D8F; background: rgba(42,157,143,0.15); }
    .agent-row.error   { border-left: 3px solid #EF4444; background: rgba(239,68,68,0.15); }
    .agent-name { font-size: 0.82rem; font-weight: 600; color: white; }
    .agent-status-text { font-size: 0.75rem; color: rgba(255,255,255,0.55); margin-left: auto; }

    .log-entry {
        background: white; border-left: 3px solid #2A9D8F;
        padding: 0.6rem 1rem; border-radius: 0 6px 6px 0;
        margin-bottom: 0.4rem; font-size: 0.82rem; color: #374151;
        font-family: 'Inter', monospace;
    }

    .badge { display: inline-block; padding: 0.2rem 0.65rem; border-radius: 99px; font-size: 0.72rem; font-weight: 600; }
    .badge-navy   { background: #EEF2FF; color: #1B2B5E; }
    .badge-teal   { background: #ECFDF5; color: #2A9D8F; }
    .badge-orange { background: #FFF4ED; color: #E76F28; }
    .badge-gray   { background: #F3F4F6; color: #6B7280; }

    .health-card {
        background: white; border: 1px solid #E8ECF0; border-radius: 12px;
        padding: 1.25rem; text-align: center;
        box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    }
    .health-card .hc-icon  { font-size: 1.8rem; margin-bottom: 0.4rem; }
    .health-card .hc-title { font-size: 0.78rem; font-weight: 700; text-transform: uppercase;
                              letter-spacing: 0.06em; color: #6B7280; margin-bottom: 0.5rem; }
    .health-card .hc-score { font-size: 2rem; font-weight: 800; margin-bottom: 0.4rem; }
    .health-badge {
        display: inline-block; padding: 0.25rem 0.75rem; border-radius: 99px;
        font-size: 0.75rem; font-weight: 600; margin-bottom: 0.4rem;
    }
    .health-card .hc-powered { font-size: 0.7rem; color: #9CA3AF; margin-top: 0.3rem; }
    .coming-soon-badge {
        background: #FEF3C7; color: #92400E; display: inline-block;
        padding: 0.25rem 0.75rem; border-radius: 99px; font-size: 0.75rem; font-weight: 600;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #1B2B5E, #2A9D8F) !important;
        border: none !important; font-weight: 700 !important; font-size: 1rem !important;
        padding: 0.75rem 2rem !important; border-radius: 8px !important;
        color: white !important; transition: opacity 0.2s !important;
    }
    .stButton > button[kind="primary"]:hover { opacity: 0.9 !important; }

    section[data-testid="stSidebar"] { background: #1B2B5E !important; }
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] .sidebar-section-title {
        color: rgba(255,255,255,0.85) !important; font-weight: 600 !important;
    }
    section[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.15) !important; }
    section[data-testid="stSidebar"] .sidebar-section-title {
        font-size: 0.7rem !important; font-weight: 700 !important;
        text-transform: uppercase !important; letter-spacing: 0.1em !important;
        color: rgba(255,255,255,0.5) !important; margin-bottom: 0.5rem !important;
    }
    section[data-testid="stSidebar"] [data-baseweb="select"] {
        background: white !important; border-radius: 6px !important;
    }
    section[data-testid="stSidebar"] [data-baseweb="select"] * {
        color: #1B2B5E !important; background: white !important;
    }
    [data-baseweb="popover"] li,
    [data-baseweb="popover"] [role="option"],
    [data-baseweb="menu"] li { color: #1B2B5E !important; background: white !important; }
    [data-baseweb="popover"] li:hover,
    [data-baseweb="popover"] [role="option"]:hover,
    [data-baseweb="menu"] li:hover { background: #EEF2FF !important; color: #1B2B5E !important; }

    .stTabs [data-baseweb="tab-list"] {
        background: #EAECF4; border-radius: 10px; padding: 0.3rem;
        border: 1px solid #C8CCE0; gap: 0.2rem; margin-bottom: 1rem;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 7px !important; font-weight: 600 !important;
        font-size: 0.85rem !important; color: #4B5563 !important;
        background: transparent !important; border: 1px solid transparent !important;
        padding: 0.45rem 1.25rem !important; transition: all 0.15s ease !important;
    }
    .stTabs [data-baseweb="tab"]:hover:not([aria-selected="true"]) {
        background: #D8DCF0 !important; color: #1B2B5E !important;
        border-color: #B0B8D8 !important;
    }
    .stTabs [aria-selected="true"] {
        background: #1B2B5E !important; color: white !important;
        border-color: #1B2B5E !important; box-shadow: 0 2px 6px rgba(27,43,94,0.3) !important;
    }
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] { display: none !important; }

    .custom-info {
        background: #EEF2FF; border-left: 4px solid #1B2B5E;
        padding: 0.75rem 1rem; border-radius: 0 8px 8px 0;
        font-size: 0.85rem; color: #1B2B5E; margin: 0.5rem 0;
    }
    .custom-success {
        background: #ECFDF5; border-left: 4px solid #2A9D8F;
        padding: 0.75rem 1rem; border-radius: 0 8px 8px 0;
        font-size: 0.85rem; color: #065F46; margin: 0.5rem 0;
    }
    .custom-warning {
        background: #FFF4ED; border-left: 4px solid #E76F28;
        padding: 0.75rem 1rem; border-radius: 0 8px 8px 0;
        font-size: 0.85rem; color: #9A3412; margin: 0.5rem 0;
    }

    #MainMenu { visibility: hidden; }
    footer    { visibility: hidden; }
    header    { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ─── Initialize session state ──────────────────────────
defaults = {
    "agent_logs": [],
    "running": False,
    "crew_result": None,
    "final_output": None,
    "references": "",
    "word_content": "",
    "excel_content": "",
    "style_profile": "",
    "detected_sections": [],
    "selected_sections": [],
    "audience": "Academic Journal — High Impact (e.g. Lancet, NEJM, Nature)",
    "audience_instructions": "",
    "paper_length": "Medium (5-8 pages)",
    "chart_paths": [],
    "topic": "",
    "quality_results": {},
    "model": "gpt-4o",
    "agent_models": {},
    "agent_status": {
        "Literature Discovery": "waiting",
        "Reference Finder":     "waiting",
        "Reference Validator":  "waiting",
        "Clinical Data Analyst":"waiting",
        "Research Synthesizer": "waiting",
        "Paper Writer":         "waiting",
        "Humanisation":         "waiting",
    }
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─── Load persisted session on first run ───────────────
if "_session_loaded" not in st.session_state:
    st.session_state["_session_loaded"] = True
    saved = load_session()
    if saved:
        # Restore saved values to session state
        for key in ["final_output", "references", "topic", "selected_sections", 
                    "style_profile", "detected_sections", "word_content", 
                    "excel_content", "chart_paths", "crew_result", 
                    "quality_results", "audience", "paper_length"]:
            if key in saved and saved[key]:
                st.session_state[key] = saved[key]

# ─── Audience map ──────────────────────────────────────
audience_instructions_map = {
    "Academic Journal — High Impact (e.g. Lancet, NEJM, Nature)": "Rigorous academic tone. Structured abstract. Dense citations (20-40). 3500-5000 words. Clear clinical implications.",
    "Academic Journal — Domain Specific (e.g. JAMIA, BMJ Open)":  "Technical but accessible. IMRaD structure. 15-30 references. Detailed methods.",
    "Policy & Government Brief":                                   "Clear, direct, non-technical. Executive summary upfront. Tables and bullets. Focus on recommendations.",
    "Industry / Healthcare Organization Report":                   "Professional business tone. ROI-focused. Heavy tables and call-out boxes. Executive summary.",
    "Conference Paper (e.g. AMIA, IEEE)":                         "Concise 4-8 pages. Strong novelty statement. 10-20 references.",
    "Grant Proposal":                                              "Compelling narrative. Specific aims. Preliminary data. Innovation and significance sections.",
}

length_map = {
    "Short (2-4 pages)":        "1-2 paragraphs per section",
    "Medium (5-8 pages)":       "2-4 paragraphs per section",
    "Long (9-15 pages)":        "4-6 paragraphs per section",
    "Comprehensive (15+ pages)":"6+ paragraphs per section",
}

# ─── Header ────────────────────────────────────────────
st.markdown("""
<div class="app-header">
    <div>
        <h1>AI Research Paper Assistant</h1>
        <p>Multi-agent system for automated academic paper writing &nbsp;·&nbsp;
           Zero-hallucination references &nbsp;·&nbsp; Publication-ready output</p>
    </div>
</div>
""", unsafe_allow_html=True)

# ─── Sidebar ───────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding: 1rem 0 0.5rem 0;">
        <div style="font-size:1.1rem; font-weight:800; color:white;">Configuration</div>
        <div style="font-size:0.75rem; color:rgba(255,255,255,0.5); margin-top:0.25rem;">
            Set your preferences below
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # ── Autonomy Level ────────────────────────────────
    st.markdown('<div class="sidebar-section-title">Autonomy Level</div>', unsafe_allow_html=True)
    autonomy = st.slider("Autonomy Level", min_value=1, max_value=4, value=2, key="autonomy_slider", label_visibility="collapsed",
                         help="1=Suggest only · 2=Draft+Review · 3=Auto-write · 4=Fully autonomous")
    autonomy_labels = {
        1: "💡 Suggest Only",
        2: "📝 Draft + Review",
        3: "✍️  Auto Write & Cite",
        4: "🤖 Fully Autonomous"
    }
    st.markdown(f"""
    <div style="background:rgba(255,255,255,0.1); border-radius:6px;
                padding:0.5rem 0.75rem; font-size:0.82rem; font-weight:600; color:white;">
        {autonomy_labels[autonomy]}
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # ── Model Configuration ───────────────────────────
    st.markdown('<div class="sidebar-section-title">Model Configuration</div>',
                unsafe_allow_html=True)

    available_providers = get_available_providers()
    all_model_options   = get_all_model_options(available_providers)

    if not all_model_options:
        st.markdown("""
        <div style="background:rgba(239,68,68,0.15);border-radius:6px;padding:0.5rem 0.75rem;
                    font-size:0.78rem;color:#FCA5A5;">
            ⚠️ No API keys found in .env
        </div>
        """, unsafe_allow_html=True)
        model        = "gpt-4o"
        agent_models = {}
    else:
        model_labels  = [o["label"] for o in all_model_options]
        model_values  = [o["value"] for o in all_model_options]
        default_model = get_default_model(available_providers)
        default_idx   = model_values.index(default_model) if default_model in model_values else 0

        st.markdown("""
        <div style="font-size:0.75rem;color:rgba(255,255,255,0.6);margin-bottom:0.3rem;">
            Default model (all agents)
        </div>
        """, unsafe_allow_html=True)
        selected_idx = st.selectbox(
            "Select model",
            options=range(len(model_labels)),
            format_func=lambda i: model_labels[i],
            index=default_idx,
            key="global_model_select",
            label_visibility="collapsed"
        )
        model = model_values[selected_idx]

        selected_opt = all_model_options[selected_idx]
        provider_cfg = available_providers.get(selected_opt["provider"], {})
        st.markdown(f"""
        <div style="background:rgba(255,255,255,0.1);border-radius:6px;
                    padding:0.4rem 0.75rem;font-size:0.78rem;color:white;margin-top:0.3rem;">
            {provider_cfg.get('icon','🟢')} {provider_cfg.get('label','')}
            &nbsp;&nbsp;<span style="color:rgba(255,255,255,0.5);font-size:0.72rem;">active</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        with st.expander("⚙️ Per-agent model overrides", expanded=False):
            st.markdown("""
            <div style="font-size:0.75rem;color:#6B7280;margin-bottom:0.5rem;">
                Override the model for individual agents.
                Leave as Default to use the global model above.
            </div>
            """, unsafe_allow_html=True)

            agent_models    = {}
            override_labels = ["— Default (use global) —"] + model_labels
            override_values = [None] + model_values

            for agent_def in AGENT_DEFINITIONS:
                st.markdown(f"""
                <div style="font-size:0.78rem;font-weight:600;color:white;
                            margin-top:0.6rem;margin-bottom:0.2rem;">
                    {agent_def['label']}
                </div>
                """, unsafe_allow_html=True)
                override_idx = st.selectbox(
                    f"Model for {agent_def['label']}",
                    options=range(len(override_labels)),
                    format_func=lambda i: override_labels[i],
                    index=0,
                    key=f"agent_model_{agent_def['key']}",
                    label_visibility="collapsed"
                )
                chosen = override_values[override_idx]
                if chosen is not None:
                    agent_models[agent_def["key"]] = chosen

        st.session_state["model"]        = model
        st.session_state["agent_models"] = agent_models

    st.divider()

    # ── Agent Pipeline ────────────────────────────────
    st.markdown('<div class="sidebar-section-title">Agent Pipeline</div>', unsafe_allow_html=True)
    status_config = {
        "waiting": ("⏳", "waiting", "Waiting"),
        "running": ("▶",  "running", "Running..."),
        "done":    ("✓",  "done",    "Complete"),
        "error":   ("✗",  "error",   "Error"),
    }
    agent_icons = {
        "Literature Discovery": "🔍",
        "Reference Finder":     "📚",
        "Reference Validator":  "✅",
        "Clinical Data Analyst":"📊",
        "Research Synthesizer": "🔬",
        "Paper Writer":         "✍️",
        "Humanisation":         "🧑‍💼",
    }
    for agent, status in st.session_state["agent_status"].items():
        icon_sym, css_class, label = status_config.get(status, ("⏳", "waiting", "Waiting"))
        agent_icon = agent_icons.get(agent, "•")
        st.markdown(f"""
        <div class="agent-row {css_class}">
            <span style="font-size:0.9rem">{agent_icon}</span>
            <span class="agent-name">{agent}</span>
            <span class="agent-status-text">{label}</span>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # ── Setup Checklist ───────────────────────────────
    has_topic   = bool(st.session_state.get("topic"))
    has_style   = bool(st.session_state.get("style_profile"))
    has_content = bool(st.session_state.get("word_content"))
    has_data    = bool(st.session_state.get("excel_content"))
    n_sections  = len(st.session_state.get("selected_sections", []))

    st.markdown('<div class="sidebar-section-title">Setup Checklist</div>', unsafe_allow_html=True)
    checks = [
        ("Topic set",            has_topic),
        ("Style guide",          has_style),
        ("Your content",         has_content),
        ("Data uploaded",        has_data),
        (f"{n_sections} sections", n_sections > 0),
    ]
    for label, done in checks:
        icon  = "✓" if done else "○"
        color = "#2A9D8F" if done else "rgba(255,255,255,0.4)"
        st.markdown(f"""
        <div style="display:flex; align-items:center; gap:0.5rem;
                    padding:0.3rem 0; font-size:0.8rem; color:{color}; font-weight:500;">
            <span style="font-weight:800">{icon}</span> {label}
        </div>
        """, unsafe_allow_html=True)

    # ── Clear Session Button ──────────────────────────
    st.divider()
    if st.button("🗑️ Clear Saved Session", use_container_width=True, help="Clear all saved data and start fresh"):
        clear_session()
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# ─── Tabs ──────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "  Paper Setup  ",
    "  Data & Analysis  ",
    "  Run Agents  ",
    "  Output  "
])

# ══════════════════════════════════════════════════════
# TAB 1 — Paper Setup
# ══════════════════════════════════════════════════════
with tab1:
    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown('<div class="section-header">Research Topic</div>', unsafe_allow_html=True)
        topic = st.text_area(
            "Research Topic",
            placeholder="e.g. Dynamic and Adaptive Clinical Guidelines using AI and Digital Health",
            height=110,
            key="topic_input",
            label_visibility="collapsed"
        )
        st.session_state["topic"] = topic

        st.markdown("<br>", unsafe_allow_html=True)

        st.markdown('<div class="section-header">Reference Paper — Style & Quality Guide</div>',
                    unsafe_allow_html=True)
        st.markdown("""
        <div class="custom-info">
            Upload a high-quality paper from your organization (.docx or .pdf).
            Agents will extract its writing style, tone, structure, and citation density.
        </div>
        """, unsafe_allow_html=True)

        uploaded_ref = st.file_uploader(
            "Upload Reference Paper (.docx or .pdf)",
            type=["docx", "pdf"],
            key="ref_paper_upload"
        )

        if uploaded_ref:
            os.makedirs("data/uploads", exist_ok=True)
            ref_path = f"data/uploads/{uploaded_ref.name}"
            with open(ref_path, "wb") as f:
                f.write(uploaded_ref.getbuffer())

            with st.spinner("Analyzing style and structure..."):
                from tools.word_parser import extract_word_content
                extracted = extract_word_content(ref_path)

                if extracted["status"] == "SUCCESS":
                    stats = extracted["stats"]
                    st.markdown(f"""
                    <div class="custom-success">
                        ✓ Reference paper loaded: <strong>{uploaded_ref.name}</strong>
                    </div>
                    """, unsafe_allow_html=True)

                    c1, c2, c3 = st.columns(3)
                    c1.metric("Words",    f"{stats['total_words']:,}")
                    c2.metric("Sections", stats["headings"])
                    c3.metric("Tables",   stats["tables"])

                    detected_sections = [h["text"] for h in extracted["content"]["headings"]]
                    st.session_state["detected_sections"] = detected_sections

                    with st.expander("View detected structure"):
                        for h in extracted["content"]["headings"]:
                            st.write(f"• {h['text']}  `{h['level']}`")

                    style_profile = f"""
Style and tone guide based on reference document: {uploaded_ref.name}
Word count: {stats['total_words']} | Sections: {stats['headings']} | Tables: {stats['tables']}

Detected structure:
{chr(10).join(['- ' + h['text'] for h in extracted['content']['headings']])}

Writing style notes:
- Match the tone, depth, and argumentation style of this document
- Use similar section naming conventions
- Match the level of detail in tables and data presentation
- Use similar paragraph length and academic language level
- Match how evidence and citations are woven into the text

Reference excerpt (first 2000 characters):
{extracted['content']['full_text'][:2000]}
"""
                    st.session_state["style_profile"] = style_profile
                else:
                    st.error(f"Error reading file: {extracted.get('error')}")

        st.markdown("<br>", unsafe_allow_html=True)

        st.markdown('<div class="section-header">Target Audience & Journal</div>',
                    unsafe_allow_html=True)
        audience_options = list(audience_instructions_map.keys()) + ["Custom"]
        audience_type = st.selectbox("Target Audience", audience_options, key="audience_select", label_visibility="collapsed")

        if audience_type == "Custom":
            custom_aud = st.text_input(
                "Describe your target audience",
                placeholder="e.g. Hospital CIOs and clinical informaticists",
                key="custom_audience_input"
            )
            st.session_state["audience"] = custom_aud
            st.session_state["audience_instructions"] = ""
        else:
            st.session_state["audience"] = audience_type
            st.session_state["audience_instructions"] = audience_instructions_map.get(audience_type, "")
            st.markdown(f"""
            <div class="custom-info" style="font-size:0.8rem;">
                {audience_instructions_map.get(audience_type, "")}
            </div>
            """, unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="section-header">Paper Sections</div>', unsafe_allow_html=True)
        section_mode = st.radio(
            "Section Mode",
            ["Use structure from reference paper",
             "Choose from standard sections",
             "Define my own sections"],
            key="section_mode",
            label_visibility="collapsed"
        )

        selected_sections = []

        if section_mode == "Use structure from reference paper":
            detected = st.session_state.get("detected_sections", [])
            seen = set()
            unique_detected = []
            for s in detected:
                if s not in seen:
                    seen.add(s)
                    unique_detected.append(s)

            if unique_detected:
                st.markdown(f"""
                <div class="custom-success">
                    ✓ {len(unique_detected)} sections detected from reference paper
                </div>
                """, unsafe_allow_html=True)
                for i, s in enumerate(unique_detected):
                    if st.checkbox(s, value=True, key=f"ref_sec_{i}_{s[:20]}"):
                        selected_sections.append(s)
            else:
                st.markdown("""
                <div class="custom-warning">
                    Please upload a reference paper first to detect its structure
                </div>
                """, unsafe_allow_html=True)

        elif section_mode == "Choose from standard sections":
            standard = [
                "Abstract", "Executive Summary", "Introduction",
                "Background & Problem Statement", "Literature Review",
                "Methodology", "Results", "Discussion",
                "Recommendations", "Implementation Approach",
                "Financial Analysis", "Conclusion", "References", "Appendix"
            ]
            default_on = {"Abstract", "Introduction", "Literature Review",
                          "Discussion", "Conclusion", "References"}
            cols = st.columns(2)
            for i, s in enumerate(standard):
                with cols[i % 2]:
                    if st.checkbox(s, value=s in default_on, key=f"std_sec_{s}"):
                        selected_sections.append(s)

        elif section_mode == "Define my own sections":
            custom_input = st.text_area(
                "Enter one section per line",
                placeholder="Executive Summary\nIntroduction\nThe Problem\nThe Solution\nConclusion",
                height=180,
                key="custom_sections_input"
            )
            if custom_input:
                selected_sections = [s.strip() for s in custom_input.split("\n") if s.strip()]

        if selected_sections:
            st.session_state["selected_sections"] = selected_sections
            st.markdown(f"""
            <div style="margin-top:0.75rem;">
                <span class="badge badge-navy">{len(selected_sections)} sections selected</span>
            </div>
            """, unsafe_allow_html=True)
            with st.expander("Preview selected sections"):
                for i, s in enumerate(selected_sections, 1):
                    st.write(f"{i}. {s}")

        st.markdown("<br>", unsafe_allow_html=True)

        st.markdown('<div class="section-header">Paper Length</div>', unsafe_allow_html=True)
        paper_length = st.select_slider(
            "Paper Length",
            options=["Short (2-4 pages)", "Medium (5-8 pages)",
                     "Long (9-15 pages)", "Comprehensive (15+ pages)"],
            value=st.session_state["paper_length"],
            key="paper_length_slider",
            label_visibility="collapsed"
        )
        st.session_state["paper_length"] = paper_length
        st.markdown(f"""
        <div style="margin-top:0.4rem;">
            <span class="badge badge-teal">{length_map.get(paper_length, '')}</span>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
# TAB 2 — Data & Analysis
# ══════════════════════════════════════════════════════
with tab2:
    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown('<div class="section-header">Upload Your Content</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="custom-info">
            Upload your research notes, draft findings, or any content you want
            included in the paper (.docx or .pdf).
        </div>
        """, unsafe_allow_html=True)

        uploaded_word = st.file_uploader(
            "Word or PDF Document (.docx or .pdf)",
            type=["docx", "pdf"],
            key="word_upload"
        )

        if uploaded_word:
            os.makedirs("data/uploads", exist_ok=True)
            word_path = f"data/uploads/{uploaded_word.name}"
            with open(word_path, "wb") as f:
                f.write(uploaded_word.getbuffer())

            from tools.word_parser import extract_word_content, format_word_content_for_agent
            extracted = extract_word_content(word_path)

            if extracted["status"] == "SUCCESS":
                stats = extracted["stats"]
                st.markdown(f"""
                <div class="custom-success">
                    ✓ Content loaded: <strong>{uploaded_word.name}</strong>
                </div>
                """, unsafe_allow_html=True)

                c1, c2, c3 = st.columns(3)
                c1.metric("Words",      stats["total_words"])
                c2.metric("Paragraphs", stats["paragraphs"])
                c3.metric("Tables",     stats["tables"])

                with st.expander("Preview content"):
                    st.text(extracted["content"]["full_text"][:1000] + "...")

                st.session_state["word_content"] = format_word_content_for_agent(extracted)
            else:
                st.error(f"Error: {extracted['error']}")

    with col2:
        st.markdown('<div class="section-header">Upload Data & Results</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="custom-info">
            Upload Excel or CSV files. The system will auto-analyze your data,
            generate charts, and embed insights into the paper.
        </div>
        """, unsafe_allow_html=True)

        uploaded_excel = st.file_uploader(
            "Excel or CSV file",
            type=["xlsx", "xls", "csv"],
            key="excel_upload"
        )

        if uploaded_excel:
            os.makedirs("data/uploads", exist_ok=True)
            excel_path = f"data/uploads/{uploaded_excel.name}"
            with open(excel_path, "wb") as f:
                f.write(uploaded_excel.getbuffer())

            from tools.excel_parser import analyze_excel, format_excel_content_for_agent

            with st.spinner("Analyzing data..."):
                analysis = analyze_excel(excel_path)

            if analysis.get("status") != "ERROR":
                st.markdown(f"""
                <div class="custom-success">
                    ✓ Data loaded: <strong>{uploaded_excel.name}</strong>
                </div>
                """, unsafe_allow_html=True)

                c1, c2 = st.columns(2)
                c1.metric("Rows",    analysis["shape"]["rows"])
                c2.metric("Columns", analysis["shape"]["cols"])

                if analysis["charts"]:
                    st.markdown('<div class="section-header">Generated Charts</div>',
                                unsafe_allow_html=True)
                    for chart_path in analysis["charts"]:
                        if os.path.exists(chart_path):
                            st.image(chart_path)

                if analysis["insights"]:
                    st.markdown('<div class="section-header">Key Insights</div>',
                                unsafe_allow_html=True)
                    for insight in analysis["insights"]:
                        st.markdown(f'<div class="log-entry">• {insight}</div>',
                                    unsafe_allow_html=True)

                with st.expander("Preview data"):
                    import pandas as pd
                    df = (pd.read_csv(excel_path)
                          if uploaded_excel.name.endswith(".csv")
                          else pd.read_excel(excel_path))
                    st.dataframe(df.head(10))

                st.session_state["excel_content"] = format_excel_content_for_agent(analysis)
                st.session_state["chart_paths"]   = analysis["charts"]
            else:
                st.error(f"Error: {analysis['error']}")

# ══════════════════════════════════════════════════════
# TAB 3 — Run Agents
# ══════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-header">Setup Summary</div>', unsafe_allow_html=True)
    items = [
        ("Topic",       "Set ✓"    if st.session_state.get("topic")         else "Not set",    st.session_state.get("topic")),
        ("Sections",    f"{len(st.session_state.get('selected_sections',[]))} selected",        len(st.session_state.get('selected_sections',[])) > 0),
        ("Style Guide", "Loaded ✓" if st.session_state.get("style_profile") else "Not loaded", st.session_state.get("style_profile")),
        ("Content",     "Loaded ✓" if st.session_state.get("word_content")  else "Not loaded", st.session_state.get("word_content")),
        ("Autonomy",    autonomy_labels.get(autonomy, ""), True),
        ("Model",       st.session_state.get("model", "gpt-4o"), True),
    ]
    cols = st.columns(len(items))
    for col, (label, value, ok) in zip(cols, items):
        with col:
            color = "#2A9D8F" if ok else "#E76F28"
            st.markdown(f"""
            <div style="background:white; border-radius:8px; padding:0.85rem;
                        border:1px solid #E8ECF0; border-top:3px solid {color}; text-align:center;">
                <div style="font-size:0.68rem; font-weight:700; text-transform:uppercase;
                            letter-spacing:0.06em; color:#6B7280; margin-bottom:0.3rem;">{label}</div>
                <div style="font-size:0.85rem; font-weight:700; color:{color};">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    ready = bool(st.session_state.get("topic")) and len(st.session_state.get("selected_sections", [])) > 0

    if not ready:
        st.markdown("""
        <div class="custom-warning">
            Please complete Paper Setup — set a topic and select sections before running.
        </div>
        """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        run_button = st.button(
            "▶  Start Research Agents",
            type="primary",
            use_container_width=True,
            disabled=not ready or st.session_state["running"]
        )

    # ── RUN BUTTON HANDLER ────────────────────────────────────────────────────
    if run_button:
        # Reset state
        st.session_state["agent_logs"]      = []
        st.session_state["running"]         = True
        st.session_state["crew_result"]     = None
        st.session_state["final_output"]    = None
        st.session_state["quality_results"] = {}
        for agent in st.session_state["agent_status"]:
            st.session_state["agent_status"][agent] = "waiting"

        topic        = st.session_state.get("topic", "")
        sections     = st.session_state.get("selected_sections", [])
        model        = st.session_state.get("model", "gpt-4o")
        agent_models = st.session_state.get("agent_models", {})

        from agents.crew_runner import run_crew, log_queue

        # Drain any stale logs
        while not log_queue.empty():
            try:    log_queue.get_nowait()
            except: pass

        # Status message — no spinner wrapper so rerun works cleanly
        status_placeholder = st.empty()
        status_placeholder.markdown("""
        <div class="custom-info" style="font-size:0.95rem;">
            ⏳ Agents are working — this takes 4–6 minutes.
            Live progress is visible in your terminal.
        </div>
        """, unsafe_allow_html=True)

        # ── Run crew (blocking) ───────────────────────────────────────────────
        result = run_crew(topic, sections, autonomy, model, agent_models)

        # ── Drain logs into session state ─────────────────────────────────────
        while not log_queue.empty():
            try:
                st.session_state["agent_logs"].append(log_queue.get_nowait())
            except: break

        # ── Clean and save output ─────────────────────────────────────────────
        final = str(result).strip() if result else ""

        # Strip any accidental markdown code fences from result
        if final.startswith("```markdown"):
            final = final[len("```markdown"):].strip()
        elif final.startswith("```"):
            final = final[3:].strip()
        if final.endswith("```"):
            final = final[:-3].strip()

        st.session_state["crew_result"]  = final
        st.session_state["final_output"] = final
        st.session_state["running"]      = False
        
        # ── Save session to disk for persistence across page refresh ──
        save_session(st.session_state)

        status_placeholder.empty()

        # ── Rerun only if we have output ──────────────────────────────────────
        if st.session_state["final_output"]:
            st.session_state["goto_output"] = True
            st.rerun()
        else:
            st.error("⚠️ The crew ran but returned no output. Check your terminal for errors.")

    # ── Agent Logs (Enhanced Terminal View) ──────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-header">Live Agent Activity</div>', unsafe_allow_html=True)

    # Show live terminal command when running
    if st.session_state.get("running"):
        st.markdown("""
        <div style="background:#1a1a2e; border-radius:10px; padding:1rem; margin-bottom:1rem; border:1px solid #16213e;">
            <div style="display:flex; align-items:center; gap:0.5rem; margin-bottom:0.75rem;">
                <span style="color:#81c784;">●</span>
                <span style="color:#90caf9; font-weight:600; font-size:0.85rem;">Live Terminal View</span>
                <span style="color:#616161; font-size:0.75rem; margin-left:auto;">Run this command to see real-time logs</span>
            </div>
            <div style="background:#0d1117; border-radius:6px; padding:0.75rem; font-family:'Monaco','Menlo','Ubuntu Mono',monospace;">
                <code style="color:#a5d6a7; font-size:0.82rem;">docker logs -f research-agent-research-agent-1</code>
            </div>
        </div>
        """, unsafe_allow_html=True)

    if st.session_state["agent_logs"]:
        # Terminal-style log container
        log_html = """
        <div style="background:#1a1a2e; border-radius:10px; padding:1rem; max-height:400px; overflow-y:auto; border:1px solid #16213e;">
            <div style="display:flex; align-items:center; gap:0.5rem; margin-bottom:0.75rem; padding-bottom:0.5rem; border-bottom:1px solid #16213e;">
                <span style="width:12px; height:12px; border-radius:50%; background:#ef5350;"></span>
                <span style="width:12px; height:12px; border-radius:50%; background:#ffca28;"></span>
                <span style="width:12px; height:12px; border-radius:50%; background:#66bb6a;"></span>
                <span style="color:#616161; font-size:0.75rem; margin-left:0.5rem;">Agent Execution Log</span>
            </div>
        """
        for msg in st.session_state["agent_logs"]:
            # Color code based on message content
            if "error" in msg.lower() or "❌" in msg:
                color, icon = "#ef9a9a", "✗"
            elif "✅" in msg or "complete" in msg.lower() or "success" in msg.lower():
                color, icon = "#81c784", "✓"
            elif "starting" in msg.lower() or "▶" in msg:
                color, icon = "#90caf9", "▶"
            elif "warning" in msg.lower() or "⚠" in msg:
                color, icon = "#fff59d", "⚠"
            else:
                color, icon = "#a5d6a7", "•"
            safe_msg = msg.replace("<", "&lt;").replace(">", "&gt;")
            log_html += f'<div style="padding:0.3rem 0; font-family:Monaco,Menlo,monospace; font-size:0.78rem; color:{color};"><span style="color:#616161; margin-right:0.5rem;">{icon}</span>{safe_msg}</div>'
        log_html += "</div>"
        st.markdown(log_html, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background:#1a1a2e; border-radius:10px; padding:1.5rem; text-align:center; border:1px solid #16213e;">
            <div style="color:#90caf9; font-size:1.2rem; margin-bottom:0.5rem;">📋</div>
            <div style="color:#a5d6a7; font-size:0.85rem; font-weight:500;">Agent logs will appear here</div>
            <div style="color:#616161; font-size:0.78rem; margin-top:0.25rem;">Start the agents to see live activity</div>
        </div>
        """, unsafe_allow_html=True)

    if st.session_state["crew_result"]:
        st.markdown("""
        <div class="custom-success">
            ✓ All agents completed. Check the <strong>Output</strong> tab for your paper.
        </div>
        """, unsafe_allow_html=True)

        with st.expander("👁 Quick preview (full paper is in Output tab)", expanded=True):
            output = st.session_state["final_output"]
            c1, c2 = st.columns(2)
            c1.metric("Word Count", f"{len(output.split()):,}")
            c2.metric("Characters", f"{len(output):,}")
            st.markdown(output[:3000] + "\n\n*... [Full paper in Output tab]*")

# ══════════════════════════════════════════════════════
# TAB 4 — Output
# ══════════════════════════════════════════════════════
with tab4:
    if not st.session_state.get("final_output"):
        st.markdown("""
        <div class="custom-info" style="font-size:1rem; padding:2rem; text-align:center;">
            Your generated paper will appear here after running the agents.
        </div>
        """, unsafe_allow_html=True)
    else:
        output     = st.session_state["final_output"]
        word_count = len(output.split())

        # ── Extract references FIRST (before dashboard) ──
        from tools.exporter import export_to_word, export_to_pdf, extract_references
        references = extract_references(output)
        if references:
            st.session_state["references"] = references
        else:
            # Crew runner already stored vault-validated refs; don't overwrite with empty
            references = st.session_state.get("references", "")

        # ── Paper Stats ───────────────────────────────────
        ref_count = len([r for r in references.split("\n") if r.strip()]) if references else 0
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Word Count",  f"{word_count:,}")
        c2.metric("Characters",  f"{len(output):,}")
        c3.metric("Sections",    len(st.session_state.get("selected_sections", [])))
        c4.metric("References",  ref_count)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Paper Health Dashboard ────────────────────────
        st.markdown('<div class="section-header">📊 Paper Health Dashboard</div>',
                    unsafe_allow_html=True)

        # ── Run AI Detection and Plagiarism checks if not already done ──
        quality = st.session_state.get("quality_results", {})
        if "ai_detection" not in quality:
            ai_result = check_ai_score(output)
            quality["ai_detection"] = ai_result
            st.session_state["quality_results"] = quality
        if "plagiarism" not in quality:
            plag_result = check_plagiarism(output)
            quality["plagiarism"] = plag_result
            st.session_state["quality_results"] = quality
        references = st.session_state.get("references", "")

        hc1, hc2, hc3 = st.columns(3)

        # Card 1: AI Detection
        ai = quality.get("ai_detection", {})
        with hc1:
            if not ai or ai.get("status") == "pending":
                st.markdown("""
                <div class="health-card">
                    <div class="hc-icon">🤖</div>
                    <div class="hc-title">AI Detection</div>
                    <div style="margin:0.5rem 0;">
                        <span class="coming-soon-badge">🔒 Coming Soon</span>
                    </div>
                    <div class="hc-powered">Add WINSTON_API_KEY to .env to activate</div>
                </div>
                """, unsafe_allow_html=True)
            elif ai.get("status") == "ok":
                score = ai["score"]
                bg    = "#D1FAE5" if score < 25 else "#FEF3C7" if score < 60 else "#FEE2E2"
                fg    = "#065F46" if score < 25 else "#92400E" if score < 60 else "#991B1B"
                icon  = "✅" if score < 25 else "⚠️" if score < 60 else "❌"
                st.markdown(f"""
                <div class="health-card">
                    <div class="hc-icon">🤖</div>
                    <div class="hc-title">AI Detection</div>
                    <div class="hc-score" style="color:{fg};">{score}%</div>
                    <div><span class="health-badge" style="background:{bg};color:{fg};">{icon} {ai['label']}</span></div>
                    <div class="hc-powered">Powered by Winston AI</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                ai_label = ai.get("label", "Error")
                ai_msg = ai.get("message", "Check failed")[:80]
                st.markdown(f"""
                <div class="health-card" style="border-color:#FECACA;">
                    <div class="hc-icon">🤖</div>
                    <div class="hc-title">AI Detection</div>
                    <div><span class="health-badge" style="background:#FEE2E2;color:#991B1B;">⚠️ {ai_label}</span></div>
                    <div style="color:#DC2626;font-size:0.72rem;margin-top:0.4rem;word-break:break-word;">{ai_msg}</div>
                    <div class="hc-powered">Powered by Winston AI</div>
                </div>
                """, unsafe_allow_html=True)

        # Card 2: Plagiarism
        plag = quality.get("plagiarism", {})
        with hc2:
            if not plag or plag.get("status") == "pending":
                st.markdown("""
                <div class="health-card">
                    <div class="hc-icon">📄</div>
                    <div class="hc-title">Plagiarism</div>
                    <div style="margin:0.5rem 0;">
                        <span class="coming-soon-badge">🔒 Coming Soon</span>
                    </div>
                    <div class="hc-powered">Add WINSTON_API_KEY to .env to activate</div>
                </div>
                """, unsafe_allow_html=True)
            elif plag.get("status") == "ok":
                score = plag["score"]
                bg    = "#D1FAE5" if score < 5 else "#FEF3C7" if score < 20 else "#FEE2E2"
                fg    = "#065F46" if score < 5 else "#92400E" if score < 20 else "#991B1B"
                icon  = "✅" if score < 5 else "⚠️" if score < 20 else "❌"
                st.markdown(f"""
                <div class="health-card">
                    <div class="hc-icon">📄</div>
                    <div class="hc-title">Plagiarism</div>
                    <div class="hc-score" style="color:{fg};">{score}%</div>
                    <div><span class="health-badge" style="background:{bg};color:{fg};">{icon} {plag['label']}</span></div>
                    <div class="hc-powered">Powered by Winston AI</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                plag_label = plag.get("label", "Error")
                plag_msg = plag.get("message", "Check failed")[:80]
                st.markdown(f"""
                <div class="health-card" style="border-color:#FECACA;">
                    <div class="hc-icon">📄</div>
                    <div class="hc-title">Plagiarism</div>
                    <div><span class="health-badge" style="background:#FEE2E2;color:#991B1B;">⚠️ {plag_label}</span></div>
                    <div style="color:#DC2626;font-size:0.72rem;margin-top:0.4rem;word-break:break-word;">{plag_msg}</div>
                    <div class="hc-powered">Powered by Winston AI</div>
                </div>
                """, unsafe_allow_html=True)

        # Card 3: Reference Validation
        ref_count = len([r for r in references.split("\n") if r.strip()]) if references else 0
        bg    = "#D1FAE5" if ref_count > 0 else "#FEF3C7"
        fg    = "#065F46" if ref_count > 0 else "#92400E"
        icon  = "✅" if ref_count > 0 else "⚠️"
        label = "All Verified" if ref_count > 0 else "None Found"
        with hc3:
            st.markdown(f"""
            <div class="health-card">
                <div class="hc-icon">📚</div>
                <div class="hc-title">References</div>
                <div class="hc-score" style="color:{fg};">{ref_count}</div>
                <div><span class="health-badge" style="background:{bg};color:{fg};">{icon} {label}</span></div>
                <div class="hc-powered">Powered by CrossRef</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Download Buttons ──────────────────────────────
        st.markdown('<div class="section-header">Download Paper</div>', unsafe_allow_html=True)

        word_path  = export_to_word(output)
        pdf_path   = export_to_pdf(output)

        col1, col2, col3 = st.columns(3)
        with col1:
            with open(word_path, "rb") as f:
                st.download_button(
                    "⬇  Download Word (.docx)",
                    data=f.read(),
                    file_name="research_paper.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True
                )
        with col2:
            with open(pdf_path, "rb") as f:
                st.download_button(
                    "⬇  Download PDF",
                    data=f.read(),
                    file_name="research_paper.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
        with col3:
            st.download_button(
                "⬇  Download References",
                data=references if references else "No references extracted",
                file_name="references.txt",
                mime="text/plain",
                use_container_width=True
            )

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Paper Viewer ──────────────────────────────────
        out_tab1, out_tab2 = st.tabs(["  Rendered Paper  ", "  Raw Markdown  "])

        with out_tab1:
            clean = re.sub(r'[^\x00-\x7F\u00C0-\u024F\u2000-\u206F\u20A0-\u20CF]+', '', output)
            st.markdown("""
            <div style="background:white; border-radius:10px; padding:2.5rem 3rem;
                        border:1px solid #E8ECF0; line-height:1.8;
                        font-family:'Inter',sans-serif; color:#1F2937;">
            """, unsafe_allow_html=True)
            st.markdown(clean)
            st.markdown("</div>", unsafe_allow_html=True)

        with out_tab2:
            st.code(output, language="markdown")

# ── Auto-navigate to Output tab after crew completes ─────────────────────────
if st.session_state.pop("goto_output", False):
    st.markdown("""
    <script>
        function clickOutputTab() {
            var tabs = window.parent.document.querySelectorAll('[data-baseweb="tab"]');
            for (var i = 0; i < tabs.length; i++) {
                if (tabs[i].innerText.trim() === "Output") {
                    tabs[i].click();
                    return true;
                }
            }
            return false;
        }
        // Retry up to 10 times every 150ms in case DOM isn't ready
        var attempts = 0;
        var interval = setInterval(function() {
            if (clickOutputTab() || attempts >= 10) {
                clearInterval(interval);
            }
            attempts++;
        }, 150);
    </script>
    """, unsafe_allow_html=True)