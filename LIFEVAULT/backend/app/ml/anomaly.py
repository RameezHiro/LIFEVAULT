"""
ML Feature 4 — Inactivity Anomaly Detector
Z-score based anomaly detection on personal login intervals.
Learns each user's rhythm — a daily user triggers HIGH after 10 days,
a weekly user stays LOW for the same gap.
"""

from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, date
import math
import statistics

class AnomalyRequest(BaseModel):
    login_history: List[str]          # ISO date strings e.g. ["2025-01-01", "2025-01-03"]
    current_date: Optional[str] = None  # ISO date, defaults to today
    threshold_days: Optional[int] = 90  # fallback threshold

class AnomalyResult(BaseModel):
    risk_level: str          # LOW / MEDIUM / HIGH / CRITICAL
    risk_score: float        # 0–100
    z_score: Optional[float] # how many std devs above mean
    days_since_login: int
    personal_avg_gap: Optional[float]  # user's normal gap in days
    personal_std: Optional[float]
    recommendation: str
    method: str              # "zscore" or "threshold_fallback"
    verdict: str             # human-readable one-liner

def _parse_dates(date_strings: List[str]) -> List[date]:
    parsed = []
    for ds in date_strings:
        try:
            parsed.append(datetime.fromisoformat(ds).date())
        except Exception:
            pass
    return sorted(parsed)

def detect_anomaly(req: AnomalyRequest) -> AnomalyResult:
    today = (
        datetime.fromisoformat(req.current_date).date()
        if req.current_date
        else date.today()
    )

    login_dates = _parse_dates(req.login_history)

    if not login_dates:
        return AnomalyResult(
            risk_level="CRITICAL",
            risk_score=95.0,
            z_score=None,
            days_since_login=9999,
            personal_avg_gap=None,
            personal_std=None,
            recommendation="No login history found. Vault trigger may be imminent.",
            method="threshold_fallback",
            verdict="No login history on record. Treating as critical."
        )

    last_login = login_dates[-1]
    days_since = (today - last_login).days

    # Need at least 3 logins to compute meaningful stats
    if len(login_dates) < 3:
        # Fallback to simple threshold logic
        ratio = days_since / req.threshold_days
        risk_score = min(ratio * 100, 100)

        if risk_score < 30:   risk_level = "LOW"
        elif risk_score < 55: risk_level = "MEDIUM"
        elif risk_score < 80: risk_level = "HIGH"
        else:                 risk_level = "CRITICAL"

        return AnomalyResult(
            risk_level=risk_level,
            risk_score=round(risk_score, 1),
            z_score=None,
            days_since_login=days_since,
            personal_avg_gap=None,
            personal_std=None,
            recommendation=_recommendation(risk_level, days_since, None),
            method="threshold_fallback",
            verdict=f"Insufficient history ({len(login_dates)} logins). Using {req.threshold_days}-day threshold."
        )

    # Compute inter-login gaps
    gaps = [(login_dates[i] - login_dates[i-1]).days for i in range(1, len(login_dates))]

    avg_gap = statistics.mean(gaps)
    std_gap = statistics.stdev(gaps) if len(gaps) > 1 else 1.0
    std_gap = max(std_gap, 0.5)  # avoid division by zero

    # Z-score of current silence relative to personal baseline
    z = (days_since - avg_gap) / std_gap

    # Convert Z-score to 0–100 risk score
    # Z <= 0: normal, Z = 1: slightly odd, Z = 2: concerning, Z >= 3: critical
    if z <= 0:
        risk_score = max(0, 10 + z * 5)        # slightly below 10 if very early
    elif z <= 1:
        risk_score = 10 + (z * 20)             # 10–30
    elif z <= 2:
        risk_score = 30 + ((z - 1) * 35)       # 30–65
    elif z <= 3:
        risk_score = 65 + ((z - 2) * 25)       # 65–90
    else:
        risk_score = min(90 + ((z - 3) * 5), 100)  # 90–100

    risk_score = round(max(0, min(risk_score, 100)), 1)

    if risk_score < 25:   risk_level = "LOW"
    elif risk_score < 50: risk_level = "MEDIUM"
    elif risk_score < 75: risk_level = "HIGH"
    else:                 risk_level = "CRITICAL"

    return AnomalyResult(
        risk_level=risk_level,
        risk_score=risk_score,
        z_score=round(z, 2),
        days_since_login=days_since,
        personal_avg_gap=round(avg_gap, 1),
        personal_std=round(std_gap, 1),
        recommendation=_recommendation(risk_level, days_since, avg_gap),
        method="zscore",
        verdict=_verdict(risk_level, days_since, avg_gap, z)
    )

def _recommendation(risk_level: str, days: int, avg: Optional[float]) -> str:
    if risk_level == "LOW":
        return "All normal. No action needed."
    elif risk_level == "MEDIUM":
        return f"It has been {days} days since last login. Consider sending a gentle reminder."
    elif risk_level == "HIGH":
        if avg:
            return f"This user normally logs in every {avg:.0f} days. {days} days of silence is unusual. Alert recommended."
        return f"{days} days of inactivity detected. Alert the trusted contact soon."
    else:
        if avg:
            return f"CRITICAL: {days} days of silence vs normal {avg:.0f}-day rhythm. Trigger the Dead Man's Switch immediately."
        return f"CRITICAL: {days} days without login. Trigger alert now."

def _verdict(risk_level: str, days: int, avg: float, z: float) -> str:
    if risk_level == "LOW":
        return f"Within normal range. Last seen {days} days ago (avg gap: {avg:.0f} days)."
    elif risk_level == "MEDIUM":
        return f"Slightly above normal. {days} days vs usual {avg:.0f} days (Z={z:.1f})."
    elif risk_level == "HIGH":
        return f"Unusual silence. {days} days — {z:.1f} standard deviations above personal average."
    else:
        return f"Critical anomaly. {days} days of silence is {z:.1f}x beyond normal pattern. Switch may need to trigger."
