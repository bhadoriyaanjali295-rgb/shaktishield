from pathlib import Path

from waitress import serve

from app import create_app

if not (Path(__file__).parent / "ml" / "model.joblib").exists():
    from ml.train import train
    train()

app = create_app()

if __name__ == "__main__":
    print("ShaktiShield running on http://127.0.0.1:5000 (Ctrl+C to stop)")
    serve(app, host="127.0.0.1", port=5000)