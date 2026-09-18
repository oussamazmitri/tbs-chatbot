from flask import Flask, request, jsonify, stream_with_context, Response
from flask_migrate import Migrate
from database.db import db
from database.models import Prompt, Exchange, User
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

app = Flask(__name__)
limiter = Limiter(get_remote_address, app =app, default_limits =["10 per minute"] )
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    "connect_args": {"check_same_thread": False}
}
db.init_app(app)
migrate = Migrate(app,db)
with app.app_context():
    db.create_all()
    load_cache()

from api.middleware import middleware_bl
from api.prompt_manag import prompt_bp
from api.user_manag import user_bl

app.register_blueprint(middleware_bl, prefix = '/auth')
app.register_blueprint(prompt_bp, prefix = '/prompt')
app.register_blueprint(user_bl, prefix = '/user')

if __name__ == "__main__":
    app.run(debug=True)