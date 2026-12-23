
import os
import sqlite3
import joblib
from pathlib import Path
from datetime import datetime
from functools import wraps

from flask import (
    Flask, request, redirect, session, flash,
    render_template_string, jsonify, abort
)
from werkzeug.security import (
    generate_password_hash, check_password_hash
)
from markupsafe import Markup, escape


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

BASE = Path(__file__).resolve().parent
INSTANCE = BASE / "instance"
INSTANCE.mkdir(exist_ok=True)

DB = INSTANCE / "shaktishield.db"

app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "local-demo-key-change-before-deployment"
)


# ==========================================
# LOAD TRAINED AI/ML MODEL
# ==========================================

MODEL_PATH = BASE / "safety_model.joblib"

safety_model = None

if MODEL_PATH.exists():
    try:
        safety_model = joblib.load(MODEL_PATH)
        print("ShaktiShield AI ML Model Loaded Successfully!")
    except Exception as error:
        print("ML Model Loading Error:", error)
else:
    print("ML Model not found. Train it first.")


# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db


# ==========================================
# 3. DATABASE TABLES
# ==========================================

with connect() as db:
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            created TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
    """)


# ==========================================
# 4. MAIN WEBSITE DESIGN
# ==========================================

BASE_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1.0">

    <title>{{ title }} | ShaktiShield AI</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            background: #fff7fb;
            color: #302437;
            font-family: Arial, sans-serif;
        }

        nav {
            background: #fff;
            padding: 18px 7%;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            flex-wrap: wrap;
            border-bottom: 1px solid #f2dce8;
            position: sticky;
            top: 0;
        }

        nav a {
            color: #8d2459;
            text-decoration: none;
            margin: 0 8px;
            font-weight: bold;
        }

        .brand {
            font-size: 21px;
            color: #bd286c;
        }

        main {
            max-width: 1100px;
            margin: 35px auto;
            padding: 0 20px;
            min-height: 70vh;
        }

        .hero {
            padding: 55px 35px;
            background: linear-gradient(130deg, #ffe0ee, #fff0f7);
            border-radius: 25px;
        }

        h1 {
            font-size: 40px;
            color: #8d2459;
            margin: 10px 0;
        }

        h2 {
            color: #8d2459;
        }

        p {
            line-height: 1.6;
            color: #716575;
        }

        .grid {
            display: grid;
            grid-template-columns:
                repeat(auto-fit, minmax(240px, 1fr));
            gap: 18px;
            margin: 22px 0;
        }

        .card {
            background: #fff;
            border: 1px solid #f1dce7;
            padding: 23px;
            border-radius: 17px;
            box-shadow: 0 8px 25px #7d315010;
        }

        .btn,
        button {
            display: inline-block;
            background: #bd286c;
            color: #fff;
            border: 0;
            border-radius: 9px;
            padding: 12px 17px;
            text-decoration: none;
            cursor: pointer;
            font-weight: bold;
            margin: 5px 3px;
        }

        .alt {
            background: #fbe5ef;
            color: #8d2459;
        }

        .danger {
            background: #c62845;
        }

        input,
        textarea,
        select {
            display: block;
            width: 100%;
            padding: 12px;
            margin: 8px 0 15px;
            border: 1px solid #e8cfdd;
            border-radius: 8px;
            font-size: 15px;
        }

        label {
            font-weight: bold;
            font-size: 14px;
        }

        .notice {
            padding: 12px;
            background: #fce5ee;
            border-radius: 9px;
            margin: 10px 0;
        }

        small {
            color: #847987;
        }

        .item {
            border-top: 1px solid #f1dce7;
            padding: 12px 0;
            overflow-wrap: anywhere;
        }

        footer {
            text-align: center;
            padding: 25px;
            color: #887b89;
            border-top: 1px solid #f1dce7;
        }

        @media (max-width: 600px) {
            nav {
                display: block;
            }

            nav div {
                margin-top: 12px;
            }

            h1 {
                font-size: 31px;
            }
        }
    </style>
</head>

<body>

    <nav>
        <a class="brand" href="/">
            🛡️ ShaktiShield AI
        </a>

        <div>
            <a href="/">Home</a>

            {% if session.get('user_id') %}
                <a href="/dashboard">Dashboard</a>
                <a href="/reports">Reports</a>

                {% if session.get('admin') %}
                    <a href="/admin">Admin</a>
                {% endif %}

                <a href="/logout">Logout</a>

            {% else %}
                <a href="/login">Login</a>
                <a href="/register">Register</a>
            {% endif %}
        </div>
    </nav>

    <main>
        {% for category, message in
            get_flashed_messages(with_categories=true) %}
            <div class="notice">{{ message }}</div>
        {% endfor %}

        {{ body }}
    </main>

    <footer>
        ShaktiShield AI — Your Safety, Our Priority —
        India Emergency: 112
    </footer>

</body>
</html>
"""


