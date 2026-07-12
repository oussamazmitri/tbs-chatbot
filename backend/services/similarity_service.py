import faiss
import numpy as np
import os
import json
from fuzzywuzzy import fuzz
from difflib import SequenceMatcher

def word_similarity(query, saved_queries, min_confidence = 0.8):
    best_score = 0

    query = query.replace("?", "")
    for i,saved_query in enumerate(saved_queries):
        saved_query_normalized = saved_query.replace("?", "")
        if query.lower() == saved_query_normalized.lower():
            return saved_query
        len_ratio = min(len(query), len(saved_query_normalized))/max(len(query), len(saved_query_normalized))
        if len_ratio < 0.5:
            continue 
        query_words = set(query.lower().split())
        saved_query_words = set(saved_query_normalized.lower().split())
        jaccard_similarity = len(query_words & saved_query_words) / len(query_words | saved_query_words) if query_words | saved_query_words else 0
        token_set = fuzz.token_set_ratio(query, saved_query_normalized)/100
        token_sort = fuzz.token_sort_ratio(query, saved_query_normalized)/100
        simple_ratio = fuzz.ratio(query, saved_query_normalized)/100
        query_score = token_set*0.2 + token_sort*0.3+simple_ratio*0.3+jaccard_similarity*0.2
        if query_score >= min_confidence:
            return saved_query
    return None