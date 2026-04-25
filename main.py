from dotenv import load_dotenv
load_dotenv()

from crewai import Crew, Process, LLM
from agents.literature_agent import literature_agent
from agents.reference_agent import reference_finder_agent
from agents.validator_agent import reference_validator_agent
from tasks.literature_task import create_literature_task
from tasks.reference_tasks import create_reference_task, create_validation_task

topic = input("🔍 Enter your research topic: ")

literature_task = create_literature_task(topic)
reference_task = create_reference_task(topic)
validation_task = create_validation_task(topic)

validation_task.context = [reference_task]

crew = Crew(
    agents=[literature_agent, reference_finder_agent, reference_validator_agent],
    tasks=[literature_task, reference_task, validation_task],
    process=Process.hierarchical,
    manager_llm=LLM(model="gpt-4o-mini"),
    verbose=True
)

result = crew.kickoff()

print("\n\n" + "="*60)
print("📚 FINAL RESEARCH REPORT")
print("="*60)
print(result)