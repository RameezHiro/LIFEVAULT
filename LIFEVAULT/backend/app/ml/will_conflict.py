"""
ML Feature 5 — Will Conflict Detector
Rule-based NLP + Jaccard fuzzy string similarity.
Detects 3 classes of conflict:
  1. Same asset → multiple beneficiaries (HIGH)
  2. Similar-looking beneficiary names → possible typos (MEDIUM)
  3. People in farewell letters but absent from will → orphaned (LOW)
"""

from pydantic import BaseModel
from typing import List, Optional
import re

class WillEntry(BaseModel):
    asset: str
    beneficiary: str
    note: Optional[str] = ""

class WillCheckRequest(BaseModel):
    will_entries: List[WillEntry]
    letter_recipients: Optional[List[str]] = []  # names from AakhriKhat

class Conflict(BaseModel):
    type: str           # "duplicate_asset" | "similar_name" | "orphaned_recipient"
    severity: str       # HIGH / MEDIUM / LOW
    description: str
    involved: List[str] # assets or names involved

class WillCheckResult(BaseModel):
    health_score: float          # 0–100
    conflicts: List[Conflict]
    conflict_count: int
    orphaned_recipients: List[str]
    verdict: str
    is_clean: bool

def _normalise(s: str) -> str:
    return re.sub(r'\s+', ' ', s.strip().lower())

def _jaccard_similarity(a: str, b: str) -> float:
    """Jaccard similarity on character bigrams."""
    def bigrams(s):
        s = _normalise(s)
        return set(s[i:i+2] for i in range(len(s) - 1))
    bg_a = bigrams(a)
    bg_b = bigrams(b)
    if not bg_a or not bg_b:
        return 0.0
    intersection = len(bg_a & bg_b)
    union = len(bg_a | bg_b)
    return intersection / union if union > 0 else 0.0

def _are_similar_names(a: str, b: str) -> bool:
    """Returns True if two names look like typos of each other."""
    na, nb = _normalise(a), _normalise(b)
    if na == nb:
        return False  # exact match is fine — same person
    sim = _jaccard_similarity(na, nb)
    return sim >= 0.55  # tuned threshold

def check_will(req: WillCheckRequest) -> WillCheckResult:
    conflicts = []
    entries = req.will_entries
    recipients = [_normalise(r) for r in (req.letter_recipients or [])]

    # ── CONFLICT CLASS 1: Same asset assigned to multiple beneficiaries ───────
    asset_map: dict[str, list[str]] = {}
    for entry in entries:
        key = _normalise(entry.asset)
        asset_map.setdefault(key, []).append(entry.beneficiary)

    for asset, beneficiaries in asset_map.items():
        if len(beneficiaries) > 1:
            conflicts.append(Conflict(
                type="duplicate_asset",
                severity="HIGH",
                description=(
                    f'Asset "{asset}" is assigned to {len(beneficiaries)} people: '
                    f'{", ".join(beneficiaries)}. Only one can inherit it.'
                ),
                involved=[asset] + beneficiaries
            ))

    # ── CONFLICT CLASS 2: Similar-looking beneficiary names (typos) ──────────
    beneficiary_names = list(set(entry.beneficiary for entry in entries))
    checked_pairs = set()

    for i in range(len(beneficiary_names)):
        for j in range(i + 1, len(beneficiary_names)):
            a, b = beneficiary_names[i], beneficiary_names[j]
            pair_key = tuple(sorted([_normalise(a), _normalise(b)]))
            if pair_key in checked_pairs:
                continue
            checked_pairs.add(pair_key)

            if _are_similar_names(a, b):
                sim = _jaccard_similarity(a, b)
                conflicts.append(Conflict(
                    type="similar_name",
                    severity="MEDIUM",
                    description=(
                        f'"{a}" and "{b}" look very similar '
                        f'(similarity: {sim:.0%}). Possible typo — are they the same person?'
                    ),
                    involved=[a, b]
                ))

    # ── CONFLICT CLASS 3: Orphaned letter recipients (in khat, not in will) ──
    will_beneficiaries_norm = set(_normalise(e.beneficiary) for e in entries)
    orphaned = []

    for recipient in recipients:
        # Check if this recipient (or something close) is in the will
        found = False
        for wb in will_beneficiaries_norm:
            if recipient == wb or _jaccard_similarity(recipient, wb) >= 0.6:
                found = True
                break
        if not found:
            orphaned.append(recipient)
            conflicts.append(Conflict(
                type="orphaned_recipient",
                severity="LOW",
                description=(
                    f'"{recipient}" received a personal letter but has no assets '
                    f'assigned in the Digital Will. Did you mean to include them?'
                ),
                involved=[recipient]
            ))

    # ── HEALTH SCORE ──────────────────────────────────────────────────────────
    penalty = 0
    for c in conflicts:
        if c.severity == "HIGH":   penalty += 25
        elif c.severity == "MEDIUM": penalty += 12
        elif c.severity == "LOW":  penalty += 5

    # Base score — reward for having entries
    base = min(len(entries) * 8, 60)  # up to 60 pts for coverage
    completeness_bonus = 40 if len(entries) >= 5 else len(entries) * 8
    health_score = max(0, min(100, completeness_bonus + base // 2 - penalty))

    if not entries:
        health_score = 0

    is_clean = len(conflicts) == 0

    # ── VERDICT ───────────────────────────────────────────────────────────────
    high_count = sum(1 for c in conflicts if c.severity == "HIGH")
    medium_count = sum(1 for c in conflicts if c.severity == "MEDIUM")
    low_count = sum(1 for c in conflicts if c.severity == "LOW")

    if is_clean and len(entries) >= 3:
        verdict = f"Your Digital Will looks clean. {len(entries)} assets, no conflicts detected."
    elif is_clean:
        verdict = f"No conflicts found, but consider adding more assets ({len(entries)} so far)."
    elif high_count > 0:
        verdict = f"{high_count} critical conflict(s) found. Same asset assigned to multiple people — fix before it causes family disputes."
    elif medium_count > 0:
        verdict = f"{medium_count} possible typo(s) in beneficiary names. Double-check the spellings."
    else:
        verdict = f"{low_count} people received letters but have no assets in your will. Consider adding them."

    return WillCheckResult(
        health_score=round(health_score, 1),
        conflicts=conflicts,
        conflict_count=len(conflicts),
        orphaned_recipients=orphaned,
        verdict=verdict,
        is_clean=is_clean
    )
