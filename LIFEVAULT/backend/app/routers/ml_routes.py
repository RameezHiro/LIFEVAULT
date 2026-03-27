from fastapi import APIRouter

from app.ml.categoriser import categorise_title
from app.ml.anomaly import inactivity_anomaly_detector
from app.ml.letter_score import score_letter_clarity
from app.ml.readiness import legacy_readiness_score
from app.ml.sentiment import analyse_khat
from app.ml.predict_readiness import predict_readiness
from app.ml.will_conflict import check_will_conflicts
from app.schemas import (
    MLAnomalyIn,
    MLCategoriseIn,
    MLKhatIn,
    MLLetterScoreIn,
    MLWillCheckIn,
    MLScoreIn,
    MLPredictReadinessIn,
)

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


# v2.0 ML endpoints (Hackathon MVP Edition)
@router.post("/anomaly")
def ml_anomaly(body: MLAnomalyIn):
    return inactivity_anomaly_detector(body)


@router.post("/will-check")
def ml_will_check(body: MLWillCheckIn):
    return check_will_conflicts(body)


@router.post("/predict-readiness")
def ml_predict_readiness(body: MLPredictReadinessIn):
    return predict_readiness(body)


@router.post("/letter-score")
def ml_letter_score(body: MLLetterScoreIn):
    return score_letter_clarity(body)
