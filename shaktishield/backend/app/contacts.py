from flask import Blueprint, jsonify
from flask_login import current_user, login_required

from .db import get_db
from .utils import body, text, valid_email

bp = Blueprint("contacts", __name__)


def read_contact():
    data = body()
    name, email = text(data, "name"), text(data, "email").lower()
    if not name or not valid_email(email):
        return None
    return name, email, text(data, "phone", 20)


@bp.get("/contacts")
@login_required
def list_contacts():
    rows = get_db().execute("SELECT id, name, email, phone FROM contacts WHERE user_id = ?",
                            (current_user.id,)).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.post("/contacts")
@login_required
def add_contact():
    contact = read_contact()
    if not contact:
        return jsonify(error="Enter a name and a valid email"), 400
    db = get_db()
    count = db.execute("SELECT COUNT(*) FROM contacts WHERE user_id = ?",
                       (current_user.id,)).fetchone()[0]
    if count >= 5:
        return jsonify(error="You can add only 5 contacts"), 400
    db.execute("INSERT INTO contacts (user_id, name, email, phone) VALUES (?, ?, ?, ?)",
               (current_user.id, *contact))
    db.commit()
    return jsonify(ok=True), 201


@bp.put("/contacts/<int:contact_id>")
@login_required
def edit_contact(contact_id):
    contact = read_contact()
    if not contact:
        return jsonify(error="Enter a name and a valid email"), 400
    db = get_db()
    cur = db.execute("UPDATE contacts SET name = ?, email = ?, phone = ? WHERE id = ? AND user_id = ?",
                     (*contact, contact_id, current_user.id))
    db.commit()
    return (jsonify(ok=True), 200) if cur.rowcount else (jsonify(error="Not found"), 404)


@bp.delete("/contacts/<int:contact_id>")
@login_required
def delete_contact(contact_id):
    db = get_db()
    cur = db.execute("DELETE FROM contacts WHERE id = ? AND user_id = ?",
                     (contact_id, current_user.id))
    db.commit()
    return (jsonify(ok=True), 200) if cur.rowcount else (jsonify(error="Not found"), 404)
