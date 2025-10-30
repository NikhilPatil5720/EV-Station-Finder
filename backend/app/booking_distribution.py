import requests
import pandas as pd
import matplotlib.pyplot as plt

# API endpoints
STATIONS_URL = "http://127.0.0.1:8000/stations"
BOOKINGS_URL = "http://127.0.0.1:8000/bookings"

# Fetch stations
stations_resp = requests.get(STATIONS_URL)
stations = stations_resp.json()

# Fetch bookings
bookings_resp = requests.get(BOOKINGS_URL)
bookings = bookings_resp.json()

# Create DataFrames
stations_df = pd.DataFrame(stations)
bookings_df = pd.DataFrame(bookings)

# ✅ Analysis 1: Booking distribution per station
station_booking_counts = bookings_df['station_id'].value_counts().sort_index()

plt.figure(figsize=(12, 6))
station_booking_counts.plot(kind='bar')
plt.xlabel("Station ID")
plt.ylabel("Number of Bookings")
plt.title("Number of Bookings per Station")
plt.grid(True)
plt.show()

# ✅ Analysis 2: Connector type distribution
connector_counts = bookings_df['connector_type'].value_counts()

plt.figure(figsize=(8, 6))
connector_counts.plot(kind='pie', autopct='%1.1f%%')
plt.title("Connector Type Usage Distribution")
plt.ylabel("")
plt.show()

# ✅ Save data for table representation
bookings_df.to_csv("bookings_data.csv", index=False)
stations_df.to_csv("stations_data.csv", index=False)

print("Analysis complete. Data saved to 'bookings_data.csv' and 'stations_data.csv'")

print("Columns in bookings data:", bookings_df.columns)
print(bookings_df.head())




