"""Creates the Flask app. The backend is a JSON API; it also serves ../frontend."""
import os
import secrets
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_login import LoginManager
from flask_wtf.csrf import CSRFError, CSRFProtect, generate_csrf

from .db import close_db, init_db

BACKEND = Path(__file__).resolve().parent.parent
FRONTEND = BACKEND.parent / "frontend"

login_manager = LoginManager()
csrf = CSRFProtect()
limiter = Limiter(get_remote_address, storage_uri="memory://")


def create_app(config=None):
    load_dotenv(BACKEND / ".env")
    app = Flask(__name__, static_folder=str(FRONTEND), static_url_path="")
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        DATABASE=str(BACKEND / "shaktishield.db"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=16 * 1024,
    )
    app.config.update(config or {})

    login_manager.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)
    app.teardown_appcontext(close_db)

    from . import admin, auth, contacts, incidents, sos
    for module in (admin, auth, contacts, incidents, sos):
        app.register_blueprint(module.bp, url_prefix="/api")

    @app.get("/")
    def home():
        return app.send_static_file("index.html")

    @app.get("/api/csrf")
    def csrf_token():
        return jsonify(token=generate_csrf())

    @login_manager.unauthorized_handler
    def unauthorized():
        return jsonify(error="Please log in"), 401

    @app.errorhandler(CSRFError)
    def bad_token(_e):
        return jsonify(error="Page expired. Refresh and try again"), 400

    @app.errorhandler(429)
    def too_many(_e):
        return jsonify(error="Too many tries. In danger, call 112 now"), 429

    with app.app_context():
        init_db()
    return app
