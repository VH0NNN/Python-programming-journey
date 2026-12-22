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



data = fetch_weather(10.31272592366545, 123.9599123185659)

if data:
    current = data["current"]
    units = data["current_units"]

    print("=== Local Weather ===")
    print(f"Temperature: {current['temperature_2m']}{units['temperature_2m']}")
    print(f"Humidity:    {current['relative_humidity_2m']}{units['relative_humidity_2m']}")
    print(f"Wind Speed:  {current['wind_speed_10m']} {units['wind_speed_10m']}")