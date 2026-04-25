from crewai import Task
from agents.literature_agent import literature_agent

def create_literature_task(topic: str) -> Task:
    return Task(
        description=f"""
        Research the following topic thoroughly: "{topic}"

        Your job:
        1. Search for the most relevant academic papers on this topic
        2. Identify the key themes and sub-topics
        3. Note the most cited/influential authors
        4. Identify any research gaps or open questions
        5. Organize findings into a clear literature map
        """,
        expected_output="""
        A structured literature map containing:
        - List of top 8 relevant papers (title, authors, year, URL)
        - Key themes identified
        - Influential authors in this field
        - Research gaps observed
        """,
        agent=literature_agent
    )