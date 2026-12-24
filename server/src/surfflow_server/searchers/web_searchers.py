# coding=utf-8
import os
import requests

from dotenv import load_dotenv

load_dotenv()

headers = {
    'Authorization': f'Bearer {os.environ["OLLAMA_API_KEY"]}',
}

response = requests.post(
    'https://ollama.com/api/web_search',
    headers=headers,
    json={
        # 'query': 'Recent advances in Agentic RAG',
        'query': 'Recent books about NLP and AI Agents',
        'max_results': 5,
    },
    timeout=30,
)
response.raise_for_status()

results = response.json()['results']

print(results)
