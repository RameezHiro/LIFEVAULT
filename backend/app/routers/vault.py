import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.security import get_current_user

router = APIRouter(prefix="/api/vault", tags=["vault"])


def _item_out(row: models.VaultItem) -> schemas.VaultItemOut:
    try:
        payload = json.loads(row.payload) if row.payload else {}
    except json.JSONDecodeError:
        payload = {}
    return schemas.VaultItemOut(
        id=row.id,
        item_type=row.item_type,
        title=row.title,
        category=row.category,
        payload=payload,
        created_at=row.created_at,
    )


@router.get("", response_model=list[schemas.VaultItemOut])
def list_vault(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(models.VaultItem).filter(models.VaultItem.user_id == user.id).all()
    return [_item_out(r) for r in rows]


@router.post("", response_model=schemas.VaultItemOut)
def add_item(
    body: schemas.VaultItemIn,
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = models.VaultItem(
        user_id=user.id,
        item_type=body.item_type,
        title=body.title,
        category=body.category,
        payload=json.dumps(body.payload),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _item_out(row)


@router.delete("/{item_id}")
def delete_item(
    item_id: int,
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(models.VaultItem)
        .filter(models.VaultItem.id == item_id, models.VaultItem.user_id == user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Not found")
    db.delete(row)
    db.commit()
    return {"ok": True}
