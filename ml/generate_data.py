"""
Generates synthetic but realistic household emission profiles for training.
Grounded in real-world ranges (India context, adjustable):
  - Flights: 0-12/year, short/medium/long haul
  - Diet: vegetarian / mixed / heavy-meat patterns
  - Energy: 50-800 kWh/month household electricity
  - Transport: car/bike/public transit commute patterns

Output: a DataFrame of engineered features + true annual CO2 (target for Random Forest)
"""

import numpy as np
import pandas as pd

np.random.seed(42)

# Emission factors (kg CO2) — same source as services/calculator.py, kept in sync
FLIGHT_FACTOR   = {"short": 0.255, "medium": 0.195, "long": 0.150}
FOOD_FACTOR     = {"beef": 27.0, "chicken": 6.9, "vegetables": 2.0, "dairy": 3.2}
ENERGY_KWH      = 0.82
TRANSPORT_FACTOR = {"car": 0.171, "motorbike": 0.103, "bus": 0.105, "train": 0.041, "metro": 0.028}

DIET_PROFILES = {
    "vegetarian":  {"beef": 0,   "chicken": 0,   "vegetables": 300, "dairy": 80},
    "mixed":       {"beef": 15,  "chicken": 40,  "vegetables": 200, "dairy": 60},
    "heavy_meat":  {"beef": 60,  "chicken": 80,  "vegetables": 100, "dairy": 50},
}

TRANSPORT_PROFILES = {
    "public_transit": {"mode": "metro",      "km_per_week": 80},
    "mixed_commute":  {"mode": "bus",        "km_per_week": 100},
    "car_heavy":      {"mode": "car",        "km_per_week": 150},
}


def generate_household(n: int = 2000) -> pd.DataFrame:
    rows = []

    for _ in range(n):
        # ── Flights ──
        n_flights = np.random.choice([0, 1, 2, 3, 4, 6, 8, 12],
                                      p=[0.25, 0.2, 0.2, 0.15, 0.1, 0.05, 0.03, 0.02])
        haul_type = np.random.choice(["short", "medium", "long"], p=[0.5, 0.35, 0.15])
        avg_distance = {"short": 350, "medium": 1500, "long": 6000}[haul_type]
        flight_co2 = n_flights * avg_distance * FLIGHT_FACTOR[haul_type]

        # ── Diet ──
        diet_type = np.random.choice(list(DIET_PROFILES.keys()), p=[0.3, 0.5, 0.2])
        diet = DIET_PROFILES[diet_type]
        food_co2 = sum(diet[food] * FOOD_FACTOR[food] for food in diet)

        # ── Energy ──
        monthly_kwh = np.random.normal(250, 100)
        monthly_kwh = max(50, monthly_kwh)
        energy_co2 = monthly_kwh * 12 * ENERGY_KWH

        # ── Transport ──
        transport_type = np.random.choice(list(TRANSPORT_PROFILES.keys()), p=[0.3, 0.4, 0.3])
        t_profile = TRANSPORT_PROFILES[transport_type]
        transport_co2 = t_profile["km_per_week"] * 52 * TRANSPORT_FACTOR[t_profile["mode"]]

        total_co2 = flight_co2 + food_co2 + energy_co2 + transport_co2

        # Add small noise to simulate real-world measurement variance
        total_co2 *= np.random.normal(1.0, 0.05)

        rows.append({
            # Features (what the model will use to predict)
            "n_flights_year":     n_flights,
            "avg_flight_distance": avg_distance,
            "diet_type":          diet_type,
            "monthly_kwh":        round(monthly_kwh, 1),
            "transport_km_week":  t_profile["km_per_week"],
            "transport_mode":     t_profile["mode"],

            # Target (what we want to predict)
            "annual_co2_kg":      round(total_co2, 1),

            # Breakdown (useful for the Impact Simulator later)
            "flight_co2_kg":      round(flight_co2, 1),
            "food_co2_kg":        round(food_co2, 1),
            "energy_co2_kg":      round(energy_co2, 1),
            "transport_co2_kg":   round(transport_co2, 1),
        })

    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = generate_household(2000)
    df.to_csv("ml/data/synthetic_households.csv", index=False)
    print(f"Generated {len(df)} synthetic household profiles")
    print(df[["annual_co2_kg", "diet_type", "transport_mode"]].describe(include="all"))
