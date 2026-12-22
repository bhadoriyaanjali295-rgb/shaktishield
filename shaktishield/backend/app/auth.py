from flask import Blueprint, jsonify
from flask_login import UserMixin, current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from . import limiter, login_manager
from .admin import is_admin
from .db import get_db
from .utils import body, text, valid_email

bp = Blueprint("auth", __name__)


class User(UserMixin):
    def __init__(self, row):
        self.id = row["id"]
        self.name = row["name"]


@login_manager.user_loader
def load_user(user_id):
    row = get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return User(row) if row else None


@bp.post("/register")
@limiter.limit("5 per minute")
def register():
    data = body()
    name, email = text(data, "name"), text(data, "email").lower()
    password = data.get("password")
    if not name or not valid_email(email):
        return jsonify(error="Enter your name and a valid email"), 400
    if not isinstance(password, str) or not 8 <= len(password) <= 128:
        return jsonify(error="Password must be 8 to 128 characters"), 400
    db = get_db()
    if db.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
        return jsonify(error="This email is already registered"), 400
    db.execute("INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
               (name, email, generate_password_hash(password)))
    db.commit()
    return jsonify(ok=True), 201


@bp.post("/login")
@limiter.limit("5 per minute")
def login():
    data = body()
    row = get_db().execute("SELECT * FROM users WHERE email = ?",
                           (text(data, "email").lower(),)).fetchone()
    password = data.get("password")
    if not row or not isinstance(password, str) or not check_password_hash(row["password_hash"], password):
        return jsonify(error="Wrong email or password"), 401
    login_user(User(row))
    return jsonify(name=row["name"])


@bp.post("/logout")
@login_required
def logout():
    logout_user()
    return jsonify(ok=True)


@bp.get("/me")
@login_required
def me():
    return jsonify(name=current_user.name, is_admin=is_admin(current_user.id))


@bp.delete("/account")
@login_required
def delete_account():
    db = get_db()
    db.execute("DELETE FROM users WHERE id = ?", (current_user.id,))
    db.commit()
    logout_user()
    return jsonify(ok=True)
