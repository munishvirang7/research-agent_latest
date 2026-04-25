<div align="center">

# 🧠 AI Research Paper Assistant
### Version 1.0

**A multi-agent AI system that automates academic research paper writing**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![CrewAI](https://img.shields.io/badge/CrewAI-Multi--Agent-FF6B6B?style=for-the-badge&logo=robot&logoColor=white)](https://crewai.com)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-412991?style=for-the-badge&logo=openai&logoColor=white)](https://openai.com)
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
| 10 | [Version 1 Features & Limitations](#-version-1-features--limitations) |

---

## ✨ What This Application Does

The AI Research Paper Assistant helps clinical and research teams draft high-quality academic papers by:

- 🔍 **Automatically discovering** relevant academic literature on any topic
- ✅ **Finding and validating** real references using CrossRef API *(zero hallucination)*
- 📄 **Accepting your own content** — upload Word documents with your notes/findings
- 📊 **Accepting your own data** — upload Excel/CSV files for auto-analysis and chart generation
- 🎨 **Mimicking the style** of a reference paper you upload
- ✍️ **Writing complete papers** tailored to your target audience (journal, policy brief, etc.)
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
│  Only verified refs enter the writing pool   │
└─────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│          🧠 CREW MANAGER (GPT-4o)            │
│     Orchestrates all agents hierarchically   │
└─────────────────────────────────────────────┘
         │
    ┌────┴────────────────────┐
    │                         │
    ▼                         ▼
📚 Literature Agent      📎 Reference Agent
(DuckDuckGo search)      (Find citations)
    │                         │
    └────────┬────────────────┘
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
    (Draft complete paper — verified refs only)
             │
             ▼
    📦 Final Output
    (Word + PDF + Markdown + References)
```

---

## 🤖 Agent Descriptions

### 📚 Literature Discovery Agent
**File:** `agents/literature_agent.py`

**Role:** Searches for relevant academic papers on the research topic.

- Uses DuckDuckGo to search academic sources (PubMed, arXiv, etc.)
- Falls back gracefully if search fails
- Returns a structured literature map with key themes, influential authors, and research gaps

**Tools:** `academic_search_tool`

---

### 📎 Reference Finder Agent
**File:** `agents/reference_agent.py`

**Role:** Finds specific citations and references for the topic.

- Searches for papers that can be cited in the final paper
- Focuses on finding real, verifiable papers
- Never invents references

**Tools:** `academic_search_tool`

---

### ✅ Reference Validator Agent
**File:** `agents/validator_agent.py`

**Role:** Validates every reference using CrossRef API.

- Takes each reference title and queries CrossRef
- Returns `VALIDATED`, `NOT FOUND`, or `ERROR` for each
- Only `VALIDATED` references are passed to the writer

**Tools:** `reference_validator_tool`

---

### 🔬 Research Synthesis Agent
**File:** `agents/synthesis_agent.py`

**Role:** Synthesizes findings from literature into a coherent narrative.

- Reads the literature map and validated references
- Identifies connections between papers
- Creates section-by-section outlines
- Highlights research gaps to address

---

### ✍️ Paper Writer Agent
**File:** `agents/writer_agent.py`

**Role:** Writes the complete research paper.

- Receives the synthesis, verified references, user content, and style guide
- Writes each section in full prose
- **ONLY cites from the verified reference pool**
- Matches the style and tone of the reference paper
- Writes exclusively in English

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
2. **Every single paper** is validated against CrossRef API
3. Only papers with confirmed DOIs enter the **verified pool**
4. Rejected papers are discarded and never shown to the writer
5. This happens **BEFORE agents start** — zero hallucination guaranteed

### Step 4 — ⚙️ Crew Executes
1. **Literature Agent** maps the research landscape
2. **Reference Agent** finds additional citations
3. **Validator Agent** double-checks all references
4. **Synthesis Agent** connects findings into a narrative
5. **Writer Agent** drafts the complete paper using **ONLY** verified references

### Step 5 — 📦 Output Generated
1. Writer's hallucinated references section is stripped
2. CrossRef-validated references are appended
3. Paper exported to Word, PDF, and Markdown
4. References available as separate download

---

### 🤖 Agent Usage Per Step

| Step | Description | Agent(s) Used |
|------|-------------|---------------|
| Step 1 | User configures the paper | *(User input — no agent)* |
| Step 2 | User uploads content & data | *(User input — no agent)* |
| Step 3 | Reference Vault builds verified pool | *(Pre-agent tool — no LLM agent)* |
| Step 4a | Literature landscape mapping | 📚 Literature Discovery Agent |
| Step 4b | Citation & reference finding | 📎 Reference Finder Agent |
| Step 4c | Reference verification via CrossRef | ✅ Reference Validator Agent |
| Step 4d | Synthesis of findings into narrative | 🔬 Research Synthesis Agent |
| Step 4e | Full paper drafting | ✍️ Paper Writer Agent |
| Step 5 | Output export (Word / PDF / Markdown) | *(System export — no agent)* |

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
| 🎓 Semantic Scholar | `tools/semantic_scholar.py` | Backup paper search | Free *(key needed)* |
| 🧠 OpenAI GPT-4o | via CrewAI | LLM for all agents | Paid *(your key)* |
| 🤖 CrewAI | Framework | Multi-agent orchestration | Free |
| 🎨 Streamlit | UI | Web interface | Free |

---

## 📁 Project Structure

```
research-agent/
├── 🔑 .env                          # API keys (never commit this)
├── 🚫 .gitignore                    # Git ignore rules
├── 📦 requirements.txt              # Python dependencies
├── 🚀 main.py                       # CLI entry point
├── ✅ validate.py                   # Validation/testing script
│
├── 🤖 agents/                       # Agent definitions
│   ├── crew_runner.py               # Main orchestrator
│   ├── literature_agent.py          # Literature discovery
│   ├── reference_agent.py           # Reference finder
│   ├── validator_agent.py           # Reference validator
│   ├── synthesis_agent.py           # Research synthesizer
│   └── writer_agent.py              # Paper writer
│
├── 📋 tasks/                        # Task definitions
│   ├── literature_task.py           # Literature discovery task
│   ├── reference_tasks.py           # Reference tasks
│   └── writing_tasks.py             # Synthesis + writing tasks
│
├── 🛠️ tools/                        # Tool implementations
│   ├── __init__.py                  # CrewAI tool wrappers
│   ├── crossref_tool.py             # CrossRef API
│   ├── duckduckgo_tool.py           # DuckDuckGo search
│   ├── excel_parser.py              # Excel/CSV analysis
│   ├── exporter.py                  # Word/PDF export
│   ├── reference_vault.py           # Zero-hallucination vault
│   ├── semantic_scholar.py          # Semantic Scholar API
│   └── word_parser.py               # Word document parser
│
├── 🎨 ui/
│   └── app.py                       # Streamlit UI
│
├── 📂 data/
│   └── uploads/                     # User uploaded files (gitignored)
│
└── 📤 outputs/                      # Generated papers (gitignored)
    └── charts/                      # Auto-generated charts
```

---

## ⚙️ Setup & Installation

### Prerequisites

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python) ![OpenAI](https://img.shields.io/badge/OpenAI-API_Key-green?logo=openai) ![Git](https://img.shields.io/badge/Git-Required-orange?logo=git)

### Installation

```bash
# Clone the repo
git clone https://github.com/munishvirang7/research-agent-.git
cd research-agent-

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### Environment Variables

```env
OPENAI_API_KEY=your-openai-key-here
OPENAI_MODEL=gpt-4o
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
3. Click **🚀 Start Research Agents**
4. Watch live agent activity feed
5. Wait 3–5 minutes for completion

### Tab 4 — 📦 Output
1. View rendered paper
2. Download as **Word (.docx)**
3. Download as **PDF**
4. Download **References** *(CrossRef validated only)*

---

## 🔒 Zero Hallucination Reference System

### The Problem
LLMs frequently hallucinate references — inventing paper titles, authors, and DOIs that look real but don't exist. This is **unacceptable** for academic work.

### Our Solution

```
❌ TRADITIONAL APPROACH (broken):
Write paper → Add citations → Validate → Hallucinations slip through

✅ OUR APPROACH (zero hallucination):
Search → Validate ALL → Build verified pool → Writer ONLY uses verified pool
```

### How It Works

| Step | Action |
|------|--------|
| 1️⃣ | Reference Vault searches for papers **before** agents start |
| 2️⃣ | **Every paper** is validated against CrossRef API |
| 3️⃣ | Unverified papers are **rejected and discarded** |
| 4️⃣ | Only papers with confirmed DOIs enter the **verified pool** |
| 5️⃣ | Writer is instructed: *"You MUST ONLY cite from this list"* |
| 6️⃣ | Writer's references section is **stripped** after writing |
| 7️⃣ | Only CrossRef-validated references are **appended** to final paper |

> ✅ **Result:** Every reference in the final paper has a confirmed DOI from CrossRef. Zero hallucinations.

---

## 📊 Version 1 Features & Limitations

### ✅ Version 1 Features

| Feature | Status |
|---------|--------|
| Multi-agent paper writing (5 agents) | ✅ |
| Zero hallucination reference system | ✅ |
| Reference paper style mimicking | ✅ |
| Word document content injection | ✅ |
| Excel/CSV data analysis + charts | ✅ |
| Target audience selection (6 types) | ✅ |
| Paper section flexibility | ✅ |
| Autonomy levels (1–4) | ✅ |
| Export to Word, PDF, Markdown | ✅ |
| Live agent activity feed | ✅ |
| DuckDuckGo search (free, no key) | ✅ |
| Streamlit web UI | ✅ |

### ⚠️ Known Limitations

- ⏱️ Processing time: 5–10 minutes per paper
- 📚 Reference pool size limited by DuckDuckGo rate limits
- 🔴 No real-time streaming of agent output
- 📄 PDF export is basic formatting
- 🔐 No user authentication
- 👤 Single user only (no multi-tenant)

### 🚀 Planned for Version 2

- ⚡ Parallel agent execution (faster)
- 📡 Real-time streaming output
- 🎨 Better PDF formatting
- 🎓 Semantic Scholar integration (more references)
- 📊 Reference hallucination score display
- 👥 Multi-user support
- 💾 Save/load paper sessions
- 📰 Direct journal submission formatting (IEEE, APA, Vancouver)

---

<div align="center">

**Built with ❤️ by [munishvirang7](https://github.com/munishvirang7)**

[![GitHub](https://img.shields.io/badge/GitHub-munishvirang7-181717?style=for-the-badge&logo=github)](https://github.com/munishvirang7)

</div>
