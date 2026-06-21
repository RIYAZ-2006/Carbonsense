from beanie import Document, Indexed
from pydantic import Field
from datetime import datetime, timezone
from typing import Annotated, Literal, Optional


ActivityCategory = Literal["flight", "food", "energy", "transport"]


class Activity(Document):
    """
    A single logged activity by a user.
    `details` holds category-specific fields:
      flight    → {"distance_km": 500, "haul_type": "short"}
      food      → {"food_type": "beef", "quantity_kg": 1.5}
      energy    → {"kwh": 200} or {"lpg_kg": 14.2}
      transport → {"mode": "car", "distance_km": 30}
    """
    user_id: Annotated[str, Indexed()]
    category: ActivityCategory
    details: dict

    co2_kg: float                     # calculated emission for this entry
    logged_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "activities"
        indexes = [
            [("user_id", 1), ("logged_at", -1)],  # fast "last 30 days" queries
        ]

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "category": self.category,
            "details": self.details,
            "co2_kg": round(self.co2_kg, 2),
            "logged_at": self.logged_at.isoformat(),
        }
