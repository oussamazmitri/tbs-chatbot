import unittest
import faiss
import os
import numpy as np
import sys

sys.path.append(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from embedding.embedder import prompt_embedder

if os.path.exists("test_index.faiss"):
    index3 = faiss.read_index("test_index.faiss")
    print("FAISS loaded:", index3.ntotal)
else:
    base_index3 = faiss.IndexFlatIP(3072)
    index3 = faiss.IndexIDMap(base_index3)
    print("New FAISS index created")
    faiss.write_index(index3, "test_index.faiss")

    
def normalize(v):
    if v.ndim == 1:
        v = v.reshape(1, -1)
    norm = np.linalg.norm(v, axis=1, keepdims=True)
    norm = np.maximum(norm, 1e-12)
    return v / norm

def get_similar_prompt_id(vector_query):
     vector_query = normalize(vector_query)
     distances, indices = index3.search(vector_query, 1)
     if distances[0][0] >= 0.9:
        return indices[0][0]
     else :
          return None

def save_index(vector_query,id):
     id_np = np.array([id], dtype=np.int64)
     vector_query = normalize(vector_query)
     index3.add_with_ids(vector_query,id_np)
     faiss.write_index(index3, "test_index.faiss")

"""vector = prompt_embedder("what is tbs")
save_index(vector, 1)"""

class VectorSimilarity(unittest.TestCase):

    def test_tbs_variations(self):
        queries = [
            "tell me about tbs",
            "can you explain what is tbs",
            "what is tbs",
            "give me information about tbs"
        ]

        for query in queries:
            with self.subTest(query=query):
                vector = prompt_embedder(query)
                result = get_similar_prompt_id(vector)
                self.assertEqual(result, 1)

if __name__ == "__main__":
    unittest.main()