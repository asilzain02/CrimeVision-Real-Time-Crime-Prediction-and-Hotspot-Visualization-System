# 🇮🇳 Real-Time Crime Prediction & Hotspot Visualization – India

A production-quality machine learning system that analyzes Indian crime data, predicts future crimes, detects hotspots, and visualizes them on an interactive map dashboard.

---

## 📂 Project Structure

```
crime_prediction_project/
├── data/
│   ├── crime_dataset.csv          ← Generated / replace with real dataset
│   └── generate_dataset.py        ← Synthetic Indian city data generator
├── backend/
│   ├── main.py                    ← FastAPI server
│   ├── train_model.py             ← Model training pipeline
│   ├── predict.py                 ← Prediction module
│   └── hotspot.py                 ← K-Means & DBSCAN hotspot detection
├── models/
│   ├── crime_model.pkl            ← Trained RandomForestClassifier
│   ├── label_encoder.pkl          ← Crime type encoder
│   ├── features.pkl               ← Feature list
│   └── kmeans_hotspot.pkl         ← K-Means cluster model
├── frontend/
│   ├── index.html                 ← Dashboard UI
│   ├── script.js                  ← Leaflet map + Chart.js logic
│   └── style.css                  ← Dark theme styles
├── notebooks/
│   └── data_analysis.ipynb        ← Exploratory analysis
├── requirements.txt
└── README.md
```

---

## 🗃️ Real Indian Crime Datasets

| Source | URL | Description |
|--------|-----|-------------|
| **Kaggle – Indian Crimes Dataset** | https://www.kaggle.com/datasets/sudhanvahg/indian-crimes-dataset | Geo-tagged crime records with lat/lon |
| **Kaggle – NCRB Crime in India** | https://www.kaggle.com/datasets/rajanand/crime-in-india | State-wise 2001–2022, 75+ CSVs |
| **data.gov.in – NCRB Official** | https://www.data.gov.in/dataset-group-name/Crime%20Statistics | Government open data portal |
| **OpenCity Mumbai/Bengaluru 2023** | https://data.opencity.in/dataset?tags=Crime | City-level FIR data |
| **NCRB Official Reports** | https://ncrb.gov.in/crime-in-india-year-2022 | PDF + CSV format |

> **To use a real dataset:** Download and save as `data/crime_dataset.csv` with columns:
> `crime_type, latitude, longitude, date, time, location_description, city`

---

## ⚙️ Setup

### 1. Clone / extract the project

```bash
cd crime_prediction_project
```

### 2. Create virtual environment (recommended)

```bash
python3 -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🚀 Running the Project

### Step 1 – Generate Dataset (or use real data)

```bash
cd data
python generate_dataset.py
# → Generates data/crime_dataset.csv with 2,000 Indian city crime records
```

### Step 2 – Train the ML Model

```bash
cd backend
python train_model.py
# → Saves models/ crime_model.pkl, label_encoder.pkl, features.pkl
```

### Step 3 – Start FastAPI Backend

```bash
cd backend
# uvicorn main:app --reload --port 8000
uvicorn backend.main:app --host 0.0.0.0 --port 8000
# → Server at http://localhost:8000
# → Docs at http://localhost:8000/docs
```

### Step 4 – Open Frontend Dashboard

```bash
# Open in browser (no server needed)
open frontend/index.html          # macOS
xdg-open frontend/index.html      # Linux
start frontend/index.html         # Windows
```

> The frontend works in **offline mode** even without the backend — it uses embedded static data. Connect to the backend for live API responses.

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| POST | `/predict` | Predict crime type & risk level |
| GET | `/hotspots` | K-Means & DBSCAN cluster data |
| GET | `/stats` | Crime summary statistics |
| GET | `/temporal` | Crimes by hour/day/month |
| GET | `/crimes` | Paginated crime records |
| GET | `/map` | Folium HTML heatmap |

### Example Prediction Request

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 19.07,
    "longitude": 72.87,
    "hour": 22,
    "day_of_week": 5,
    "month": 3
  }'
```

### Example Response

```json
{
  "predicted_crime": "Chain Snatching",
  "confidence": 0.1450,
  "risk_score": 0.4821,
  "risk_level": "HIGH",
  "top_predictions": [
    {"crime_type": "Theft", "probability": 0.1850},
    {"crime_type": "Chain Snatching", "probability": 0.1450},
    {"crime_type": "Robbery", "probability": 0.1120}
  ]
}
```

---

## 🧠 ML Pipeline

### Features Used

| Feature | Description |
|---------|-------------|
| `latitude` | GPS latitude |
| `longitude` | GPS longitude |
| `hour` | Hour of day (0-23) |
| `day_of_week` | 0=Monday, 6=Sunday |
| `month` | Month (1-12) |
| `is_weekend` | Binary weekend flag |
| `is_night` | Binary night flag (20:00-05:00) |
| `quarter` | Quarter of year |
| `location_enc` | Encoded location type |
| `city_enc` | Encoded city |

### Model

- **Algorithm:** RandomForestClassifier (200 trees, balanced class weights)
- **Task:** Multi-class crime type classification
- **Output:** Crime type + probability per class → Risk score

---

## 🔥 Hotspot Detection

### K-Means Clustering
- Groups crime locations into N spatial clusters
- Returns cluster centers, crime counts, dominant crime type, risk level

### DBSCAN
- Density-based clustering — finds naturally dense crime zones
- Tolerates noise points (isolated crimes)
- No need to pre-specify cluster count

---

## 🗺️ Map Features

- **Dark CartoDB basemap** for high visibility
- **Heatmap layer** — crime density gradient (blue → orange → red)
- **Hotspot markers** — 🔥 icons at K-Means cluster centers
- **Click-to-predict** — click anywhere on map to get risk prediction
- **Real-time simulation** — new crime events appear every 5 seconds
- **Filters** by city, crime type, map layer

---

## 📊 Dashboard Charts

1. **Crimes by Hour** — identifies night-time crime spikes
2. **Crimes by Day** — weekly pattern analysis
3. **Crime Type Donut** — distribution of all crime categories

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.10+, FastAPI, Uvicorn |
| ML | scikit-learn, pandas, numpy |
| Clustering | K-Means, DBSCAN |
| Maps | Leaflet.js, Leaflet.heat, Folium |
| Charts | Chart.js 4 |
| Frontend | HTML5, CSS3, Vanilla JS |
| Database | SQLite (optional extension) |

---

## 🔮 Future Enhancements

- [ ] LSTM time-series crime forecasting
- [ ] GeoJSON hotspot polygon overlays
- [ ] Live police alert push notifications
- [ ] Streamlit admin dashboard
- [ ] PostgreSQL + PostGIS for geospatial queries
- [ ] Docker deployment

---

## 📄 License

MIT License – free to use, modify, and distribute.
