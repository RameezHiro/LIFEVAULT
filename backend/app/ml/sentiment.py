import re

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_analyzer = SentimentIntensityAnalyzer()

# Hinglish-friendly keyword boosts (lowercase)
LOVE = r"\b(love|pyaar|mohabbat|chahta|chahti|miss|yaad|dil|family|beta|beti|maa|papa|always yours)\b"
HOPE = r"\b(hope|umeed|aage|khush|strong|theek|allah|bhagwan|dua|better|tomorrow)\b"
REGRET = r"\b(sorry|maaf|regret|galati|forgive|could not|na kar paya|na kar payi)\b"
PEACE = r"\b(peace|sukoon|aram|rest|shanti|chhod|ja raha|ja rahi|final)\b"
SAD = r"\b(sad|dukh|rona|alone|akela|miss you|goodbye|alvida|last)\b"


def analyse_khat(text: str) -> dict:
    text = text.strip() or " "
    vs = _analyzer.polarity_scores(text)
    compound = vs["compound"]
    lower = text.lower()

    def hits(pattern: str) -> int:
        return len(re.findall(pattern, lower, re.I))

    love = 20 + hits(LOVE) * 12 + max(0, compound) * 25
    hope = 15 + hits(HOPE) * 10 + max(0, compound) * 15
    regret = 10 + hits(REGRET) * 18 + max(0, -compound) * 20
    peace = 12 + hits(PEACE) * 14 + (0.5 - abs(compound)) * 10
    sadness = 8 + hits(SAD) * 12 + max(0, -compound) * 22

    raw = {"love": love, "hope": hope, "regret": regret, "peace": peace, "sadness": sadness}
    total = sum(raw.values()) or 1
    pct = {k: round(100 * v / total, 1) for k, v in raw.items()}
    dominant = max(pct, key=pct.get)

    verdicts = {
        "love": "Your letter carries deep love — the reader will feel how much they meant to you.",
        "hope": "Hope shines through your words; it will steady someone when they need it most.",
        "regret": "Honest regret makes space for forgiveness — that courage is a gift.",
        "peace": "A quiet peace runs through this note; it reads like a gentle goodbye.",
        "sadness": "Sadness here is tender, not heavy — it says you cared enough to feel.",
    }
    verdict = verdicts[dominant]

    return {
        "emotions": pct,
        "dominant_emotion": dominant,
        "verdict": verdict,
        "vader_compound": round(compound, 3),
    }
