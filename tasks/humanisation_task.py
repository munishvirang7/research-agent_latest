from crewai import Task
from agents.humanisation_agent import humanisation_agent

MAX_WORDS = 5000


def create_burstiness_task(paper_content: str) -> Task:
    """
    Second-pass task focused purely on the statistical features AI detectors
    measure: sentence length variance (burstiness) and lexical unpredictability
    (perplexity). Runs after the main humanisation pass.
    """
    return Task(
        description=f"""
You are doing a final pass on an academic paper to make it undetectable by
AI content detectors. The paper has already been edited for style. Your job
is purely STATISTICAL — change the measurable patterns that detectors flag,
not the meaning.

AI detectors flag two things above all else:
1. LOW BURSTINESS — all sentences roughly the same length (15-25 words)
2. LOW PERPLEXITY — predictable, safe word choices throughout

YOUR TASK — go paragraph by paragraph and apply ALL of the following:

BURSTINESS (most important):
- At least 2 sentences per paragraph must be SHORT: under 10 words. Cut them
  hard. One idea. Done.
- At least 1 sentence per paragraph must be LONG: 35-50 words, using a dash—
  or parenthetical (like this) to extend it naturally.
- Vary where the short sentences appear: sometimes first, sometimes last,
  sometimes mid-paragraph.

PERPLEXITY (word-level unpredictability):
- Replace at least 3 "safe" words per paragraph with more specific or unusual
  but correct alternatives. Examples: "important"→"consequential" or "pressing",
  "shows"→"reveals" or "lays bare", "used"→"deployed" or "applied selectively",
  "large"→"substantial" or "outsized".
- Add one concrete detail or qualifier per 3 paragraphs where none existed:
  a number, a country name, a time period, a specific programme name.

CONTRACTIONS AND HEDGES (human voice):
- Where grammatically appropriate for the venue, use contractions:
  "it is"→"it's", "we have"→"we've", "there is"→"there's"
- Add at least one genuinely hedged claim per section: "the data here are
  suggestive rather than conclusive", "this may reflect X rather than Y",
  "we cannot rule out that"

HARD CONSTRAINTS:
- Do NOT change any numbers, statistics, or named entities
- Do NOT alter citations or references
- Do NOT change section headings
- Do NOT remove any paragraph

Return ONLY the paper. Start with the title. No commentary.

PAPER:
{paper_content}
        """,
        expected_output=(
            "The complete paper with dramatically varied sentence lengths "
            "(mix of under-10-word and over-35-word sentences in every paragraph), "
            "unpredictable vocabulary, and natural hedging. All facts and structure preserved."
        ),
        agent=humanisation_agent
    )


def create_humanisation_task(paper_content: str, audience: str = "Academic Journal") -> Task:
    words = paper_content.split()
    if len(words) > MAX_WORDS:
        content_to_refine = " ".join(words[:MAX_WORDS])
    else:
        content_to_refine = paper_content

    return Task(
        description=f"""
You are rewriting an academic paper to pass AI detection tools while remaining
publication-ready for a {audience}. The paper currently reads as AI-generated.
Your job is aggressive linguistic transformation, not light editing.

═══ HARD CONSTRAINTS (never violate) ═══
- Do NOT change any facts, numbers, statistics, or data
- Do NOT add, remove, or alter citations or references
- Do NOT rename or reorder section headings
- Do NOT shorten the paper — every paragraph must survive in full
- Do NOT add new claims or analysis

═══ TRANSFORMATION RULES (apply throughout) ═══

SENTENCE STRUCTURE — break the AI uniformity:
- Mix very short sentences (4–8 words) with long complex ones (30–40 words)
- Start some sentences with "But", "And", "Yet", "So" where natural
- Use em dashes for asides — the way real authors think aloud — mid-sentence
- Add parenthetical remarks (especially to qualify bold claims)
- Occasionally break a thought across two sentences where one AI sentence would do

VOCABULARY — strip AI fingerprints:
- Replace: utilize→use, implement→apply, facilitate→support, leverage→draw on,
  demonstrate→show, indicate→suggest, significant→notable or substantial,
  it is worth noting→(delete or rephrase), in conclusion→(rephrase naturally)
- Avoid consecutive sentences starting with "The", "This", "These"
- Vary how you refer to the study/paper: "this analysis", "our approach",
  "the proposed model", "the framework described here"

RESEARCHER VOICE — add human perspective:
- Insert measured uncertainty: "the evidence here is mixed", "this remains contested",
  "our reading of the data suggests", "one limitation worth naming"
- Reference the reasoning process occasionally: "this distinction matters because",
  "the implication is straightforward", "put differently"
- Use field-specific shorthand naturally (ANC, UHC, RBF — no need to re-expand
  on every mention after first use)

PARAGRAPH RHYTHM — destroy AI uniformity:
- Vary paragraph length: some 2–3 sentences, some 6–7
- Occasionally end a paragraph with a single punchy sentence
- Do not open every paragraph with a topic sentence — sometimes lead with evidence
  or context before the main point

TRANSITIONS — replace AI boilerplate:
BANNED: Furthermore, Moreover, Additionally, It is important to note,
        It is worth noting, In conclusion, In summary, Notably, Importantly
USE INSTEAD: "This matters because", "The pattern holds", "What follows from this",
             "The practical consequence", "Taken together", "Against this backdrop",
             "The challenge, then, is", "This is not a minor point"

═══ SELF-CHECK before returning ═══
Scan your output for:
□ Any paragraph where all sentences are similar length → fix it
□ Any three consecutive sentences starting with "The/This/These" → break them up
□ Any banned transition word still present → replace it
□ Any sentence over 45 words with no punctuation break → split or add em dash

Return ONLY the complete rewritten paper. No preamble, no commentary, no "Here is
the revised paper:" — just the paper itself, starting with the title.

PAPER TO REWRITE:
{content_to_refine}
        """,
        expected_output=(
            "The complete rewritten paper with varied sentence lengths, natural researcher "
            "voice, stripped AI transition words, and authentic academic prose rhythm. "
            "All facts, citations, structure, and section headings preserved exactly. "
            "No content removed or shortened. Paper begins directly with the title."
        ),
        agent=humanisation_agent
    )
