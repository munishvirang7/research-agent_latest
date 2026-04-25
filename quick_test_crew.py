from crewai import Agent, Task, Crew, Process, LLM
import os
from dotenv import load_dotenv
load_dotenv()

llm = LLM(
    model="groq/llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY")
)

agent = Agent(
    role="Test Agent",
    goal="Answer questions briefly",
    backstory="You are a helpful assistant.",
    llm=llm,
    verbose=True,
    allow_delegation=False
)

task = Task(
    description="Say hello and confirm you are running on Groq Llama 3.3.",
    expected_output="A single sentence confirmation.",
    agent=agent
)

crew = Crew(agents=[agent], tasks=[task], process=Process.sequential)
result = crew.kickoff()
print("Result:", result)
