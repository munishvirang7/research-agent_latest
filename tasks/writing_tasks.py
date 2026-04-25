from crewai import Task
from agents.writer_agent import writer_agent
from agents.synthesis_agent import synthesis_agent


def create_synthesis_task(topic: str, sections: list) -> Task:
    return Task(
        description=f"""
        Synthesize research findings for the topic: "{topic}"

        Your job:
        1. Identify key themes across all papers found
        2. Build a coherent narrative connecting findings
        3. Create detailed outline for: {', '.join(sections)}
        4. Note where references should be cited
        5. Highlight research gaps
        """,
        expected_output="""
        A detailed synthesis with:
        - Key themes and findings
        - Section by section outline
        - Citation placement suggestions
        - Research gaps
        """,
        agent=synthesis_agent
    )


def create_writing_task(
    topic: str,
    sections: list,
    style_profile: str = "",
    audience_instructions: str = "",
    audience: str = "",
    paper_length: str = "Medium (5-8 pages)",
    has_data: bool = False
) -> Task:

    sections_str = '\n'.join([f"- {s}" for s in sections])
    num_sections = len(sections)

    length_guide = {
        "Short (2-4 pages)": {
            "per_section": "250-400 words per section",
            "total": f"Target total: {num_sections * 300}-{num_sections * 400} words",
            "detail": "Each section should be 2-3 solid paragraphs of 80-120 words each"
        },
        "Medium (5-8 pages)": {
            "per_section": "450-700 words per section",
            "total": f"Target total: {num_sections * 500}-{num_sections * 700} words",
            "detail": "Each section should be 3-5 paragraphs of 100-150 words each"
        },
        "Long (9-15 pages)": {
            "per_section": "750-1100 words per section",
            "total": f"Target total: {num_sections * 800}-{num_sections * 1100} words",
            "detail": "Each section should be 5-7 paragraphs of 120-170 words each"
        },
        "Comprehensive (15+ pages)": {
            "per_section": "1200-1800 words per section",
            "total": f"Target total: {num_sections * 1200}-{num_sections * 1800} words",
            "detail": "Each section should be 7-10 paragraphs of 150-200 words each"
        },
    }

    guide = length_guide.get(paper_length, length_guide["Medium (5-8 pages)"])

    description = f"""
    Please write a complete, high-quality research paper in English on: "{topic}"

    Target audience: {audience}
    Target length: {paper_length}

    Word count guidance:
    - {guide['per_section']}
    - {guide['total']}
    - {guide['detail']}
    - Please develop each section fully with evidence, analysis, and examples
    - Where a section feels thin, expand with additional supporting evidence,
      real-world examples, implications, or connections to other sections

    Please write all of the following sections in full:
    {sections_str}

    Writing guidelines:
    1. Write each section in flowing prose — avoid bullet points in the main body
    2. Use formal academic language appropriate for the target audience
    3. Cite references naturally within the text
    4. Each section should meet the word count guidance above
    5. Format the paper in clean Markdown
    6. Include a complete References section at the end
    7. Write all sections out in full without truncating
    """

    if has_data:
        description += """

Data integration note:
The Data Analyst agent has produced a Results section from the uploaded dataset.
Please incorporate those findings directly into the Results section of the paper,
citing specific statistics and comparisons from the data analysis.
"""

    if style_profile:
        description += f"""

Style and tone guide:
Please match the writing style, tone, and structure of the following reference:
{style_profile}
"""

    if audience_instructions:
        description += f"""

Audience writing notes:
{audience_instructions}
"""

    return Task(
        description=description,
        expected_output=f"""
        A complete research paper in Markdown format with:
        - All {num_sections} sections written in full prose
        - Approximately {guide['per_section']} for every section
        - {guide['total']}
        - Appropriate tone for: {audience}
        - Proper citations throughout
        - Results section incorporating uploaded data findings
        - Complete references section
        """,
        agent=writer_agent
    )