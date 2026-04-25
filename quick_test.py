from crewai import LLM
import os
from dotenv import load_dotenv
load_dotenv()

print("GROQ_API_KEY found:", bool(os.getenv("GROQ_API_KEY")))

llm = LLM(
    model="groq/llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY")
)
response = llm.call("Say hello in one sentence.")
print("Response:", response)
