# 8. Project Implementation Plan

| Week | Work | Done when |
|---|---|---|
| 1 | Folders, Flask app, database | Home page opens |
| 2 | Register, login, logout | Two users can log in |
| 3 | Contacts | Add, edit, delete works |
| 4 | SOS and email | Contact receives the location |
| 5 | Dataset and model | Model is trained and scored |
| 6 | Connect model to dashboard | Checker shows a result |
| 7 | Testing, security | All tests pass |
| 8 | MCP, report, demo | Demo runs from start to end |

## The AI part
**Data** (`ml/data.csv`, columns `text,label`): write at least 200 examples of each label, `distress` and `safe`. Include Hinglish if users will type it. Add tricky safe lines such as "this exam is killing me". Do not use real people's private chats.

**Training** (`ml/train.py`):
```python
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

df = pd.read_csv("ml/data.csv").dropna().drop_duplicates(subset="text")
X_train, X_test, y_train, y_test = train_test_split(
    df.text, df.label, test_size=0.2, stratify=df.label, random_state=42)

model = make_pipeline(
    TfidfVectorizer(ngram_range=(1, 2)),
    LogisticRegression(class_weight="balanced", max_iter=1000))
model.fit(X_train, y_train)

print(classification_report(y_test, model.predict(X_test)))
joblib.dump(model, "ml/model.joblib")
```

**Prediction** (`ml/predict.py`):
```python
from pathlib import Path
import joblib

model = joblib.load(Path(__file__).with_name("model.joblib"))

def predict(text):
    probs = model.predict_proba([text])[0]
    best = probs.argmax()
    return {"label": str(model.classes_[best]), "confidence": float(probs[best])}
```

Look most at **recall for distress**: how many real distress messages the model catches.
