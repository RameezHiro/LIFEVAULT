from datetime import datetime
from typing import Any

from pydantic import BaseModel, EmailStr, Field


class TrustedContactIn(BaseModel):
    name: str
    phone: str
    email: EmailStr | None = None
    relation: str


class RegisterBody(BaseModel):
    name: str
    phone: str
    email: EmailStr
    password: str = Field(min_length=6)
    trusted_contact: TrustedContactIn
    inactivity_days: int = 90


class LoginBody(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    name: str
    phone: str
    email: str
    inactivity_days: int
    last_checkin: datetime
    trusted_contact: TrustedContactIn | None = None

    class Config:
        from_attributes = True


class VaultItemIn(BaseModel):
    item_type: str
    title: str
    category: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class VaultItemOut(BaseModel):
    id: int
    item_type: str
    title: str
    category: str | None
    payload: dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True


class KhatIn(BaseModel):
    recipient_name: str
    recipient_relation: str
    content: str
    emotion_data: dict[str, Any] | None = None


class KhatOut(BaseModel):
    id: int
    recipient_name: str
    recipient_relation: str
    content: str
    emotion_data: dict[str, Any] | None
    delivered: bool

    class Config:
        from_attributes = True


class WillIn(BaseModel):
    asset_name: str
    beneficiary: str
    notes: str | None = None


class WillOut(BaseModel):
    id: int
    asset_name: str
    beneficiary: str
    notes: str | None

    class Config:
        from_attributes = True


class SwitchStatusOut(BaseModel):
    last_checkin: datetime
    inactivity_days: int
    days_since_checkin: int
    reminder_window: bool
    triggered: bool
    demo_access_link: str | None = None
    expires_at: datetime | None = None


class MLScoreIn(BaseModel):
    has_trusted_contact: bool
    bank_count: int
    will_count: int
    document_count: int
    khat_count: int
    insurance_count: int
    property_count: int
    password_count: int


class MLKhatIn(BaseModel):
    text: str


class MLCategoriseIn(BaseModel):
    title: str


class AccessOtpRequest(BaseModel):
    pass


class AccessOtpVerify(BaseModel):
    otp: str


class SwitchPatchBody(BaseModel):
    inactivity_days: int


# ---------------------------
# v2.0 ML endpoint schemas
# ---------------------------


class MLAnomalyIn(BaseModel):
    # Timestamps of the user's past logins (sorted or unsorted).
    login_times: list[datetime]
    # If omitted, defaults to current server time.
    now: datetime | None = None
    # Used for fallback logic when history is too small.
    inactivity_days: int = 90
    # Minimum history entries to compute a stable Z-score.
    min_history_entries: int = 3


class MLWillEntryIn(BaseModel):
    asset_name: str
    beneficiary: str


class MLWillCheckIn(BaseModel):
    will_entries: list[MLWillEntryIn]
    # Recipient names from farewell letters (khat). Used to detect "orphaned" recipients.
    letter_recipient_names: list[str] = Field(default_factory=list)
    # Jaccard similarity threshold to treat two beneficiary names as the "same person".
    name_match_threshold: float = 0.9
    # Lower threshold for flagging suspiciously similar names.
    similarity_threshold: float = 0.85


class MLPredictReadinessSnapshotIn(MLScoreIn):
    as_of: datetime


class MLPredictReadinessIn(BaseModel):
    history: list[MLPredictReadinessSnapshotIn]
    # Target score to estimate "time-to-ready".
    target_score: int = 80
    # If omitted, defaults to the latest snapshot time (or current server time if history is empty).
    now: datetime | None = None


class MLLetterScoreIn(BaseModel):
    text: str
