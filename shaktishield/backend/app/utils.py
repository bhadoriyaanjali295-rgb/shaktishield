from flask import request


def body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def text(data, key, limit=100):
    value = data.get(key)
    return value.strip()[:limit] if isinstance(value, str) else ""


def valid_email(value):
    name, _, domain = value.partition("@")
    return bool(name) and "." in domain and not any(c.isspace() or c in ",;<>" for c in value)
