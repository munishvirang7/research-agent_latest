from dotenv import load_dotenv
load_dotenv()

import requests
from tools.semantic_scholar import search_semantic_scholar
from tools.duckduckgo_tool import search_papers_ddg

print("\n" + "="*50)
print("🧪 VALIDATION REPORT")
print("="*50)

# Test 1: Semantic Scholar
print("\n1️⃣  Testing Semantic Scholar API...")
results = search_semantic_scholar("transformer models healthcare", limit=3)
if results and "error" not in results[0]:
    print(f"   ✅ Semantic Scholar working — got {len(results)} papers")
    print(f"   📄 First paper: {results[0]['title']}")
else:
    print(f"   ⚠️  Semantic Scholar failed: {results[0].get('error')}")

# Test 2: DuckDuckGo fallback
print("\n2️⃣  Testing DuckDuckGo fallback...")
ddg_results = search_papers_ddg("transformer models healthcare", limit=3)
if ddg_results and "error" not in ddg_results[0]:
    print(f"   ✅ DuckDuckGo working — got {len(ddg_results)} results")
    print(f"   📄 First result: {ddg_results[0]['title']}")
else:
    print(f"   ⚠️  DuckDuckGo failed")

# Test 3: OpenAI connection
print("\n3️⃣  Testing OpenAI connection...")
from openai import OpenAI
import os
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Say: OpenAI connected!"}],
    max_tokens=20
)
print(f"   ✅ OpenAI working — {response.choices[0].message.content}")

# Test 4: CrewAI tool
print("\n4️⃣  Testing CrewAI tool wrapper...")
from tools import academic_search_tool
print("   ✅ CrewAI tool imported successfully")

print("\n" + "="*50)
print("🎯 VALIDATION COMPLETE")
print("="*50 + "\n")