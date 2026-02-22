from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os
from utils import query_normalizer, query_embedding
from RAG_service import get_related_chunks
from llm import get_response
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    username = db.Column(db.String(50), unique = True, nullable = False)
    email = db.Column(db.String(120), unique = True, nullable = False)
    password = db.Column(db.String(120), nullable = False)

class Prompt(db.Model):
    id = db.Column(db.Integer,unique = True, primary_key = True)
    prompt = db.Column(db.Text)
    response = db.Column(db.Text)
    chunk_used = db.Column(db.String(50))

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
    return jsonify({"message": "login successful"}), 200

@app.route('/enter_prompt', methods = ['POST'])
def enter_prompt():
    ids = []
    data = request.get_json()
    prompt = data.get('prompt')
    if not prompt:
        return jsonify({"error": "empty prompt provided"}),400
    query = query_normalizer(prompt)
    query_vector = query_embedding(query)
    related_chunks = get_related_chunks(query_vector)
    for chunk in related_chunks:
        ids.append(str(chunk['id']))
    ids = ",".join(ids)
    response = get_response(related_chunks, prompt)
    new_session = Prompt(prompt = prompt, response = response, chunk_used = str(ids))
    db.session.add(new_session)
    db.session.commit()
    return jsonify ({"response": response})

if __name__ == "__main__":
    app.run(debug=True)

