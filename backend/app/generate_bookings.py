# import requests
# from datetime import datetime, timedelta
# import random

# API_URL = "http://127.0.0.1:8000/bookings"  # Your Swagger URL base

# connector_types = ["Type1", "Type2", "CCS", "CHAdeMO"]

# start_time = datetime(2025, 8, 17, 21, 51) + timedelta(minutes=booking_id)
# end_time = start_time + timedelta(minutes=1)
# for i in range(1, 101):
#     payload = {
#     "id": booking_id,
#     "user_id": f"user{random.randint(1,100)}",
#     "station_id": random.randint(1,5),
#     "connector_type": random.choice(["Type2", "CHAdeMO", "CCS"]),
#     "start_time": start_time.strftime("%Y-%m-%dT%H:%M:%S"),
#     "end_time": end_time.strftime("%Y-%m-%dT%H:%M:%S"),
#     "status": "reserved"
#     }
    
#     response = requests.post(API_URL, json=payload)
#     if response.status_code == 200 or response.status_code == 201:
#         print(f"Booking {i} created successfully")
#     else:
#         print(f"Failed to create booking {i}: {response.text}")











import requests
from datetime import datetime, timedelta
import random

API_URL = "http://127.0.0.1:8000/bookings"  # Your Swagger URL base
connector_types = ["Type1", "Type2", "CCS", "CHAdeMO"]

base_time = datetime(2025, 8, 17, 21, 51)

for i in range(1, 101):
    start_time = base_time + timedelta(minutes=i)  # Increment 1 minute for each booking
    end_time = start_time + timedelta(minutes=1)
    TOTAL_STATIONS = 100
    payload = {
        "id": i,
        "user_id": f"user{random.randint(1,TOTAL_STATIONS)}",
        "station_id": random.randint(1,5),
        "connector_type": random.choice(connector_types),
        "start_time": start_time.strftime("%Y-%m-%dT%H:%M:%S"),
        "end_time": end_time.strftime("%Y-%m-%dT%H:%M:%S"),
        "status": "reserved"
    }

    response = requests.post(API_URL, json=payload)
    if response.status_code in [200, 201]:
        print(f"Booking {i} created successfully")
    else:
        print(f"Failed to create booking {i}: {response.text}")
