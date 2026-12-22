from flask import Blueprint, jsonify
from flask_login import current_user, login_required

from . import limiter
from .admin import admin_required
from .db import get_db
from .sos import number
from .utils import body, text

bp = Blueprint("incidents", __name__)
KINDS = ("Harassment", "Stalking", "Online abuse", "Unsafe place", "Other")


@bp.get("/incidents")
@login_required
def my_reports():
    rows = get_db().execute("""SELECT kind, place, description, status, created_at FROM incidents
                               WHERE user_id = ? ORDER BY id DESC""", (current_user.id,)).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.post("/incidents")
@login_required
@limiter.limit("10 per hour")
def add_report():
    data = body()
    kind, description = text(data, "kind"), text(data, "description", 1000)
    if kind not in KINDS or not description:
        return jsonify(error="Choose a type and write what happened"), 400
    lat, lng = number(data.get("latitude"), 90), number(data.get("longitude"), 180)
    if lat is None or lng is None:
        lat = lng = None
    db = get_db()
    db.execute("""INSERT INTO incidents (user_id, kind, place, description, latitude, longitude)
                  VALUES (?, ?, ?, ?, ?, ?)""",
               (current_user.id, kind, text(data, "place", 200), description, lat, lng))
    db.commit()
    return jsonify(ok=True), 201


@bp.get("/admin/incidents")
@admin_required
def all_reports():
    rows = get_db().execute("""SELECT i.id, u.name, u.email, i.kind, i.place, i.description,
                                      i.latitude, i.longitude, i.status, i.created_at
                               FROM incidents i JOIN users u ON u.id = i.user_id
                               ORDER BY i.id DESC LIMIT 100""").fetchall()
    return jsonify([dict(r) for r in rows])


@bp.put("/admin/incidents/<int:report_id>")
@admin_required
def set_status(report_id):
    status = text(body(), "status")
    if status not in ("new", "reviewing", "resolved"):
        return jsonify(error="Unknown status"), 400
    db = get_db()
    cur = db.execute("UPDATE incidents SET status = ? WHERE id = ?", (status, report_id))
    db.commit()
    return (jsonify(ok=True), 200) if cur.rowcount else (jsonify(error="Not found"), 404)
