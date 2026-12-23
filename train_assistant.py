
from pathlib import Path
import joblib

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_val_score
)

from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    classification_report,
    accuracy_score,
    confusion_matrix
)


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
        "I need police assistance immediately",
        "Someone is trying to assault me",
        "I am being physically attacked right now",
        "Someone has threatened to kill me",
        "I am locked inside and need urgent help",
        "A person is trying to forcefully enter my room",
        "I am in immediate danger from an attacker",
        "Someone is holding me against my will",
        "I need police because my life is threatened",
        "A person is physically hurting me right now",
        "I cannot escape an immediate attack",
        "Someone is attacking me right now and I need help",
        "I am in immediate danger and cannot escape",
        "Please send help because someone is hurting me",
        "Someone is trying to physically assault me",
        "I am being held against my will",
        "A person is threatening to harm me right now",
        "I need urgent police help",
        "Someone is forcing me into a vehicle",
        "I am locked in a room with someone threatening me",
        "I fear someone may seriously hurt me",
        "My life is in immediate danger",
        "Someone is breaking into my house right now",
        "I am unable to escape an attacker",
        "Please help me because I am under immediate threat",
        "Someone is physically attacking my family",
        "I need emergency assistance immediately",
        "A violent person is threatening me",
        "I am trapped and need police assistance",
        "Someone is trying to hurt me right now",
        "I need urgent protection from an attacker"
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
        "How can I plan a safe journey",
        "What should I do if I lose my way while travelling",
        "How can I verify my cab booking",
        "What precautions should I take in a train",
        "How can I plan a route before travelling",
        "How can I send my journey details to my family",
        "What are safe ways to travel by public transport",
        "How do I check whether a transport service is reliable",
        "What should I carry when travelling alone",
        "How can I monitor my journey location",
        "What should I do before starting a long journey"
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
        "How can I report cybercrime in India",
        "Someone stole my social media password",
        "I received a fraudulent online transaction request",
        "A stranger is threatening me through email",
        "Someone is using my photographs without permission online",
        "I suspect an online financial scam",
        "How can I recover a hacked account",
        "Someone is impersonating me on Instagram",
        "I received an unknown OTP request",
        "How can I report digital identity theft",
        "Someone is threatening to publish private information online",
        "Someone accessed my account without permission",
        "How can I report an online financial fraud",
        "I think someone is stealing my identity online",
        "Someone is misusing my personal data",
        "How do I report a fake Instagram account",
        "My private photos are being shared online",
        "Someone is threatening me using social media",
        "How can I protect my online banking account",
        "I received a suspicious link on WhatsApp",
        "Someone is trying to steal my OTP",
        "My email account has been compromised",
        "How do I report digital payment fraud",
        "Someone is pretending to be me on Facebook",
        "I am receiving threatening messages online",
        "How can I stop someone from accessing my account",
        "Someone is misusing my photographs on the internet",
        "How do I secure my personal information online",
        "I have become a victim of an internet scam",
        "Someone is demanding money through online threats",
        "Where can I report cybercrime in India"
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
        "Someone is not respecting my boundaries",
        "Someone repeatedly makes unwanted comments",
        "My colleague keeps making inappropriate remarks",
        "A person keeps sending unwanted attention",
        "I am experiencing repeated bullying at college",
        "Someone keeps disturbing me despite asking them to stop",
        "My neighbour repeatedly harasses me",
        "I receive unwanted messages from the same person",
        "Someone keeps making me uncomfortable at work",
        "I am facing repeated verbal harassment",
        "A person ignores my boundaries repeatedly",
        "Someone keeps making inappropriate comments about me",
        "I am being bullied repeatedly by my classmates",
        "My colleague makes unwanted personal remarks",
        "Someone keeps staring at me and making me uncomfortable",
        "I face repeated verbal harassment at work",
        "A person keeps bothering me every day",
        "Someone repeatedly sends unwanted attention",
        "I am experiencing harassment in my college",
        "My supervisor keeps making inappropriate comments",
        "Someone is disturbing me even after I said no",
        "A person repeatedly follows me without threatening me",
        "I am being teased and bullied by other students",
        "Someone keeps making unwanted remarks in public",
        "My coworker repeatedly crosses my personal boundaries",
        "I am facing repeated unwanted behaviour",
        "Someone is troubling me through repeated comments",
        "I want to report repeated harassment",
        "A person keeps contacting me against my wishes",
        "I feel uncomfortable because of repeated unwanted attention",
        "How can I get support for workplace bullying"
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
        "Tell me some basic safety guidelines",
        "What should I include in a personal safety plan",
        "How can I prepare emergency contact details",
        "What are useful everyday safety habits",
        "How can I improve my awareness in public",
        "What basic precautions should everyone follow",
        "How can I organize important emergency information",
        "What should I keep ready for unexpected situations",
        "How can I learn basic personal safety practices",
        "What are some useful safety preparations at home",
        "How can I keep emergency information accessible"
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
# COMPARE ML ALGORITHMS
# ==========================================

models = {
    "Naive Bayes": Pipeline([
        ("tfidf", TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True
        )),
        ("classifier", MultinomialNB(alpha=0.3))
    ]),

    "Logistic Regression": Pipeline([
        ("tfidf", TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True
        )),
        ("classifier", LogisticRegression(
            max_iter=2000,
            class_weight="balanced"
        ))
    ])
}


# ==========================================
# CROSS VALIDATION
# ==========================================

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

best_model = None
best_name = None
best_score = -1

print("\nCOMPARING MODELS")

for name, candidate in models.items():

    scores = cross_val_score(
        candidate,
        X_train,
        y_train,
        cv=cv,
        scoring="f1_macro"
    )

    mean_score = scores.mean()

    print(f"\n{name}")
    print("Cross-validation F1:", round(mean_score, 4))

    if mean_score > best_score:
        best_score = mean_score
        best_model = candidate
        best_name = name


# ==========================================
# TRAIN SELECTED MODEL
# ==========================================

print("\nSelected model:", best_name)

best_model.fit(X_train, y_train)


# ==========================================
# FINAL TEST EVALUATION
# ==========================================

predictions = best_model.predict(X_test)

print("\nINCORRECT PREDICTIONS")

for question, actual, predicted in zip(
    X_test, y_test, predictions
):
    if actual != predicted:
        print("\nQuestion:", question)
        print("Actual category:", actual)
        print("Predicted category:", predicted)

accuracy = accuracy_score(y_test, predictions)

print("\n================================")
print("FINAL MODEL EVALUATION")
print("================================")

print(f"Test accuracy: {accuracy * 100:.2f}%")

print("\nClassification Report:")

print(classification_report(
    y_test,
    predictions,
    zero_division=0
))

print("\nConfusion Matrix:")

print(confusion_matrix(
    y_test,
    predictions,
    labels=best_model.classes_
))


# ==========================================
# SAVE SELECTED MODEL
# ==========================================

model_path = Path(__file__).resolve().parent / "safety_model.joblib"

joblib.dump(best_model, model_path)

print("\n================================")
print("TRAINING COMPLETED")
print("================================")

print("Selected algorithm:", best_name)
print("Model saved successfully!")
print("Location:", model_path)
