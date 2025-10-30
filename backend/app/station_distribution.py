import pandas as pd

# Load the saved bookings data
bookings_df = pd.read_csv("bookings_data.csv")

# Convert start_time to datetime properly
bookings_df['start_time'] = pd.to_datetime(bookings_df['start_time'], errors='coerce')

# Drop rows with invalid datetime (if any)
bookings_df = bookings_df.dropna(subset=['start_time'])

# Calculate bookings per station
station_booking_counts = bookings_df['station_id'].value_counts().reset_index()
station_booking_counts.columns = ['station_id', 'booking_count']

# Save to CSV
station_booking_counts.to_csv("station_booking_distribution.csv", index=False)
print("✅ Station-wise booking distribution saved to 'station_booking_distribution.csv'")



# import pandas as pd

# # Load your CSV file
# bookings_df = pd.read_csv("bookings_data.csv")

# # Convert to datetime and remove microseconds
# bookings_df['start_time'] = pd.to_datetime(bookings_df['start_time'], errors='coerce')
# bookings_df['end_time'] = pd.to_datetime(bookings_df['end_time'], errors='coerce')

# # Format back to string without microseconds
# bookings_df['start_time'] = bookings_df['start_time'].dt.strftime('%Y-%m-%dT%H:%M:%S')
# bookings_df['end_time'] = bookings_df['end_time'].dt.strftime('%Y-%m-%dT%H:%M:%S')

# bookings_df = bookings_df.dropna(subset=['start_time', 'end_time'])

# bookings_df.to_csv("bookings_data_clean.csv", index=False)
