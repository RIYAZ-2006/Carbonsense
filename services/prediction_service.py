from fastapi import HTTPException

from models.emission_log import EmissionLog
from ml.predict import predict_segment


async def predict_user_segment(user_id: str, period: str) -> dict:
    """
    Reads the user's REAL logged breakdown for a given month (e.g. "2026-06")
    and classifies them into a lifestyle segment via KMeans.

    This is the bridge between "what the user actually logged" (Activity/EmissionLog)
    and "what the ML model thinks their pattern looks like" (KMeans cluster).
    """
    log = await EmissionLog.find_one(
        EmissionLog.user_id == user_id,
        EmissionLog.period == period,
    )

    if not log or not log.breakdown:
        raise HTTPException(
            status_code=404,
            detail="No activity data found for this period. Log some activities first.",
        )

    # EmissionLog.breakdown keys are "flight" | "food" | "energy" | "transport"
    # KMeans expects "_co2_kg" suffixed keys — translate here
    breakdown_for_model = {
        "flight_co2_kg":    log.breakdown.get("flight", 0.0),
        "food_co2_kg":      log.breakdown.get("food", 0.0),
        "energy_co2_kg":    log.breakdown.get("energy", 0.0),
        "transport_co2_kg": log.breakdown.get("transport", 0.0),
    }

    segment = await predict_segment(breakdown_for_model)

    # Persist the result back onto the log so the dashboard can read it directly
    log.segment = segment
    await log.save()

    return {
        "period": period,
        "segment": segment,
        "breakdown": log.breakdown,
        "total_co2_kg": round(log.total_co2_kg, 2),
    }
