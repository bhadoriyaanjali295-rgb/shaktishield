# 5. API

JSON requests and replies. Login uses a session cookie. POST, PUT and DELETE need the `X-CSRFToken` header.

| Method | Path | Login | Purpose |
|---|---|---|---|
| GET | /api/csrf | No | Get the CSRF token |
| GET | /api/admin/summary | Admin | Totals, users, recent alerts |
| GET/POST | /api/incidents | Yes | My reports, new report |
| GET | /api/admin/incidents | Admin | All reports |
| PUT | /api/admin/incidents/{id} | Admin | Change status |
| GET | /api/me | Yes | My name |
| DELETE | /api/account | Yes | Delete my account |
| POST | /api/register | No | `{name, email, password}` |
| POST | /api/login | No | `{email, password}` |
| POST | /api/logout | Yes | End session |
| GET | /api/contacts | Yes | List my contacts |
| POST | /api/contacts | Yes | `{name, email, phone}` |
| PUT | /api/contacts/{id} | Yes | Edit |
| DELETE | /api/contacts/{id} | Yes | Delete |
| POST | /api/sos | Yes | `{latitude, longitude}` (both may be null) |
| POST | /api/analyze | Yes | `{text}` up to 500 characters |

## Examples
SOS reply:
```json
{"status": "sent", "sent_to": ["Mother", "Friend"], "failed": []}
```

Analyze reply:
```json
{"label": "distress", "confidence": 0.87}
```

## Errors
`{"error": "message"}` with 400 (bad input), 401 (not logged in), 404 (not found or not yours), 429 (too many requests), 500 (server problem).
