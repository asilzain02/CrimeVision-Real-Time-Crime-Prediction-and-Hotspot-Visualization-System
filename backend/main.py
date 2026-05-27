"""
main.py  –  FastAPI backend for Indian Crime Prediction System
--------------------------------------------------------------
Endpoints:
  GET  /                        Health check
  POST /predict                 Predict crime at a location/time
  GET  /hotspots                K-Means & DBSCAN hotspot clusters
  GET  /stats                   Summary statistics
  GET  /temporal                Hour / day / month breakdown
  GET  /crimes                  All crime records (paginated)
  GET  /map                     Folium HTML map
  GET  /rules                   Association rules (Apriori – Technique #3)

Run:
  pip install fastapi uvicorn folium mlxtend
  uvicorn main:app --reload --port 8000
"""

import os, sys, json
from datetime import datetime


# ── allow importing sibling modules ──────────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))

import pandas as pd

try:
    from fastapi import FastAPI, Query, HTTPException
    from fastapi.staticfiles import StaticFiles
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import HTMLResponse, JSONResponse
    from pydantic import BaseModel
    HAS_FASTAPI = True
except ImportError:
    HAS_FASTAPI = False
    print("[WARN] FastAPI not installed. Run: pip install fastapi uvicorn")

try:
    import folium
    from folium.plugins import HeatMap, MarkerCluster
    HAS_FOLIUM = True
except ImportError:
    HAS_FOLIUM = False
    print("[WARN] Folium not installed. Run: pip install folium")

from hotspot import (
    load_coordinates, kmeans_hotspots, dbscan_hotspots,
    temporal_analysis, summary_stats
)
from predict import predict_crime

# ── Technique #3: Apriori Association Rule Mining ─────────────────────────────
try:
    from apriori import get_association_rules
    HAS_APRIORI = True
except ImportError:
    HAS_APRIORI = False
    print("[WARN] apriori.py not found – /rules endpoint will be disabled.")

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "crime_dataset.csv")

