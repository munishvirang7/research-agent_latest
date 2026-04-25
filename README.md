#  AI Research Paper Assistant — Version 1

A multi-agent AI system that automates academic research paper writing using CrewAI, OpenAI, and a suite of free tools. Built for clinical and research teams who need high-quality, publication-ready papers.

---

##  Table of Contents
1. [What This Application Does](#what-it-does)
2. [System Architecture](#architecture)
3. [Agent Descriptions](#agents)
4. [How It Works — Step by Step](#how-it-works)
5. [Tools & APIs Used](#tools)
6. [Project Structure](#structure)
7. [Setup & Installation](#setup)
8. [How to Use the UI](#ui-guide)
9. [Zero Hallucination Reference System](#zero-hallucination)
10. [Version 1 Features & Limitations](#v1-features)

---

## 1. What This Application Does {#what-it-does}

The AI Research Paper Assistant helps clinical and research teams draft high-quality academic papers by:

- **Automatically discovering** relevant academic literature on any topic
- **Finding and validating** real references using CrossRef API (zero hallucination)
- **Accepting your own content** — upload Word documents with your notes/findings
- **Accepting your own data** — upload Excel/CSV files for auto-analysis and chart generation
- **Mimicking the style** of a reference paper you upload
- **Writing complete papers** tailored to your target audience (journal, policy brief, etc.)
- **Exporting** to Word (.docx), PDF, and Markdown

---

## 2. System Architecture {#architecture}

```
User Input (UI)
    │
    ├── Research Topic
    ├── Reference Paper (style guide)
    ├── Word Document (your content)
    ├── Excel/CSV (your data)
    ├── Target Audience
    ├── Paper Sections
    └── Autonomy Level
         │
         ▼
┌─────────────────────────────────────────────┐
│           REFERENCE VAULT (Pre-step)         │
│  CrossRef validates ALL references FIRST     │
│  Only verified refs enter the writing pool   │
└─────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│              CREW MANAGER (GPT-4o)           │
│  Orchestrates all agents hierarchically      │
└─────────────────────────────────────────────┘
         │
    ┌────┴────────────────────┐
    │                         │
    ▼                         ▼
Literature Agent         Reference Agent
(DuckDuckGo search)      (Find citations)
    │                         │
    └────────┬────────────────┘
             │
             ▼
    Validator Agent
    (CrossRef verification)
             │
             ▼
    Synthesis Agent
    (Connect findings into narrative)
             │
             ▼
    Writer Agent
    (Draft complete paper — verified refs only)
             │
             ▼
    Final Output
    (Word + PDF + Markdown + References)
```

---

## 3. Agent Descriptions {#agents}

###  Literature Discovery Agent
**File:** `agents/literature_agent.py`

**Role:** Searches for relevant academic papers on the research topic.

**How it works:**
- Uses DuckDuckGo to search academic sources (PubMed, arXiv, etc.)
- Falls back gracefully if search fails
- Returns a structured literature map with key themes, influential authors, and research gaps

**Tools used:** `academic_search_tool`

---

### Reference Finder Agent
**File:** `agents/reference_agent.py`

**Role:** Finds specific citations and references for the topic.

**How it works:**
- Searches for papers that can be cited in the final paper
- Focuses on finding real, verifiable papers
- Never invents references

**Tools used:** `academic_search_tool`

---

###  Reference Validator Agent
**File:** `agents/validator_agent.py`

**Role:** Validates every reference using CrossRef API.

**How it works:**
- Takes each reference title and queries CrossRef
- Returns VALIDATED, NOT FOUND, or ERROR for each
- Only VALIDATED references are passed to the writer

**Tools used:** `reference_validator_tool`

---

### 🔬 Research Synthesis Agent
**File:** `agents/synthesis_agent.py`

**Role:** Synthesizes findings from literature into a coherent narrative.

**How it works:**
- Reads the literature map and validated references
- Identifies connections between papers
- Creates section-by-section outlines
- Highlights research gaps to address

---

###  Paper Writer Agent
**File:** `agents/writer_agent.py`

**Role:** Writes the complete research paper.

**How it works:**
- Receives the synthesis, verified references, user content, and style guide
- Writes each section in full prose
- ONLY cites from the verified reference pool
- Matches the style and tone of the reference paper
- Writes exclusively in English

---

## 4. How It Works — Step by Step {#how-it-works}

### Step 1 — User Configures the Paper (UI)
1. User enters a **research topic**
2. User uploads a **reference paper** (.docx) — agents extract its style, tone, structure
3. User selects **paper sections** (from reference, standard, or custom)
4. User selects **target audience** (journal type, policy brief, etc.)
5. User sets **paper length** and **autonomy level**

### Step 2 — User Uploads Content (UI)
1. User uploads a **Word document** with their own research notes/findings
2. User uploads **Excel/CSV** with data/statistics
3. System auto-analyzes data, generates charts, extracts insights

### Step 3 — Reference Vault Builds (Pre-crew)
1. System searches DuckDuckGo for papers on the topic
2. **Every single paper** is validated against CrossRef API
3. Only papers with confirmed DOIs enter the **verified pool**
4. Rejected papers are discarded and never shown to the writer
5. This happens BEFORE agents start — zero hallucination guaranteed

### Step 4 — Crew Executes
1. **Literature Agent** maps the research landscape
2. **Reference Agent** finds additional citations
3. **Validator Agent** double-checks all references
4. **Synthesis Agent** connects findings into a narrative
5. **Writer Agent** drafts the complete paper using ONLY verified references

### Step 5 — Output Generated
1. Writer's hallucinated references section is stripped
2. CrossRef-validated references are appended
3. Paper exported to Word, PDF, and Markdown
4. References available as separate download

---

## 5. Tools & APIs Used {#tools}

| Tool | File | Purpose | Cost |
|------|------|---------|------|
| DuckDuckGo Search | `tools/duckduckgo_tool.py` | Search academic papers | Free |
| CrossRef API | `tools/crossref_tool.py` | Validate references | Free |
| Reference Vault | `tools/reference_vault.py` | Pre-validate all refs | Free |
| Word Parser | `tools/word_parser.py` | Extract content from .docx | Free |
| Excel Parser | `tools/excel_parser.py` | Analyze data, generate charts | Free |
| Exporter | `tools/exporter.py` | Export to Word/PDF | Free |
| Semantic Scholar | `tools/semantic_scholar.py` | Backup paper search | Free (key needed) |
| OpenAI GPT-4o | via CrewAI | LLM for all agents | Paid (your key) |
| CrewAI | Framework | Multi-agent orchestration | Free |
| Streamlit | UI | Web interface | Free |

---

## 6. Project Structure {#structure}

```
research-agent/
├── .env                          # API keys (never commit this)
├── .gitignore                    # Git ignore rules
├── requirements.txt              # Python dependencies
├── main.py                       # CLI entry point
├── validate.py                   # Validation/testing script
│
├── agents/                       # Agent definitions
│   ├── crew_runner.py            # Main orchestrator
│   ├── literature_agent.py       # Literature discovery
│   ├── reference_agent.py        # Reference finder
│   ├── validator_agent.py        # Reference validator
│   ├── synthesis_agent.py        # Research synthesizer
│   └── writer_agent.py           # Paper writer
│
├── tasks/                        # Task definitions
│   ├── literature_task.py        # Literature discovery task
│   ├── reference_tasks.py        # Reference tasks
│   └── writing_tasks.py          # Synthesis + writing tasks
│
├── tools/                        # Tool implementations
│   ├── __init__.py               # CrewAI tool wrappers
│   ├── crossref_tool.py          # CrossRef API
│   ├── duckduckgo_tool.py        # DuckDuckGo search
│   ├── excel_parser.py           # Excel/CSV analysis
│   ├── exporter.py               # Word/PDF export
│   ├── reference_vault.py        # Zero-hallucination vault
│   ├── semantic_scholar.py       # Semantic Scholar API
│   └── word_parser.py            # Word document parser
│
├── ui/
│   └── app.py                    # Streamlit UI
│
├── data/
│   └── uploads/                  # User uploaded files (gitignored)
│
└── outputs/                      # Generated papers (gitignored)
    └── charts/                   # Auto-generated charts
```

---

## 7. Setup & Installation {#setup}

### Prerequisites
- Python 3.10+
- OpenAI API key
- Git

### Installation

```bash
# Clone the repo
git clone https://github.com/Medtronic-LABS/research-agent.git
cd research-agent

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### Environment Variables

Create a `.env` file:
```
OPENAI_API_KEY=your-openai-key-here
OPENAI_MODEL=gpt-4o
CREWAI_TRACING_ENABLED=false
```

### Run the App

```bash
streamlit run ui/app.py
```

---

## 8. How to Use the UI {#ui-guide}

### Tab 1 — Paper Setup
1. **Research Topic** — Enter what you want to write about
2. **Reference Paper** — Upload a .docx paper to match its style
3. **Paper Sections** — Choose from reference structure, standard sections, or define your own
4. **Target Audience** — Select journal type or custom audience
5. **Paper Length** — Short to Comprehensive

### Tab 2 — Data & Analysis
1. **Word Document** — Upload your research notes or draft content
2. **Excel/CSV** — Upload data for auto-analysis and chart generation

### Tab 3 — Run Agents
1. Verify all settings are configured (Topic ✅, Sections ✅, Style ✅)
2. Set **Autonomy Level** in sidebar (1=Suggest to 4=Fully Auto)
3. Click **🚀 Start Research Agents**
4. Watch live agent activity feed
5. Wait 3-5 minutes for completion

### Tab 4 — Output
1. View rendered paper
2. Download as **Word (.docx)**
3. Download as **PDF**
4. Download **References** (CrossRef validated only)

---

## 9. Zero Hallucination Reference System {#zero-hallucination}

### The Problem
LLMs frequently hallucinate references — inventing paper titles, authors, and DOIs that look real but don't exist. This is unacceptable for academic work.

### Our Solution

```
TRADITIONAL APPROACH (broken):
Write paper → Add citations → Validate → Hallucinations slip through

OUR APPROACH (zero hallucination):
Search → Validate ALL → Build verified pool → Writer ONLY uses verified pool
```

### How It Works
1. **Before agents start**, the Reference Vault searches for papers
2. **Every paper** is validated against CrossRef API
3. Papers that can't be verified are **rejected and discarded**
4. Only papers with confirmed real DOIs enter the **verified pool**
5. The writer agent is instructed: **"You MUST ONLY cite from this list"**
6. After writing, the writer's references section is **stripped**
7. Only the CrossRef-validated references are **appended** to the final paper

### Result
Every reference in the final paper has a confirmed DOI from CrossRef. Zero hallucinations.

---

## 10. Version 1 Features & Limitations {#v1-features}

###  Version 1 Features
- Multi-agent paper writing (5 specialized agents)
- Zero hallucination reference system via CrossRef
- Reference paper style mimicking
- Word document content injection
- Excel/CSV data analysis and chart generation
- Target audience selection (6 types)
- Paper section flexibility (reference/standard/custom)
- Autonomy levels (1-4)
- Export to Word, PDF, Markdown
- Live agent activity feed
- DuckDuckGo search (free, no key)
- Streamlit web UI

###  Known Limitations
- Processing time: 5-10 minutes per paper
- Reference pool size: limited by DuckDuckGo rate limits
- No real-time streaming of agent output
- PDF export is basic formatting
- No user authentication
- Single user only (no multi-tenant)

###  Planned for Version 2
- Parallel agent execution (faster)
- Real-time streaming output
- Better PDF formatting
- Semantic Scholar integration (more references)
- Reference hallucination score display
- Multi-user support
- Save/load paper sessions
- Direct journal submission formatting (IEEE, APA, Vancouver)
