"""
train_model.py
--------------
Improved model:
- Keeps original crime types (no mapping)
- Uses XGBoost
- Better feature engineering
- No unnecessary data loss
"""

import os, pickle
import pandas as pd
import numpy as np
from xgboost import XGBClassifier
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.utils.class_weight import compute_sample_weight
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

DATA_PATH  = os.path.join(os.path.dirname(__file__), "..", "data", "converted_dataset.csv")
MODEL_DIR  = os.path.join(os.path.dirname(__file__), "..", "models")
os.makedirs(MODEL_DIR, exist_ok=True)

# ── 1. Load Data ─────────────────────────────────────────
def load_data(path):
    df = pd.read_csv(path)
    print(f"[DATA] Loaded {len(df)} rows")
    return df


# ── 2. Feature Engineering ───────────────────────────────
def engineer_features(df):
    df = df.copy()

    print("Before cleaning:", len(df))

    # Only drop critical missing values
    print("\nMissing values BEFORE cleaning:")
    print(df.isnull().sum())
    #df.dropna(subset=["latitude", "longitude", "date", "time", "crime_type"], inplace=True)

    df = df[
        df["latitude"].notna() &
        df["longitude"].notna() &
        df["date"].notna() &
        df["crime_type"].notna()
    ]

    df["time"] = df["time"].fillna("12:00")


    # Normalize crime_type text
    df["crime_type"] = df["crime_type"].astype(str).str.strip().str.title()

    # Datetime
    # df["datetime"] = pd.to_datetime(
    #     df["date"] + " " + df["time"],
    #     format="%d-%m-%Y %H:%M",   # ✅ CORRECT FORMAT
    #     errors="coerce"
    # )
    #df.dropna(subset=["datetime"], inplace=True)

    df["datetime"] = pd.to_datetime(
        df["date"] + " " + df["time"],
        format="%Y-%m-%d %H:%M",   # ✅ EXACT MATCH
        errors="coerce"
    )

    print("Invalid datetime rows:", df["datetime"].isna().sum())

    df = df[df["datetime"].notna()]

    print("After preprocessing:", len(df))

    # Time features
    df["hour"] = df["datetime"].dt.hour
    df["day_of_week"] = df["datetime"].dt.dayofweek
    df["month"] = df["datetime"].dt.month

    # Time blocks
    def get_time_block(h):
        if 5 <= h < 12:
            return 0
        elif 12 <= h < 17:
            return 1
        elif 17 <= h < 21:
            return 2
        else:
            return 3

    df["time_block"] = df["hour"].apply(get_time_block)

    # Extra time features
    df["is_peak_hour"] = df["hour"].isin([8,9,18,19,20]).astype(int)
    df["is_late_night"] = ((df["hour"] >= 23) | (df["hour"] <= 4)).astype(int)

    # Spatial features (higher resolution)
    df["lat_grid"] = (df["latitude"] * 50).astype(int)
    df["lon_grid"] = (df["longitude"] * 50).astype(int)

    # Handle missing categorical
    df["location_description"] = df["location_description"].fillna("Unknown")
    df["city"] = df["city"].fillna("Unknown")

    # Encode categorical
    le_loc = LabelEncoder()
    df["location_enc"] = le_loc.fit_transform(df["location_description"])

    le_city = LabelEncoder()
    df["city_enc"] = le_city.fit_transform(df["city"])

    # 🔥 Frequency feature (IMPORTANT)
    loc_freq = df["location_description"].value_counts()
    df["location_freq"] = df["location_description"].map(loc_freq)

    # 🔥 Interaction feature
    df["location_time"] = df["location_enc"] * 10 + df["time_block"]

    print("Final dataset size:", len(df))

    return df


# ── 3. Encode Target ─────────────────────────────────────
def encode_target(df):
    le = LabelEncoder()
    # df["location_enc"] = df["location_enc"] // 3
    # crime_map = {
    #     # 🔴 Financial Crimes
    #     "Fraud": "Financial",
    #     "Identity Theft": "Financial",
    #     "Cybercrime": "Financial",
    #     "Counterfeiting": "Financial",

    #     # 🟠 Property Crimes
    #     "Burglary": "Property",
    #     "Vandalism": "Property",
    #     "Shoplifting": "Property",
    #     "Arson": "Property",

    #     # 🔵 Violent Crimes
    #     "Assault": "Violent",
    #     "Homicide": "Violent",
    #     "Kidnapping": "Violent",
    #     "Sexual Assault": "Violent",
    #     "Domestic Violence": "Violent",
    #     "Firearm Offense": "Violent",

    #     # 🟢 Drug-related Crimes
    #     "Drug Offense": "Drug",
    #     "Public Intoxication": "Drug",

    #     # 🟡 Vehicle-related Crimes
    #     "Vehicle - Stolen": "Vehicle",

    #     # ⚫ Traffic-related Crimes
    #     "Traffic Violation": "Traffic",

    #     # ⚪ Other Crimes
    #     "Illegal Possession": "Other",
    #     "Extortion": "Other",
    #     "Robbery": "Other"
    # }

    # df["crime_type"] = df["crime_type"].str.strip().str.title()
    # df["crime_type"] = df["crime_type"].map(crime_map).fillna("Other")
    df["geo_cluster"] = df["lat_grid"] * 1000 + df["lon_grid"]

    df["crime_label"] = le.fit_transform(df["crime_type"])
    return df, le


