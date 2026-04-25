from crewai import Task
from agents.humanisation_agent import humanisation_agent

# Maximum words to send to humanisation agent in one pass
# Keeps the prompt manageable and prevents LLM hangs
MAX_WORDS = 5000


def create_humanisation_task(paper_content: str, audience: str = "Academic Journal") -> Task:
    # Trim if needed — crew_runner will reattach the tail
    words = paper_content.split()
    if len(words) > MAX_WORDS:
        content_to_refine = " ".join(words[:MAX_WORDS])
    else:
        content_to_refine = paper_content

    return Task(
        description=f"""
You are refining an academic research paper for publication in a {audience}.

Refinement rules:
- Do NOT change any facts, statistics, numbers, or data
- Do NOT add, remove, or alter any citations or references
- Do NOT change section headings or overall structure
- Do NOT shorten the paper — every paragraph must be preserved in full
- DO vary sentence length — mix short direct sentences with longer analytical ones
- DO replace overused AI transitions (Furthermore, Moreover, It is worth noting,
  Additionally, In conclusion) with natural academic phrasing
- DO add appropriate epistemic hedging where suitable (may suggest, appears to indicate,
  evidence points toward)
- DO use clinical and epidemiological terminology naturally and precisely
- DO ensure the abstract, introduction, and conclusion sound especially fluent

Return ONLY the complete refined paper. Do not add commentary, preamble, or summaries.

PAPER TO REFINE:
{content_to_refine}
        """,
        expected_output=(
            "The complete refined paper with improved natural language flow, "
            "varied sentence structure, and authentic clinical research voice. "
            "All facts, citations, structure, and section headings preserved exactly. "
            "No content removed or shortened."
        ),
        agent=humanisation_agent
    )