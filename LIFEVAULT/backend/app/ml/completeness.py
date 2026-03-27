from pydantic import BaseModel

class VaultState(BaseModel):
    has_bank_details: bool = False
    bank_count: int = 0
    has_documents: bool = False
    doc_count: int = 0
    has_passwords: bool = False
    has_aakhri_khat: bool = False
    khat_count: int = 0
    has_digital_will: bool = False
    has_insurance: bool = False
    has_property: bool = False
    trusted_contact_set: bool = False

WEIGHTS = {
    "trusted_contact_set": 20,
    "has_bank_details": 18,
    "has_digital_will": 15,
    "has_documents": 15,
    "has_aakhri_khat": 10,
    "has_insurance": 10,
    "has_property": 8,
    "has_passwords": 4,
}

NUDGES = {
    "trusted_contact_set": {
        "title": "Set a Trusted Contact",
        "message": "Without a trusted contact, your vault can never be accessed when it matters most.",
        "urgency": "critical"
    },
    "has_bank_details": {
        "title": "Add Bank Details",
        "message": "Families take an average of 8 months to discover hidden bank accounts. Add yours now.",
        "urgency": "high"
    },
    "has_digital_will": {
        "title": "Create Your Digital Will",
        "message": "Without a will, courts decide who gets what. It takes just minutes to define.",
        "urgency": "high"
    },
    "has_documents": {
        "title": "Upload Important Documents",
        "message": "Property disputes last 14 months on average without clear documents.",
        "urgency": "high"
    },
    "has_aakhri_khat": {
        "title": "Write Your AakhriKhat",
        "message": "The things left unsaid hurt the most. Write your letter to your loved ones today.",
        "urgency": "medium"
    },
    "has_insurance": {
        "title": "Record Insurance Policies",
        "message": "₹4.5 lakh crore in insurance goes unclaimed in India every year. Don't let yours be lost.",
        "urgency": "medium"
    },
    "has_property": {
        "title": "Add Property Details",
        "message": "Property papers are the #1 cause of family conflict after death. Store yours safely.",
        "urgency": "medium"
    },
    "has_passwords": {
        "title": "Save Critical Passwords",
        "message": "Locked accounts and lost emails leave families helpless. Add your critical passwords.",
        "urgency": "low"
    },
}

def compute_score(vault: VaultState) -> dict:
    state_dict = vault.dict()
    score = 0
    missing = []
    completed = []

    for field, weight in WEIGHTS.items():
        if state_dict.get(field):
            score += weight
            completed.append(field)
        else:
            missing.append({
                "field": field,
                "weight": weight,
                **NUDGES[field]
            })

    # Bonus points
    if vault.bank_count >= 2: score = min(score + 3, 100)
    if vault.khat_count >= 2: score = min(score + 2, 100)
    if vault.doc_count >= 3: score = min(score + 2, 100)

    if score >= 85: grade = "Well Prepared"
    elif score >= 60: grade = "Partially Ready"
    elif score >= 35: grade = "Getting Started"
    else: grade = "Not Ready"

    grade_color = {
        "Well Prepared": "#4ec994",
        "Partially Ready": "#f0b060",
        "Getting Started": "#e07040",
        "Not Ready": "#e24b4a"
    }[grade]

    top_nudges = sorted(missing, key=lambda x: -x["weight"])[:2]

    return {
        "score": score,
        "grade": grade,
        "grade_color": grade_color,
        "completed_count": len(completed),
        "total_count": len(WEIGHTS),
        "top_nudges": top_nudges,
        "all_missing": missing,
        "completed": completed,
    }
