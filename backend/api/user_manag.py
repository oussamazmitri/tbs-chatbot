from flask import Flask, request, jsonify, stream_with_context, Response, Blueprint
from werkzeug.security import generate_password_hash, check_password_hash
from database.db import db
from database.models import User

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


user_bl = Blueprint("user_manag", __name__)

@user_bl.route('/register', methods = ['POST'])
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