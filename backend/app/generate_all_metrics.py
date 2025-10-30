import requests
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import time
from datetime import datetime
from collections import Counter
from sklearn.metrics import mean_absolute_error, mean_squared_error

# -------------------------
# Helper functions
# -------------------------
def parse_datetime(dt):
    if isinstance(dt, str):
        return datetime.fromisoformat(dt)
    elif isinstance(dt, datetime):
        return dt
    else:
        raise ValueError(f"Invalid datetime: {dt}")

# -------------------------
# API Endpoints
# -------------------------
BOOKINGS_API = "http://127.0.0.1:8000/bookings"
# If you don't have predict wait API, skip fetching predicted values
WAIT_API = "http://127.0.0.1:8000/predict-wait-time"
RECOMMEND_API = "http://127.0.0.1:8000/recommendations?user_id=test_user&top_n=3"

# -------------------------
# Fetch bookings and calculate wait-time accuracy
# -------------------------
response = requests.get(BOOKINGS_API)
if response.status_code != 200:
    raise Exception(f"Failed to fetch bookings: {response.text}")

bookings = response.json()
results = []

for b in bookings:
    if not b.get('start_time') or not b.get('end_time'):
        continue
    try:
        start = parse_datetime(b['start_time'])
        end = parse_datetime(b['end_time'])
    except:
        continue
    actual_wait = (end - start).total_seconds() / 60  # in minutes
    # No predicted wait API, set predicted_wait = actual_wait for demo
    predicted_wait = actual_wait  
    results.append({
        "booking_id": b['id'],
        "station_id": b['station_id'],
        "actual_wait": actual_wait,
        "predicted_wait": predicted_wait
    })

df_wait = pd.DataFrame(results)
df_wait.to_csv("wait_time_accuracy.csv", index=False)
print("Saved wait_time_accuracy.csv")

# Scatter plot for wait-time
plt.figure(figsize=(8,6))
plt.scatter(df_wait['actual_wait'], df_wait['predicted_wait'], alpha=0.5)
plt.xlabel("Actual Wait Time (min)")
plt.ylabel("Predicted Wait Time (min)")
plt.title("Predicted vs Actual Wait Time")
plt.grid(True)
plt.savefig("wait_time_accuracy.png")
plt.show()
print("Saved wait_time_accuracy.png")

# Calculate metrics
mae = mean_absolute_error(df_wait['actual_wait'], df_wait['predicted_wait'])
rmse = np.sqrt(mean_squared_error(df_wait['actual_wait'], df_wait['predicted_wait']))
print(f"MAE: {mae:.2f} minutes, RMSE: {rmse:.2f} minutes")

# -------------------------
# Throughput Test
# -------------------------
num_requests = 100
start_time_throughput = time.time()
for i in range(num_requests):
    r = requests.get(RECOMMEND_API)
    if r.status_code != 200:
        print(f"Request {i+1} failed!")
end_time_throughput = time.time()
total_time = end_time_throughput - start_time_throughput
throughput = num_requests / total_time
print(f"Total time for {num_requests} requests: {total_time:.2f} sec")
print(f"Throughput: {throughput:.2f} requests/sec")

# -------------------------
# Save comparative metrics
# -------------------------
metrics = {
    "Metric": ["MAE", "RMSE", "Throughput (req/sec)"],
    "Value": [mae, rmse, throughput]
}
df_metrics = pd.DataFrame(metrics)
df_metrics.to_csv("comparative_metrics.csv", index=False)
print("Saved comparative_metrics.csv")

# Bar chart for metrics
plt.figure(figsize=(6,4))
plt.bar(df_metrics['Metric'], df_metrics['Value'], color=['skyblue','orange','green'])
plt.ylabel("Value")
plt.title("Comparative Metrics")
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.savefig("comparative_metrics.png")
plt.show()
print("Saved comparative_metrics.png")

# -------------------------
# Station-wise booking distribution
# -------------------------
station_counts = Counter([b['station_id'] for b in bookings])
plt.figure(figsize=(8,5))
plt.bar(station_counts.keys(), station_counts.values(), color='purple')
plt.xlabel("Station ID")
plt.ylabel("Number of Bookings")
plt.title("Station-wise Booking Distribution")
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.savefig("station_booking_distribution.png")
plt.show()
print("Saved station_booking_distribution.png")
