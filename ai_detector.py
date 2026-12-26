from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

# Local educational classifier dataset
TRAINING_TEXTS = [
    "Your bank account is blocked verify immediately",
    "You won a prize click this link",
    "Send your OTP to claim your reward",
    "Urgent update your account password",
    "Claim your free gift now",
    "Your package delivery is waiting for payment",
    "Your account has been suspended verify now",
    "Congratulations you have won money",
    "Your account has been compromised reset your password now",
    "Immediate action required verify your KYC",
    "Claim lottery prize by paying a processing fee",
    "Police complaint against you pay fine today",
    "Your ATM card has been blocked share OTP",
    "Transfer money now to unlock your refund",
    "Exclusive bonus reward click before midnight",
    "Courier payment pending verify delivery details",
    "Your payment was successful",
    "Meeting is scheduled for tomorrow",
    "Hello how are you",
    "Please find the attached class notes",
    "I will call you later",
    "Your appointment is confirmed",
    "Thank you for your message",
    "The college event starts tomorrow",
    "Your invoice is available in the customer portal",
    "Please review the document when you have time",
    "The team meeting begins at 10 am",
    "Your subscription renewal is complete",
    "Thanks for contacting support we will respond soon",
    "Here is the recipe I mentioned earlier",
    "Your package will arrive on Monday",
    "Can we reschedule our appointment",
    "The payment receipt is attached",
]

TRAINING_LABELS = [
    1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
]

MODEL = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        sublinear_tf=True,
        strip_accents="unicode",
    )),
    ("classifier", LogisticRegression(
        class_weight="balanced",
        max_iter=1000,
        random_state=42,
    ))
])

MODEL.fit(TRAINING_TEXTS, TRAINING_LABELS)


def predict_risk(message: str) -> float:
    text = message.strip()
    if not text:
        return 0.0

    probability = MODEL.predict_proba([text])[0][1]
    return round(float(probability) * 100, 2)
