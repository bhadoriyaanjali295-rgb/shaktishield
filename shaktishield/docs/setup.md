# 9. Setup and Initialisation

Need: Python 3.10 or newer.

Open a terminal in `shaktishield/backend`.

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac or Linux
pip install -r requirements.txt
python run.py
```
Open http://127.0.0.1:5000. The database and the model are created on the first run.

## For email alerts
Copy `.env.example` to `.env` and fill it in. A Gmail app password needs 2-Step Verification.
Make a secret key: `python -c "import secrets; print(secrets.token_hex(32))"`
Without `.env`, SOS shows "Alert NOT sent", and you are logged out when the server restarts.

## Tests and retraining
```bash
python -m pytest
python -m ml.train
```
