"""
ML Feature 7 — AakhriKhat Letter Readability & Clarity Scorer
Heuristic NLP — 5 emotional dimension matching + Hinglish keyword corpus + length scoring.
While Feature 2 (sentiment) tells HOW the letter FEELS,
Feature 7 tells HOW COMPLETE the letter IS.
5 dimensions: Personal Address, Gratitude, Memory, Instruction/Wish, Apology/Closure
"""

from pydantic import BaseModel
from typing import List, Optional
import re

class LetterScoreRequest(BaseModel):
    text: str
    recipient_name: Optional[str] = ""   # used for personalisation check

class DimensionScore(BaseModel):
    name: str
    score: float        # 0–20 (each dimension worth max 20 pts; length adds up to 20)
    max_score: float
    found_signals: List[str]
    tip: Optional[str]

class LetterScoreResult(BaseModel):
    total_score: float              # 0–100
    grade: str                      # Needs More / Getting There / Good / Heartfelt / Profound
    dimensions: List[DimensionScore]
    suggestions: List[str]          # up to 3 actionable suggestions
    verdict: str                    # poetic one-liner
    word_count: int
    is_hinglish: bool

# ── KEYWORD CORPUS ────────────────────────────────────────────────────────────

PERSONAL_ADDRESS = [
    # English
    "dear", "my love", "my dear", "sweetheart", "darling", "my son", "my daughter",
    "my wife", "my husband", "my child", "my friend", "my brother", "my sister",
    # Hindi/Urdu romanised
    "mere beta", "meri beti", "meri jaan", "meri zindagi", "mera pyaar",
    "mere dost", "mere bhai", "meri behen", "priya", "aziz",
    "tu", "tum", "aap", "tumhara", "tera", "apna",
]

GRATITUDE = [
    # English
    "thank you", "grateful", "thankful", "blessed", "privilege", "honour",
    "appreciate", "gratitude", "lucky", "fortunate",
    # Hindi
    "shukriya", "shukr", "meherbani", "ehsaan", "dhanyawad", "abhaari",
    "khush", "sukoon", "nemat", "dua",
]

MEMORY_SHARED = [
    # English
    "remember when", "i remember", "that day", "when we", "we used to",
    "i will never forget", "those days", "our time", "together we",
    "the time you", "you always", "you used to",
    # Hindi
    "yaad hai", "yaad karta", "yaad karti", "woh din", "woh waqt",
    "hum dono", "mil ke", "saath", "purani yaadein", "bachpan",
]

INSTRUCTION_WISH = [
    # English
    "i want you to", "please", "take care", "make sure", "remember to",
    "i hope you", "i wish", "promise me", "don't forget", "always",
    "i trust you", "you will", "be strong", "be happy", "keep going",
    # Hindi
    "khayal rakhna", "dhyan rakhna", "wada karo", "vaada", "umeed",
    "khush rehna", "aage badhna", "strong rehna", "haar mat maanna",
    "zindagi jeena", "meri dua hai", "meri tamanna",
]

APOLOGY_CLOSURE = [
    # English
    "sorry", "forgive me", "i apologise", "i was wrong", "i should have",
    "i could have", "if i hurt", "i love you", "always loved", "love always",
    "goodbye", "farewell", "until we meet", "see you",
    # Hindi
    "maafi", "maaf karna", "maaf kar do", "galti", "bhool",
    "pyaar karta hoon", "pyaar karti hoon", "hamesha chahta", "hamesha chahti",
    "alvida", "khuda hafiz", "milenge", "rab rakha",
]

# ── HELPERS ───────────────────────────────────────────────────────────────────

HINGLISH_SIGNALS = [
    "karo", "karna", "hoon", "hai", "tha", "thi", "nahi", "nahin",
    "bahut", "aur", "mera", "teri", "tere", "mere", "hum", "tum",
    "pyaar", "yaad", "zindagi", "dil", "khushi", "dua", "allah",
]

def _lower(text: str) -> str:
    return text.lower()

def _is_hinglish(text: str) -> bool:
    t = _lower(text)
    matches = sum(1 for w in HINGLISH_SIGNALS if w in t)
    return matches >= 2

def _score_dimension(
    text: str,
    keywords: List[str],
    max_pts: float,
    recipient: str = ""
) -> tuple[float, List[str]]:
    """Returns (score, found_signals)."""
    t = _lower(text)
    found = []

    for kw in keywords:
        if kw in t:
            found.append(kw)

    # Also check recipient name personalisation
    if recipient and _lower(recipient) in t:
        if "personal address" not in found:
            found.append(f"mentions '{recipient}'")

    if not found:
        return 0.0, []

    # Score: first match = 60% of max, each additional = +10% up to max
    raw = 0.6 + (len(found) - 1) * 0.13
    score = min(raw, 1.0) * max_pts
    return round(score, 1), found[:5]  # cap display at 5 signals

