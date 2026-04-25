from crewai import Task
from agents.reference_agent import reference_finder_agent
from agents.validator_agent import reference_validator_agent

def create_reference_task(topic: str) -> Task:
    return Task(
        description=f"""
        Find the most relevant academic references for this topic: "{topic}"

        Your job:
        1. Search for real academic papers on this topic
        2. Collect at least 5 papers with full details
        3. Format each reference in APA style
        4. Include title, authors, year, DOI, and URL for each
        """,
        expected_output="""
        A list of 5+ validated academic references in APA format with:
        - Full title
        - Authors
        - Year
        - DOI
        - URL
        """,
        agent=reference_finder_agent
    )

def create_validation_task(topic: str) -> Task:
    return Task(
        description=f"""
        Validate all references found for the topic: "{topic}"

        Your job:
        1. Take each reference from the Reference Finder's output
        2. For EACH paper, call the validate_paper_reference tool with the paper's TITLE as the argument
           Example: validate_paper_reference(title="Performance-based financing in low-income countries")
        3. Mark each as VALIDATED, NOT FOUND, or ERROR based on the tool's response
        4. Provide a final validation report
        5. Flag any suspicious or unverifiable references
        
        IMPORTANT: You MUST pass the paper title as the 'title' argument to the validation tool.
        Do NOT call the tool with empty arguments.
        """,
        expected_output="""
        A validation report containing:
        - Status of each reference (VALIDATED/NOT FOUND/ERROR)
        - Confirmed DOI for validated references
        - List of any failed validations with reasons
        - Overall validation score (e.g. 4/5 references validated)
        """,
        agent=reference_validator_agent,
        context=[]  # will be updated in main.py
    )
