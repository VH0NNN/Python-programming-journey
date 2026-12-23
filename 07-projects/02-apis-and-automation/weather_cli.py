import time
from datetime import datetime
import requests

CACHE_TTL = 300  # 5 minutes (in seconds)

WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Light rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Light snow",
    73: "Moderate snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Light rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Light snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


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
        "current": "temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m",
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
    "4": ("Baguio", 16.4023, 120.596