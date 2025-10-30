import pandas as pd
from datetime import datetime

# Load CSVs
bookings_df = pd.read_csv("bookings_data.csv")
stations_df = pd.read_csv("stations_data.csv")

# Fix datetime parsing
bookings_df['start_time'] = pd.to_datetime(bookings_df['start_time'], errors='coerce')
bookings_df['end_time'] = pd.to_datetime(bookings_df['end_time'], errors='coerce')

# Check for invalid rows
print(f"Invalid start_time rows: {bookings_df['start_time'].isna().sum()}")
print(f"Invalid end_time rows: {bookings_df['end_time'].isna().sum()}")

# Drop invalid rows if any
bookings_df = bookings_df.dropna(subset=['start_time', 'end_time'])

# Proceed with metrics calculation (same as before)
total_stations = stations_df['id'].nunique()
total_bookings = len(bookings_df)
avg_bookings_per_station = total_bookings / total_stations
most_used_connector = bookings_df['connector_type'].mode()[0]
bookings_df['start_hour'] = bookings_df['start_time'].dt.hour
peak_hour = bookings_df['start_hour'].mode()[0]

print(f"📊 Total Stations: {total_stations}")
print(f"📊 Total Bookings: {total_bookings}")
print(f"📊 Avg Bookings per Station: {avg_bookings_per_station:.2f}")
print(f"📊 Most Used Connector Type: {most_used_connector}")
print(f"📊 Peak Booking Start Hour: {peak_hour}:00")

metrics = {
    "Total Stations": [total_stations],
    "Total Bookings": [total_bookings],
    "Avg Bookings per Station": [avg_bookings_per_station],
    "Most Used Connector Type": [most_used_connector],
    "Peak Booking Hour": [f"{peak_hour}:00"]
}

metrics_df = pd.DataFrame(metrics)
metrics_df.to_csv("performance_metrics.csv", index=False)
print("\n✅ Metrics saved to 'performance_metrics.csv'")
