from utils import query_embedding
import faiss
import numpy as np
import os
import json

def string_similarity(query, saved_queries):
    query_words = set(query.lower().split())
    for i,saved_query in enumerate(saved_queries):
        saved_query_words = set(saved_query.lower().split())
        similarity = len(query_words & saved_query_words) / len(query_words | saved_query_words)
        #print(similarity)
        if similarity >= 0.9:
            return i
    return None