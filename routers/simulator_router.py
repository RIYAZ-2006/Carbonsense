from fastapi import APIRouter, Depends

from schemas.simulator_schemas import (
    FlightSwapRequest, DietChangeRequest,
    EnergyReductionRequest, TransportSwapRequest,
)
from services.impact_simulator import (
    simulate_flight_swap, simulate_diet_change,
    simulate_energy_reduction, simulate_transport_swap,
)
from config.jwt_utils import get_current_user

router = APIRouter(prefix="/simulate", tags=["simulator"])

# Note: these are pure CPU math (no DB/network), so they run instantly —
# no need for asyncio.to_thread() here unlike the ML predict routes.


@router.post("/flight-swap")
async def flight_swap(payload: FlightSwapRequest, user_id: str = Depends(get_current_user)):
    return simulate_flight_swap(
        payload.n_flights, payload.distance_km, payload.from_haul, payload.to_alternative
    )


@router.post("/diet-change")
async def diet_change(payload: DietChangeRequest, user_id: str = Depends(get_current_user)):
    return simulate_diet_change(payload.current_food_kg, payload.new_food_kg)


@router.post("/energy-reduction")
async def energy_reduction(payload: EnergyReductionRequest, user_id: str = Depends(get_current_user)):
    return simulate_energy_reduction(payload.current_kwh, payload.reduction_pct)


@router.post("/transport-swap")
async def transport_swap(payload: TransportSwapRequest, user_id: str = Depends(get_current_user)):
    return simulate_transport_swap(
        payload.distance_km_week, payload.from_mode, payload.to_mode
    )
