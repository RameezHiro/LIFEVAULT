from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

LABELS = [
    "Fixed Deposit",
    "Insurance Policy",
    "Property Document",
    "Mutual Fund/Stocks",
    "Bank Account",
    "Vehicle Document",
    "Valuables",
    "Identity Document",
    "Password/Login",
    "Pension/PF",
]

# ~50 short Indian-context examples (synthetic for MVP)
TRAINING_DATA: list[tuple[str, str]] = [
    ("SBI FD receipt 2019", "Fixed Deposit"),
    ("HDFC fixed deposit certificate", "Fixed Deposit"),
    ("ICICI FD maturity letter", "Fixed Deposit"),
    ("Post office time deposit", "Fixed Deposit"),
    ("5 year tax saver FD", "Fixed Deposit"),
    ("LIC term policy document", "Insurance Policy"),
    ("Star health insurance card", "Insurance Policy"),
    ("vehicle insurance renewal acko", "Insurance Policy"),
    ("HDFC ergo mediclaim papers", "Insurance Policy"),
    ("LIC premium receipt 2024", "Insurance Policy"),
    ("sale deed flat Andheri", "Property Document"),
    ("index II property registration", "Property Document"),
    ("society share certificate", "Property Document"),
    ("leave and license agreement", "Property Document"),
    ("property tax receipt BMC", "Property Document"),
    ("CDSL demat statement", "Mutual Fund/Stocks"),
    ("Zerodha contract note equity", "Mutual Fund/Stocks"),
    ("SIP statement HDFC mutual fund", "Mutual Fund/Stocks"),
    ("NPS tier 1 holding statement", "Mutual Fund/Stocks"),
    ("portfolio valuation stocks", "Mutual Fund/Stocks"),
    ("SBI savings account passbook", "Bank Account"),
    ("Axis current account kit", "Bank Account"),
    ("bank statement salary account", "Bank Account"),
    ("UPI linked account details", "Bank Account"),
    ("NEFT beneficiary add form", "Bank Account"),
    ("RC book four wheeler MH", "Vehicle Document"),
    ("PUC certificate bike", "Vehicle Document"),
    ("car insurance policy number", "Vehicle Document"),
    ("vehicle loan closure letter", "Vehicle Document"),
    ("driving license renewal", "Vehicle Document"),
    ("gold jewellery locker inventory", "Valuables"),
    ("family silver utensils list", "Valuables"),
    ("diamond ring appraisal", "Valuables"),
    ("safe deposit box keys", "Valuables"),
    ("heirloom watch serial", "Valuables"),
    ("Aadhaar card PDF", "Identity Document"),
    ("PAN card scan", "Identity Document"),
    ("passport copy renewal", "Identity Document"),
    ("voter ID card", "Identity Document"),
    ("driving licence number", "Identity Document"),
    ("Gmail password recovery email", "Password/Login"),
    ("net banking login userid", "Password/Login"),
    ("Instagram account credentials", "Password/Login"),
    ("phone PIN and pattern note", "Password/Login"),
    ("router admin password", "Password/Login"),
    ("EPF passbook UAN", "Pension/PF"),
    ("PF withdrawal form 19", "Pension/PF"),
    ("pension payment order PPO", "Pension/PF"),
    ("EPS statement EPFO", "Pension/PF"),
    ("gratuity nomination form", "Pension/PF"),
]


@lru_cache(maxsize=1)
def _pipeline() -> Pipeline:
    texts, y = zip(*TRAINING_DATA)
    pipe = Pipeline(
        [
            ("tfidf", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), min_df=1)),
            ("clf", MultinomialNB()),
        ]
    )
    pipe.fit(texts, y)
    return pipe


def categorise_title(title: str) -> dict:
    title = (title or "").strip()
    if not title:
        return {
            "category": "Identity Document",
            "confidence": 0.0,
            "alternatives": ["Bank Account", "Password/Login"],
        }
    pipe = _pipeline()
    proba = None
    try:
        proba = pipe.predict_proba([title])[0]
        classes = pipe.classes_
        ranked = sorted(zip(classes, proba), key=lambda x: -x[1])
        top = ranked[0]
        alts = [c for c, _ in ranked[1:3]]
        return {
            "category": top[0],
            "confidence": round(float(top[1]) * 100, 1),
            "alternatives": alts,
        }
    except Exception:
        pred = pipe.predict([title])[0]
        return {"category": pred, "confidence": 70.0, "alternatives": LABELS[:2]}
