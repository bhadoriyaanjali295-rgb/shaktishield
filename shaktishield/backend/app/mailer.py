import os
import smtplib
from email.message import EmailMessage


def send_alert(to, name, link):
    msg = EmailMessage()
    msg["Subject"] = f"SOS: {' '.join(name.split())} needs help"
    msg["From"] = os.environ["MAIL_USER"]
    msg["To"] = to
    where = link or "Location not available"
    msg.set_content(f"{name} pressed SOS.\n{where}\nCall now. Emergency: 112")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as server:
        server.login(os.environ["MAIL_USER"], os.environ["MAIL_APP_PASSWORD"])
        server.send_message(msg)
