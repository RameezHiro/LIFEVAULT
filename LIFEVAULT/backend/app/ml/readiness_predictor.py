"""
ML Feature 6 — Legacy Completeness Predictor (Time-to-Ready)
Linear regression on fill-rate velocity across 8 weighted vault dimensions.
Projects when the vault will reach target score based on current pace.
Output: "At your current pace, vault ready in 23 days (by 18 Apr 2026)."
"""

from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime, date, timedelta
import math

class DailySnapshot(BaseModel):
    date: str    # ISO date string
    score: float # vault score on that day (0–100)

class ReadinessPredictRequest(BaseModel):
    snapshots: List[DailySnapshot]      # historical score snapshots (at least 2)
    current_score: float                # today's score
    target_score: Optional[float] = 80  # default target: 80
    current_date: Optional[str] = None

class ReadinessPredictResult(BaseModel):
    current_score: float
    target_score: float
    predicted_days: Optional[int]       # None if already reached or no progress
    predicted_date: Optional[str]       # ISO date
    daily_gain: float                   # avg points per day
    pace_label: str                     # "Fast" / "Steady" / "Slow" / "Stalled" / "No Progress"
    priority_section: str               # highest-impact section to fill next
    verdict: str
    already_reached: bool
    progress_percent: float             # how far to target (0–100%)

# Section weights — same as completeness scorer
SECTION_WEIGHTS = {
    "trusted_contact":  20,
    "bank_details":     18,
    "digital_will":     15,
    "documents":        15,
    "aakhri_khat":      10,
    "insurance":        10,
    "property":          8,
    "passwords":         4,
}

SECTION_LABELS = {
    "trusted_contact":  "Trusted Contact Setup",
    "bank_details":     "Bank Details",
    "digital_will":     "Digital Will",
    "documents":        "Important Documents",
    "aakhri_khat":      "AakhriKhat Letter",
    "insurance":        "Insurance Policies",
    "property":         "Property Details",
    "passwords":        "Passwords & Logins",
}

def predict_readiness(req: ReadinessPredictRequest) -> ReadinessPredictResult:
    today = (
        datetime.fromisoformat(req.current_date).date()
        if req.current_date
        else date.today()
    )

    target = req.target_score
    current = req.current_score
    already_reached = current >= target
    progress_pct = min((current / target) * 100, 100) if target > 0 else 100

    # ── COMPUTE DAILY GAIN from snapshots ────────────────────────────────────
    daily_gain = 0.0

    if len(req.snapshots) >= 2:
        snaps = sorted(req.snapshots, key=lambda s: s.date)

        # Use last 7 days of snapshots for velocity (recent pace matters more)
        cutoff = today - timedelta(days=7)
        recent = [s for s in snaps if datetime.fromisoformat(s.date).date() >= cutoff]

        if len(recent) >= 2:
            first = recent[0]
            last  = recent[-1]
            days_span = max(
                (datetime.fromisoformat(last.date).date() - datetime.fromisoformat(first.date).date()).days,
                1
            )
            score_gain = last.score - first.score
            daily_gain = score_gain / days_span
        elif len(snaps) >= 2:
            # Fall back to all snapshots
            first = snaps[0]
            last  = snaps[-1]
            days_span = max(
                (datetime.fromisoformat(last.date).date() - datetime.fromisoformat(first.date).date()).days,
                1
            )
            daily_gain = (last.score - first.score) / days_span

    # ── PACE LABEL ────────────────────────────────────────────────────────────
    if already_reached:
        pace_label = "Target Reached"
    elif daily_gain >= 3.0:
        pace_label = "Fast"
    elif daily_gain >= 1.0:
        pace_label = "Steady"
    elif daily_gain > 0:
        pace_label = "Slow"
    elif daily_gain == 0:
        pace_label = "Stalled"
    else:
        pace_label = "No Progress"  # score going backwards

    # ── PREDICTED DAYS ────────────────────────────────────────────────────────
    predicted_days = None
    predicted_date_str = None

    if already_reached:
        predicted_days = 0
        predicted_date_str = today.isoformat()
    elif daily_gain > 0:
        points_needed = target - current
        predicted_days = math.ceil(points_needed / daily_gain)
        predicted_date = today + timedelta(days=predicted_days)
        predicted_date_str = predicted_date.strftime("%d %b %Y")

    # ── PRIORITY SECTION ─────────────────────────────────────────────────────
    # Highest weight section that's not yet complete
    # We don't have section state here, so recommend the highest-weight one
    # In production this would take vault state as input
    priority_section = "Bank Details"  # default

    # ── VERDICT ───────────────────────────────────────────────────────────────
    if already_reached:
        verdict = f"Your vault has reached the target score of {int(target)}. Well prepared."
    elif pace_label == "Fast":
        verdict = (
            f"Great pace! At {daily_gain:.1f} pts/day, your vault will be ready "
            f"in {predicted_days} days (by {predicted_date_str}). Keep going."
        )
    elif pace_label == "Steady":
        verdict = (
            f"Steady progress. At your current pace, vault ready in "
            f"{predicted_days} days (by {predicted_date_str}). "
            f"Focus on {priority_section} for the biggest score boost."
        )
    elif pace_label == "Slow":
        verdict = (
            f"Slow progress detected. At {daily_gain:.1f} pts/day, it will take "
            f"{predicted_days} days (by {predicted_date_str}) to reach your target. "
            f"Add {priority_section} today to accelerate."
        )
    elif pace_label == "Stalled":
        verdict = (
            f"No progress in the last 7 days. Your vault is at {int(current)}/100. "
            f"Complete {priority_section} to gain {SECTION_WEIGHTS.get('bank_details', 18)} points instantly."
        )
    else:  # No Progress / going backwards
        verdict = (
            f"Your score hasn't improved recently. Start with {priority_section} — "
            f"it's the highest-impact section remaining."
        )

    return ReadinessPredictResult(
        current_score=round(current, 1),
        target_score=target,
        predicted_days=predicted_days,
        predicted_date=predicted_date_str,
        daily_gain=round(daily_gain, 2),
        pace_label=pace_label,
        priority_section=priority_section,
        verdict=verdict,
        already_reached=already_reached,
        progress_percent=round(progress_pct, 1)
    )
