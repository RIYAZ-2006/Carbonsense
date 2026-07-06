from datetime import datetime, timezone
from fastapi import HTTPException

from models.activity import Activity
from models.emission_log import EmissionLog
from services.calculator import calculate_co2
from schemas.activity_schemas import LogActivityRequest


async def log_activity(user_id: str, payload: LogActivityRequest) -> dict:
    # Pure CPU math — no await needed for this line itself
    try:
        co2_kg = calculate_co2(payload.category, payload.details)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    activity = Activity(
        user_id=user_id,
        category=payload.category,
        details=payload.details,
        co2_kg=co2_kg,
    )
    await activity.insert()                      # async — DB write

    await _update_monthly_rollup(user_id, payload.category, co2_kg)

    return activity.to_dict()


async def _update_monthly_rollup(user_id: str, category: str, co2_kg: float) -> None:
    period = datetime.now(timezone.utc).strftime("%Y-%m")

    log = await EmissionLog.find_one(
        EmissionLog.user_id == user_id,
        EmissionLog.period == period,
    )

    if not log:
        log = EmissionLog(user_id=user_id, period=period)

    log.total_co2_kg += co2_kg
    log.breakdown[category] = log.breakdown.get(category, 0.0) + co2_kg
    log.updated_at = datetime.now(timezone.utc)

    await log.save()


async def get_user_activities(user_id: str, limit: int = 50) -> list[dict]:
    activities = (
        await Activity.find(Activity.user_id == user_id)
        .sort(-Activity.logged_at)
        .limit(limit)
        .to_list()
    )
    return [a.to_dict() for a in activities]


async def get_current_month_summary(user_id: str) -> dict:
    period = datetime.now(timezone.utc).strftime("%Y-%m")
    log = await EmissionLog.find_one(
        EmissionLog.user_id == user_id,
        EmissionLog.period == period,
    )
    if not log:
        return {"period": period, "total_co2_kg": 0.0, "by_category": {}}
    return {**log.to_dict(), "by_category": log.to_dict()["breakdown"]}
