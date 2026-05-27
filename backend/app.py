from flask import Flask, request, jsonify, stream_with_context, Response
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from utils import query_embedding, generate_session_token, prompt_grammer_cleaner
from RAG_service import get_related_chunks, get_similar_prompt_id, save_index
from llm import get_short_response, get_detailed_response
from config import response_starting_messages
import random
import time
from datetime import datetime, timedelta
from flask_limiter import Limiter
from concurrent.futures import ThreadPoolExecutor
from flask_limiter.util import get_remote_address
from comparison import string_similarity
import numpy as np
import faiss
import json
app = Flask(__name__)
limiter = Limiter(get_remote_address, app =app, default_limits =["10 per minute"] )
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    "connect_args": {"check_same_thread": False}
}
db = SQLAlchemy(app)
class User(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    username = db.Column(db.String(50), unique = True, nullable = False)
    email = db.Column(db.String(120), unique = True, nullable = False)
    password = db.Column(db.String(120), nullable = False)
class Session(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    session_token = db.Column(db.String(128), unique  = True)
    created_at = db.Column(db.DateTime, default = time.time())
    expires_at = db.Column(db.DateTime)
    last_active = db.Column(db.DateTime)
class Prompt(db.Model):
    id = db.Column(db.Integer,unique = True, primary_key = True)
    raw_prompt = db.Column(db.Text)
    normalized_prompt = db.Column(db.Text)
    short_response = db.Column(db.Text)
    chunk_used = db.Column(db.String(50))
    is_detailed = db.Column(db.Boolean)
    detailed_response = db.Column(db.Text)
    vector_index = db.Column(db.LargeBinary)
with app.app_context():
    db.create_all()

@app.route('/register', methods = ['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    if not username or not email or not password:
        return jsonify({"error":"username,email, or password is missed"}), 400
    if User.query.filter((User.username == username) | (User.email == email)).first():
        return jsonify({"error": "username or email already exists"}), 400
    hashed_password = generate_password_hash(password)
    new_user = User(username = username, email = email, password = hashed_password)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"message":f"User {username} registered successfully"}),201

@app.route('/login', methods = ['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    email= data.get('email')
    password = data.get('password')
    if not username or not email or not password:
        return jsonify({"error": "username, email, or password is missed"}),400
    user = User.query.filter((User.username == username) & (User.email == email)).first()
    if not user:
        return jsonify({"error": "check username or email (if you are not registered please register)"}), 404
    if not check_password_hash(user.password, password):
        return jsonify({"error": "invalide password"}), 401
    new_session = Session(user_id = user.id, session_token = generate_session_token(), created_at = datetime.now(), expires_at = datetime.now() + timedelta(hours = 4))
    db.session.add(new_session)
    db.session.commit()
    return jsonify({"message": "login successful", "userid": user.id}), 200

executor = ThreadPoolExecutor(max_workers=2)
@app.route('/get_short_answer', methods = ['POST'])
@limiter.limit("5/minute")
def get_short_answer():
    data = request.get_json()
    prompt = data.get('prompt')
    userid = data.get('userid')
    is_logged_in = Session.query.filter((Session.user_id == userid) & (time.time() < Session.expires_at)).order_by(Session.created_at.desc()).first()
    if not is_logged_in:
        return jsonify({"error":"please log in first"}), 400
    elif not prompt:
        return jsonify({"error": "empty prompt provided"}),400
    else :
        corrected_query = prompt_grammer_cleaner(prompt)
        saved_query = [p.normalized_prompt for p in Prompt.query.all()]
        string_similarity_var = string_similarity(corrected_query, saved_query)
        def generate_response():
            if string_similarity_var is not None:
                response_index = string_similarity_var+1
                row = Prompt.query.get(response_index)
                #print(row)
                quick_response = row.short_response
                
            else:
                query_vector = query_embedding(corrected_query)
                rows = Prompt.query.all()
                if rows:
                    sim_prompt = get_similar_prompt_id(query_vector)
                    if sim_prompt is not None:
                        print("yes***********************************")
                        response_index = sim_prompt
                        row = Prompt.query.get(int(response_index+1))
                        quick_response = row.short_response
                        save_index(query_vector)
                    else:
                        related_chunks = get_related_chunks(query_vector, 1)
                        yield json.dumps({"patial_response":related_chunks}) + "\n"
                        quick_response = get_short_response(related_chunks, corrected_query)
                        save_index(query_vector)
                else:
                    print("i am here")
                    related_chunks = get_related_chunks(query_vector,1)
                    yield json.dumps({"patial_response":related_chunks}) + "\n"
                    quick_response = get_short_response(related_chunks, corrected_query)
                    save_index(query_vector)
            new_prompt = Prompt(raw_prompt = prompt,normalized_prompt =  corrected_query,
                                short_response = quick_response, vector_index = query_vector)
            
            db.session.add(new_prompt)
            db.session.commit()
            last_id = new_prompt.id
            ran = random.choice(response_starting_messages)
            last_row = Prompt.query.order_by(Prompt.id.desc()).first()
            
            yield json.dumps({
                "response": ran + str(quick_response),
                "interaction_id": last_id,
            })
        return Response(stream_with_context(generate_response()), mimetype = "application/json")
"""@app.route('/get_detailed/<int:prompt_id>')
def get_detailed(prompt_id):
    interaction = Prompt.query.get(prompt_id)
    return jsonify({"detailed":interaction.detailed_response})"""
if __name__ == "__main__":
    app.run(debug=True)