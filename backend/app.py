from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from utils import query_normalizer, query_embedding, generate_session_token, prompt_grammer_cleaner
from RAG_service import get_related_chunks, get_related_chunks_2
from llm import get_short_response, get_detailed_response
from config import response_starting_messages
import random
import time
from datetime import datetime, timedelta
from flask_limiter import Limiter
from concurrent.futures import ThreadPoolExecutor
from flask_limiter.util import get_remote_address
from comparison import string_similarity, embedding_based_similarity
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
    normalized_prmpt = db.Column(db.Text)
    response = db.Column(db.Text)
    chunk_used = db.Column(db.String(50))
    is_detailed = db.Column(db.Boolean)
    detailed_response = db.Column(db.Text)
    vector_index = db.Column(db.String(50))
    num_of_call = db.Column(db.Integer, default = 0)
class Exchange(db.Model):
    id = db.Column(db.Integer, unique = True, primary_key = True)
    input = db.Column(db.Text)
    quick_output = db.Column(db.Text, default = "in process")
    detailed_output = db.Column(db.Text, default = "not provide")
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
    if User.query.filter((User.username == username) or (User.email == email)).first():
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
@app.route('/enter_prompt', methods = ['POST'])
@limiter.limit("5/minute")
def enter_prompt():
    ids = []
    data = request.get_json()
    prompt = data.get('prompt')
    userid = data.get('userid')
    is_detailed = data.get('is_detailed')
    is_logged_in = Session.query.filter((Session.user_id == userid) & (time.time() < Session.expires_at)).order_by(Session.created_at.desc()).first()
    if not is_logged_in:
        return jsonify({"error":"please log in first"})
    if not prompt:
        return jsonify({"error": "empty prompt provided"}),400
    query = query_normalizer(prompt)
    query = prompt_grammer_cleaner(query)
    saved_query = [p.normalized_prmpt for p in Prompt.query.all()]
    #print(saved_query)
    string_similarity_var = string_similarity(query, saved_query)
    #print(string_similarity_var)
    if string_similarity_var is not None:
        row = Prompt.query.get(string_similarity_var+1)
        interaction_id = row.id
        quick_response = row.response
        row.num_of_call = row.num_of_call + 1
        db.session.commit()
        if is_detailed and row.detailed_response == "not provide":
                chunks_to_pass_ids = row.chunk_used
                chunks_to_pass_ids = chunks_to_pass_ids.split(",")
                chunks_to_pass_ids = [int(x.strip()) for x in chunks_to_pass_ids if x.strip()]
                print(chunks_to_pass_ids)
                chunks_to_pass = get_related_chunks_2(chunks_to_pass_ids)
                print(chunks_to_pass)
                detailed_response = get_detailed_response(chunks_to_pass, query)
                print(detailed_response)
                row.detailed_response = detailed_response
                row.is_detailed = True
                db.session.commit()
    else:
        var = embedding_based_similarity(query)
        if var[0]== "found":
            id = int(var[1])
            row = Prompt.query.filter(Prompt.id==id).first()
            print(type(var[1]))
            print(row)
            quick_response = row.response
            if is_detailed and row.detailed_response == "not provide":
                chunks_to_pass_ids = row.chunk_used
                chunks_to_pass_ids = chunks_to_pass_ids.split(",")
                chunks_to_pass_ids = [int(x.strip()) for x in chunks_to_pass_ids if x.strip()]
                chunks_to_pass = get_related_chunks_2(chunks_to_pass_ids)
                chunks_to_pass = chunks_to_pass[1:3]
                detailed_response = get_detailed_response(chunks_to_pass, query)
                row.detailed_response = detailed_response
                row.is_detailed = True
            row.num_of_call = row.num_of_call +1
            interaction_id = row.id
            db.session.commit()
        else:
            var = var[1].tolist()
            print(var)
            related_chunks = get_related_chunks(var)
            for chunk in related_chunks:
                ids.append(str(chunk['id']))
            ids = ",".join(ids)
            new_interaction = Prompt(normalized_prmpt = query, response = "in process",
                                     detailed_response = "not provide", chunk_used = str(ids), is_detailed= is_detailed)
            db.session.add(new_interaction)
            db.session.commit()
            interaction_id = new_interaction.id
            quick_response = get_short_response(related_chunks[0], query)
            interaction = Prompt.query.get(interaction_id)
            interaction.num_of_call = interaction.num_of_call +1
            interaction.response = quick_response
            db.session.commit()
            if is_detailed:
                chunks_to_pass = related_chunks[1:3]
                def handle_detailed(interaction_id, chunks_to_pass, query):
                    with app.app_context():
                        try:
                            detailed_response = get_detailed_response(chunks_to_pass, query)
                            interaction = Prompt.query.get(interaction_id)
                            interaction.detailed_response = detailed_response
                            interaction.is_detailed = True
                            db.session.commit()
                        except Exception as e:
                            db.session.rollback()
                            print("Detailed failed:", e)
                executor.submit(handle_detailed, interaction_id, chunks_to_pass, query)
    new_exchange = Exchange(input = prompt, quick_output = quick_response)
    db.session.add(new_exchange)
    db.session.commit()
    ran = random.choice(response_starting_messages)
    return jsonify({
        "response": ran + str(quick_response),
        "interaction_id": interaction_id,
        "detailed_running": is_detailed
    })
@app.route('/get_detailed/<int:prompt_id>')
def get_detailed(prompt_id):
    interaction = Prompt.query.get(prompt_id)
    return jsonify({"detailed":interaction.detailed_response})
if __name__ == "__main__":
    app.run(debug=True)