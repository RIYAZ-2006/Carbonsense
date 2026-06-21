"""
Impact Simulator — answers "what if I changed X?" questions.

Takes a user's current breakdown and a proposed change, returns the
CO2 delta. This is pure math (reuses the same emission factors as
services/calculator.py) — no ML needed here, predictions are exact
recalculations, not estimates.

Used by:
  1. Direct API calls from the frontend ("what if I take the train instead?")
  2. The AI Advisor as a tool — Claude calls this to back up its tips with numbers
"""

from services.calculator import EMISSION_FACTORS, calculate_co2


def simulate_flight_swap(n_flights: int, distance_km: float, from_haul: str, to_alternative: str) -> dict:
    """
    to_alternative: "train" | "fewer_flights" | a different haul_type
    """
    current_co2 = n_flights * distance_km * EMISSION_FACTORS["flight"][from_haul]

    if to_alternative == "train":
        new_co2 = n_flights * distance_km * EMISSION_FACTORS["transport"]["train"]
    elif to_alternative == "fewer_flights":
        # halve the flight count as the suggested swap
        new_co2 = (n_flights // 2) * distance_km * EMISSION_FACTORS["flight"][from_haul]
    else:
        new_co2 = n_flights * distance_km * EMISSION_FACTORS["flight"].get(to_alternative, EMISSION_FACTORS["flight"][from_haul])

    return _build_result("flight", current_co2, new_co2, f"Switch {n_flights} flights to {to_alternative}")


def simulate_diet_change(current_food_kg: dict, new_food_kg: dict) -> dict:
    """
    current_food_kg / new_food_kg = {"beef": 15, "chicken": 40, "vegetables": 200, "dairy": 60}
    """
    current_co2 = sum(
        qty * EMISSION_FACTORS["food"].get(food, 0) for food, qty in current_food_kg.items()
    )
    new_co2 = sum(
        qty * EMISSION_FACTORS["food"].get(food, 0) for food, qty in new_food_kg.items()
    )

    return _build_result("food", current_co2, new_co2, "Diet composition change")


def simulate_energy_reduction(current_kwh: float, reduction_pct: float) -> dict:
    """reduction_pct: e.g. 0.2 for a 20% cut in electricity usage"""
    current_co2 = current_kwh * 12 * EMISSION_FACTORS["energy"]["kwh"]
    new_kwh = current_kwh * (1 - reduction_pct)
    new_co2 = new_kwh * 12 * EMISSION_FACTORS["energy"]["kwh"]

    return _build_result("energy", current_co2, new_co2, f"Reduce electricity usage by {int(reduction_pct*100)}%")


def simulate_transport_swap(distance_km_week: float, from_mode: str, to_mode: str) -> dict:
    current_co2 = distance_km_week * 52 * EMISSION_FACTORS["transport"][from_mode]
    new_co2 = distance_km_week * 52 * EMISSION_FACTORS["transport"][to_mode]

    return _build_result("transport", current_co2, new_co2, f"Switch commute from {from_mode} to {to_mode}")


def _build_result(category: str, current_co2: float, new_co2: float, description: str) -> dict:
    savings = current_co2 - new_co2
    savings_pct = (savings / current_co2 * 100) if current_co2 > 0 else 0

    return {
        "category": category,
        "description": description,
        "current_co2_kg": round(current_co2, 1),
        "projected_co2_kg": round(new_co2, 1),
        "savings_kg": round(savings, 1),
        "savings_pct": round(savings_pct, 1),
    }
