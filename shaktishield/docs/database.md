# 4. Database (SQLite)

Save this as `backend/app/schema.sql`.

```sql
CREATE TABLE IF NOT EXISTS users (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  name          TEXT NOT NULL,
  email         TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  created_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS contacts (
  id       INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  name     TEXT NOT NULL,
  email    TEXT NOT NULL,
  phone    TEXT
);

CREATE TABLE IF NOT EXISTS alerts (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  latitude   REAL,
  longitude  REAL,
  status     TEXT NOT NULL CHECK (status IN ('sent','partial','failed')),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

## Notes
- One user has many contacts and many alerts
- Run `PRAGMA foreign_keys = ON` on every connection
- The limit of 5 contacts is checked in Python
- Messages typed into the AI checker are **not saved**
- Times are stored in UTC

## Admins
The `admins` table lists admin user ids. Add one with `python make_admin.py you@example.com`.

## Incidents
The `incidents` table stores reports: type, place, description, optional location and status.
