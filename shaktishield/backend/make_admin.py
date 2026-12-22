"""Make a registered user an admin. Run: python make_admin.py you@example.com"""
import sys

from app import create_app
from app.db import get_db

if len(sys.argv) != 2:
    raise SystemExit("Use: python make_admin.py you@example.com")

with create_app().app_context():
    db = get_db()
    row = db.execute("SELECT id FROM users WHERE email = ?", (sys.argv[1].strip().lower(),)).fetchone()
    if not row:
        raise SystemExit("No user with this email. Register on the website first.")
    db.execute("INSERT OR IGNORE INTO admins (user_id) VALUES (?)", (row["id"],))
    db.commit()
    print("Done. Refresh the website to see the admin dashboard.")
