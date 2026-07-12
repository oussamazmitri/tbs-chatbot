import faiss
import numpy as np
import json
import os
from services.utils import normalize
with open(r"D:\Desktop\tbs_ml_project\data\tbs_regulations_json_28_5", "r", encoding = 'utf-8') as f:
        json_content = json.load(f)
if os.path.exists("index.faiss"):
    index = faiss.read_index("index.faiss")
    print("FAISS loaded:", index.ntotal)
else:
    base_index = faiss.IndexFlatIP(3072)
    index = faiss.IndexIDMap(base_index)
    print("New FAISS index created")
    faiss.write_index(index, "index.faiss")

index2 = faiss.read_index(r"D:\Desktop\tbs_ml_project\data\embedding_index6.faiss")

def get_related_chunks(query_vector,k):
    normalized_query = normalize(query_vector)
    distances2, indices2 = index2.search(normalized_query, k)
    print(distances2)
    if distances2[0][0] < 0.6:
         return 404, 404
    if k == 1:
         best_index = indices2[0][0]
         return json_content[best_index]
    related_topics = []
    for i in indices2[0]:
        related_topics.append(json_content[i]['content'])

    return related_topics, indices2

def get_similar_prompt_id(vector_query):
     vector_query = normalize(vector_query)
     distances, indices = index.search(vector_query, 1)
     if distances[0][0] >= 0.75:
        return indices[0][0]
     else :
          return None
     
def save_index(vector_query,id):
     id_np = np.array([id], dtype=np.int64)
     vector_query = normalize(vector_query)
     index.add_with_ids(vector_query,id_np)
     faiss.write_index(index, "index.faiss")