"""
Loads the trained Random Forest + KMeans models ONCE at startup and exposes
predict functions for the FastAPI routes to call.

IMPORTANT — async note:
scikit-learn's .predict() is pure CPU work (no I/O), so it does NOT need
`await`. But since it can take a few ms-to-seconds on a busy server, we run
it in a threadpool via asyncio.to_thread() so it never blocks the event loop
that's serving other users' requests.
"""

import asyncio
import joblib
import pandas as pd
from pathlib import Path

MODEL_DIR = Path(__file__).parent / "trained_models"

# ── Loaded once at import time — NOT reloaded per-request ──
_rf_pipeline = joblib.load(MODEL_DIR / "rf_emission_model.joblib")
_kmeans_bundle = joblib.load(MODEL_DIR / "kmeans_segmentation.joblib")


def _predict_annual_co2_sync(features: dict) -> float:
    """
    features = {
        "n_flights_year": int,
        "avg_flight_distance": float,
        "monthly_kwh": float,
        "transport_km_week": float,
        "diet_type": "vegetarian" | "mixed" | "heavy_meat",
        "transport_mode": "car" | "bus" | "train" | "metro" | "motorbike",
    }
    """
    X = pd.DataFrame([features])
    prediction = _rf_pipeline.predict(X)[0]
    return round(float(prediction), 1)


def _predict_segment_sync(breakdown: dict) -> str:
    """
    breakdown = {"flight_co2_kg": .., "food_co2_kg": .., "energy_co2_kg": .., "transport_co2_kg": ..}
    Returns the human-readable segment label, e.g. "energy_heavy_1"
    """
    cols = _kmeans_bundle["feature_order"]  # e.g. flight_pct, food_pct, ...
    total = sum(breakdown.values()) or 1.0  # avoid div by zero

    proportions = {
        col: breakdown[col.replace("_pct", "_co2_kg")] / total
        for col in cols
    }

    X = pd.DataFrame([proportions])[cols]
    X_scaled = _kmeans_bundle["scaler"].transform(X)
    cluster_id = _kmeans_bundle["kmeans"].predict(X_scaled)[0]

    return _kmeans_bundle["cluster_labels"][cluster_id]


# ── Async wrappers — what the FastAPI routes actually call ──

async def predict_annual_co2(features: dict) -> float:
    return await asyncio.to_thread(_predict_annual_co2_sync, features)


async def predict_segment(breakdown: dict) -> str:
    return await asyncio.to_thread(_predict_segment_sync, breakdown)
