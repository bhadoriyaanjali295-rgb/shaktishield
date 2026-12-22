# 15. Debugging

## Method
1. Read the last line of the error
2. Repeat the problem
3. Check the Flask terminal and browser console (F12)
4. Change one thing at a time
5. Add a test after fixing

| Problem | Likely reason | Fix |
|---|---|---|
| `ModuleNotFoundError` | venv not active | Activate it, install requirements |
| `FileNotFoundError: model.joblib` | Model not trained | `python -m ml.train` |
| Email login fails | Normal password used | Use a Gmail app password |
| Email not seen | Spam folder | Check spam |
| No location | Permission denied or no HTTPS | Allow it; use localhost or HTTPS |
| 400 CSRF error | Token missing | Send `X-CSRFToken` |
| `no such table` | Database not created | `flask --app app init-db` |
| Model answers badly | Little or unbalanced data | Add more varied examples |

Use `debug=True` only on your own computer.
