import pandas as pd
import matplotlib.pyplot as plt

# Load distribution data
station_booking_counts = pd.read_csv("station_booking_distribution.csv")

# Plot bar chart
plt.figure(figsize=(15, 6))
plt.bar(station_booking_counts['station_id'], station_booking_counts['booking_count'])
plt.xlabel("Station ID")
plt.ylabel("Number of Bookings")
plt.title("Station-wise Booking Distribution")
plt.grid(True)
plt.savefig("station_booking_distribution_chart.png")
plt.show()
print("✅ Station booking distribution chart saved as 'station_booking_distribution_chart.png'")
