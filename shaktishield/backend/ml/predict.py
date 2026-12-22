from functools import lru_cache
from pathlib import Path

import joblib


@lru_cache(maxsize=1)
def load_model():
    return joblib.load(Path(__file__).with_name("model.joblib"))


def predict(text):
    model = load_model()
    probs = model.predict_proba([text])[0]
    best = probs.argmax()
    return {"label": str(model.classes_[best]), "confidence": float(probs[best])}
