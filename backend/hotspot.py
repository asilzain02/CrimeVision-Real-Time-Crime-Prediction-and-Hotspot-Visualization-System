"""
hotspot.py
----------
Detects crime hotspots using K-Means and DBSCAN clustering.
Returns cluster centers, labels, and high-risk zones.
"""

import os, pickle
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler


DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "crime_dataset_metropolitan_city.csv")
MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "models")


def load_coordinates(csv_path: str = DATA_PATH,
                     crime_type: str = None,
                     city: str = None) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    df.dropna(subset=["latitude", "longitude"], inplace=True)

    if crime_type and crime_type.lower() != "all":
        df = df[df["crime_type"].str.lower() == crime_type.lower()]
    if city and city.lower() != "all":
        df = df[df["city"].str.lower() == city.lower()]

    return df


# ── K-Means Hotspot Detection ──────────────────────────────────────────────────
def kmeans_hotspots(df: pd.DataFrame, n_clusters: int = None):
    """
    Returns:
        centers  : list of {lat, lon, cluster_id, crime_count, top_crime}
        labels   : per-row cluster assignments
    """
    if n_clusters is None:
        n_clusters = max(3, int(len(df) / 200))

    coords = df[["latitude", "longitude"]].values
    if len(coords) < n_clusters:
        n_clusters = max(2, len(coords) // 2)

    km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = km.fit_predict(coords)

    df = df.copy()
    df["cluster"] = labels

    centers = []
    for cid in range(n_clusters):
        cluster_df = df[df["cluster"] == cid]
        top_crime  = cluster_df["crime_type"].mode()[0] if len(cluster_df) else "Unknown"
        centers.append({
            "cluster_id":   int(cid),
            "latitude":     round(float(km.cluster_centers_[cid][0]), 6),
            "longitude":    round(float(km.cluster_centers_[cid][1]), 6),
            "crime_count":  int(len(cluster_df)),
            "top_crime":    top_crime,
            "risk_level":   _risk_level(len(cluster_df), len(df)),
        })

    # Sort by crime count descending
    centers.sort(key=lambda x: x["crime_count"], reverse=True)

    # Save model
    os.makedirs(MODEL_DIR, exist_ok=True)
    with open(os.path.join(MODEL_DIR, "kmeans_hotspot.pkl"), "wb") as f:
        pickle.dump(km, f)

    return centers, labels


# ── DBSCAN High-Density Zones ──────────────────────────────────────────────────
def dbscan_hotspots(df: pd.DataFrame, eps: float = 0.015, min_samples: int = 8): # ~1.5km radius for clustering
    """
    eps        : max distance between points in a cluster (degrees, ~1.5 km)
    min_samples: min points to form a dense cluster

    Returns:
        clusters : list of {lat, lon, size, top_crime, risk_level}
        n_noise  : number of noise points
    """
    coords  = df[["latitude", "longitude"]].values
    # scaler  = StandardScaler()
    # coords_scaled = scaler.fit_transform(coords)

    db     = DBSCAN(eps=eps, min_samples=min_samples, n_jobs=-1)
    labels = db.fit_predict(coords)
    # labels = db.fit_predict(coords_scaled)

    df = df.copy()
    df["dbscan_cluster"] = labels

    unique_labels = set(labels) - {-1}
    n_noise       = int(np.sum(labels == -1))

    clusters = []
    for cid in unique_labels:
        cluster_df = df[df["dbscan_cluster"] == cid]
        center_lat = float(cluster_df["latitude"].mean())
        center_lon = float(cluster_df["longitude"].mean())
        top_crime  = cluster_df["crime_type"].mode()[0]
        clusters.append({
            "cluster_id":  int(cid),
            "latitude":    round(center_lat, 6),
            "longitude":   round(center_lon, 6),
            "size":        int(len(cluster_df)),
            "top_crime":   top_crime,
            "risk_level":  _risk_level(len(cluster_df), len(df)),
            "crimes":      cluster_df["crime_type"].value_counts().to_dict(),
        })

    clusters.sort(key=lambda x: x["size"], reverse=True)
    return clusters, n_noise


# ── Temporal Hotspot Analysis ──────────────────────────────────────────────────
def temporal_analysis(df: pd.DataFrame) -> dict:
    """Returns crime counts by hour, day, month for charting."""
    df = df.copy()
    df["datetime"] = pd.to_datetime(df["date"] + " " + df["time"], errors="coerce")
    df.dropna(subset=["datetime"], inplace=True)

    hour_counts = df.groupby(df["datetime"].dt.hour).size().to_dict()
    day_counts  = df.groupby(df["datetime"].dt.day_name()).size().to_dict()
    month_counts= df.groupby(df["datetime"].dt.month).size().to_dict()

    return {
        "by_hour":  {str(k): int(v) for k, v in sorted(hour_counts.items())},
        "by_day":   {k: int(v) for k, v in day_counts.items()},
        "by_month": {str(k): int(v) for k, v in sorted(month_counts.items())},
    }


# ── Summary Statistics ─────────────────────────────────────────────────────────
def summary_stats(df: pd.DataFrame) -> dict:
    total  = len(df)
    top_ct = df["crime_type"].value_counts()
    city_ct= df["city"].value_counts() if "city" in df.columns else pd.Series()

    return {
        "total_crimes":      int(total),
        "unique_crime_types":int(df["crime_type"].nunique()),
        "most_common_crime": str(top_ct.index[0]) if len(top_ct) else "N/A",
        "crime_distribution":{k: int(v) for k, v in top_ct.items()},
        "city_distribution": {k: int(v) for k, v in city_ct.items()},
    }


# ── Helper ─────────────────────────────────────────────────────────────────────
def _risk_level(count: int, total: int) -> str:
    pct = count / total if total > 0 else 0
    if pct >= 0.10:
        return "CRITICAL"
    elif pct >= 0.05:
        return "HIGH"
    elif pct >= 0.02:
        return "MEDIUM"
    else:
        return "LOW"


# ── CLI Test ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    df = load_coordinates()
    print(f"Loaded {len(df)} records\n")

    print("=== K-MEANS HOTSPOTS ===")
    centers, _ = kmeans_hotspots(df, n_clusters=9)
    for c in centers[:5]:
        print(c)

    print("\n=== DBSCAN CLUSTERS ===")
    clusters, noise = dbscan_hotspots(df)
    print(f"Found {len(clusters)} dense clusters | Noise points: {noise}")
    for c in clusters[:5]:
        print(c)

    print("\n=== TEMPORAL ANALYSIS ===")
    t = temporal_analysis(df)
    print("Peak hour:", max(t["by_hour"], key=lambda k: t["by_hour"][k]))

    print("\n=== SUMMARY STATS ===")
    stats = summary_stats(df)
    print(stats)
