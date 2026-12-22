from flask import Blueprint, jsonify
from flask_login import current_user, login_required

from . import limiter, mailer
from .db import get_db
from .utils import body, text

bp = Blueprint("sos", __name__)


def number(value, limit):
    ok = isinstance(value, (int, float)) and not isinstance(value, bool)
    return value if ok and -limit <= value <= limit else None


@bp.post("/sos")
@login_required
@limiter.limit("5 per minute")
def sos():
    data = body()
    lat, lng = number(data.get("latitude"), 90), number(data.get("longitude"), 180)
    if lat is None or lng is None:
        lat = lng = None
    link = f"https://www.google.com/maps?q={lat},{lng}" if lat is not None else None

    db = get_db()
    people = db.execute("SELECT name, email FROM contacts WHERE user_id = ?",
                        (current_user.id,)).fetchall()
    if not people:
        return jsonify(error="No contacts added. Call 112 now"), 400

    sent, failed = [], []
    for person in people:
        try:
            mailer.send_alert(person["email"], current_user.name, link)
            sent.append(person["name"])
        except Exception as error:  # one bad address must not stop the others
            print("Email failed:", type(error).__name__)
            failed.append(person["name"])

    status = "failed" if not sent else "partial" if failed else "sent"
    db.execute("INSERT INTO alerts (user_id, latitude, longitude, status) VALUES (?, ?, ?, ?)",
               (current_user.id, lat, lng, status))
    db.commit()
    return jsonify(status=status, sent_to=sent, failed=failed, location=link is not None)


@bp.post("/analyze")
@login_required
def analyze():
    message = text(body(), "text", 501)
    if not message or len(message) > 500:
        return jsonify(error="Enter 1 to 500 characters"), 400
    try:
        from ml.predict import predict
        return jsonify(predict(message))
    except Exception as error:
        print("Model failed:", type(error).__name__)
        return jsonify(error="Checker not available. SOS still works"), 500
