
from flask import Blueprint, render_template, session, redirect, url_for, abort, request, flash
from functools import wraps

import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DB = BASE / "instance" / "shaktishield.db"

def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return redirect("/login")

        if not session.get("admin"):
            abort(403)

        return func(*args, **kwargs)

    return wrapper


@admin_bp.route("/")
@admin_required
def dashboard():
    with connect() as db:
        total_users = db.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        total_reports = db.execute(
            "SELECT COUNT(*) FROM reports"
        ).fetchone()[0]

        categories = db.execute("""
            SELECT category, COUNT(*) AS total
            FROM reports
            GROUP BY category
            ORDER BY total DESC
        """).fetchall()

        recent_reports = db.execute("""
            SELECT reports.*, users.name AS person
            FROM reports
            JOIN users ON users.id = reports.user_id
            ORDER BY reports.id DESC
            LIMIT 5
        """).fetchall()

    return render_template(
        "admin/dashboard.html",
        total_users=total_users,
        total_reports=total_reports,
        categories=categories,
        recent_reports=recent_reports
    )


@admin_bp.route("/users")
@admin_required
def users():
    with connect() as db:
        all_users = db.execute("""
            SELECT id, name, email
            FROM users
            ORDER BY id DESC
        """).fetchall()

    return render_template(
        "admin/users.html",
        users=all_users
    )


@admin_bp.route("/reports")
@admin_required
def reports():
    with connect() as db:
        all_reports = db.execute("""
            SELECT reports.*, users.name AS person,
                   users.email AS email
            FROM reports
            JOIN users ON users.id = reports.user_id
            ORDER BY reports.id DESC
        """).fetchall()

    return render_template(
        "admin/reports.html",
        reports=all_reports
    )


@admin_bp.route("/delete-report/<int:report_id>", methods=["POST"])
@admin_required
def delete_report(report_id):
    with connect() as db:
        db.execute(
            "DELETE FROM reports WHERE id = ?",
            (report_id,)
        )

    flash("Incident report deleted successfully.", "success")
    return redirect(url_for("admin.reports"))
