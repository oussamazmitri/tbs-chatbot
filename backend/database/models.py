from db import db
import time

class User(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    username = db.Column(db.String(50), unique = True, nullable = False)
    email = db.Column(db.String(120), unique = True, nullable = False)
    password = db.Column(db.String(120), nullable = False)
    register_date = db.Column(db.DateTime, default = time.time())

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