# ==========================================
# 5. PAGE RENDERING FUNCTION
# ==========================================

def page(title, body):
    return render_template_string(
        BASE_HTML,
        title=title,
        body=Markup(body)
    )


# ==========================================
# 6. LOGIN REQUIRED DECORATOR
# ==========================================

def login_required(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        if not session.get("user_id"):
            flash("Please log in first.")
            return redirect("/login")

        return func(*args, **kwargs)

    return wrapper


# ==========================================
# 7. HOME PAGE
# ==========================================

@app.route("/")
def home():

    body = """
    <section class="hero">

        <small>SAFETY | SUPPORT | EMPOWERMENT</small>

        <h1>
            Your Safety,<br>
            Our Priority.
        </h1>

        <p>
            A digital safety companion to help you connect
            with trusted people, record incidents and find
            general safety guidance.
        </p>

        <a class="btn" href="/register">Get Started</a>
        <a class="btn alt" href="/login">Login</a>

        <p>
            <b>
                In immediate danger in India, call 112.
            </b>
        </p>

    </section>

    <h2>Safety Tools in One Place</h2>

    <div class="grid">

        <div class="card">
            <h2>🛡️ Trusted Contacts</h2>
            <p>Save important emergency contact details.</p>
        </div>

        <div class="card">
            <h2>🚨 Emergency Support</h2>
            <p>Quick access to India's emergency number 112.</p>
        </div>

        <div class="card">
            <h2>📝 Incident Reports</h2>
            <p>Save incident records in your account.</p>
        </div>

        <div class="card">
            <h2>🤖 Safety Assistant</h2>
            <p>Get general safety suggestions.</p>
        </div>

    </div>
    """

    return page("Home", body)


# ==========================================
# 8. USER REGISTRATION
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or len(password) < 8:

            flash(
                "Enter all details. Password must have "
                "at least 8 characters."
            )

        else:

            try:

                with connect() as db:

                    cursor = db.execute(
                        """
                        INSERT INTO users(name, email, password)
                        VALUES (?, ?, ?)
                        """,
                        (
                            name,
                            email,
                            generate_password_hash(password)
                        )
                    )

                    user_id = cursor.lastrowid

                session.clear()

                session.update(
                    user_id=user_id,
                    name=name,
                    email=email,
                    admin=(
                        email ==
                        os.environ.get("ADMIN_EMAIL", "").strip().lower()
                    )
                )

                return redirect("/dashboard")

            except sqlite3.IntegrityError:

                flash("This email is already registered.")

    body = """
    <div class="card" style="max-width:480px; margin:auto">

        <h1>Create Account</h1>

        <form method="post">

            <label>Name</label>
            <input name="name" required>

            <label>Email</label>
            <input name="email" type="email" required>

            <label>Password (minimum 8 characters)</label>
            <input name="password"
                   type="password"
                   minlength="8"
                   required>

            <button>Create Account</button>

        </form>

    </div>
    """

    return page("Register", body)


# ==========================================
# 9. USER LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        with connect() as db:

            user = db.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,)
            ).fetchone()

        if user and check_password_hash(user["password"], password):

            session.clear()

            session.update(
                user_id=user["id"],
                name=user["name"],
                email=email,
                admin=(
                    email ==
                    os.environ.get("ADMIN_EMAIL", "").strip().lower()
                )
            )

            return redirect("/dashboard")

        flash("Incorrect email or password.")

    body = """
    <div class="card" style="max-width:460px; margin:auto">

        <h1>Login</h1>

        <form method="post">

            <label>Email</label>
            <input type="email" name="email" required>

            <label>Password</label>
            <input type="password" name="password" required>

            <button>Login</button>

        </form>

    </div>
    """

    return page("Login", body)


