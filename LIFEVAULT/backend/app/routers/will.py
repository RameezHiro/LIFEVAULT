from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.security import get_current_user

router = APIRouter(prefix="/api/will", tags=["will"])


@router.get("", response_model=list[schemas.WillOut])
def list_will(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(models.DigitalWillEntry).filter(models.DigitalWillEntry.user_id == user.id).all()
    return rows


@router.post("", response_model=schemas.WillOut)
def add_will(
    body: schemas.WillIn,
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = models.DigitalWillEntry(
        user_id=user.id,
        asset_name=body.asset_name,
        beneficiary=body.beneficiary,
        notes=body.notes,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.delete("/{will_id}")
def delete_will(
    will_id: int,
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(models.DigitalWillEntry)
        .filter(models.DigitalWillEntry.id == will_id, models.DigitalWillEntry.user_id == user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Not found")
    db.delete(row)
    db.commit()
    return {"ok": True}
