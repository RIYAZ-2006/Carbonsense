from pydantic import BaseModel, Field
from typing import Literal


class LogActivityRequest(BaseModel):
    category: Literal["flight", "food", "energy", "transport"]
    details: dict = Field(
        description=(
            "flight: {distance_km, haul_type}. "
            "food: {food_type, quantity_kg}. "
            "energy: {kwh} or {lpg_kg}. "
            "transport: {mode, distance_km}."
        )
    )
