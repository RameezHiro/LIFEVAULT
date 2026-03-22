from fastapi import APIRouter

from app.ml.categoriser import categorise_title
from app.ml.readiness import legacy_readiness_score
from app.ml.sentiment import analyse_khat
from app.schemas import MLCategoriseIn, MLKhatIn, MLScoreIn

router = APIRouter(prefix="/api/ml", tags=["ml"])


@router.post("/score")
def ml_score(body: MLScoreIn):
    return legacy_readiness_score(body)


@router.post("/analyse-khat")
def ml_analyse_khat(body: MLKhatIn):
    return analyse_khat(body.text)


@router.post("/categorise")
def ml_categorise(body: MLCategoriseIn):
    return categorise_title(body.title)
