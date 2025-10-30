import requests
import pandas as pd
from datetime import datetime
from sklearn.metrics import mean_absolute_error, mean_squared_error
import matplotlib.pyplot as plt
import numpy as np
import random

# -------------------------
# Helper function to parse datetime
# -------------------------
def parse_datetime(dt):
    if isinstance(dt, str):
        return datetime.fromisoformat(dt)
    elif isinstance(dt, datetime):
        return dt
    else:
        raise ValueError(f"Invalid datetime: {dt}")

# -------------------------
# Dummy predicted wait function
# -------------------------
def predict_wait_time(station_id):
    # Dummy prediction: random wait time between 1-10 minutes
    return random.randint(1, 10)

# -------------------------
# API Endpoint
# -------------------------
BOOKINGS_API = "http://127.0.0.1:8000/bookings"  # Replace with your actual bookings API

# -------------------------
# Fetch all bookings
# -------------------------
response = requests.get(BOOKINGS_API)
if response.status_code != 200:
    raise Exception(f"Failed to fetch bookings: {response.text}")

bookings = response.json()  # List of booking dicts
results = []

# -------------------------
# Process each booking
# -------------------------
for b in bookings:
    if not b.get('start_time') or not b.get('end_time'):
        print(f"Skipping booking {b.get('id')} due to missing start or end time")
        continue

    try:
        start = parse_datetime(b['start_time'])
        end = parse_datetime(b['end_time'])
    except ValueError as e:
        print(f"Skipping booking {b.get('id')} due to invalid datetime: {e}")
        continue

    actual_wait = (end - start).total_seconds() / 60  # in minutes

    # Use dummy predicted wait
    predicted_wait = predict_wait_time(b['station_id'])

    results.append({
        "booking_id": b['id'],
        "station_id": b['station_id'],
        "actual_wait": actual_wait,
        "predicted_wait": predicted_wait
    })

# -------------------------
# Save results to CSV
# -------------------------
df = pd.DataFrame(results)
df.to_csv("wait_time_accuracy.csv", index=False)
print("Saved wait_time_accuracy.csv")

# -------------------------
# Calculate error metrics
# -------------------------
if len(df) > 0:
    mae = mean_absolute_error(df['actual_wait'], df['predicted_wait'])
    rmse = np.sqrt(mean_squared_error(df['actual_wait'], df['predicted_wait']))
    print(f"MAE: {mae:.2f} minutes, RMSE: {rmse:.2f} minutes")
else:
    print("No valid bookings to calculate metrics.")

# -------------------------
# Generate scatter plot
# -------------------------
if len(df) > 0:
    plt.figure(figsize=(8,6))
    plt.scatter(df['actual_wait'], df['predicted_wait'], alpha=0.5, color='blue')
    plt.xlabel("Actual Wait Time (min)")
    plt.ylabel("Predicted Wait Time (min)")
    plt.title("Predicted vs Actual Wait Time")
    plt.grid(True)
    plt.savefig("wait_time_accuracy.png")
    plt.show()
    print("Saved wait_time_accuracy.png")
else:
    print("No valid bookings to plot.")
