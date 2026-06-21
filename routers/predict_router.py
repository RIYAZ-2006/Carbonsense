from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Query

from schemas.predict_schemas import PredictRequest
from ml.predict import predict_annual_co2
from services.prediction_service import predict_user_segment
from config.jwt_utils import get_current_user

router = APIRouter(prefix="/predict", tags=["prediction"])


@router.post("/annual-co2")
async def predict_annual(
    payload: PredictRequest,
    user_id: str = Depends(get_current_user),
):
    """
    Manual what-if prediction — user enters hypothetical activity levels,
    gets a Random Forest estimate of their annual footprint.
    Used by the Impact Simulator (e.g. "what if I cut flights to 2/year?").
    """
    prediction = await predict_annual_co2(payload.model_dump())
    return {"predicted_annual_co2_kg": prediction}


@router.get("/segment")
async def get_segment(
    period: str = Query(default=None, description="YYYY-MM, defaults to current month"),
    user_id: str = Depends(get_current_user),
):
    """
    Classifies the user's REAL logged activity (this month by default)
    into a KMeans lifestyle segment.
    """
    if period is None:
        period = datetime.now(timezone.utc).strftime("%Y-%m")

    result = await predict_user_segment(user_id, period)
    return result
