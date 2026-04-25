from crewai import Task
from agents.data_analyst_agent import data_analyst_agent


def create_data_analysis_task(topic: str, excel_content: str) -> Task:
    """
    Creates a task for the Data Analyst agent to interpret uploaded
    Excel/CSV data and produce a citable Results section.
    Only created when Excel data is available.
    """
    return Task(
        description=f"""
        You are analyzing clinical and patient outcomes data for a research paper on: "{topic}"

        The following dataset has been uploaded by the research team:

        {excel_content}

        Your job:
        1. Interpret the key statistics and what they mean clinically
        2. Compare groups where relevant (e.g. VBC vs FFS, before vs after, by region)
        3. Identify the most significant findings with exact numbers and percentages
        4. Note trends, patterns, and outliers in the data
        5. Write a structured Results section (400-600 words) in formal academic prose
           that can be directly incorporated into the research paper
        6. Use specific figures from the data — mean values, percentage changes,
           group comparisons — cited as "the data show" or "analysis reveals"

        The Results section should read as original research findings,
        not as a description of what the dataset contains.
        """,
        expected_output="""
        A structured Results section (400-600 words) in academic prose containing:
        - Key quantitative findings with specific numbers
        - Group comparisons with percentage differences
        - Clinical interpretation of the statistics
        - Trend analysis where time data is available
        - Written in formal academic language ready for paper inclusion
        """,
        agent=data_analyst_agent
    )