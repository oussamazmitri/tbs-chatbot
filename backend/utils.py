import google.generativeai as genai
import numpy as np
from dotenv import load_dotenv
import os
from config import acronyms
import language_tool_python
import secrets
load_dotenv()
embedding_api_key = os.getenv("embedding_api_key")
genai.configure(api_key = embedding_api_key)
def query_normalizer(query):
    query = query.lower()
    for acr in acronyms:
        for key,value in acr.items():
            val = f" {key} "
            if val in query or query.endswith(f" {key}") or query.startswith(f"{key} "):
                query = query.replace(key, value)
    return query

def query_embedding(query):
    response = genai.embed_content(
        model = "gemini-embedding-001",
        content = query)
    query_vector = response['embedding']
    query_vector = np.array([query_vector]).astype("float32")
    return query_vector

def generate_session_token(length= 64):
    return secrets.token_hex(length)

def prompt_grammer_cleaner(prompt):
    tool = language_tool_python.LanguageTool('en-US')
    matches = tool.check(prompt)
    corrected_prompt = tool.correct(prompt)
    if not matches:
        print(prompt)
        return prompt
    
    return corrected_prompt

