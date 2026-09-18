from database.db import db
import time
from datetime import datetime
from sqlalchemy import JSON
class User(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    username = db.Column(db.String(50), unique = True, nullable = False)
    email = db.Column(db.String(120), unique = True, nullable = False)
    password = db.Column(db.String(120), nullable = False)
    register_date = db.Column(db.DateTime, default = datetime.utcnow)
    status = db.Column(db.Enum("tbs student", "other university student", "bac student", "other"))
    age = db.Column(db.Integer)

class Session(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    session_token = db.Column(db.String(128), unique  = True)
    created_at = db.Column(db.DateTime, default = datetime.utcnow)
    expires_at = db.Column(db.DateTime)
    last_active = db.Column(db.DateTime)

class Prompt(db.Model):
    id = db.Column(db.Integer,unique = True, primary_key = True)
    general_prompt = db.Column(db.Text)
    short_response = db.Column(db.Text)
    chunk_used = db.Column(JSON)
    is_detailed = db.Column(db.Boolean)
    detailed_response = db.Column(db.Text)
    open_questions = db.Column(JSON)

class Exchange(db.Model):
    id = db.Column(db.Integer, unique = True, primary_key = True)
    general_prompt_id = db.Column(db.Integer, db.ForeignKey("prompt.id"))
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    raw_prompt = db.Column(db.Text)
    normalized_prompt = db.Column(db.Text)
    time = db.Column(db.DateTime, default = datetime.utcnow)
    keywords = db.Column(JSON)
    status = db.Column(db.Enum("follow_up", "message"))