
from pathlib import Path
import joblib

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score


# ==========================================
# SHAKTISHIELD AI - IMPROVED TRAINING DATA
# ==========================================

data = {

    "emergency": [
        "I am in immediate danger",
        "Someone is attacking me",
        "Someone is trying to hurt me",
        "I need urgent help right now",
        "A person is threatening me",
        "I am trapped and scared",
        "I feel unsafe right now",
        "Someone is following me and threatening me",
        "There is an emergency",
        "I need immediate emergency assistance",
        "Someone is forcing me to go with them",
        "I am afraid for my safety",
        "A stranger is threatening my life",
        "I need help because someone is hurting me",
        "I am being attacked",
        "Please help me I am in danger",
        "Someone is trying to break into my home",
        "I cannot get away from this person",
        "I am facing a serious threat",
        "I need police assistance immediately"
    ],

    "travel": [
        "How can I travel safely at night",
        "I am travelling alone",
        "Is it safe to take a taxi at night",
        "How do I share my trip location",
        "What should I check before entering a cab",
        "I am going home late",
        "How can I stay safe on public transport",
        "My driver is taking a different route",
        "What precautions should I take while travelling",
        "How can women stay safe while commuting",
        "How do I check a taxi driver",
        "I am travelling to another city alone",
        "What should I do before booking a cab",
        "How can I protect myself during a journey",
        "Is it safe to travel alone by bus",
        "How can I share my live location",
        "What should I do if my taxi stops unexpectedly",
        "How can I stay safe at a railway station",
        "Give me tips for travelling alone",
        "How can I plan a safe journey"
    ],

    "cyber": [
        "Someone is blackmailing me online",
        "I received a suspicious message",
        "Someone created a fake social media account",
        "How can I report online harassment",
        "Someone is asking for my password",
        "I think my account has been hacked",
        "Someone is threatening to share my photos",
        "How do I protect my personal information online",
        "I received a fake payment link",
        "Someone is sending me threatening emails",
        "How can I secure my social media account",
        "Someone is pretending to be me online",
        "I am receiving unwanted online messages",
        "How do I report a fake profile",
        "Someone stole my personal information",
        "I clicked on a suspicious link",
        "How can I avoid internet scams",
        "Someone is asking me for an OTP",
        "My social media account is not secure",
        "How can I report cybercrime in India"
    ],

    "harassment": [
        "Someone keeps following me",
        "A person is making unwanted comments",
        "I am being bullied",
        "Someone is disturbing me repeatedly",
        "I feel uncomfortable because of someone's behaviour",
        "How can I report workplace harassment",
        "Someone is sending unwanted messages",
        "I am facing harassment in public",
        "A person keeps staring at me and disturbing me",
        "Someone is making inappropriate remarks",
        "I am being harassed at work",
        "A stranger keeps approaching me",
        "Someone is repeatedly contacting me without permission",
        "How do I report stalking",
        "I am uncomfortable with someone's behaviour",
        "A person is troubling me every day",
        "Someone is following me on my way home",
        "I am facing bullying in college",
        "How can I get help with harassment",
        "Someone is not respecting my boundaries"
    ],

    "general": [
        "Give me some personal safety tips",
        "How can I protect myself",
        "What safety precautions should I follow",
        "How can I stay alert in public places",
        "Tell me about emergency helpline numbers",
        "What should be in a safety checklist",
        "How can I prepare an emergency contact list",
        "Give me general safety advice",
        "How can I improve my personal security",
        "What items should I keep in an emergency kit",
        "How can I stay aware of my surroundings",
        "What are basic safety rules for women",
        "How can I prepare for an emergency",
        "How can I contact trusted people quickly",
        "Give me some self protection tips",
        "What should I do to stay safe in public",
        "How can I create a personal safety plan",
        "What information should emergency contacts have",
        "How can I be more careful online and offline",
        "Tell me some basic safety guidelines"
    ]
}


# ==========================================
# PREPARE DATA
# ==========================================

texts = []
labels = []

for category, questions in data.items():
    for question in questions:
        texts.append(question)
        labels.append(category)

print("Total training examples:", len(texts))
print("Categories:", list(data.keys()))


# ==========================================
# SPLIT TRAINING AND TEST DATA
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    texts,
    labels,
    test_size=0.20,
    random_state=42,
    stratify=labels
)


# ==========================================
# CREATE ML PIPELINE
# ==========================================

model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True
        )
    ),
    (
        "classifier",
        MultinomialNB(alpha=0.3)
    )
])


# ==========================================
# TRAIN MODEL
# ==========================================

print("\nTraining ShaktiShield AI model...")

model.fit(X_train, y_train)


# ==========================================
# EVALUATE MODEL
# ==========================================

predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("\n================================")
print("MODEL EVALUATION")
print("================================")

print(f"Test accuracy: {accuracy * 100:.2f}%")

print("\nClassification Report:")

print(
    classification_report(
        y_test,
        predictions,
        zero_division=0
    )
)


# ==========================================
# SAVE TRAINED MODEL
# ==========================================

model_path = Path(__file__).resolve().parent / "safety_model.joblib"

joblib.dump(model, model_path)

print("\n================================")
print("TRAINING COMPLETED")
print("================================")

print("Model saved successfully!")
print("Location:", model_path)
