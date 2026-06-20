import requests
import json 
import os
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv("api_key")
def get_short_response(context, question):
    content = ""
    for con in context:
        content += con
    prompt = f"""You are an AI assistant. You must answer the question using ONLY the information provided in the context below.

Rules:
- Do NOT use any external knowledge.
- Do NOT make assumptions.
- give as details as possible.
- Do NOT add information that is not explicitly stated in the context.
- if there are little details in the provided context return closey related topics.
- If the answer is not found in the context, respond with:
  "I didn't find any information about this topic."

Context:
{str(content)}

Question:
{str(question)}

Answer:
"""
    api_response = requests.post(url = "https://openrouter.ai/api/v1/chat/completions",
                             headers = {"Authorization": f"bearer {api_key}"},
                             data = json.dumps({"model": "openrouter/owl-alpha",
                                               "messages": [{"role": "user",
                                                            "content":prompt}]}))
    result = api_response.json()
    try :
        response = result["choices"][0]['message']['content']
    except: 
        response = content
    return response