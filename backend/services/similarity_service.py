import faiss
import numpy as np
import os
import json
from fuzzywuzzy import fuzz
from difflib import SequenceMatcher
from database.models import Exchange

with open (r"D:\Desktop\tbs_ml_project\data\keywords.json", "r", encoding = "utf-8") as f:
    data = json.load(f)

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


def keyword_similarity(query, saved_query_id = None, use = 0):
    keywords_set = set()
    if use == 1:
        query = query.lower()
        row = Exchange.query.get(saved_query_id)
        row_keywords = row.keywords
        if row_keywords is None:
            print(1)
            return "valid"
    for item in data:
        for category, keywords in item.items():
            for keyword in keywords:
                if keyword in query:
                    keywords_set.add(category)
    if use == 1:
        print(2)
        if keywords_set is None:
            print(3)
            return "valid"
        interaction = set(row_keywords) & keywords_set
        union = set(row_keywords) | keywords_set
        if len(union) ==0 :
            return None
        score = len(interaction)/len(union)
        if score >= 0.4:
            print(4)
            return keywords_set
        print(6)
        return None
    print(5)
    return keywords_set
        

    