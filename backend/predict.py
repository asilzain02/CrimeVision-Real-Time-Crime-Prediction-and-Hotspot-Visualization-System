"""
predict.py
----------
Loads trained model and makes crime probability predictions.
"""

import os, pickle
import pandas as pd
import numpy as np


MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "models")


def load_model():
    with open(os.path.join(MODEL_DIR, "crime_model.pkl"), "rb") as f:
        clf = pickle.load(f)
    with open(os.path.join(MODEL_DIR, "label_encoder.pkl"), "rb") as f:
        le = pickle.load(f)
    with open(os.path.join(MODEL_DIR, "features.pkl"), "rb") as f:
        features = pickle.load(f)
    return clf, le, features


def predict_crime(
    latitude: float,
    longitude: float,
    hour: int,
    day_of_week: int,
    month: int,
    location_enc: int = 0,
    city_enc: int = 0,
) -> dict:
    """
    Returns predicted crime type and probability for each class.

    Parameters
    ----------
    latitude, longitude : GPS coordinates
    hour                : 0-23
    day_of_week         : 0=Monday … 6=Sunday
    month               : 1-12
    location_enc        : encoded location type (0 if unknown)
    city_enc            : encoded city id (0 if unknown)
    """
    clf, le, features = load_model()

    is_weekend = int(day_of_week >= 5)
    is_night   = int(hour >= 20 or hour <= 5)
    quarter    = (month - 1) // 3 + 1

    # row = pd.DataFrame([{
    #     "latitude":     latitude,
    #     "longitude":    longitude,
    #     "hour":         hour,
    #     "day_of_week":  day_of_week,
    #     "month":        month,
    #     "is_weekend":   is_weekend,
    #     "is_night":     is_night,
    #     "quarter":      quarter,
    #     "location_enc": location_enc,
    #     "city_enc":     city_enc,
    # }])[features]

    data = {
        "latitude": latitude,
        "longitude": longitude,
        "hour": hour,
        "day_of_week": day_of_week,
        "month": month,
        "is_weekend": is_weekend,
        "is_night": is_night,
        "quarter": quarter,
        "location_enc": location_enc,
        "city_enc": city_enc,
    }

    row = pd.DataFrame([data])

    # Ensure correct feature order and fill missing columns
    for f in features:
        if f not in row.columns:
            row[f] = 0

    row = row[features]



    # proba        = clf.predict_proba(row)[0]
    try:
        proba = clf.predict_proba(row)[0]
    except Exception as e:
        print("Prediction error:", e)
        raise
    pred_label   = clf.predict(row)[0]
    pred_crime   = le.inverse_transform([pred_label])[0]



    # Top-5 predictions
    top_indices  = np.argsort(proba)[::-1][:5]
    top_crimes   = [
        {"crime_type": le.inverse_transform([i])[0], "probability": round(float(proba[i]), 4)}
        for i in top_indices
    ]

    # Overall risk score (weighted sum of severity)
    severity = {
        "Murder": 1.0, "Robbery": 0.85, "Assault": 0.80,
        "Burglary": 0.70, "Drug Offense": 0.65, "Eve Teasing": 0.60,
        "Chain Snatching": 0.55, "Vehicle Theft": 0.50, "Theft": 0.45,
        "Fraud": 0.40, "Cyber Crime": 0.35, "Pickpocketing": 0.30,
    }
    risk_score = float(sum(
        proba[i] * severity.get(le.inverse_transform([i])[0], 0.3)
        for i in range(len(proba))
    ))

    return {
        "predicted_crime":   pred_crime,
        "confidence":        round(float(proba[pred_label]), 4),
        "risk_score":        round(risk_score, 4),
        "risk_level":        _risk_label(risk_score),
        "top_predictions":   top_crimes,
        "input": {
            "latitude": latitude, "longitude": longitude,
            "hour": hour, "day_of_week": day_of_week, "month": month,
        },
    }


def batch_predict(records: list) -> list:
    """
    records: list of dicts with keys matching predict_crime parameters.
    """
    return [predict_crime(**r) for r in records]


def _risk_label(score: float) -> str:
    if score >= 0.65:
        return "CRITICAL"
    elif score >= 0.45:
        return "HIGH"
    elif score >= 0.25:
        return "MEDIUM"
    else:
        return "LOW"


# ── CLI Test ──────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    result = predict_crime(
        latitude=19.07,
        longitude=72.87,
        hour=22,
        day_of_week=5,
        month=3,
    )
    print("Prediction result:")
    for k, v in result.items():
        print(f"  {k}: {v}")
