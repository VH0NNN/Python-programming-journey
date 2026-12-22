import requests


def fetch_weather(lat, lon):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
    }

    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.RequestException as err:
        print("Network error:", err)
        return None

    if response.status_code != 200:
        print("Request failed with status code:", response.status_code)
        return None

    return response.json()


CITIES = {
    "1": ("Lapu-Lapu / Cebu", 10.31272592366545, 123.9599123185659),
    "2": ("Manila", 14.5995, 120.9842),
    "3": ("Davao City", 7.1907, 125.4553),
    "4": ("Baguio", 16.4023, 120.5960),
}

cache = {}

while True:
    print("\n=== Philippine Weather CLI ===")
    for key, (name, _, _) in CITIES.items():
        print(f"{key}. {name}")
    print("5. Exit")

    choice = input("Choose a city: ").strip()

    if choice == "5":
        print("Goodbye!")
        break

    if choice not in CITIES:
        print("Invalid city choice.")
        continue

    name, lat, lon = CITIES[choice]

    if choice in cache:
        data = cache[choice]
        source = "cache (instant)"
    else:
        data = fetch_weather(lat, lon)
        if data:
            cache[choice] = data
        source = "live API"

    if data:
        current = data["current"]
        units = data["current_units"]
        print(f"\n=== {name} Weather [{source}] ===")
        print(f"Temperature: {current['temperature_2m']}{units['temperature_2m']}")
        print(f"Humidity:    {current['relative_humidity_2m']}{units['relative_humidity_2m']}")
        print(f"Wind Speed:  {current['wind_speed_10m']} {units['wind_speed_10m']}")