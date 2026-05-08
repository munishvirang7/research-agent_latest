<div align="center">

# 🧠 AI Research Paper Assistant
### Version 1.1

**A multi-agent AI system that automates academic research paper writing**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![CrewAI](https://img.shields.io/badge/CrewAI-1.14+-FF6B6B?style=for-the-badge&logo=robot&logoColor=white)](https://crewai.com)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-412991?style=for-the-badge&logo=openai&logoColor=white)](https://openai.com)
[![Anthropic](https://img.shields.io/badge/Anthropic-Claude-D97706?style=for-the-badge&logo=anthropic&logoColor=white)](https://anthropic.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![License](https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge)](LICENSE)

<br/>

> Built for **clinical and research teams** who need high-quality, publication-ready papers — automatically.

</div>

---

## 📋 Table of Contents

| # | Section |
|---|---------|
| 1 | [What This Application Does](#-what-this-application-does) |
| 2 | [System Architecture](#-system-architecture) |
| 3 | [Agent Descriptions](#-agent-descriptions) |
| 4 | [How It Works — Step by Step](#-how-it-works--step-by-step) |
| 5 | [Tools & APIs Used](#-tools--apis-used) |
| 6 | [Project Structure](#-project-structure) |
| 7 | [Setup & Installation](#-setup--installation) |
| 8 | [How to Use the UI](#-how-to-use-the-ui) |
| 9 | [Zero Hallucination Reference System](#-zero-hallucination-reference-system) |
| 10 | [Paper Health Dashboard](#-paper-health-dashboard) |
| 11 | [Version 1.1 Features & Limitations](#-version-11-features--limitations) |

---

## ✨ What This Application Does

The AI Research Paper Assistant helps clinical and research teams draft high-quality academic papers by:

- 🔍 **Automatically discovering** relevant academic literature on any topic
- ✅ **Finding and validating** real references using CrossRef API *(zero hallucination)*
- 📄 **Accepting your own content** — upload Word documents with your notes/findings
- 📊 **Accepting your own data** — upload Excel/CSV files for auto-analysis and chart generation
- 🎨 **Mimicking the style** of a reference paper you upload
- ✍️ **Writing complete papers** tailored to your target audience (journal, policy brief, etc.)
- 🧬 **Humanising output** via a two-pass AI detection reduction pipeline
- 🔬 **Checking paper health** — AI detection score, plagiarism, and reference validation
- 📦 **Exporting** to Word (.docx), PDF, and Markdown

---

## 🏗️ System Architecture

```
User Input (UI)
    │
    ├── 📝 Research Topic
    ├── 📎 Reference Paper (style guide)
    ├── 📄 Word Document (your content)
    ├── 📊 Excel/CSV (your data)
    ├── 🎯 Target Audience
    ├── 📑 Paper Sections
    └── ⚙️  Autonomy Level
         │
         ▼
┌─────────────────────────────────────────────┐
│        🔒 REFERENCE VAULT (Pre-step)         │
│  CrossRef validates ALL references FIRST     │
│  Junk titles & unknown authors filtered out  │
│  Only verified refs enter the writing pool   │
└─────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│     Sequential CrewAI Pipeline               │
│     Supports OpenAI + Anthropic (Claude)     │
└─────────────────────────────────────────────┘
         │
    ┌────┴──────────────────────────┐
    ▼                               ▼
📚 Literature Agent          📎 Reference Agent
(DuckDuckGo search)          (Find citations)
    │                               │
    └────────────┬──────────────────┘
                 │
                 ▼
        ✅ Validator Agent
        (CrossRef verification)
                 │
                 ▼
        🔬 Synthesis Agent
        (Connect findings into narrative)
                 │
                 ▼
        ✍️  Writer Agent
        (Draft paper — verified refs only)
                 │
                 ▼
        🧬 Humanisation Agent — Pass 1
        (Style rewrite: transitions, voice, structure)
                 │
                 ▼
        💥 Humanisation Agent — Pass 2
        (Burstiness boost: sentence length variance)
                 │
                 ▼
        📊 Paper Health Dashboard
        (AI Detection · Plagiarism · Reference count)
                 │
                 ▼
        📦 Final Output
        (Word + PDF + Markdown + References)
```

---

## 🤖 Agent Descriptions

### 📚 Literature Discovery Agent
**File:** `agents/literature_agent.py`

Searches for relevant academic papers on the research topic using DuckDuckGo, targeting PubMed and arXiv. Returns a structured literature map with key themes, influential authors, and research gaps.

---

### 📎 Reference Finder Agent
**File:** `agents/reference_agent.py`

Finds specific citations for the topic. Focuses on real, verifiable papers and never invents references.

---

### ✅ Reference Validator Agent
**File:** `agents/validator_agent.py`

Validates every reference using CrossRef API. Returns `VALIDATED`, `NOT FOUND`, or `ERROR` for each. Only `VALIDATED` references are passed to the writer.

---

### 🔬 Research Synthesis Agent
**File:** `agents/synthesis_agent.py`

Synthesizes findings from literature into a coherent narrative, identifies connections between papers, and creates section-by-section outlines.

---

### ✍️ Paper Writer Agent
**File:** `agents/writer_agent.py`

Writes the complete research paper. Receives synthesis, verified references, user content, and style guide. **ONLY cites from the verified reference pool.**

---

### 🧬 Humanisation Agent — Pass 1
**File:** `agents/humanisation_agent.py` · `tasks/humanisation_task.py`

Rewrites the paper to reduce AI detection scores. Targets:
- Banned AI transitions (`Furthermore`, `Moreover`, `Additionally`)
- Sentence structure uniformity
- Researcher voice and epistemic hedging
- Paragraph rhythm variation

Uses **Claude** (cross-model) when `ANTHROPIC_API_KEY` is set, regardless of the global model — cross-model rewriting breaks AI detection patterns more effectively.

---

### 💥 Humanisation Agent — Pass 2 (Burstiness Boost)
**File:** `tasks/humanisation_task.py` → `create_burstiness_task()`

Second targeted pass focusing on the statistical signals AI detectors measure:
- **Burstiness**: forces very short sentences (< 10 words) and long sentences (35–50 words) in every paragraph
- **Perplexity**: replaces predictable word choices with precise, less common alternatives
- **Contractions and hedges**: adds authentic human uncertainty markers

---

## 🔄 How It Works — Step by Step

### Step 1 — 🖥️ User Configures the Paper
1. Enter a **research topic**
2. Upload a **reference paper** (.docx) — agents extract its style, tone, structure
3. Select **paper sections** (from reference, standard, or custom)
4. Select **target audience** (journal type, policy brief, etc.)
5. Set **paper length** and **autonomy level**

### Step 2 — 📤 User Uploads Content
1. Upload a **Word document** with your own research notes/findings
2. Upload **Excel/CSV** with data/statistics
3. System auto-analyzes data, generates charts, extracts insights

### Step 3 — 🔒 Reference Vault Builds
1. System searches DuckDuckGo for papers on the topic
2. **Every paper** is validated against CrossRef API
3. Junk titles (e.g. "PubMed", "Advanced Search") are filtered before hitting CrossRef
4. Papers with no real authors are rejected
5. Only papers with confirmed DOIs enter the **verified pool**

### Step 4 — ⚙️ Crew Executes (Agents 1–5)
1. **Literature Agent** maps the research landscape
2. **Reference Agent** finds additional citations
3. **Validator Agent** double-checks all references
4. **Synthesis Agent** connects findings into a narrative
5. **Writer Agent** drafts the complete paper using **ONLY** verified references

### Step 5 — 🧬 Humanisation (Agents 6–7)
1. Writer's hallucinated references section is stripped
2. CrossRef-validated references are appended
3. **Pass 1**: style rewrite — transitions, voice, paragraph rhythm
4. **Pass 2**: burstiness boost — sentence length variance and vocabulary unpredictability
5. Verified references re-anchored after both passes

### Step 6 — 📊 Paper Health Dashboard
1. **AI Detection** scored via Winston AI
2. **Plagiarism** checked via Winston AI
3. **References** counted and validated count shown
4. Paper exported to Word, PDF, and Markdown

---

### 🤖 Agent Usage Per Step

| Step | Description | Agent(s) Used |
|------|-------------|---------------|
| Step 1 | User configures the paper | *(User input — no agent)* |
| Step 2 | User uploads content & data | *(User input — no agent)* |
| Step 3 | Reference Vault builds verified pool | *(Pre-agent tool — no LLM)* |
| Step 4a | Literature landscape mapping | 📚 Literature Discovery Agent |
| Step 4b | Citation & reference finding | 📎 Reference Finder Agent |
| Step 4c | Reference verification via CrossRef | ✅ Reference Validator Agent |
| Step 4d | Synthesis of findings into narrative | 🔬 Research Synthesis Agent |
| Step 4e | Full paper drafting | ✍️ Paper Writer Agent |
| Step 5a | Style humanisation | 🧬 Humanisation Agent (Pass 1) |
| Step 5b | Burstiness & perplexity boost | 💥 Humanisation Agent (Pass 2) |
| Step 6 | Quality & integrity checks | *(Winston AI API — no LLM)* |

---

## 🛠️ Tools & APIs Used

| Tool | File | Purpose | Cost |
|------|------|---------|------|
| 🦆 DuckDuckGo Search | `tools/duckduckgo_tool.py` | Search academic papers | Free |
| 🔗 CrossRef API | `tools/crossref_tool.py` | Validate references | Free |
| 🔒 Reference Vault | `tools/reference_vault.py` | Pre-validate all refs | Free |
| 📄 Word Parser | `tools/word_parser.py` | Extract content from .docx | Free |
| 📊 Excel Parser | `tools/excel_parser.py` | Analyze data, generate charts | Free |
| 📦 Exporter | `tools/exporter.py` | Export to Word/PDF | Free |
| 🧠 Winston AI | `tools/winston_ai_tool.py` | AI detection + plagiarism | Paid *(optional)* |
| 🤖 OpenAI GPT-4o | via CrewAI | LLM for all agents | Paid *(your key)* |
| 🟠 Anthropic Claude | via CrewAI | Humanisation (cross-model) | Paid *(optional)* |
| 🤖 CrewAI | Framework | Multi-agent orchestration | Free |
| 🎨 Streamlit | UI | Web interface | Free |

---

## 📁 Project Structure

```
research-agent/
├── 🔑 .env                          # API keys (never commit this)
├── 🚫 .gitignore                    # Git ignore rules
├── 📦 requirements.txt              # Python dependencies
│
├── 🤖 agents/                       # Agent definitions
│   ├── crew_runner.py               # Main orchestrator (7-agent pipeline)
│   ├── literature_agent.py          # Literature discovery
│   ├── reference_agent.py           # Reference finder
│   ├── validator_agent.py           # Reference validator
│   ├── synthesis_agent.py           # Research synthesizer
│   ├── writer_agent.py              # Paper writer
│   ├── humanisation_agent.py        # AI detection reducer
│   ├── data_analyst_agent.py        # Excel/CSV analyst
│   └── model_config.py              # Model configuration
│
├── 📋 tasks/                        # Task definitions
│   ├── literature_task.py           # Literature discovery task
│   ├── reference_tasks.py           # Reference tasks
│   ├── writing_tasks.py             # Synthesis + writing tasks
│   ├── humanisation_task.py         # Pass 1 + Pass 2 humanisation tasks
│   └── data_analysis_task.py        # Data analysis task
│
├── 🛠️ tools/                        # Tool implementations
│   ├── crossref_tool.py             # CrossRef API
│   ├── duckduckgo_tool.py           # DuckDuckGo search
│   ├── excel_parser.py              # Excel/CSV analysis
│   ├── exporter.py                  # Word/PDF export
│   ├── reference_vault.py           # Zero-hallucination vault + junk filter
│   ├── winston_ai_tool.py           # AI detection + plagiarism check
│   └── word_parser.py               # Word document parser
│
├── 🎨 ui/
│   ├── app.py                       # Streamlit UI
│   └── persistence.py               # Session save/load
│
└── 🔧 utils/
    └── logger.py                    # Structured logging
```

---

## ⚙️ Setup & Installation

### Prerequisites

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python) ![OpenAI](https://img.shields.io/badge/OpenAI-API_Key-green?logo=openai) ![Git](https://img.shields.io/badge/Git-Required-orange?logo=git)

> **Important:** Requires `crewai>=1.14.0`. Earlier versions have a pydantic compatibility bug that prevents the app from starting.

### Installation

```bash
# Clone the repo
git clone https://github.com/munishvirang7/research-agent_latest.git
cd research-agent_latest

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env and add your API keys
```

### Environment Variables

```env
# Required
OPENAI_API_KEY=your-openai-key-here

# Optional — enables Claude for humanisation (recommended for lower AI scores)
ANTHROPIC_API_KEY=your-anthropic-key-here

# Optional — enables AI detection + plagiarism dashboard
WINSTON_API_KEY=your-winston-key-here

# Optional — more academic references
SEMANTIC_SCHOLAR_API_KEY=your-semantic-scholar-key-here

CREWAI_TRACING_ENABLED=false
```

### Run the App

```bash
streamlit run ui/app.py
```

---

## 🖥️ How to Use the UI

### Tab 1 — 📝 Paper Setup
1. **Research Topic** — Enter what you want to write about
2. **Reference Paper** — Upload a .docx paper to match its style
3. **Paper Sections** — Choose from reference structure, standard sections, or define your own
4. **Target Audience** — Select journal type or custom audience
5. **Paper Length** — Short to Comprehensive

### Tab 2 — 📊 Data & Analysis
1. **Word Document** — Upload your research notes or draft content
2. **Excel/CSV** — Upload data for auto-analysis and chart generation

### Tab 3 — 🚀 Run Agents
1. Verify all settings are configured *(Topic ✅, Sections ✅, Style ✅)*
2. Set **Autonomy Level** in sidebar *(1=Suggest → 4=Fully Auto)*
3. Click **▶ Start Research Agents**
4. Wait 5–8 minutes — the Output tab opens automatically on completion

### Tab 4 — 📦 Output
1. View rendered paper with clickable DOI reference links
2. Check **Paper Health Dashboard** (AI Detection · Plagiarism · References)
3. Download as **Word (.docx)**, **PDF**, or **References**

---

## 🔒 Zero Hallucination Reference System

### The Problem
LLMs frequently hallucinate references — inventing paper titles, authors, and DOIs that look real but don't exist. This is **unacceptable** for academic work.

### Our Solution

```
❌ TRADITIONAL APPROACH (broken):
Write paper → Add citations → Validate → Hallucinations slip through

✅ OUR APPROACH (zero hallucination):
Search → Filter junk → Validate ALL → Build verified pool → Writer ONLY uses verified pool
```

### How It Works

| Step | Action |
|------|--------|
| 1️⃣ | Reference Vault searches DuckDuckGo **before** agents start |
| 2️⃣ | Junk titles ("PubMed", "Advanced Search", < 4 words) are **discarded immediately** |
| 3️⃣ | Every remaining paper is validated against **CrossRef API** |
| 4️⃣ | CrossRef results with no real authors are **rejected** |
| 5️⃣ | Only papers with confirmed DOIs enter the **verified pool** |
| 6️⃣ | Writer is instructed: *"You MUST ONLY cite from this list"* |
| 7️⃣ | Writer's references section is **stripped** after writing |
| 8️⃣ | CrossRef-validated references (with clickable DOI links) are **re-anchored** to final paper |

> ✅ **Result:** Every reference in the final paper has a confirmed DOI from CrossRef. No Unknown Authors. No web page titles.

---

## 📊 Paper Health Dashboard

After every run the Output tab shows a three-panel dashboard:

| Panel | Provider | What it means |
|-------|----------|---------------|
| 🤖 **AI Detection** | Winston AI | % likelihood the paper is AI-generated. Two-pass humanisation targets reduction. Score < 50% requires human editing. |
| 📄 **Plagiarism** | Winston AI | % similarity to existing published content. AI-generated text typically scores 0% (correct — content is newly generated). |
| 📚 **References** | CrossRef | Count of CrossRef-validated references appended to the paper. |

---

## 📊 Version 1.1 Features & Limitations

### ✅ Version 1.1 Features

| Feature | Status |
|---------|--------|
| Multi-agent paper writing (7 agents) | ✅ |
| Zero hallucination reference system | ✅ |
| Junk reference filter (pre-CrossRef) | ✅ |
| Clickable DOI hyperlinks in paper | ✅ |
| Two-pass humanisation pipeline | ✅ |
| Cross-model humanisation (GPT-4o → Claude) | ✅ |
| Paper Health Dashboard (AI · Plagiarism · Refs) | ✅ |
| Reference paper style mimicking | ✅ |
| Word document content injection | ✅ |
| Excel/CSV data analysis + charts | ✅ |
| Target audience selection (6 types) | ✅ |
| Autonomy levels (1–4) | ✅ |
| Export to Word, PDF, Markdown | ✅ |
| Session persistence (auto-save/restore) | ✅ |
| Auto-navigate to Output tab on completion | ✅ |
| OpenAI + Anthropic model support | ✅ |

### ⚠️ Known Limitations

- ⏱️ Processing time: 5–10 minutes per paper
- 📚 Reference pool size limited by DuckDuckGo rate limits
- 🔴 AI detection score rarely drops below 60% without human editing
- 📄 PDF export is basic formatting
- 🔐 No user authentication
- 👤 Single user only (no multi-tenant)

### 🚀 Planned for Version 2

- ⚡ Parallel agent execution (faster)
- 📡 Real-time streaming output
- 🎨 Better PDF formatting
- 🎓 Semantic Scholar integration (more references)
- 👥 Multi-user support
- 📰 Direct journal submission formatting (IEEE, APA, Vancouver)

---

<div align="center">

**Built with ❤️ by [munishvirang7](https://github.com/munishvirang7)**

[![GitHub](https://img.shields.io/badge/GitHub-munishvirang7-181717?style=for-the-badge&logo=github)](https://github.com/munishvirang7)

</div>
