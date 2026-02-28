import requests
import json 
import os
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv("api_key")
def get_detailed_response(context, question):
    content = ""
    for con in context:
        content += str(con['content'])
    prompt = f"""You are an AI assistant. You must answer the question using ONLY the information provided in the context below.

Rules:
- Do NOT use any external knowledge.
- Do NOT make assumptions.
- Do NOT add information that is not explicitly stated in the context.
- If the answer is not found in the context, respond with:
  "I cannot find the answer in the provided documents."

Context:
{str(content)}

Question:
{str(question)}

Answer:
"""
    api_response = requests.post(url = "https://openrouter.ai/api/v1/chat/completions",
                             headers = {"Authorization": f"bearer {api_key}"},
                             data = json.dumps({"model": "upstage/solar-pro-3:free",
                                               "messages": [{"role": "user",
                                                            "content":prompt}]}))
    result = api_response.json()
    response = result["choices"][0]['message']['content']
    return response
def get_short_response(context, question):
    prompt = f"""reformulate the text provided in the context

Rules:
- Do NOT use any external knowledge.
- Do NOT make assumptions.
- Do NOT add information that is not explicitly stated in the context.
- If the answer is not found in the context, respond with:
  "I cannot find the answer in the provided documents."

Context:
{str(context)}

Question:
{str(question)}

Answer:
"""
    api_response = requests.post(url = "https://openrouter.ai/api/v1/chat/completions",
                             headers = {"Authorization": f"bearer {api_key}"},
                             data = json.dumps({"model": "arcee-ai/trinity-mini:free",
                                               "messages": [{"role": "user",
                                                            "content":prompt}]}))
    result = api_response.json()
    response = result["choices"][0]['message']['content']
    return response