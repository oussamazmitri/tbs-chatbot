import faiss
import numpy as np
import json
def get_related_chunks(query_vector):
    related_topics = []
    index = faiss.read_index(r"D:\Desktop\tbs_ml_project\data\embedding_index.faiss")
    k = 3
    distances, indecs = index.search(query_vector, k)
    with open(r"D:\Desktop\tbs_ml_project\data\tbs_regulations_json.json", "r", encoding = 'utf-8') as f:
        json_content = json.load(f)
    for i in indecs[0]:
        related_topics.append(json_content[i])
    return related_topics
    
    