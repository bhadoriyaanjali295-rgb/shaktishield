from functools import wraps

from flask import Blueprint, jsonify
from flask_login import current_user, login_required

from .db import get_db

bp = Blueprint("admin", __name__)


def is_admin(user_id):
    return get_db().execute("SELECT 1 FROM admins WHERE user_id = ?", (user_id,)).fetchone() is not None


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if not is_admin(current_user.id):
            return jsonify(error="Admins only"), 403
        return view(*args, **kwargs)
    return wrapped


@bp.get("/admin/summary")
@admin_required
def summary():
    db = get_db()

    def count(sql):
        return db.execute(sql).fetchone()[0]

    users = db.execute("""SELECT u.name, u.email, COUNT(c.id) AS contacts FROM users u
                          LEFT JOIN contacts c ON c.user_id = u.id
                          GROUP BY u.id ORDER BY u.id DESC LIMIT 50""").fetchall()
    # Exact locations are not shown to admins, to protect users' privacy
    alerts = db.execute("""SELECT u.name, a.status, a.created_at FROM alerts a
                           JOIN users u ON u.id = a.user_id
                           ORDER BY a.id DESC LIMIT 20""").fetchall()
    return jsonify(
        totals={"Users": count("SELECT COUNT(*) FROM users"),
                "Contacts": count("SELECT COUNT(*) FROM contacts"),
                "SOS alerts": count("SELECT COUNT(*) FROM alerts"),
                "Failed alerts": count("SELECT COUNT(*) FROM alerts WHERE status = 'failed'")},
        users=[dict(r) for r in users],
        alerts=[dict(r) for r in alerts])
