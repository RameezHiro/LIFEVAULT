from app.schemas import MLScoreIn


def legacy_readiness_score(data: MLScoreIn) -> dict:
    weights = {
        "trusted": 15,
        "bank": 15,
        "will": 12,
        "documents": 12,
        "khat": 12,
        "insurance": 10,
        "property": 10,
        "passwords": 14,
    }
    score = 0
    if data.has_trusted_contact:
        score += weights["trusted"]
    score += min(15, data.bank_count * 5)
    score += min(12, data.will_count * 4)
    score += min(12, data.document_count * 4)
    score += min(12, data.khat_count * 6)
    score += min(10, data.insurance_count * 5)
    score += min(10, data.property_count * 5)
    score += min(14, data.password_count * 4)

    score = int(round(min(100, score)))

    if score >= 80:
        grade = "Well Prepared"
    elif score >= 55:
        grade = "Partially Ready"
    elif score >= 30:
        grade = "Getting Started"
    else:
        grade = "Not Ready"

    nudges = []
    if not data.has_trusted_contact:
        nudges.append("Name someone you trust — they are the only bridge to your vault when it matters.")
    if data.bank_count == 0:
        nudges.append("Add at least one bank account so your family is not left searching passbooks.")
    if data.khat_count == 0:
        nudges.append("Write one Aakhri Khat — even a few lines can mean everything later.")
    if data.will_count == 0:
        nudges.append("Sketch your digital will: who gets which asset, in plain words.")
    if data.password_count == 0:
        nudges.append("Store key logins — email, UPI, and phone PINs unlock daily life.")
    if data.insurance_count == 0:
        nudges.append("List insurance policies; crores go unclaimed because families never find them.")
    if data.document_count == 0:
        nudges.append("Note where property and ID documents are kept physically.")

    defaults = [
        "Open the Dead Man's Switch page and tap Main Theek Hoon after visits.",
        "Complete one more vault section today — small steps add up.",
    ]
    for line in defaults:
        if len(nudges) >= 2:
            break
        if line not in nudges:
            nudges.append(line)
    nudges = nudges[:2]

    return {"score": score, "grade": grade, "nudges": nudges}
