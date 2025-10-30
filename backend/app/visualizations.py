import pandas as pd
import matplotlib.pyplot as plt

# Load wait time accuracy CSV
df = pd.read_csv("wait_time_accuracy.csv")

# Booking Distribution per Station
station_counts = df.groupby("station_id").size()
station_counts.plot(kind="bar")
plt.xlabel("Station ID")
plt.ylabel("Number of Bookings")
plt.title("Booking Distribution per Station")
plt.savefig("station_booking_distribution.png")
plt.show()

# Throughput / Response Time plot (if simulated)
import numpy as np
num_requests = 100
response_times = np.random.normal(loc=0.2, scale=0.05, size=num_requests)
plt.plot(range(num_requests), response_times)
plt.xlabel("Request Index")
plt.ylabel("Response Time (s)")
plt.title("Response Time per Request")
plt.savefig("throughput_plot.png")
plt.show()
