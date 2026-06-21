"""
Pure Python emission calculator — no I/O, no async needed.
Factors sourced from IPCC / India CEA 2023 grid average / EPA.
"""

EMISSION_FACTORS = {
    # kg CO2 per km per passenger
    "flight": {
        "short":  0.255,   # < 500km
        "medium": 0.195,   # 500-3000km
        "long":   0.150,   # > 3000km
    },
    # kg CO2 per kg of food
    "food": {
        "beef":        27.0,
        "lamb":        24.0,
        "pork":         7.6,
        "chicken":      6.9,
        "fish":         5.4,
        "dairy":        3.2,
        "vegetables":   2.0,
        "fruits":       1.1,
        "grains":       1.4,
    },
    # kg CO2 per unit
    "energy": {
        "kwh":    0.82,   # India CEA grid average
        "lpg_kg": 2.98,
    },
    # kg CO2 per km
    "transport": {
        "car":        0.171,
        "motorbike":  0.103,
        "bus":        0.105,
        "train":      0.041,
        "metro":      0.028,
    },
}


def calculate_co2(category: str, details: dict) -> float:
    """
    Returns CO2 in kg for a single activity entry.
    Raises ValueError on unknown category/subtype so bad data fails loudly.
    """
    if category == "flight":
        haul = details.get("haul_type", "medium")
        distance = float(details.get("distance_km", 0))
        factor = EMISSION_FACTORS["flight"].get(haul)
        if factor is None:
            raise ValueError(f"Unknown haul_type: {haul}")
        return distance * factor

    if category == "food":
        food_type = details.get("food_type")
        quantity = float(details.get("quantity_kg", 0))
        factor = EMISSION_FACTORS["food"].get(food_type)
        if factor is None:
            raise ValueError(f"Unknown food_type: {food_type}")
        return quantity * factor

    if category == "energy":
        if "kwh" in details:
            return float(details["kwh"]) * EMISSION_FACTORS["energy"]["kwh"]
        if "lpg_kg" in details:
            return float(details["lpg_kg"]) * EMISSION_FACTORS["energy"]["lpg_kg"]
        raise ValueError("energy details must include 'kwh' or 'lpg_kg'")

    if category == "transport":
        mode = details.get("mode")
        distance = float(details.get("distance_km", 0))
        factor = EMISSION_FACTORS["transport"].get(mode)
        if factor is None:
            raise ValueError(f"Unknown transport mode: {mode}")
        return distance * factor

    raise ValueError(f"Unknown category: {category}")
