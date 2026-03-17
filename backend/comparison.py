from utils import query_embedding
import faiss
import numpy as np
import os
import json
with open(r"D:\Desktop\tbs_ml_project\data\tbs_regulations_json_v5 - Copy.json", "r", encoding = 'utf-8') as f:
        json_content = json.load(f)
index_2 = faiss.read_index(r"D:\Desktop\tbs_ml_project\data\embedding_index7.faiss")
def string_similarity(query, saved_queries):
    query_words = set(query.lower().split())
    for i,saved_query in enumerate(saved_queries):
        saved_query_words = set(saved_query.lower().split())
        similarity = len(query_words & saved_query_words) / len(query_words | saved_query_words)
        #print(similarity)
        if similarity > 0.9:
            return i
    return None
embedding_dim = 3072
faiss_index_file = r"D:\Desktop\tbs_ml_project\data\embedding_index_query.faiss"
similarity_threshold = 80
def load_faiss_index():
    if os.path.exists(faiss_index_file):
        return faiss.read_index(faiss_index_file)
    else:
        return faiss.IndexFlatL2(embedding_dim)
def embedding_based_similarity(query):
    index = load_faiss_index()
    query_vector = query_embedding(query).astype("float32").reshape(1,-1)
    print(index.ntotal)
    if index.ntotal > 0:
        distances, indices = index.search(query_vector, 1)
        similarity = distances[0][0]
        matched_indx = indices[0][0]
        #print(similarity)
        if similarity <= similarity_threshold:
            print(matched_indx)
            print("hello")
            return "found", matched_indx
    index.add(query_vector)
    faiss.write_index(index, faiss_index_file)
    distances, indices = index_2.search(query_vector, 4)
    matched_indx = indices[0][0]
    return "not found", indices