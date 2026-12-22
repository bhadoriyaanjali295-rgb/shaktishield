# 11. Authentication and Security

## Authentication
- Hash passwords with `generate_password_hash` from Werkzeug; check with `check_password_hash`
- Password of at least 8 characters
- Use Flask-Login for sessions
- Same error for wrong email and wrong password

## Security checklist
- [ ] CSRF protection (Flask-WTF)
- [ ] Cookies: HttpOnly, SameSite=Lax, Secure when online
- [ ] SQL placeholders only
- [ ] Each user can open only their own data
- [ ] Rate limits: login 5 per minute, SOS 5 per minute
- [ ] When SOS is limited, the screen still says to call 112
- [ ] Check all input length and format
- [ ] Secrets only in `.env`
- [ ] `debug=False` when online
- [ ] HTTPS when online (phone browsers need it for location)

## Privacy
- Read location only when SOS is pressed
- Do not log message text or passwords
- Ask contacts' permission before adding them
- Let users delete their account and data
