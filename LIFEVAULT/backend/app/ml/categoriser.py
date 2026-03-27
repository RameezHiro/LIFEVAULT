from pydantic import BaseModel
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import numpy as np

class AssetRequest(BaseModel):
    title: str

_model = None

TRAINING_DATA = [
    ("SBI fixed deposit receipt", "Fixed Deposit"),
    ("FD certificate HDFC bank", "Fixed Deposit"),
    ("bank FD maturity document", "Fixed Deposit"),
    ("recurring deposit passbook axis", "Fixed Deposit"),
    ("fixed deposit renewal certificate", "Fixed Deposit"),
    ("term deposit ICICI", "Fixed Deposit"),
    ("LIC policy document endowment", "Insurance Policy"),
    ("term life insurance certificate", "Insurance Policy"),
    ("health insurance mediclaim star", "Insurance Policy"),
    ("HDFC life insurance premium receipt", "Insurance Policy"),
    ("vehicle insurance policy car", "Insurance Policy"),
    ("accident insurance cover letter", "Insurance Policy"),
    ("property registration deed flat", "Property Document"),
    ("flat sale agreement purchase", "Property Document"),
    ("land ownership certificate 7/12", "Property Document"),
    ("house ownership papers registry", "Property Document"),
    ("property tax receipt municipal", "Property Document"),
    ("plot registration document", "Property Document"),
    ("mutual fund statement zerodha", "Mutual Fund / Stocks"),
    ("SIP investment document ELSS", "Mutual Fund / Stocks"),
    ("equity portfolio statement demat", "Mutual Fund / Stocks"),
    ("shares certificate NSE BSE", "Mutual Fund / Stocks"),
    ("demat account holdings", "Mutual Fund / Stocks"),
    ("PPF account statement", "Mutual Fund / Stocks"),
    ("savings account passbook SBI", "Bank Account"),
    ("current account statement HDFC", "Bank Account"),
    ("bank account details ICICI branch", "Bank Account"),
    ("joint account nominee form", "Bank Account"),
    ("salary account details", "Bank Account"),
    ("vehicle registration certificate RC", "Vehicle Document"),
    ("car RC book ownership transfer", "Vehicle Document"),
    ("two wheeler scooter papers", "Vehicle Document"),
    ("gold jewellery receipt purchase", "Valuables"),
    ("locker contents list bank", "Valuables"),
    ("diamond jewellery valuation certificate", "Valuables"),
    ("PAN card permanent account number", "Identity Document"),
    ("Aadhar card UID", "Identity Document"),
    ("passport copy travel document", "Identity Document"),
    ("voter ID election card", "Identity Document"),
    ("birth certificate", "Identity Document"),
    ("gmail password email login", "Password / Login"),
    ("facebook instagram account password", "Password / Login"),
    ("net banking login credentials", "Password / Login"),
    ("UPI PIN phone pay google pay", "Password / Login"),
    ("wifi router password home", "Password / Login"),
    ("pension fund EPFO statement", "Pension / PF"),
    ("provident fund EPF account", "Pension / PF"),
    ("NPS national pension scheme", "Pension / PF"),
    ("gratuity payment letter employer", "Pension / PF"),
]

CATEGORY_ICONS = {
    "Fixed Deposit": "🏦",
    "Insurance Policy": "🛡️",
    "Property Document": "🏠",
    "Mutual Fund / Stocks": "📈",
    "Bank Account": "💳",
    "Vehicle Document": "🚗",
    "Valuables": "💎",
    "Identity Document": "🪪",
    "Password / Login": "🔑",
    "Pension / PF": "👴",
}

def train_categoriser():
    global _model
    texts, labels = zip(*TRAINING_DATA)
    _model = Pipeline([
        ('tfidf', TfidfVectorizer(ngram_range=(1, 2), min_df=1, analyzer='word')),
        ('clf', MultinomialNB(alpha=0.3))
    ])
    _model.fit(texts, labels)
    print("✅ Asset categoriser trained")

def categorise_asset(title: str) -> dict:
    global _model
    if _model is None:
        train_categoriser()

    if not title.strip():
        return {"predicted_category": "Document", "confidence": 0, "icon": "📄", "alternatives": []}

    probas = _model.predict_proba([title])[0]
    classes = _model.classes_
    top_idx = np.argmax(probas)
    confidence = round(float(probas[top_idx]) * 100, 1)

    top3_idx = np.argsort(probas)[::-1][:3]

    return {
        "predicted_category": classes[top_idx],
        "confidence": confidence,
        "icon": CATEGORY_ICONS.get(classes[top_idx], "📄"),
        "alternatives": [
            {
                "category": classes[i],
                "probability": round(float(probas[i]) * 100, 1),
                "icon": CATEGORY_ICONS.get(classes[i], "📄")
            }
            for i in top3_idx[1:3] if probas[i] > 0.05
        ]
    }
