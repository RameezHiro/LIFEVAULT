import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.security import get_current_user

router = APIRouter(prefix="/api", tags=["khat"])


def _khat_out(k: models.AakhriKhat) -> schemas.KhatOut:
    em = None
    if k.emotion_data:
        try:
            em = json.loads(k.emotion_data)
        except json.JSONDecodeError:
            em = None
    return schemas.KhatOut(
        id=k.id,
        recipient_name=k.recipient_name,
        recipient_relation=k.recipient_relation,
        content=k.content,
        emotion_data=em,
        delivered=k.delivered,
    )


@router.get("/khat", response_model=list[schemas.KhatOut])
def list_khat(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(models.AakhriKhat).filter(models.AakhriKhat.user_id == user.id).all()
    return [_khat_out(r) for r in rows]


@router.post("/khat", response_model=schemas.KhatOut)
def save_khat(
    body: schemas.KhatIn,
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    em_json = json.dumps(body.emotion_data) if body.emotion_data else None
    k = models.AakhriKhat(
        user_id=user.id,
        recipient_name=body.recipient_name,
        recipient_relation=body.recipient_relation,
        content=body.content,
        emotion_data=em_json,
    )
    db.add(k)
    db.commit()
    db.refresh(k)
    return _khat_out(k)


@router.put("/khat/{khat_id}", response_model=schemas.KhatOut)
def update_khat(
    khat_id: int,
    body: schemas.KhatIn,
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    k = (
        db.query(models.AakhriKhat)
        .filter(models.AakhriKhat.id == khat_id, models.AakhriKhat.user_id == user.id)
        .first()
    )
    if not k:
        raise HTTPException(status_code=404, detail="Not found")
    k.recipient_name = body.recipient_name
    k.recipient_relation = body.recipient_relation
    k.content = body.content
    k.emotion_data = json.dumps(body.emotion_data) if body.emotion_data else None
    db.commit()
    db.refresh(k)
    return _khat_out(k)


@router.delete("/khat/{khat_id}")
def delete_khat(
    khat_id: int,
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    k = (
        db.query(models.AakhriKhat)
        .filter(models.AakhriKhat.id == khat_id, models.AakhriKhat.user_id == user.id)
        .first()
    )
    if not k:
        raise HTTPException(status_code=404, detail="Not found")
    db.delete(k)
    db.commit()
    return {"ok": True}
