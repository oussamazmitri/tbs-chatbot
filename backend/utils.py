import google.generativeai as genai
import numpy as np
from dotenv import load_dotenv
import os
from config import acronyms
import language_tool_python
import secrets
from flask import Flask, request, jsonify
import time
load_dotenv()
embedding_api_key = os.getenv("embedding_api_key")
genai.configure(api_key = embedding_api_key)
tool = language_tool_python.LanguageTool('en-US')
"""def query_normalizer(query):
    query = query.lower()
    for acr in acronyms:
        for key,value in acr.items():
            val = f" {key} "
            if val in query or query.endswith(f" {key}") or query.startswith(f"{key} "):
                query = query.replace(key, value)
    return query"""

def query_embedding(query):
    response = genai.embed_content(
        model = "gemini-embedding-001",
        content = query)
    query_vector = response['embedding']
    query_vector = np.array([query_vector]).astype("float32")
    print(query_vector)
    return query_vector

def generate_session_token(length= 64):
    return secrets.token_hex(length)

def prompt_grammer_cleaner(prompt):
    return tool.correct(prompt)

