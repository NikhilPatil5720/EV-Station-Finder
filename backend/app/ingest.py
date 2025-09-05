import requests

def fetch_stations(lat, lon, distance_km=10):
    url = (
        f"https://api.openchargemap.io/v3/poi/?output=json"
        f"&latitude={lat}&longitude={lon}"
        f"&distance={distance_km}&distanceunit=KM&maxresults=20"
    )
    headers = {"X-API-Key": "93088ee5-5b40-43af-abfc-aa089a37e150"}
    r = requests.get(url, headers=headers)
    return r.json()
