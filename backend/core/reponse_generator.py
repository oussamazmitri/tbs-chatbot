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
- give as details as possible.
- Do NOT add information that is not explicitly stated in the context.
- if there are little details in the provided context return closey related topics.
- If the answer is not found in the context, respond with:
  "there are no more details about this subject in the internal documents."

Context:
{str(content)}

Question:
{str(question)}

Answer:
"""
    api_response = requests.post(url = "https://openrouter.ai/api/v1/chat/completions",
                             headers = {"Authorization": f"bearer {api_key}"},
                             data = json.dumps({"model": "liquid/lfm-2.5-1.2b-thinking:free",
                                               "messages": [{"role": "user",
                                                            "content":prompt}]}))
    result = api_response.json()
    
    try :
        response = result["choices"][0]['message']['content']
    except: 
        response = content
    return response


def get_short_response(context, question):
   return "llm call"
   """ prompt = freformulate the text provided in the context

Rules:
- Do NOT use any external knowledge.
- Do NOT make assumptions.
- Do NOT add information that is not explicitly stated in the context.
- If the answer is not found in the context, respond with:
  "I cannot find the answer in the provided documents."

Context:
{str(context['content'])}

Question:
{str(question)}

Answer:
    api_response = requests.post(url = "https://openrouter.ai/api/v1/chat/completions",
                             headers = {"Authorization": f"bearer {api_key}"},
                             data = json.dumps({"model": "liquid/lfm-2.5-1.2b-instruct:free",
                                               "messages": [{"role": "user",
                                                            "content":prompt}]}))
    result = api_response.json()
    try:
        #response = result["choices"][0]['message']['content']
        response = "llm call"
    except: 
        response = "llm call" #str(context['content'])
    return response"""