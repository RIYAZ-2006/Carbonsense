from fastapi import APIRouter, Depends

from schemas.activity_schemas import LogActivityRequest
from services.activity_service import (
    log_activity,
    get_user_activities,
    get_current_month_summary,
)
from config.jwt_utils import get_current_user

router = APIRouter(prefix="/activities", tags=["activities"])


@router.post("", status_code=201)
async def create_activity(
    payload: LogActivityRequest,
    user_id: str = Depends(get_current_user),
):
    activity = await log_activity(user_id, payload)
    return {"message": "Activity logged", "activity": activity}


@router.get("")
async def list_activities(user_id: str = Depends(get_current_user)):
    activities = await get_user_activities(user_id)
    return {"activities": activities}


@router.get("/summary")
async def monthly_summary(user_id: str = Depends(get_current_user)):
    summary = await get_current_month_summary(user_id)
    return {"summary": summary}
