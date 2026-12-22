# 13. Integrations

| Service | Use | Cost | When |
|---|---|---|---|
| Browser Geolocation | Current location | Free | Version 1 |
| Gmail SMTP | Email alerts | Free, with daily limits | Version 1 |
| Google Maps link | Show location | Free | Version 1 |
| Telegram Bot | Faster alerts | Free | Version 2 |
| SMS service | Text alerts | Usually paid | Version 2 |

Map link: `https://www.google.com/maps?q=LATITUDE,LONGITUDE`

## Email sender (`backend/app/mailer.py`)
```python
import os, smtplib
from email.message import EmailMessage

def send_alert(to, name, link):
    msg = EmailMessage()
    msg["Subject"] = f"SOS: {name} needs help"
    msg["From"] = os.environ["MAIL_USER"]
    msg["To"] = to
    where = link or "Location not available"
    msg.set_content(f"{name} pressed SOS.\n{where}\nCall her now. Emergency: 112")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as server:
        server.login(os.environ["MAIL_USER"], os.environ["MAIL_APP_PASSWORD"])
        server.send_message(msg)
```
