# 1. Project Requirements: ShaktiShield AI

## Problem
In an emergency, a woman may have no time to call several people and explain where she is.

## Goal
A web app that alerts trusted contacts with her location in one tap, and uses a simple AI model to spot messages that sound like danger.

## Users
- **User:** registers, adds contacts, sends SOS
- **Trusted contact:** receives the alert by email (no account needed)

## Must have (version 1)
1. Register, log in, log out
2. Add, edit and delete up to 5 trusted contacts
3. SOS button with a 5 second cancel countdown
4. Email alert with a Google Maps location link
5. AI check: is a typed message "distress" or "safe"?
6. Helplines page: 112 (emergency), 181 (women helpline)

## Good to have (version 2)
- Safety check-in timer: alerts contacts if not cancelled in time
- Alert history
- Telegram alerts
- "Police near me" map link

## Quality needs
- Alert is sent within 10 seconds on a normal connection
- Works on a phone screen
- Passwords are never stored as plain text
- SOS still works if the AI model fails or location is not available

## Limits (say these in your viva)
- A website cannot read location when it is closed
- Email alerts can be delayed or land in spam
- The AI model can be wrong
- This project **does not replace calling 112**

## Success check
A test user registers, adds a contact, presses SOS, and the contact receives the email with the location.
