from pydantic import BaseModel

class KhatRequest(BaseModel):
    text: str

EMOTION_KEYWORDS = {
    "love": ["love", "pyaar", "beta", "beti", "proud", "care", "always", "family",
             "heart", "dear", "precious", "cherish", "miss", "together", "forever",
             "maa", "papa", "baba", "meri", "tera", "tumhara", "apna"],
    "hope": ["hope", "future", "aage", "believe", "strong", "achieve", "succeed",
             "dream", "grow", "better", "trust", "faith", "will", "can", "shall",
             "jaayega", "hoga", "karega", "banega", "chalega"],
    "regret": ["sorry", "maafi", "wish", "could", "should", "forgive", "mistakes",
               "wrong", "hurt", "failed", "kash", "kaash", "chahta", "chahti",
               "nahi kar paya", "bol nahi", "keh nahi"],
    "peace": ["peace", "okay", "fine", "ready", "accept", "happy", "glad", "grateful",
              "thankful", "blessed", "content", "shanti", "sukoon", "theek", "khush"],
    "sadness": ["gone", "nahi rahunga", "nahi rahungi", "apart", "alone", "grief",
                "miss you", "without me", "last", "final", "goodbye", "alvida",
                "chhod", "jaana", "jaate"],
}

VERDICTS = {
    ("love", "hope"): "Your letter carries deep love and quiet hope. The person reading this will feel exactly how much they meant to you.",
    ("love", "regret"): "Your letter holds love and a wish that more had been said sooner. That honesty will mean everything to them.",
    ("love", "peace"): "Your letter radiates love and a calm acceptance. It will bring them comfort in the hardest moments.",
    ("love", "sadness"): "Your letter is full of love — and the tenderness of someone who cared deeply. That will stay with them forever.",
    ("hope", "regret"): "Your letter shows you believe in them, even while acknowledging what you wished had been different. That is rare and beautiful.",
    ("hope", "peace"): "Your letter is forward-looking and at peace. It will give them strength when they need it most.",
    ("peace", "sadness"): "Your letter holds a gentle acceptance alongside grief. It will help them find their own peace.",
    ("regret", "sadness"): "Your letter is honest and raw. The person reading it will know you were human, and they will love you more for it.",
}

def analyse_khat(text: str) -> dict:
    text_lower = text.lower()
    words = text_lower.split()
    word_count = len(words)

    # Score each emotion
    emotion_scores = {}
    for emotion, keywords in EMOTION_KEYWORDS.items():
        matches = sum(1 for kw in keywords if kw in text_lower)
        raw_score = min((matches / max(len(keywords) * 0.3, 1)) * 100, 100)
        emotion_scores[emotion] = round(raw_score, 1)

    # Simple positive/negative word counts for overall sentiment
    positive_words = ["good", "great", "wonderful", "beautiful", "proud", "love",
                      "happy", "joy", "blessing", "best", "achha", "sundar", "khushi"]
    negative_words = ["sad", "sorry", "miss", "pain", "hurt", "lost", "gone",
                      "dukh", "dard", "takleef"]

    pos_count = sum(1 for w in words if w in positive_words)
    neg_count = sum(1 for w in words if w in negative_words)

    overall = "positive" if pos_count >= neg_count else "reflective"

    # Boost love if many positive words
    if pos_count > 2:
        emotion_scores["love"] = min(emotion_scores["love"] + 20, 100)

    # Sort emotions
    sorted_emotions = sorted(emotion_scores.items(), key=lambda x: -x[1])
    top2 = [e[0] for e in sorted_emotions[:2] if e[1] > 0]

    # Get verdict
    if len(top2) >= 2:
        key = tuple(sorted(top2[:2]))
        verdict = VERDICTS.get(key,
            "Your letter holds something real and true. It will matter deeply to the person who reads it."
        )
    elif len(top2) == 1:
        verdict = f"Your letter is filled with {top2[0]}. That alone will mean the world to them."
    else:
        verdict = "Your letter holds something real and true. It will matter deeply to the person who reads it."

    # Depth score based on word count
    if word_count < 20: depth = "Brief but meaningful"
    elif word_count < 60: depth = "Thoughtful"
    elif word_count < 150: depth = "Heartfelt"
    else: depth = "Deeply personal"

    return {
        "overall_sentiment": overall,
        "emotion_scores": emotion_scores,
        "dominant_emotion": top2[0] if top2 else "love",
        "top_emotions": top2[:2] if len(top2) >= 2 else top2,
        "verdict": verdict,
        "word_count": word_count,
        "depth": depth,
    }
