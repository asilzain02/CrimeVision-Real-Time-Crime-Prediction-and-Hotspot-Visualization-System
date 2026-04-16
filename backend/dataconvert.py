import pandas as pd
import numpy as np

# Load your dataset
df = pd.read_csv(r"E:\Zain collage file\SEM VIII\Data Mining Technique\Project\data\crime_dataset_india.csv")

# --- 1. Extract date and time ---
df["date"] = pd.to_datetime(df["Date of Occurrence"], errors="coerce").dt.date
df["time"] = pd.to_datetime(df["Time of Occurrence"], errors="coerce").dt.strftime("%H:%M")

# --- 2. Map columns ---
df_new = pd.DataFrame({
    "crime_type": df["Crime Description"].str.title(),
    "city": df["City"],
    "date": df["date"],
    "time": df["time"],
    "location_description": df["Crime Domain"]  # using domain as location type
})

# --- 3. Generate Latitude & Longitude (IMPORTANT) ---
# Fake but realistic coordinates based on city

city_coords = {
    "Ahmedabad": (23.0225, 72.5714),
    "Chennai": (13.0827, 80.2707),
    "Delhi": (28.7041, 77.1025),
    "Mumbai": (19.0760, 72.8777),
    "Pune": (18.5204, 73.8567),
    "Ludhiana": (30.9000, 75.8573)
}

def get_coords(city):
    if city in city_coords:
        lat, lon = city_coords[city]
        # add small randomness
        return lat + np.random.uniform(-0.05, 0.05), lon + np.random.uniform(-0.05, 0.05)
    return 20 + np.random.uniform(-5, 5), 75 + np.random.uniform(-5, 5)

coords = df_new["city"].apply(get_coords)
df_new["latitude"] = coords.apply(lambda x: x[0])
df_new["longitude"] = coords.apply(lambda x: x[1])

# --- 4. Final column order ---
df_new = df_new[[
    "crime_type",
    "latitude",
    "longitude",
    "date",
    "time",
    "location_description",
    "city"
]]

# --- 5. Save ---
df_new.to_csv("converted_dataset.csv", index=False)

print("✅ Dataset converted successfully!")