# ── 4. Features ──────────────────────────────────────────
FEATURES = [
    "latitude", "longitude",
    "lat_grid", "lon_grid",
    "hour", "day_of_week", "month",
    "time_block",
    "is_peak_hour", "is_late_night",
    "location_enc", "city_enc",
    "location_freq",
    
    "location_time"
]


# ── 5. Train Model ───────────────────────────────────────
def train(df, le):
    X = df[FEATURES]
    y = df["crime_label"].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print(f"[TRAIN] Training samples: {len(X_train)} | Test samples: {len(X_test)}")

    # clf = GradientBoostingClassifier(
    #     n_estimators=400,
    #     learning_rate=0.05,
    #     max_depth=4,
    #     subsample=0.8,
    #     random_state=42
    # )
    
    
    
    clf = XGBClassifier(
        n_estimators=400,
        max_depth=4,          # reduce from 6
        learning_rate=0.05,
        subsample=0.9,
        colsample_bytree=0.9,
        gamma=0.2,            # penalize splits
        objective='multi:softprob',
        eval_metric='mlogloss',
        random_state=42,
        n_jobs=-1
    )

    #clf.fit(X_train, y_train)

    sample_weights = compute_sample_weight(
        class_weight='balanced',
        y=y_train
    )

    clf.fit(X_train, y_train, sample_weight=sample_weights)
    proba = clf.predict_proba(X_test)

    # avoid single-class dominance
    proba = proba / proba.sum(axis=1, keepdims=True)

    y_pred = clf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)

    print(f"\n[EVAL] Accuracy: {acc:.4f}")
    print("\n[EVAL] Classification Report:")
    print(classification_report(y_test, y_pred, target_names=le.classes_, zero_division=0))

    # Feature importance
    fi = pd.Series(clf.feature_importances_, index=FEATURES).sort_values(ascending=False)
    print("\n[FEATURE IMPORTANCE]")
    print(fi)

    return clf


# ── 6. Save ──────────────────────────────────────────────
def save_model(clf, le):
    pickle.dump(clf, open(os.path.join(MODEL_DIR, "crime_model.pkl"), "wb"))
    pickle.dump(le, open(os.path.join(MODEL_DIR, "label_encoder.pkl"), "wb"))
    pickle.dump(FEATURES, open(os.path.join(MODEL_DIR, "features.pkl"), "wb"))
    print("\n[SAVE] Model saved successfully")


# ── MAIN ────────────────────────────────────────────────
if __name__ == "__main__":
    df = load_data(DATA_PATH)
    df = engineer_features(df)
    df, le = encode_target(df)

    model = train(df, le)
    save_model(model, le)

    print("\n✅ Training Complete")



    #DATASET EVALUATION
# [DATA] Loaded 40160 rows
# Before cleaning: 40160

# Missing values BEFORE cleaning:
# crime_type                  0
# latitude                    0
# longitude                   0
# date                        0
# time                    24332
# location_description        0
# city                        0
# dtype: int64
# Invalid datetime rows: 0
# After preprocessing: 40160
# Final dataset size: 40160
# [TRAIN] Training samples: 32128 | Test samples: 8032

# [EVAL] Accuracy: 0.1931

# [EVAL] Classification Report:
#                      precision    recall  f1-score   support

#               Arson       0.52      0.54      0.53       379
#             Assault       0.17      0.16      0.16       383
#            Burglary       0.11      0.08      0.09       396
#      Counterfeiting       0.07      0.07      0.07       374
#          Cybercrime       0.10      0.10      0.10       380
#   Domestic Violence       0.16      0.17      0.16       386
#        Drug Offense       0.09      0.09      0.09       378
#           Extortion       0.07      0.07      0.07       375
#     Firearm Offense       0.53      0.51      0.52       386
#               Fraud       0.09      0.09      0.09       393
#            Homicide       0.07      0.07      0.07       382
#      Identity Theft       0.16      0.16      0.16       384
#  Illegal Possession       0.10      0.12      0.11       379
#          Kidnapping       0.07      0.06      0.07       384
# Public Intoxication       0.08      0.09      0.08       382
#             Robbery       0.18      0.17      0.18       386
#      Sexual Assault       0.18      0.15      0.16       383
#         Shoplifting       0.09      0.09      0.09       372
#   Traffic Violation       1.00      1.00      1.00       383
#           Vandalism       0.08      0.08      0.08       395
#    Vehicle - Stolen       0.16      0.19      0.17       372

#            accuracy                           0.19      8032
#           macro avg       0.19      0.19      0.19      8032
#        weighted avg       0.19      0.19      0.19      8032


# [FEATURE IMPORTANCE]
# location_enc     0.486145
# location_freq    0.283149
# location_time    0.163115
# time_block       0.006507
# lat_grid         0.006384
# longitude        0.006310
# latitude         0.006231
# day_of_week      0.006212
# is_peak_hour     0.006164
# city_enc         0.006113
# month            0.006056
# lon_grid         0.006020
# hour             0.005839
# is_late_night    0.005755
# dtype: float32

# [SAVE] Model saved successfully

# ✅ Training Complete