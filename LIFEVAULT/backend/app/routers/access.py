import json
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/api/access", tags=["access"])


class OtpResponse(BaseModel):
    message: str
    demo_otp: str


class VaultSnapshot(BaseModel):
    owner_name: str
    messages: list[dict[str, Any]]
    vault_items: list[dict[str, Any]]
    digital_will: list[dict[str, Any]]
    trusted_contact_name: str | None


@router.get("/{token}/meta")
def access_meta(token: str, db: Session = Depends(get_db)):
    row = db.query(models.AccessToken).filter(models.AccessToken.token == token).first()
    if not row or row.expires_at < datetime.utcnow():
        raise HTTPException(status_code=404, detail="Invalid or expired link")
    owner = db.query(models.User).filter(models.User.id == row.user_id).first()
    return {
        "valid": True,
        "owner_name": owner.name if owner else "Unknown",
        "expires_at": row.expires_at.isoformat(),
        "otp_verified": row.otp_verified,
    }


@router.post("/{token}/otp", response_model=OtpResponse)
def request_otp(token: str, db: Session = Depends(get_db)):
    row = db.query(models.AccessToken).filter(models.AccessToken.token == token).first()
    if not row or row.expires_at < datetime.utcnow():
        raise HTTPException(status_code=404, detail="Invalid or expired link")
    return OtpResponse(
        message="MVP: OTP shown here; production would SMS this code.",
        demo_otp=row.otp,
    )


@router.post("/{token}/verify", response_model=VaultSnapshot)
def verify_and_vault(token: str, body: schemas.AccessOtpVerify, db: Session = Depends(get_db)):
    otp = body.otp
    row = db.query(models.AccessToken).filter(models.AccessToken.token == token).first()
    if not row or row.expires_at < datetime.utcnow():
        raise HTTPException(status_code=404, detail="Invalid or expired link")
    if str(otp).strip() != str(row.otp).strip():
        raise HTTPException(status_code=403, detail="Invalid OTP")
    row.otp_verified = True
    row.accessed_at = datetime.utcnow()
    db.commit()

    user = db.query(models.User).filter(models.User.id == row.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Owner not found")

    khats = db.query(models.AakhriKhat).filter(models.AakhriKhat.user_id == user.id).all()
    messages = []
    for k in khats:
        em = None
        if k.emotion_data:
            try:
                em = json.loads(k.emotion_data)
            except json.JSONDecodeError:
                em = None
        messages.append(
            {
                "recipient_name": k.recipient_name,
                "recipient_relation": k.recipient_relation,
                "content": k.content,
                "emotion_data": em,
            }
        )

    items = db.query(models.VaultItem).filter(models.VaultItem.user_id == user.id).all()
    vault_items = []
    for it in items:
        try:
            payload = json.loads(it.payload) if it.payload else {}
        except json.JSONDecodeError:
            payload = {}
        vault_items.append(
            {
                "item_type": it.item_type,
                "title": it.title,
                "category": it.category,
                "payload": payload,
            }
        )

    wills = db.query(models.DigitalWillEntry).filter(models.DigitalWillEntry.user_id == user.id).all()
    digital_will = [{"asset_name": w.asset_name, "beneficiary": w.beneficiary, "notes": w.notes} for w in wills]

    tc_name = None
    if user.trusted_contact_id:
        tc = db.query(models.TrustedContact).filter(models.TrustedContact.id == user.trusted_contact_id).first()
        if tc:
            tc_name = tc.name

    return VaultSnapshot(
        owner_name=user.name,
        messages=messages,
        vault_items=vault_items,
        digital_will=digital_will,
        trusted_contact_name=tc_name,
    )


