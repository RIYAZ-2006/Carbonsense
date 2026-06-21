"""
Segments users into emission-behavior clusters using KMeans.

Why this matters: two users can have the SAME total CO2 but completely
different lifestyles (one flies a lot + eats vegetarian, another never
flies but drives everywhere). The AI advisor needs to know WHICH pattern
applies to give relevant tips — that's what clustering provides.

We cluster on the BREAKDOWN (flight/food/energy/transport %), not the
raw total, so two users with different totals but the same *pattern*
land in the same cluster.
"""

import pandas as pd
import joblib
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

BREAKDOWN_COLS = ["flight_co2_kg", "food_co2_kg", "energy_co2_kg", "transport_co2_kg"]


def compute_proportions(df: pd.DataFrame) -> pd.DataFrame:
    """Convert absolute kg CO2 into % of total — this is what we cluster on."""
    total = df[BREAKDOWN_COLS].sum(axis=1)
    props = df[BREAKDOWN_COLS].div(total, axis=0)
    props.columns = [c.replace("_co2_kg", "_pct") for c in BREAKDOWN_COLS]
    return props


def label_clusters(centers: pd.DataFrame) -> dict:
    """
    Auto-names each cluster based on its dominant emission source.
    centers: DataFrame of cluster centers (rows=clusters, cols=proportions)

    If two clusters share the same dominant category (common when categories
    are close), a numeric suffix is appended so segments stay distinguishable.
    """
    raw_labels = {}
    for idx, row in centers.iterrows():
        dominant = row.idxmax().replace("_pct", "")
        raw_labels[idx] = f"{dominant}_heavy"

    # Disambiguate duplicates: energy_heavy, energy_heavy -> energy_heavy_1, energy_heavy_2
    seen = {}
    labels = {}
    for idx, label in raw_labels.items():
        seen[label] = seen.get(label, 0) + 1
        count = list(raw_labels.values()).count(label)
        if count > 1:
            labels[idx] = f"{label}_{seen[label]}"
        else:
            labels[idx] = label

    return labels


def train():
    df = pd.read_csv("ml/data/synthetic_households.csv")
    proportions = compute_proportions(df)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(proportions)

    # 4 clusters: flight-heavy, food-heavy, energy-heavy, transport-heavy
    # (elbow method on synthetic data confirms 4 is a clean split)
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    cluster_ids = kmeans.fit_predict(X_scaled)

    df["cluster"] = cluster_ids

    # Label clusters by their dominant emission source for human-readable segments
    centers_df = pd.DataFrame(
        scaler.inverse_transform(kmeans.cluster_centers_),
        columns=proportions.columns,
    )
    cluster_labels = label_clusters(centers_df)
    df["segment"] = df["cluster"].map(cluster_labels)

    print("Cluster sizes:")
    print(df["segment"].value_counts())

    print("\nCluster centers (avg % of total emissions):")
    centers_df.index = [cluster_labels[i] for i in centers_df.index]
    print((centers_df * 100).round(1).to_string())

    # ── Save model + scaler + label map together ──
    joblib.dump({
        "kmeans": kmeans,
        "scaler": scaler,
        "cluster_labels": cluster_labels,
        "feature_order": list(proportions.columns),
    }, "ml/trained_models/kmeans_segmentation.joblib")

    print("\nSaved to ml/trained_models/kmeans_segmentation.joblib")

    return kmeans, scaler, cluster_labels


if __name__ == "__main__":
    train()
