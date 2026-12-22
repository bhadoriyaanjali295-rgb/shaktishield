# 3. Architecture

```
Browser (HTML, CSS, JavaScript)
        |  HTTPS, JSON
Flask app (Python)
   |          |              |
SQLite     ML model      Email (SMTP)
           (scikit-learn)
MCP server (separate script) --> same ML model and helpline list
```

## Technology
| Part | Choice | Why |
|---|---|---|
| Backend | Python, Flask | Easy for students |
| Database | SQLite | No server to install |
| AI/ML | TF-IDF + Logistic Regression | Small, fast, easy to explain |
| Email | Gmail SMTP with an app password | Free for a demo |
| Frontend | HTML, CSS, JavaScript | No framework needed |

## Folders
```
shaktishield/
  backend/
    app/           __init__.py, auth.py, contacts.py, sos.py, mailer.py, db.py, utils.py, schema.sql
    ml/            data.csv, train.py, predict.py
    tests/         test_app.py
    run.py  mcp_server.py  requirements.txt  .env.example
  frontend/        index.html, style.css, app.js
  docs/
```
The frontend talks to the backend only through `/api`. Flask serves the frontend files, so you run one server.

## Key decision
SOS does not depend on the AI model. If the model breaks, the alert still goes.
