import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.security import get_current_user

router = APIRouter(prefix="/api", tags=["switch"])


def _utc_for_response(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


@router.post("/checkin")
def checkin(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.last_checkin = datetime.utcnow()
    db.query(models.AccessToken).filter(models.AccessToken.user_id == user.id).delete()
    db.commit()
    return {"ok": True, "last_checkin": user.last_checkin.isoformat()}


@router.get("/switch/status", response_model=schemas.SwitchStatusOut)
def switch_status(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    now = datetime.utcnow()
    last = user.last_checkin
    if last.tzinfo is not None:
        last = last.replace(tzinfo=None)
    days_since = max(0, (now - last).days)
    reminder_window = (user.inactivity_days - days_since) <= 7 and days_since < user.inactivity_days

    active = (
        db.query(models.AccessToken)
        .filter(
            models.AccessToken.user_id == user.id,
            models.AccessToken.expires_at > now,
        )
        .order_by(models.AccessToken.id.desc())
        .first()
    )

    triggered = False
    demo_link = None
    exp_out = None

    if days_since >= user.inactivity_days:
        triggered = True
        if not active:
            raw = secrets.token_urlsafe(24)
            otp = f"{secrets.randbelow(900000) + 100000:06d}"
            exp = now + timedelta(hours=72)
            active = models.AccessToken(
                user_id=user.id,
                token=raw,
                otp=otp,
                triggered_at=now,
                expires_at=exp,
            )
            db.add(active)
            db.commit()
            db.refresh(active)
        demo_link = f"/access/{active.token}"
        exp_out = _utc_for_response(active.expires_at)

    elif active:
        triggered = True
        demo_link = f"/access/{active.token}"
        exp_out = _utc_for_response(active.expires_at)

    return schemas.SwitchStatusOut(
        last_checkin=user.last_checkin,
        inactivity_days=user.inactivity_days,
        days_since_checkin=days_since,
        reminder_window=reminder_window,
        triggered=triggered,
        demo_access_link=demo_link,
        expires_at=exp_out,
    )


@router.post("/switch/simulate-overdue")
def simulate_overdue(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.last_checkin = datetime.utcnow() - timedelta(days=user.inactivity_days + 1)
    db.commit()
    return {"ok": True}