# ── FastAPI App ───────────────────────────────────────────────────────────────
if HAS_FASTAPI:
    app = FastAPI(
        title="🇮🇳 Indian Crime Prediction API",
        description="Real-time crime prediction and hotspot detection for Indian cities.",
        version="1.0.0",
    )
    app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Pydantic Models ───────────────────────────────────────────────────────
    class PredictRequest(BaseModel):
        latitude:     float = 19.07
        longitude:    float = 72.87
        hour:         int   = 22
        day_of_week:  int   = 5      # 0=Mon … 6=Sun
        month:        int   = 3
        location_enc: int   = 0
        city_enc:     int   = 0

    # ── Routes ────────────────────────────────────────────────────────────────
    @app.get("/", tags=["Health"])
    def root():
        return {
            "status": "ok",
            "service": "Indian Crime Prediction API",
            "timestamp": datetime.utcnow().isoformat(),
            "endpoints": ["/predict", "/hotspots", "/stats", "/temporal", "/crimes", "/map", "/rules"],
        }

    @app.post("/predict", tags=["Prediction"])
    def predict(req: PredictRequest):
        """Predict the most likely crime type and risk level for given coordinates and time."""
        try:
            result = predict_crime(
                latitude=req.latitude,
                longitude=req.longitude,
                hour=req.hour,
                day_of_week=req.day_of_week,
                month=req.month,
                location_enc=req.location_enc,
                city_enc=req.city_enc,
            )
            return result
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/hotspots", tags=["Hotspots"])
    def hotspots(
        crime_type: str = Query("all", description="Filter by crime type or 'all'"),
        city:       str = Query("all", description="Filter by city or 'all'"),
        n_clusters: int = Query(9, ge=2, le=20, description="K-Means cluster count"),
    ):
        """Detect crime hotspots using K-Means and DBSCAN clustering."""
        try:
            df = load_coordinates(DATA_PATH, crime_type=crime_type, city=city)
            if len(df) < 5:
                raise HTTPException(status_code=404, detail="Not enough data for clustering.")

            km_centers, _   = kmeans_hotspots(df, n_clusters=min(n_clusters, len(df) // 2))
            db_clusters, noise = dbscan_hotspots(df)

            return {
                "kmeans": {
                    "n_clusters": len(km_centers),
                    "centers":    km_centers,
                },
                "dbscan": {
                    "n_clusters":  len(db_clusters),
                    "noise_points":noise,
                    "clusters":    db_clusters,
                },
                "filter": {"crime_type": crime_type, "city": city},
            }
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/stats", tags=["Analytics"])
    def stats(city: str = Query("all")):
        """Crime summary statistics."""
        df = load_coordinates(DATA_PATH, city=city)
        return summary_stats(df)

    @app.get("/temporal", tags=["Analytics"])
    def temporal(city: str = Query("all")):
        """Crime distribution by hour, day, and month."""
        df = load_coordinates(DATA_PATH, city=city)
        return temporal_analysis(df)

    @app.get("/crimes", tags=["Data"])
    def crimes(
        page:       int = Query(1, ge=1),
        per_page:   int = Query(50, ge=1, le=500),
        city:       str = Query("all"),
        crime_type: str = Query("all"),
    ):
        """Return paginated crime records."""
        df = load_coordinates(DATA_PATH, crime_type=crime_type, city=city)
        total  = len(df)
        start  = (page - 1) * per_page
        end    = start + per_page
        subset = df.iloc[start:end]
        return {
            "total":    total,
            "page":     page,
            "per_page": per_page,
            "data":     subset.to_dict(orient="records"),
        }

    @app.get("/map", response_class=HTMLResponse, tags=["Visualization"])
    def generate_map(
        city:       str = Query("all"),
        crime_type: str = Query("all"),
        map_type:   str = Query("heatmap", description="heatmap | clusters | both"),
    ):
        """Generate and return a Folium interactive HTML map."""
        if not HAS_FOLIUM:
            raise HTTPException(status_code=503, detail="Folium not installed.")

        df = load_coordinates(DATA_PATH, crime_type=crime_type, city=city)
        if df.empty:
            raise HTTPException(status_code=404, detail="No data for given filters.")

        center_lat = float(df["latitude"].mean())
        center_lon = float(df["longitude"].mean())

        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=5 if city == "all" else 12,
            tiles="CartoDB dark_matter",
        )

        # HeatMap layer
        if map_type in ("heatmap", "both"):
            heat_data = df[["latitude", "longitude"]].values.tolist()
            HeatMap(heat_data, radius=15, blur=20, min_opacity=0.4).add_to(m)

        # Cluster markers
        if map_type in ("clusters", "both"):
            mc = MarkerCluster(name="Crime Markers").add_to(m)
            CRIME_COLORS = {
                "Theft": "blue", "Robbery": "red", "Assault": "darkred",
                "Murder": "black", "Burglary": "orange", "Cyber Crime": "purple",
                "Vehicle Theft": "cadetblue", "Fraud": "green",
                "Chain Snatching": "darkblue", "Drug Offense": "darkgreen",
                "Eve Teasing": "pink", "Pickpocketing": "lightblue",
            }
            for _, row in df.iterrows():
                color = CRIME_COLORS.get(row.get("crime_type", ""), "gray")
                folium.CircleMarker(
                    location=[row["latitude"], row["longitude"]],
                    radius=5,
                    color=color,
                    fill=True,
                    fill_opacity=0.7,
                    popup=folium.Popup(
                        f"<b>{row.get('crime_type','?')}</b><br>"
                        f"City: {row.get('city','?')}<br>"
                        f"Date: {row.get('date','?')} {row.get('time','')}<br>"
                        f"Location: {row.get('location_description','?')}",
                        max_width=200,
                    ),
                ).add_to(mc)

        # K-Means hotspot markers
        km_centers, _ = kmeans_hotspots(df, n_clusters=min(9, len(df) // 10 + 2))
        for c in km_centers[:9]:
            folium.Marker(
                location=[c["latitude"], c["longitude"]],
                icon=folium.Icon(color="red", icon="fire", prefix="fa"),
                popup=folium.Popup(
                    f"<b>🔥 Hotspot #{c['cluster_id']}</b><br>"
                    f"Crimes: {c['crime_count']}<br>"
                    f"Top: {c['top_crime']}<br>"
                    f"Risk: {c['risk_level']}",
                    max_width=200,
                ),
                tooltip=f"Hotspot – {c['risk_level']}",
            ).add_to(m)

        folium.LayerControl().add_to(m)

        # Legend
        legend_html = """
        <div style="position:fixed;bottom:30px;left:30px;z-index:9999;
                    background:rgba(0,0,0,0.75);color:white;padding:12px 18px;
                    border-radius:10px;font-family:Arial;font-size:13px;">
          <b>🇮🇳 India Crime Map</b><br>
          🔴 Assault / Robbery / Murder<br>
          🔵 Theft / Pickpocketing<br>
          🟠 Burglary<br>
          🟢 Fraud<br>
          🔥 Hotspot Center
        </div>"""
        m.get_root().html.add_child(folium.Element(legend_html))

        return m._repr_html_()

    # ── /rules  ── Association Rule Mining (Apriori – Technique #3) ──────────
    @app.get("/rules", tags=["Association Rules"])
    def rules(
        city:       str = Query("all", description="Filter by city or 'all'"),
        crime_type: str = Query("all", description="Filter by crime type or 'all'"),
    ):
        """
        Discover crime association rules using the Apriori algorithm.

        Example:
          GET /rules?city=Mumbai

        Returns top-10 rules sorted by confidence, e.g.:
          IF location=Street AND city=Mumbai  THEN crime=Theft  (conf 72%)
        """
        if not HAS_APRIORI:
            raise HTTPException(
                status_code=503,
                detail="Apriori module unavailable. Run: pip install mlxtend",
            )
        try:
            result = get_association_rules(
                crime_type=crime_type if crime_type != "all" else None,
                city=city       if city       != "all" else None,
            )
            return {"rules": result, "count": len(result)}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


# ── Standalone test (no FastAPI) ──────────────────────────────────────────────
else:
    print("FastAPI not available – run hotspot.py / predict.py directly for testing.")
