from flask import Flask, request, jsonify, stream_with_context, Response, Blueprint
from werkzeug.security import generate_password_hash, check_password_hash
from database.models import Prompt, Session, Exchange
from database.db import db
from core.prompt_processor import prompt_grammer_cleaner
from embedding.embedder import prompt_embedder
from core.rag_engine import get_related_chunks, get_similar_prompt_id, save_index, json_content
from core.reponse_generator import get_short_response, generate_follow_up_msg
from config import response_starting_messages, rag_follow_up_phrases
from services.cache_service import saved_query
from services.utils import list_to_text
import random
import time
from datetime import datetime, timedelta
from flask_limiter import Limiter
from concurrent.futures import ThreadPoolExecutor
from flask_limiter.util import get_remote_address
from services.similarity_service import word_similarity, keyword_similarity
import numpy as np
import faiss
import json
from datetime import datetime

prompt_bp = Blueprint("prompt_manag", __name__)

executor = ThreadPoolExecutor(max_workers=2)
@prompt_bp.route('/get_short_answer', methods = ['POST'])
def get_short_answer():
    data = request.get_json()
    prompt = data.get('prompt')
    userid = data.get('userid')
    is_logged_in = Session.query.filter((Session.user_id == userid) & (datetime.now() < Session.expires_at)).order_by(Session.created_at.desc()).first()
    if not is_logged_in:
        return jsonify({"error":"please log in first"}), 401
    elif not prompt:
        return jsonify({"error": "empty prompt provided"}),400
    else :
        query_correction = prompt_grammer_cleaner(prompt)
        corrected_query = query_correction.replace("?", "")
        row_count = Prompt.query.count()
        global prompt_id
        def generate_response():
            first_generated = None
            stop = None
            if row_count:
                string_similarity_var = word_similarity(corrected_query, saved_query)
                if string_similarity_var is not None:
                    exchange_row = Exchange.query.filter(Exchange.normalized_prompt == string_similarity_var).first()
                    keywords_sim = keyword_similarity(corrected_query, saved_query_id = exchange_row.id, use = 1)

                    if keywords_sim is not None:
                        general_prompt_id = exchange_row.general_prompt_id
                        general_prompt_row = Prompt.query.get(general_prompt_id)
                        quick_response = general_prompt_row.short_response
                        prompt_id = general_prompt_row.id
                        print("hereeeeee")
                        stop = True
                else:
                    query_vector = prompt_embedder(corrected_query)
                    if query_vector[1] == "error":
                        return jsonify({"error":query_vector[0]}), 400
                    sim_prompt = get_similar_prompt_id(query_vector)
                    print(sim_prompt)
                    if sim_prompt is not None:
                        prompt_id = sim_prompt
                        row = Exchange.query.get(int(prompt_id))
                        general_prompt_id = row.general_prompt_id
                        response = Prompt.query.get(int(general_prompt_id))
                        quick_response = response.short_response
                        keywords_sim = row.keywords
                        stop = True
            if stop is None:
                query_vector = prompt_embedder(corrected_query)
                results = get_related_chunks(query_vector,5)
                related_chunks = results[0]
                if related_chunks == 404 or related_chunks == None:
                    quick_response = "this question is irrelevant"
                else:
                    quick_response = get_short_response(related_chunks, corrected_query)
                    keywords_sim = keyword_similarity(corrected_query)

                first_generated = True
            if first_generated:
                new_prompt = Prompt(general_prompt =  corrected_query,
                                short_response = quick_response,chunk_used = results[1].tolist() )
                db.session.add(new_prompt)
                db.session.commit()
                prompt_id = new_prompt.id
                prompt_id_temp = prompt_id
                save_index(query_vector, prompt_id_temp)
            new_exchange = Exchange(raw_prompt = prompt,normalized_prompt =  corrected_query,
                                    general_prompt_id = int(general_prompt_id), user_id = userid, keywords = list(keywords_sim) if keywords_sim is not None else None)
            db.session.add(new_exchange)
            db.session.commit()
            saved_query.add(corrected_query)
            ran = random.choice(response_starting_messages)
            yield json.dumps({
                "response": ran + str(quick_response),
                "interaction_id": int(prompt_id),
            })
        return Response(stream_with_context(generate_response()), mimetype = "application/json")

@prompt_bp.route('/follow_up', methods = ['POST'])
def follow_up():
    data = request.json
    prompt = data.get("prompt")
    user_id = data.get("userid")
    corrected_query = prompt_grammer_cleaner(prompt)
    corrected_query = corrected_query.lower()
    print(corrected_query)
    if corrected_query in rag_follow_up_phrases:
        last_five_question_count = db.session.query(Exchange).filter(Exchange.user_id == user_id).count()
        last_five_question = Exchange.query.filter_by(user_id = user_id).order_by(Exchange.time.desc()).limit(5).all()
        #print(last_five_question)
        last_interaction = ""
        for quest in last_five_question:
            prompt_id = quest.general_prompt_id
            print(prompt_id)
            response = Prompt.query.get(prompt_id)
            last_interaction += "user: " + response.general_prompt + "\nassistant: " + response.short_response + "\n"
            #print(last_interaction)
        chunks_list = Prompt.query.get(prompt_id).chunk_used
        print(chunks_list)
        related_chunks = ""
        for id in chunks_list[0]:
            related_chunks += "\n" + json_content[id]["content"]
        answer = generate_follow_up_msg(last_interaction, related_chunks, prompt)
        print(answer)
        return jsonify({"last_5_response":answer})

@prompt_bp.route("/get_chat_history/<int:id>", methods = ["GET"])
def get_chat_history(id):
    try: 
        rows = Exchange.query.filter_by(user_id = id).order_by(Exchange.time).all()
        history = []
        for row in rows:
            general_prompt_row = Prompt.query.get(row.general_prompt_id)
            if row.status == "message":
                history.append({"date":row.time,
                                "request":row.raw_prompt,
                                "response":general_prompt_row.short_response})
            elif row.status == "follow_up":
                history.append({"date":row.time,
                                "request":row.raw_prompt,
                                "response":general_prompt_row.detailed_response})
        return jsonify({"message": history}), 200
    except:
        return jsonify ({"error": "please try again"}),400