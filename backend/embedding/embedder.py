import google.generativeai as genai
import numpy as np
from dotenv import load_dotenv
import os
from config import acronyms
import secrets
from flask import Flask, request, jsonify
import time
load_dotenv()
embedding_api_key = os.getenv("embedding_api_key")
genai.configure(api_key = embedding_api_key)

"""def query_normalizer(query):
    query = query.lower()
    for acr in acronyms:
        for key,value in acr.items():
            val = f" {key} "
            if val in query or query.endswith(f" {key}") or query.startswith(f"{key} "):
                query = query.replace(key, value)
    return query"""

def prompt_embedder(query):
    try:
        response = genai.embed_content(
            model = "gemini-embedding-001",
            content = query)
        query_vector = response['embedding']
        query_vector = np.array(query_vector, dtype = np.float32)
        print(query_vector)
        return query_vector
    except Exception as e:
        print(e)
        return e, "error"