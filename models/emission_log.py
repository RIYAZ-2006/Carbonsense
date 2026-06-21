from beanie import Document, Indexed
from pydantic import Field
from datetime import datetime, timezone
from typing import Annotated, Optional


class EmissionLog(Document):
    """
    Monthly rollup per user. Updated whenever a new Activity is logged.
    period format: "2026-06"
    """
    user_id: Annotated[str, Indexed()]
    period: str

    total_co2_kg: float = 0.0
    breakdown: dict = Field(default_factory=dict)   # {"flight": 120.5, "food": 45.2, ...}

    # Filled in later by the ML layer (Random Forest / KMeans stages)
    predicted_annual_co2_kg: Optional[float] = None
    segment: Optional[str] = None                    # "high_emitter" | "average" | "low_emitter"

    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "emission_logs"
        indexes = [
            [("user_id", 1), ("period", 1)],   # one doc per user per month
        ]

    def to_dict(self) -> dict:
        return {
            "period": self.period,
            "total_co2_kg": round(self.total_co2_kg, 2),
            "breakdown": {k: round(v, 2) for k, v in self.breakdown.items()},
            "predicted_annual_co2_kg": self.predicted_annual_co2_kg,
            "segment": self.segment,
            "updated_at": self.updated_at.isoformat(),
        }
