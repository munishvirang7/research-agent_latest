import requests, os
from dotenv import load_dotenv
load_dotenv()

key = os.getenv('PHqj9znGV02vghz7lKCGD9QOOavlMpvw8Y2OmbSy')
print(f'Key found: {key[:10] if key else "NOT FOUND"}')

r = requests.get(
    'https://api.semanticscholar.org/graph/v1/paper/search',
    params={'query': 'transformers healthcare', 'limit': 2, 'fields': 'title'},
    headers={'x-api-key': key, 'User-Agent': 'ResearchAgent/1.0'}
)
print(f'Status: {r.status_code}')
print(r.json())