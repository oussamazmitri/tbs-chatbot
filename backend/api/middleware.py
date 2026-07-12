from flask import Flask, request, jsonify, stream_with_context, Response, Blueprint
from werkzeug.security import generate_password_hash, check_password_hash
from services.utils import generate_session_token
from database.db import db
from database.models import User, Session
from config import response_starting_messages
import random
import time
from datetime import datetime, timedelta
from flask_limiter import Limiter
from concurrent.futures import ThreadPoolExecutor
from flask_limiter.util import get_remote_address
from services.cache_service import load_cache
import numpy as np
import faiss
import json

middleware_bl = Blueprint("middelware", __name__)

@middleware_bl.route('/login', methods = ['POST'])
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

