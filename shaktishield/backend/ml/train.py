from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

HERE = Path(__file__).parent


def train():
    df = pd.read_csv(HERE / "data.csv").dropna().drop_duplicates(subset="text")
    X_train, X_test, y_train, y_test = train_test_split(
        df.text, df.label, test_size=0.2, stratify=df.label, random_state=42)
    model = make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2)),
        LogisticRegression(class_weight="balanced", max_iter=1000))
    model.fit(X_train, y_train)
    print(classification_report(y_test, model.predict(X_test), zero_division=0))
    joblib.dump(model, HERE / "model.joblib")


if __name__ == "__main__":
    train()
