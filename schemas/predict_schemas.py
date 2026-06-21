from pydantic import BaseModel, Field
from typing import Literal


class PredictRequest(BaseModel):
    n_flights_year: int = Field(ge=0, le=50)
    avg_flight_distance: float = Field(ge=0)
    monthly_kwh: float = Field(ge=0)
    transport_km_week: float = Field(ge=0)
    diet_type: Literal["vegetarian", "mixed", "heavy_meat"]
    transport_mode: Literal["car", "bus", "train", "metro", "motorbike"]
