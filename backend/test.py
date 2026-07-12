import json
from dotenv import load_dotenv
import faiss
import google.generativeai as genai
import numpy as np
import os
from config import acronyms
import time
load_dotenv()
start = time.time()
embedding_api_key = os.getenv("embedding_api_key")
genai.configure(api_key = embedding_api_key)
with open(r"D:\Desktop\tbs_ml_project\data\tbs_regulations_json_v5 - Copy.json", "r", encoding = 'utf-8') as f:
        json_content = json.load(f)
index = faiss.read_index(r"D:\Desktop\tbs_ml_project\data\embedding_index6.faiss")
k = 3
def query_embedding(query):
    response = genai.embed_content(
        model = "gemini-embedding-001",
        content = query)
    query_vector = response['embedding']
    query_vector = np.array([query_vector]).astype("float32")
    return query_vector

def get_related_chunks(query_vector):
    related_topics = []
    distances, indecs = index.search(query_vector, k)
    for i in indecs[0]:
        related_topics.append(json_content[i])
    return related_topics


print(get_related_chunks(query_embedding("my name is tbs")))
end = time.time()
print(end-start)