import time
import requests

CACHE_TTL = 300  # 5 minutes (in seconds)

def format_time(iso_time):
    try:
        dt = datetime.fromisoformat(iso_time)
        return dt.strftime("%b %d, %Y at %I:%M %p").replace(" 0", " ")
    except ValueError:
        return iso_time.replace("T", " ")


def fetch_weather(lat, lon):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        "timezone": "auto",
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


def fetch_location_name(lat, lon):
    url = "https://nominatim.openstreetmap.org/reverse"
    params = {"lat": lat, "lon": lon, "format": "json"}
    headers = {"User-Agent": "PythonWeatherCLI/1.0"}

    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
    except requests.RequestException:
        return "Unknown Location"

    if response.status_code != 200:
        return "Unknown Location"

    address = response.json().get("address", {})
    city = (
        address.get("city")
        or address.get("town")
        or address.get("municipality")
        or address.get("village")
        or address.get("county")
    )
    country = address.get("country", "")

    if city and country:
        return f"{city}, {country}"
    return country or "Unknown Location"


def get_custom_coordinates():
    try:
        lat = float(input("Enter latitude (-90 to 90): ").strip())
        lon = float(input("Enter longitude (-180 to 180): ").strip())
    except ValueError:
        print("Invalid input. Please enter numeric coordinates.")
        return None

    if not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
        print("Coordinates out of range.")
        return None

    return lat, lon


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
    print("5. Enter custom coordinates")
    print("6. Exit")

    choice = input("Choose an option: ").strip()

    if choice == "6":
        print("Goodbye!")
        break

    if choice == "5":
        coords = get_custom_coordinates()
        if not coords:
            continue
        lat, lon = coords
        name = None
    elif choice in CITIES:
        name, lat, lon = CITIES[choice]
    else:
        print("Invalid choice.")
        continue

    cache_key = f"{lat:.4f},{lon:.4f}"
    now = time.time()

    if cache_key in cache and (now - cache[cache_key][2]) < CACHE_TTL:
        data, name, _ = cache[cache_key]
        source = "cache (instant)"
    else:
        data = fetch_weather(lat, lon)
        if data:
            if name is None:
                location = fetch_location_name(lat, lon)
                name = f"{location} ({lat:.4f}, {lon:.4f})"
            cache[cache_key] = (data, name, now)
        source = "live API"

    if data:
        current = data["current"]
        units = data["current_units"]
        tz_name = data.get("timezone", "Unknown")
        tz_abbr = data.get("timezone_abbreviation", "")
        last_updated = current.get("time", "Unknown").replace("T", " ")

        print(f"\n=== {name} Weather [{source}] ===")
        print(f"Last Updated:  {last_updated} ({tz_name} / {tz_abbr})")
        print(f"Temperature:   {current['temperature_2m']}{units['temperature_2m']}")
        print(f"Humidity:      {current['relative_humidity_2m']}{units['relative_humidity_2m']}")
        print(f"Precipitation: {current['precipitation']} {units['precipitation']}")
        print(f"Wind Speed:    {current['wind_speed_10m']} {units['wind_speed_10m']}")