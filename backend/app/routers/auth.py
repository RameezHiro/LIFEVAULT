import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.security import create_token, get_current_user, hash_password, verify_password

router = APIRouter(prefix="/api", tags=["auth"])


@router.post("/register", response_model=schemas.TokenOut)
def register(body: schemas.RegisterBody, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == body.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    user = models.User(
        name=body.name,
        phone=body.phone,
        email=body.email,
        hashed_password=hash_password(body.password),
        inactivity_days=body.inactivity_days,
    )
    db.add(user)
    db.flush()

    tc = models.TrustedContact(
        user_id=user.id,
        name=body.trusted_contact.name,
        phone=body.trusted_contact.phone,
        email=body.trusted_contact.email,
        relation=body.trusted_contact.relation,
    )
    db.add(tc)
    db.flush()
    user.trusted_contact_id = tc.id
    db.commit()
    db.refresh(user)

    return schemas.TokenOut(access_token=create_token(user.email))


@router.post("/login", response_model=schemas.TokenOut)
def login(body: schemas.LoginBody, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == body.email).first()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    return schemas.TokenOut(access_token=create_token(user.email))


def _user_out(db: Session, user: models.User) -> schemas.UserOut:
    tc = None
    if user.trusted_contact_id:
        t = db.query(models.TrustedContact).filter(models.TrustedContact.id == user.trusted_contact_id).first()
        if t:
            tc = schemas.TrustedContactIn(
                name=t.name,
                phone=t.phone,
                email=t.email,
                relation=t.relation,
            )
    return schemas.UserOut(
        id=user.id,
        name=user.name,
        phone=user.phone,
        email=user.email,
        inactivity_days=user.inactivity_days,
        last_checkin=user.last_checkin,
        trusted_contact=tc,
    )


@router.get("/me", response_model=schemas.UserOut)
def me(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _user_out(db, user)


@router.patch("/me/switch", response_model=schemas.UserOut)
def update_switch_days(
    body: schemas.SwitchPatchBody,
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if body.inactivity_days < 7 or body.inactivity_days > 365:
        raise HTTPException(status_code=400, detail="inactivity_days must be 7–365")
    user.inactivity_days = body.inactivity_days
    db.commit()
    db.refresh(user)
    return _user_out(db, user)