# ==========================================
# 10. USER LOGOUT
# ==========================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


# ==========================================
# 11. USER DASHBOARD
# ==========================================

@app.route("/dashboard")
@login_required
def dashboard():

    with connect() as db:

        contacts = db.execute(
            """
            SELECT * FROM contacts
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (session["user_id"],)
        ).fetchall()

        reports = db.execute(
            """
            SELECT * FROM reports
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 5
            """,
            (session["user_id"],)
        ).fetchall()

    # Trusted contacts display
    contact_html = "".join(
        f"""
        <div class="item">
            <b>{escape(row["name"])}</b>
            — {escape(row["phone"])}

            <form method="post"
                  action="/contact/delete/{row['id']}"
                  style="display:inline">

                <button class="alt">Delete</button>

            </form>
        </div>
        """
        for row in contacts
    ) or "<p>No contacts added yet.</p>"

    # Recent reports display
    report_html = "".join(
        f"""
        <div class="item">
            <b>{escape(row["category"])}</b>
            — {escape(row["created"])}
        </div>
        """
        for row in reports
    ) or "<p>No reports yet.</p>"

    safe_name = escape(session.get("name", "User"))

    body = f"""
    <h1>Hello, {safe_name}!</h1>

    <div class="grid">

        <section class="card">

            <h2>🚨 Emergency Support</h2>

            <p>
                For immediate danger in India,
                call emergency services.
            </p>

            <a class="btn danger" href="tel:112">
                CALL 112
            </a>

            <p>
                <small>
                    This button opens your device's call option.
                    It does not send an automatic alert.
                </small>
            </p>

        </section>

        <section class="card">

            <h2>📍 Share Location</h2>

            <button type="button" onclick="getLocation()">
                Get My Location
            </button>

            <p id="locationStatus">
                Your browser will ask permission to access
                your location.
            </p>

        </section>

        <section class="card">

            <h2>🤖 Safety Assistant</h2>

            <form id="chat">

                <input id="q"
                       placeholder="Ask a safety question"
                       required>

                <button>Ask</button>

            </form>

            <p id="answer" aria-live="polite"></p>

        </section>

        <section class="card">

            <h2>➕ Add Emergency Contact</h2>

            <form method="post" action="/contact/add">

                <input name="name"
                       placeholder="Contact name"
                       required>

                <input name="phone"
                       placeholder="Phone number"
                       required>

                <button>Save Contact</button>

            </form>

        </section>

    </div>

    <section class="card">

        <h2>🛡️ My Trusted Contacts</h2>

        {contact_html}

    </section>

    <section class="card">

        <h2>📝 Recent Reports</h2>

        {report_html}

        <a class="btn" href="/reports">
            Manage Reports
        </a>

    </section>

    <script>

    function getLocation() {{

        const status =
            document.getElementById("locationStatus");

        if (!navigator.geolocation) {{

            status.textContent =
                "Geolocation is not supported.";

            return;
        }}

        status.textContent =
            "Requesting location permission...";

        navigator.geolocation.getCurrentPosition(

            position => {{

                const url =
                    "https://www.openstreetmap.org/?mlat=" +
                    position.coords.latitude +
                    "&mlon=" +
                    position.coords.longitude;

                status.innerHTML =
                    '<a target="_blank" rel="noopener" href="' +
                    url +
                    '">Open my location on OpenStreetMap</a>';
            }},

            () => {{

                status.textContent =
                    "Location permission denied or unavailable.";
            }}
        );
    }}

    document.getElementById("chat").onsubmit =
        async event => {{

            event.preventDefault();

            const answer =
                document.getElementById("answer");

            answer.textContent = "Please wait...";

            try {{

                const response = await fetch("/assistant", {{

                    method: "POST",

                    headers: {{
                        "Content-Type": "application/json"
                    }},

                    body: JSON.stringify({{
                        message: document.getElementById("q").value
                    }})
                }});

                const data = await response.json();

                answer.textContent = data.reply;

            }} catch (error) {{

                answer.textContent =
                    "Unable to get a response right now.";
            }}
        }};

    </script>
    """

    return page("Dashboard", body)


# ==========================================
# 12. ADD EMERGENCY CONTACT
# ==========================================

@app.route("/contact/add", methods=["POST"])
@login_required
def add_contact():

    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()

    if name and phone:

        with connect() as db:

            db.execute(
                """
                INSERT INTO contacts(user_id, name, phone)
                VALUES (?, ?, ?)
                """,
                (session["user_id"], name, phone)
            )

        flash("Contact saved.")

    else:

        flash("Enter a contact name and phone number.")

    return redirect("/dashboard")


# ==========================================
# 13. DELETE EMERGENCY CONTACT
# ==========================================

@app.route("/contact/delete/<int:contact_id>", methods=["POST"])
@login_required
def delete_contact(contact_id):

    with connect() as db:

        db.execute(
            """
            DELETE FROM contacts
            WHERE id = ? AND user_id = ?
            """,
            (contact_id, session["user_id"])
        )

    flash("Contact deleted.")

    return redirect("/dashboard")


# ==========================================
# 14. AI/ML SAFETY ASSISTANT
# ==========================================

SAFETY_REPLIES = {

    "emergency": (
        "If you are in immediate danger, move to a safer "
        "place if possible and call 112 in India. "
        "Contact someone you trust. This website cannot "
        "dispatch help or send automatic alerts."
    ),

    "travel": (
        "For safer travel, share your trip details with "
        "someone you trust, verify the vehicle and driver, "
        "keep your phone charged and choose well-lit routes."
    ),

    "cyber": (
        "Preserve evidence such as messages and screenshots. "
        "Do not share passwords, OTPs or financial information. "
        "Block and report suspicious accounts. In India, "
        "you can report cybercrime at cybercrime.gov.in."
    ),

    "harassment": (
        "Your safety matters. Move to a safer place if possible. "
        "Keep records of incidents if it is safe to do so, "
        "and tell someone you trust. Consider contacting "
        "the appropriate authorities."
    ),

    "general": (
        "Keep emergency contacts accessible, stay aware of "
        "your surroundings, plan your journeys and learn "
        "how to contact local emergency services. "
        "In India, the emergency number is 112."
    )
}


@app.route("/assistant", methods=["POST"])
@login_required
def assistant():

    data = request.get_json(silent=True) or {}

    question = str(data.get("message", "")).strip()

    if not question:

        return jsonify(
            reply="Please enter your safety question.",
            category="unknown"
        ), 400

    if len(question) > 1000:

        return jsonify(
            reply="Please keep your question under 1000 characters.",
            category="unknown"
        ), 400

    if safety_model is None:

        return jsonify(
            reply="The ML model is not available. Please train it first.",
            category="unknown"
        ), 503

    question_lower = question.lower()

    # Emergency phrases receive priority over ML classification.
    emergency_phrases = [
        "i am in danger",
        "i am being attacked",
        "someone is attacking me",
        "someone is hurting me",
        "someone is threatening me",
        "i need urgent help",
        "there is an emergency",
        "i am trapped",
        "i feel unsafe right now"
    ]

    if any(
        phrase in question_lower
        for phrase in emergency_phrases
    ):

        category = "emergency"

        confidence = 1.0

    else:

        # Predict the category using the trained ML model.
        probabilities = safety_model.predict_proba(
            [question]
        )[0]

        best_index = probabilities.argmax()

        confidence = float(probabilities[best_index])

        category = safety_model.classes_[best_index]

        # Use general guidance for uncertain predictions.
        if confidence < 0.40:

            category = "general"

    reply = SAFETY_REPLIES.get(
        category,
        SAFETY_REPLIES["general"]
    )

    return jsonify(
        reply=reply,
        category=category,
        confidence=round(confidence, 2)
    )


# ==========================================
# 15. INCIDENT REPORTS
# ==========================================

@app.route("/reports", methods=["GET", "POST"])
@login_required
def reports():

    if request.method == "POST":

        category = request.form.get(
            "category", ""
        ).strip()

        description = request.form.get(
            "description", ""
        ).strip()

        if category and description:

            with connect() as db:

                db.execute(
                    """
                    INSERT INTO reports(
                        user_id, category, description, created
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        session["user_id"],
                        category,
                        description,
                        datetime.now().strftime("%Y-%m-%d %H:%M")
                    )
                )

            flash(
                "Report saved. This does not notify the authorities."
            )

            return redirect("/reports")

        flash("Complete all required fields.")

    with connect() as db:

        rows = db.execute(
            """
            SELECT * FROM reports
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (session["user_id"],)
        ).fetchall()

    items = "".join(
        f"""
        <div class="item">

            <b>{escape(row["category"])}</b>

            <p>{escape(row["description"])}</p>

            <small>{escape(row["created"])}</small>

            <form method="post"
                  action="/report/delete/{row['id']}"
                  style="display:inline">

                <button class="alt">Delete</button>

            </form>

        </div>
        """
        for row in rows
    ) or "<p>No reports saved.</p>"

    body = f"""
    <div class="grid">

        <section class="card">

            <h1>New Incident Report</h1>

            <form method="post">

                <label>Category</label>

                <select name="category" required>

                    <option value="">Select</option>
                    <option>Harassment</option>
                    <option>Stalking</option>
                    <option>Unsafe Location</option>
                    <option>Online Safety</option>
                    <option>Other</option>

                </select>

                <label>Description</label>

                <textarea name="description"
                          required
                          rows="5"></textarea>

                <button>Save Report</button>

            </form>

            <small>
                Saving a report here does not notify authorities.
            </small>

        </section>

        <section class="card">

            <h2>My Reports</h2>

            {items}

        </section>

    </div>
    """

    return page("Reports", body)


# ==========================================
# 16. DELETE INCIDENT REPORT
# ==========================================

@app.route("/report/delete/<int:report_id>", methods=["POST"])
@login_required
def delete_report(report_id):

    with connect() as db:

        db.execute(
            """
            DELETE FROM reports
            WHERE id = ? AND user_id = ?
            """,
            (report_id, session["user_id"])
        )

    flash("Report deleted.")

    return redirect("/reports")


# ==========================================
# 17. ADMIN DASHBOARD
# ==========================================

@app.route("/admin")
@login_required
def admin():

    if not session.get("admin"):
        abort(403)

    with connect() as db:

        users = db.execute(
            """
            SELECT name, email
            FROM users
            ORDER BY id DESC
            """
        ).fetchall()

        reports = db.execute(
            """
            SELECT reports.*,
                   users.name AS person
            FROM reports
            JOIN users ON users.id = reports.user_id
            ORDER BY reports.id DESC
            """
        ).fetchall()

    user_html = "".join(
        f"""
        <div class="item">
            {escape(user["name"])}
            — {escape(user["email"])}
        </div>
        """
        for user in users
    ) or "<p>No users.</p>"

    report_html = "".join(
        f"""
        <div class="item">

            <b>{escape(row["person"])}</b>
            — {escape(row["category"])}

            <p>{escape(row["description"])}</p>

        </div>
        """
        for row in reports
    ) or "<p>No reports.</p>"

    body = f"""
    <h1>Administrator Dashboard</h1>

    <div class="grid">

        <section class="card">

            <h2>Users ({len(users)})</h2>

            {user_html}

        </section>

        <section class="card">

            <h2>Reports ({len(reports)})</h2>

            {report_html}

        </section>

    </div>
    """

    return page("Admin", body)


# ==========================================
# 18. ERROR HANDLING
# ==========================================

@app.errorhandler(403)
def forbidden(error):

    return page(
        "Access Denied",
        """
        <h1>403 - Access Denied</h1>
        <a class="btn" href="/dashboard">
            Back to Dashboard
        </a>
        """
    ), 403


@app.errorhandler(404)
def not_found(error):

    return page(
        "Not Found",
        """
        <h1>404 - Page Not Found</h1>
        <a class="btn" href="/">
            Return Home
        </a>
        """
    ), 404


# ==========================================
# 19. ADMIN BLUEPRINT REGISTRATION
# ==========================================

from admin.routes import admin_bp

app.register_blueprint(admin_bp)


# ==========================================
# 20. RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
