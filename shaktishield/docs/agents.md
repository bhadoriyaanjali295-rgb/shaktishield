# 6. AGENTS.md (rules for AI coding assistants)

## Project
ShaktiShield AI: a women's safety web app for a college project. Python, Flask, SQLite, scikit-learn.

## Commands (run inside `backend`)
- Run: `python run.py`
- Train model: `python -m ml.train`
- Test: `python -m pytest`

## Rules
1. Keep code simple; a student must be able to explain every line
2. Never put passwords or keys in code; use `.env`
3. Always use `?` placeholders in SQL
4. Every data query must filter by the logged-in user's id
5. SOS must never depend on the AI model
6. The AI model must never send an alert by itself
7. Never tell the user an alert was sent unless the email server accepted it
8. Tests must not send real email
9. Add a test with each feature
