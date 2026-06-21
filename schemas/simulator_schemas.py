from pydantic import BaseModel, Field
from typing import Literal, Dict


class FlightSwapRequest(BaseModel):
    n_flights: int = Field(ge=0)
    distance_km: float = Field(ge=0)
    from_haul: Literal["short", "medium", "long"]
    to_alternative: str  # "train" | "fewer_flights" | "short" | "medium" | "long"


class DietChangeRequest(BaseModel):
    current_food_kg: Dict[str, float]
    new_food_kg: Dict[str, float]


class EnergyReductionRequest(BaseModel):
    current_kwh: float = Field(ge=0)
    reduction_pct: float = Field(ge=0, le=1)


class TransportSwapRequest(BaseModel):
    distance_km_week: float = Field(ge=0)
    from_mode: Literal["car", "motorbike", "bus", "train", "metro"]
    to_mode: Literal["car", "motorbike", "bus", "train", "metro"]
