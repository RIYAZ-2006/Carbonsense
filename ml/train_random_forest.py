"""
Trains a Random Forest Regressor to predict annual CO2 emissions
from a user's activity pattern (flights, diet, energy, transport).

Why Random Forest here:
  - Handles mixed feature types well (numeric + categorical via encoding)
  - Captures non-linear interactions (e.g. heavy flyer + heavy meat = compounding)
  - Robust to outliers, doesn't need feature scaling
  - Explainable via feature_importances_ — useful for the AI advisor to know
    WHICH factor matters most for a given prediction
"""

import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

NUMERIC_FEATURES     = ["n_flights_year", "avg_flight_distance", "monthly_kwh", "transport_km_week"]
CATEGORICAL_FEATURES = ["diet_type", "transport_mode"]
TARGET               = "annual_co2_kg"


def build_pipeline() -> Pipeline:
    """
    A Pipeline bundles preprocessing + model into one object.
    This means at prediction time, you just call pipeline.predict(raw_df) —
    no need to manually re-encode categorical columns every time.
    """
    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ],
        remainder="passthrough",  # numeric features pass through unchanged
    )

    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=12,
        min_samples_leaf=4,
        random_state=42,
        n_jobs=-1,
    )

    return Pipeline(steps=[
        ("preprocess", preprocessor),
        ("model", model),
    ])


def train():
    df = pd.read_csv("ml/data/synthetic_households.csv")

    X = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    # ── Evaluate ──
    preds = pipeline.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    r2 = r2_score(y_test, preds)

    print(f"Random Forest trained.")
    print(f"  MAE: {mae:.1f} kg CO2  (avg prediction error)")
    print(f"  R²:  {r2:.3f}  (1.0 = perfect fit)")

    # ── Feature importance — tells us what drives emissions most ──
    cat_encoder = pipeline.named_steps["preprocess"].named_transformers_["cat"]
    cat_names = list(cat_encoder.get_feature_names_out(CATEGORICAL_FEATURES))
    all_feature_names = cat_names + NUMERIC_FEATURES

    importances = pipeline.named_steps["model"].feature_importances_
    importance_df = pd.DataFrame({
        "feature": all_feature_names,
        "importance": importances
    }).sort_values("importance", ascending=False)

    print("\nTop feature importances:")
    print(importance_df.head(8).to_string(index=False))

    # ── Save the trained pipeline ──
    joblib.dump(pipeline, "ml/trained_models/rf_emission_model.joblib")
    print("\nSaved to ml/trained_models/rf_emission_model.joblib")

    return pipeline


if __name__ == "__main__":
    train()