def _length_score(word_count: int) -> float:
    """Score based on letter length — max 20 pts."""
    if word_count >= 150:  return 20.0
    if word_count >= 100:  return 16.0
    if word_count >= 60:   return 12.0
    if word_count >= 30:   return 8.0
    if word_count >= 15:   return 4.0
    return 1.0

def _grade(score: float) -> str:
    if score >= 85: return "Profound"
    if score >= 70: return "Heartfelt"
    if score >= 50: return "Good"
    if score >= 30: return "Getting There"
    return "Needs More"

def _verdict(grade: str, dominant_dim: str) -> str:
    verdicts = {
        "Profound": "This letter will be treasured for generations. Every word counts.",
        "Heartfelt": "A deeply moving letter. The person reading this will feel your love completely.",
        "Good": "A good letter with real emotion. A few more personal details will make it unforgettable.",
        "Getting There": "You've made a start. Add a shared memory or a final wish to bring it to life.",
        "Needs More": "The letter is too brief to carry everything you mean. Write a little more — it matters.",
    }
    return verdicts.get(grade, "Keep writing. Every word is a gift.")

# ── MAIN SCORER ───────────────────────────────────────────────────────────────

def score_letter(req: LetterScoreRequest) -> LetterScoreResult:
    text = req.text.strip()
    recipient = req.recipient_name or ""
    word_count = len(text.split()) if text else 0
    is_hinglish = _is_hinglish(text)

    # ── Score each dimension ──────────────────────────────────────────────────
    d1_score, d1_signals = _score_dimension(text, PERSONAL_ADDRESS, 20, recipient)
    d2_score, d2_signals = _score_dimension(text, GRATITUDE, 20)
    d3_score, d3_signals = _score_dimension(text, MEMORY_SHARED, 20)
    d4_score, d4_signals = _score_dimension(text, INSTRUCTION_WISH, 20)
    d5_score, d5_signals = _score_dimension(text, APOLOGY_CLOSURE, 20)
    len_score = _length_score(word_count)

    # Total out of 120, normalise to 100
    raw_total = d1_score + d2_score + d3_score + d4_score + d5_score + len_score
    total_score = round(min((raw_total / 120) * 100, 100), 1)

    dimensions = [
        DimensionScore(
            name="Personal Address",
            score=d1_score, max_score=20,
            found_signals=d1_signals,
            tip="Start with the recipient's name or a personal term of address."
        ),
        DimensionScore(
            name="Gratitude",
            score=d2_score, max_score=20,
            found_signals=d2_signals,
            tip="Express what you're grateful for — even one specific thing is powerful."
        ),
        DimensionScore(
            name="Shared Memory",
            score=d3_score, max_score=20,
            found_signals=d3_signals,
            tip="Mention a specific memory you shared — a day, a moment, a habit."
        ),
        DimensionScore(
            name="Instruction / Final Wish",
            score=d4_score, max_score=20,
            found_signals=d4_signals,
            tip="Tell them what you hope for their future — one wish or one piece of advice."
        ),
        DimensionScore(
            name="Apology / Closure",
            score=d5_score, max_score=20,
            found_signals=d5_signals,
            tip="Close with love, forgiveness, or a farewell. Let them know it's okay."
        ),
        DimensionScore(
            name="Letter Length",
            score=len_score, max_score=20,
            found_signals=[f"{word_count} words"],
            tip="Aim for at least 60 words — enough to say what matters."
        ),
    ]

    # ── Suggestions (up to 3 weakest dimensions) ─────────────────────────────
    scored_dims = sorted(dimensions[:5], key=lambda d: d.score)
    suggestions = []
    for dim in scored_dims:
        if dim.score < 12 and dim.tip:
            suggestions.append(dim.tip)
        if len(suggestions) >= 3:
            break

    grade = _grade(total_score)
    dominant = max(dimensions[:5], key=lambda d: d.score).name
    verdict = _verdict(grade, dominant)

    return LetterScoreResult(
        total_score=total_score,
        grade=grade,
        dimensions=dimensions,
        suggestions=suggestions,
        verdict=verdict,
        word_count=word_count,
        is_hinglish=is_hinglish
    )
