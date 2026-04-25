import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

# ─── Page Config ───────────────────────────────────────
st.set_page_config(
    page_title="AI Research Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(90deg, #667eea, #764ba2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        color: #666;
        font-size: 1rem;
        margin-bottom: 2rem;
    }
    .agent-card {
        background: #f8f9fa;
        border-left: 4px solid #667eea;
        padding: 10px 15px;
        border-radius: 5px;
        margin: 5px 0;
    }
    .status-running { color: #f59e0b; font-weight: bold; }
    .status-done    { color: #10b981; font-weight: bold; }
    .status-waiting { color: #6b7280; }
    .section-box {
        background: #f0f4ff;
        border: 1px solid #c7d2fe;
        border-radius: 8px;
        padding: 15px;
        margin: 8px 0;
    }
</style>
""", unsafe_allow_html=True)

# ─── Initialize ALL session state defaults FIRST ───────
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
    "agent_status": {
        "Literature Discovery": "waiting",
        "Reference Finder": "waiting",
        "Reference Validator": "waiting",
        "Research Synthesizer": "waiting",
        "Paper Writer": "waiting",
        "Quality Checker": "waiting"
    }
}
for key, val in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ─── Header ────────────────────────────────────────────
st.markdown('<div class="main-header">🧠 AI Research Paper Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Multi-agent system for automated academic paper writing</div>', unsafe_allow_html=True)

# ─── Sidebar ───────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Configuration")

    # Autonomy Level
    st.subheader("🎛️ Autonomy Level")
    autonomy = st.slider(
        "Agent Autonomy",
        min_value=1,
        max_value=4,
        value=2,
        help="1=Suggest only, 2=Draft+Review, 3=Auto-write, 4=Fully autonomous"
    )
    autonomy_labels = {
        1: "💡 Suggest Only",
        2: "📝 Draft + Review",
        3: "✍️ Auto Write & Cite",
        4: "🤖 Fully Autonomous"
    }
    st.info(f"Mode: **{autonomy_labels[autonomy]}**")

    st.divider()

    # Model Settings
    st.subheader("🤖 Model Settings")
    model = st.selectbox(
        "OpenAI Model",
        ["gpt-4o", "gpt-4o-mini"],
        index=0
    )

    st.divider()

    # Agent Status Panel
    st.subheader("👁️ Agent Status")
    status_icons = {
        "waiting": "⏳",
        "running": "🔄",
        "done":    "✅",
        "error":   "❌"
    }
    for agent, status in st.session_state["agent_status"].items():
        icon = status_icons.get(status, "⏳")
        st.markdown(f"{icon} **{agent}**")

# ─── Audience instructions map ─────────────────────────
audience_instructions_map = {
    "Academic Journal — High Impact (e.g. Lancet, NEJM, Nature)": """
- Rigorous academic tone, highly formal
- Strong evidence-based arguments
- Structured abstract (Background, Methods, Results, Conclusion)
- Dense citation density (20-40 references)
- Word limit awareness: ~3500-5000 words
- Clear clinical/policy implications
""",
    "Academic Journal — Domain Specific (e.g. JAMIA, BMJ Open)": """
- Technical but accessible tone
- Domain-specific terminology (informatics, clinical)
- Standard IMRaD structure
- 15-30 references
- Methods section very detailed
""",
    "Policy & Government Brief": """
- Clear, direct, non-technical language
- Executive summary upfront
- Bullet points and tables for key data
- Focus on recommendations and impact
- 8-15 pages, minimal jargon
""",
    "Industry / Healthcare Organization Report": """
- Professional business tone
- ROI and impact focused
- Heavy use of tables, charts, call-out boxes
- Executive summary and key takeaways
- Mix of narrative and structured content
""",
    "Conference Paper (e.g. AMIA, IEEE)": """
- Concise, structured format
- 4-8 pages typical
- Abstract, Introduction, Methods, Results, Discussion
- Strong novelty/contribution statement
- 10-20 references
""",
    "Grant Proposal": """
- Compelling narrative with clear problem statement
- Specific aims and objectives
- Preliminary data section
- Innovation and significance sections
- Budget justification language
"""
}

length_instructions_map = {
    "Short (2-4 pages)":        "1-2 paragraphs per section, concise",
    "Medium (5-8 pages)":       "2-4 paragraphs per section, balanced",
    "Long (9-15 pages)":        "4-6 paragraphs per section, detailed",
    "Comprehensive (15+ pages)":"6+ paragraphs per section, exhaustive"
}

# ─── Main Tabs ─────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📄 Paper Setup",
    "📊 Data & Analysis",
    "🤖 Run Agents",
    "📝 Output"
])

# ══════════════════════════════════════════════════════
# TAB 1 — Paper Setup
# ══════════════════════════════════════════════════════
with tab1:
    st.header("📄 Paper Setup")
    col1, col2 = st.columns(2)

    # ── LEFT COLUMN ────────────────────────────────────
    with col1:
        st.subheader("🔍 Research Topic")
        topic = st.text_area(
            "Enter your research topic",
            placeholder="e.g. Dynamic and Adaptive Clinical Guidelines using AI",
            height=100,
            key="topic"
        )

        st.divider()

        # Reference Paper Upload
        st.subheader("📚 Reference Paper (Style & Quality Guide)")
        st.caption("Upload your high-quality paper — agents will mimic its style, tone, and structure")

        uploaded_ref_paper = st.file_uploader(
            "Upload Reference Paper (.docx)",
            type=["docx"],
            key="ref_paper_upload"
        )

        if uploaded_ref_paper:
            ref_path = f"data/uploads/{uploaded_ref_paper.name}"
            with open(ref_path, "wb") as f:
                f.write(uploaded_ref_paper.getbuffer())

            st.success(f"✅ Reference paper loaded: {uploaded_ref_paper.name}")

            with st.spinner("🔍 Analyzing style and structure..."):
                from tools.word_parser import extract_word_content
                extracted = extract_word_content(ref_path)

                if extracted["status"] == "SUCCESS":
                    stats = extracted["stats"]
                    col_a, col_b, col_c = st.columns(3)
                    col_a.metric("Words", stats["total_words"])
                    col_b.metric("Sections", stats["headings"])
                    col_c.metric("Tables", stats["tables"])

                    detected_sections = [
                        h["text"] for h in extracted["content"]["headings"]
                    ]
                    st.session_state["detected_sections"] = detected_sections

                    with st.expander("📋 Detected structure from reference paper"):
                        for h in extracted["content"]["headings"]:
                            st.write(f"• {h['text']}  `{h['level']}`")

                    style_profile = f"""
REFERENCE PAPER STYLE GUIDE:
=============================
Title: {uploaded_ref_paper.name}
Word count: {stats['total_words']}
Number of sections: {stats['headings']}
Tables used: {stats['tables']}

DETECTED STRUCTURE:
{chr(10).join(['- ' + h['text'] for h in extracted['content']['headings']])}

WRITING STYLE INSTRUCTIONS:
- Match the tone, depth, and argumentation style of this reference paper exactly
- Use similar section naming conventions
- Match the level of detail in tables and data presentation
- Use similar paragraph length and academic language level
- Match the way evidence and citations are woven into the text
- Match the executive summary / conclusion style

REFERENCE PAPER EXCERPT (first 2000 chars):
{extracted['content']['full_text'][:2000]}
"""
                    st.session_state["style_profile"] = style_profile
                    st.success("✅ Style profile extracted!")
                else:
                    st.error(f"❌ Error reading file: {extracted.get('error')}")

        st.divider()

        # Target Audience
        st.subheader("🎯 Target Audience & Journal")
        audience_options = [
            "Academic Journal — High Impact (e.g. Lancet, NEJM, Nature)",
            "Academic Journal — Domain Specific (e.g. JAMIA, BMJ Open)",
            "Policy & Government Brief",
            "Industry / Healthcare Organization Report",
            "Conference Paper (e.g. AMIA, IEEE)",
            "Grant Proposal",
            "Custom"
        ]
        audience_type = st.selectbox(
            "Select target audience",
            audience_options,
            key="audience_type"
        )

        if audience_type == "Custom":
            custom_audience = st.text_input(
                "Describe your target audience",
                placeholder="e.g. Hospital CIOs and clinical informaticists",
                key="custom_audience_input"
            )
            st.session_state["audience"] = custom_audience
            st.session_state["audience_instructions"] = ""
        else:
            st.session_state["audience"] = audience_type
            st.session_state["audience_instructions"] = audience_instructions_map.get(audience_type, "")
            with st.expander("📋 Writing guidelines for this audience"):
                st.markdown(audience_instructions_map.get(audience_type, ""))

    # ── RIGHT COLUMN ───────────────────────────────────
    with col2:
        st.subheader("📑 Paper Sections")

        section_mode = st.radio(
            "How do you want to define sections?",
            [
                "📄 Use structure from reference paper",
                "✅ Choose from standard sections",
                "✏️ Define my own sections"
            ],
            key="section_mode"
        )

        selected_sections = []

        if section_mode == "📄 Use structure from reference paper":
            detected = st.session_state.get("detected_sections", [])
            if detected:
                st.success(f"✅ {len(detected)} sections detected from reference paper")
                for section in detected:
                    if st.checkbox(section, value=True, key=f"ref_sec_{section}"):
                        selected_sections.append(section)
            else:
                st.warning("⚠️ Please upload a reference paper first to detect its structure")

        elif section_mode == "✅ Choose from standard sections":
            standard_sections = [
                "Abstract",
                "Executive Summary",
                "Introduction",
                "Background & Problem Statement",
                "Literature Review",
                "Methodology",
                "Results",
                "Discussion",
                "Recommendations",
                "Implementation Approach",
                "Financial Analysis",
                "Conclusion",
                "References",
                "Appendix"
            ]
            default_on = {
                "Abstract", "Introduction", "Literature Review",
                "Discussion", "Conclusion", "References"
            }
            for section in standard_sections:
                if st.checkbox(section, value=section in default_on,
                               key=f"std_sec_{section}"):
                    selected_sections.append(section)

        elif section_mode == "✏️ Define my own sections":
            st.caption("Enter one section per line")
            custom_input = st.text_area(
                "Your sections",
                placeholder="Executive Summary\nIntroduction\nThe Problem\nThe Solution\nConclusion",
                height=200,
                key="custom_sections_input"
            )
            if custom_input:
                selected_sections = [
                    s.strip() for s in custom_input.split("\n") if s.strip()
                ]

        if selected_sections:
            st.session_state["selected_sections"] = selected_sections
            st.info(f"📋 {len(selected_sections)} sections selected")
            with st.expander("👁️ Preview sections"):
                for i, s in enumerate(selected_sections, 1):
                    st.write(f"{i}. {s}")

        st.divider()

        # Paper Length
        st.subheader("📏 Paper Length")
        paper_length = st.select_slider(
            "Target length",
            options=[
                "Short (2-4 pages)",
                "Medium (5-8 pages)",
                "Long (9-15 pages)",
                "Comprehensive (15+ pages)"
            ],
            value=st.session_state["paper_length"],
            key="paper_length_slider"
        )
        st.session_state["paper_length"] = paper_length
        st.caption(f"📝 {length_instructions_map.get(paper_length, '')}")

# ══════════════════════════════════════════════════════
# TAB 2 — Data & Analysis
# ══════════════════════════════════════════════════════
with tab2:
    st.header("📊 Data & Analysis")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📝 Upload Your Content")
        uploaded_word = st.file_uploader(
            "Upload Word Document (.docx)",
            type=["docx"],
            key="word_upload",
            help="Your research notes, findings, draft content — any type"
        )

        if uploaded_word:
            word_path = f"data/uploads/{uploaded_word.name}"
            with open(word_path, "wb") as f:
                f.write(uploaded_word.getbuffer())

            from tools.word_parser import extract_word_content, format_word_content_for_agent
            extracted = extract_word_content(word_path)

            if extracted["status"] == "SUCCESS":
                stats = extracted["stats"]
                st.success("✅ Word doc loaded!")
                col_a, col_b, col_c = st.columns(3)
                col_a.metric("Words", stats["total_words"])
                col_b.metric("Paragraphs", stats["paragraphs"])
                col_c.metric("Tables", stats["tables"])

                with st.expander("👁️ Preview content"):
                    st.text(extracted["content"]["full_text"][:1000] + "...")

                st.session_state["word_content"] = format_word_content_for_agent(extracted)
            else:
                st.error(f"❌ Error: {extracted['error']}")

    with col2:
        st.subheader("📊 Upload Data/Results")
        uploaded_excel = st.file_uploader(
            "Upload Excel or CSV",
            type=["xlsx", "xls", "csv"],
            key="excel_upload",
            help="Your statistics, results, clinical data — any type"
        )

        if uploaded_excel:
            excel_path = f"data/uploads/{uploaded_excel.name}"
            with open(excel_path, "wb") as f:
                f.write(uploaded_excel.getbuffer())

            from tools.excel_parser import analyze_excel, format_excel_content_for_agent

            with st.spinner("📊 Analyzing data..."):
                analysis = analyze_excel(excel_path)

            if analysis.get("status") != "ERROR":
                st.success("✅ Data loaded and analyzed!")
                col_a, col_b = st.columns(2)
                col_a.metric("Rows", analysis["shape"]["rows"])
                col_b.metric("Columns", analysis["shape"]["cols"])

                if analysis["charts"]:
                    st.subheader("📈 Generated Charts")
                    for chart_path in analysis["charts"]:
                        if os.path.exists(chart_path):
                            st.image(chart_path)

                if analysis["insights"]:
                    st.subheader("💡 Key Insights")
                    for insight in analysis["insights"]:
                        st.write(f"• {insight}")

                with st.expander("📋 Preview data"):
                    import pandas as pd
                    if uploaded_excel.name.endswith(".csv"):
                        df = pd.read_csv(excel_path)
                    else:
                        df = pd.read_excel(excel_path)
                    st.dataframe(df.head(10))

                st.session_state["excel_content"] = format_excel_content_for_agent(analysis)
                st.session_state["chart_paths"] = analysis["charts"]
            else:
                st.error(f"❌ Error: {analysis['error']}")

# ══════════════════════════════════════════════════════
# TAB 3 — Run Agents
# ══════════════════════════════════════════════════════
with tab3:
    st.header("🤖 Run Agents")

    # Settings summary
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Topic", "Set ✅" if st.session_state.get("topic") else "Not set ❌")
    with col2:
        secs = st.session_state.get("selected_sections", [])
        st.metric("Sections", f"{len(secs)} selected")
    with col3:
        st.metric("Autonomy", autonomy_labels.get(autonomy, ""))
    with col4:
        has_style = "Yes ✅" if st.session_state.get("style_profile") else "No"
        st.metric("Style Guide", has_style)

    st.divider()

    # Run button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        run_button = st.button(
            "🚀 Start Research Agents",
            type="primary",
            use_container_width=True,
            disabled=not st.session_state.get("topic") or st.session_state["running"]
        )

    if not st.session_state.get("topic"):
        st.warning("⚠️ Please set a research topic in the Paper Setup tab first")

    if not st.session_state.get("selected_sections"):
        st.warning("⚠️ Please select sections in the Paper Setup tab")

    if run_button:
        st.session_state["agent_logs"] = []
        st.session_state["running"] = True
        st.session_state["crew_result"] = None

        topic      = st.session_state.get("topic", "")
        sections   = st.session_state.get("selected_sections", [])

        with st.spinner("🔄 Agents are working... this may take 3-5 minutes"):
            from agents.crew_runner import run_crew, log_queue
            import queue

            # Clear old logs from queue
            while not log_queue.empty():
                try:
                    log_queue.get_nowait()
                except Exception:
                    pass

            result = run_crew(topic, sections, autonomy, model)
            st.session_state["crew_result"] = result
            st.session_state["running"] = False
            st.session_state["final_output"] = result

            # Collect logs
            while not log_queue.empty():
                try:
                    msg = log_queue.get_nowait()
                    st.session_state["agent_logs"].append(msg)
                except Exception:
                    break

            st.rerun()

    # Agent activity feed
    st.divider()
    st.subheader("👁️ Live Agent Activity")

    if st.session_state["agent_logs"]:
        for log_msg in st.session_state["agent_logs"]:
            st.markdown(
                f'<div class="agent-card">{log_msg}</div>',
                unsafe_allow_html=True
            )
    else:
        st.info("👆 Agent activity will appear here once you start...")

    if st.session_state["crew_result"]:
        st.divider()
        st.success("✅ Agents completed! Check the 📝 Output tab for your paper.")

# ══════════════════════════════════════════════════════
# TAB 4 — Output
# ══════════════════════════════════════════════════════
with tab4:
    st.header("📝 Paper Output")

    if not st.session_state.get("final_output"):
        st.info("📄 Your generated paper will appear here after running the agents")
    else:
        output = st.session_state["final_output"]

        # Metrics
        word_count = len(output.split())
        col1, col2, col3 = st.columns(3)
        col1.metric("Word Count", f"{word_count:,}")
        col2.metric("Characters", f"{len(output):,}")
        col3.metric("Sections", len(st.session_state.get("selected_sections", [])))

        st.divider()

        # Generate exports
        from tools.exporter import export_to_word, export_to_pdf, extract_references

        word_path = export_to_word(output)
        pdf_path  = export_to_pdf(output)
        references = extract_references(output)
        st.session_state["references"] = references

        # Download buttons
        col1, col2, col3 = st.columns(3)

        with col1:
            with open(word_path, "rb") as f:
                st.download_button(
                    "⬇️ Download Word (.docx)",
                    data=f.read(),
                    file_name="research_paper.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True
                )

        with col2:
            with open(pdf_path, "rb") as f:
                st.download_button(
                    "⬇️ Download PDF",
                    data=f.read(),
                    file_name="research_paper.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

        with col3:
            st.download_button(
                "⬇️ Download References",
                data=references if references else "No references extracted",
                file_name="references.txt",
                mime="text/plain",
                use_container_width=True
            )

        st.divider()

        # Rendered paper view
        st.subheader("📄 Rendered Paper")
        
        # Clean foreign characters before rendering
        import re
        clean_output = re.sub(r'[^\x00-\x7F\u00C0-\u024F\u2000-\u206F\u20A0-\u20CF]+', '', output)
        
        st.markdown(clean_output)

        with st.expander("📋 Raw Markdown"):
            st.code(output, language="markdown")