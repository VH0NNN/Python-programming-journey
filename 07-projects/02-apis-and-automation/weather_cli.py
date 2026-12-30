from pathlib import Path
import sqlite3
import time
from datetime import datetime
import requests

CACHE_TTL = 300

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

DB_NAME = Path(__file__).resolve().parent / "weather.db"


def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location TEXT NOT NULL,
                temperature TEXT NOT NULL,
                condition TEXT NOT NULL,
                fetched_at TEXT NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                lat REAL NOT NULL,
                lon REAL NOT NULL
            )
        """)


def get_favorites():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, lat, lon FROM favorites ORDER BY name")
        return cursor.fetchall()


def add_favorite(name, lat, lon):
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO favorites (name, lat, lon) VALUES (?, ?, ?)",
                (name, lat, lon),
            )
        print(f"Saved '{name}' to favorites.")
        return True
    except sqlite3.IntegrityError:
        print(f"[!] '{name}' is already in favorites.")
        return False


def remove_favorite(fav_id):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM favorites WHERE id = ?", (fav_id,))
        return cursor.rowcount > 0


def manage_favorites():
    favorites = get_favorites()
    print("\n=== Favorite Cities ===")
    if favorites:
        for i, (_, name, lat, lon) in enumerate(favorites, start=1):
            print(f"{i}. {name} ({lat:.2f}, {lon:.2f})")
    else:
        print("No saved favorite cities yet.")

    print("\n[A] Add city  |  [D] Delete favorite  |  [Number] Check weather  |  [Enter] Back")
    action = input("Choose action: ").strip().lower()
    if not action:
        return None
    if action == "a":
        query = input("Enter city name to save: ").strip()
        if not query:
            print("[!] City name cannot be empty.")
            return None
        result = search_city(query)
        if result:
            name, lat, lon = result
            add_favorite(name, lat, lon)
        return None
    if action == "d":
        if not favorites:
            print("[!] No favorites to delete.")
            return None
        try:
            idx = int(input("Enter favorite number to remove (0 to cancel): ").strip())
        except ValueError:
            print("[!] Invalid number.")
            return None
        if 1 <= idx <= len(favorites):
            fav_id, name, _, _ = favorites[idx - 1]
            if remove_favorite(fav_id):
                print(f"Removed '{name}' from favorites.")
        return None
    if action.isdigit():
        idx = int(action)
        if 1 <= idx <= len(favorites):
            _, name, lat, lon = favorites[idx - 1]
            return name, lat, lon
    print("[!] Invalid favorites action.")
    return None


def save_history(location, temperature, condition):
    fetched_at = datetime.now().strftime("%b %d, %Y at %I:%M %p").replace(" 0", " ")
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO history (location, temperature, condition, fetched_at) VALUES (?, ?, ?, ?)",
            (location, temperature, condition, fetched_at),
        )


def view_history():
    keyword = input("Filter history by city (Enter for all): ").strip()
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM history")
        total = cursor.fetchone()[0]
        cursor.execute("""
            SELECT location, COUNT(*) AS hits
            FROM history
            GROUP BY location
            ORDER BY hits DESC
            LIMIT 1
        """)
        top_row = cursor.fetchone()
        if keyword:
            pattern = f"%{keyword}%"
            cursor.execute(
                """
                SELECT location, temperature, condition, fetched_at
                FROM history
                WHERE LOWER(location) LIKE LOWER(?)
                ORDER BY id DESC
                LIMIT 10
                """,
                (pattern,),
            )
        else:
            cursor.execute("""
                SELECT location, temperature, condition, fetched_at
                FROM history
                ORDER BY id DESC
                LIMIT 10
            """)
        rows = cursor.fetchall()

    if not rows:
        if keyword:
            print(f"\n[!] No weather history matching '{keyword}'.")
        else:
            print("\nNo weather history yet.")
        return

    lines = [
        f"{i}. {location} - {temp}, {condition} ({fetched_at})"
        for i, (location, temp, condition, fetched_at) in enumerate(rows, start=1)
    ]
    title = f"Weather History: {keyword}" if keyword else "Recent Weather History"
    summary = f"Total lookups: {total}"
    if top_row:
        summary = f"{summary} | Top: {top_row[0]} ({top_row[1]}x)"
    content_width = max(46, len(title) + 2, len(summary), max(len(line) for line in lines))
    border = "=" * (content_width + 4)
    divider = "-" * (content_width + 4)

    print(f"\n{border}")
    print(f"| {title.center(content_width)} |")
    print(f"| {summary.center(content_width)} |")
    print(divider)
    for line in lines:
        print(f"| {line:<{content_width}} |")
    print(border)


def clear_history():
    confirm = input("\nAre you sure you want to clear all weather history? (y/n): ").strip().lower()
    if confirm != "y":
        print("Cancelled. History was not cleared.")
        return

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM history")
        deleted = cursor.rowcount

    print(f"Cleared {deleted} history record(s).")


def degrees_to_compass(degrees):
    directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    index = round(degrees / 45) % 8
    return directions[index]


def format_temperature(temp_c, unit="C"):
    if unit == "F":
        temp_f = (temp_c * 9 / 5) + 32
        return f"{temp_f:.1f} F"
    return f"{temp_c:.1f} C"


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
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,weather_code,wind_speed_10m,wind_direction_10m",
        "timezone": "auto",
    }

    print("Fetching weather data...")
    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.RequestException as err:
        print(f"[!] Network error: {err}")
        return None

    if response.status_code != 200:
        print(f"[!] Request failed with status code: {response.status_code}")
        return None

    return response.json()


def fetch_location_name(lat, lon):
    url = "https://nominatim.openstreetmap.org/reverse"
    params = {"lat": lat, "lon": lon, "format": "json"}
    headers = {"User-Agent": "PythonWeatherCLI/1.0"}

    print("Looking up location name...")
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


def search_city(query):
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": query, "format": "json", "limit": 1}
    headers = {"User-Agent": "PythonWeatherCLI/1.0"}

    print(f"Searching for '{query}'...")
    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
    except requests.RequestException as err:
        print(f"[!] Network error: {err}")
        return None

    if response.status_code != 200:
        print(f"[!] Search failed with status code: {response.status_code}")
        return None

    results = response.json()
    if not results:
        print(f"[!] No location found for '{query}'.")
        return None

    place = results[0]
    lat = float(place["lat"])
    lon = float(place["lon"])
    raw_name = place.get("display_name", query)
    parts = [part.strip() for part in raw_name.split(",")]
    if len(parts) >= 2:
        name = f"{parts[0]}, {parts[-1]}"
    else:
        name = raw_name
    return name, lat, lon


def get_custom_coordinates():
    try:
        lat = float(input("Enter latitude (-90 to 90): ").strip())
        lon = float(input("Enter longitude (-180 to 180): ").strip())
    except ValueError:
        print("[!] Invalid input. Please enter numeric coordinates.")
        return None

    if not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
        print("[!] Coordinates out of range. Latitude: -90 to 90, Longitude: -180 to 180.")
        return None

    return lat, lon


def display_weather(name, data, source, temp_unit="C"):
    current = data["current"]
    units = data["current_units"]
    tz_name = data.get("timezone", "Unknown")
    tz_abbr = data.get("timezone_abbreviation", "")
    last_updated = format_time(current.get("time", "Unknown"))
    code = current.get("weather_code")
    condition = WEATHER_CODES.get(code, f"Unknown (code {code})")

    rows = [
        ("Updated", f"{last_updated} ({tz_name} / {tz_abbr})"),
        ("Condition", condition),
        ("Temperature", format_temperature(current["temperature_2m"], temp_unit)),
    ]
    if "apparent_temperature" in current:
        rows.append(("Feels Like", format_temperature(current["apparent_temperature"], temp_unit)))
    wind_text = f"{current['wind_speed_10m']} {units['wind_speed_10m']}"
    if "wind_direction_10m" in current:
        compass = degrees_to_compass(current["wind_direction_10m"])
        wind_text = f"{wind_text} ({compass})"
    rows.extend([
        ("Humidity", f"{current['relative_humidity_2m']}{units['relative_humidity_2m']}"),
        ("Precipitation", f"{current['precipitation']} {units['precipitation']}"),
        ("Wind Speed", wind_text),
    ])

    title = f" {name} "
    meta = f"Source: {source}"
    content_width = max(
        46,
        len(title) + 2,
        len(meta),
        max(len(f"{label:<14}{value}") for label, value in rows),
    )
    border = "=" * (content_width + 4)
    divider = "-" * (content_width + 4)

    print(f"\n{border}")
    print(f"| {title.center(content_width)} |")
    print(f"| {meta.center(content_width)} |")
    print(divider)
    for label, value in rows:
        line = f"{label:<14}{value}"
        print(f"| {line:<{content_width}} |")
    print(border)


CITIES = {
    "1": ("Lapu-Lapu / Cebu", 10.31272592366545, 123.9599123185659),
    "2": ("Manila", 14.5995, 120.9842),
    "3": ("Davao City", 7.1907, 125.4553),
    "4": ("Baguio", 16.4023, 120.5960),
}


def display_menu(cache, now, temp_unit="C"):
    width = 46
    border = "=" * width
    divider = "-" * width

    print(f"\n{border}")
    print(f"| {f'Philippine Weather CLI ({temp_unit})'.center(width - 4)} |")
    print(divider)
    print(f"| {'Preset Cities':<{width - 4}} |")
    for key, (name, lat, lon) in CITIES.items():
        cache_key = f"{lat:.4f},{lon:.4f}"
        badge = ""
        if cache_key in cache:
            age = int(now - cache[cache_key][2])
            if age < CACHE_TTL:
                badge = f" [cached {age}s]"
        entry = f"  {key}. {name}{badge}"
        print(f"| {entry:<{width - 4}} |")
    print(divider)
    print(f"| {'Other Options':<{width - 4}} |")
    print(f"| {'  5. Search by city name':<{width - 4}} |")
    print(f"| {'  6. Enter custom coordinates':<{width - 4}} |")
    print(f"| {'  7. Favorite cities':<{width - 4}} |")
    print(f"| {'  8. View recent history':<{width - 4}} |")
    print(f"| {'  9. Clear history':<{width - 4}} |")
    print(f"| {' 10. Exit':<{width - 4}} |")
    print(border)
    print("Tip: Append 'r' to force refresh (e.g., 1r) | Type 'u' to toggle C/F")


def main():
    cache = {}
    temp_unit = "C"
    init_db()

    try:
        while True:
            display_menu(cache, time.time(), temp_unit)

            choice = input("Choose an option (1-10 or u): ").strip().lower()

            if choice == "u":
                temp_unit = "F" if temp_unit == "C" else "C"
                print(f"Switched temperature unit to {temp_unit}.")
                continue

            force_refresh = choice.endswith("r") and choice != "r"
            if force_refresh:
                choice = choice[:-1]

            if choice == "10":
                print("\nGoodbye!")
                break

            if choice == "9":
                clear_history()
                input("\nPress Enter to return to menu...")
                continue

            if choice == "8":
                view_history()
                input("\nPress Enter to return to menu...")
                continue

            if choice == "7":
                fav = manage_favorites()
                if not fav:
                    input("\nPress Enter to return to menu...")
                    continue
                name, lat, lon = fav
            elif choice == "5":
                query = input("Enter city name: ").strip()
                if not query:
                    print("[!] City name cannot be empty.")
                    continue
                result = search_city(query)
                if not result:
                    continue
                name, lat, lon = result
            elif choice == "6":
                coords = get_custom_coordinates()
                if not coords:
                    continue
                lat, lon = coords
                name = None
            elif choice in CITIES:
                name, lat, lon = CITIES[choice]
            else:
                print("[!] Invalid choice. Please enter 1-10 (or add 'r' to refresh).")
                continue

            cache_key = f"{lat:.4f},{lon:.4f}"
            now = time.time()

            if not force_refresh and cache_key in cache and (now - cache[cache_key][2]) < CACHE_TTL:
                data, name, saved_at = cache[cache_key]
                age = int(now - saved_at)
                source = f"cache: {age}s old"
            else:
                data = fetch_weather(lat, lon)
                if data:
                    if name is None:
                        location = fetch_location_name(lat, lon)
                        name = f"{location} ({lat:.4f}, {lon:.4f})"
                    cache[cache_key] = (data, name, now)
                    current = data["current"]
                    units = data["current_units"]
                    temp = f"{current['temperature_2m']}{units['temperature_2m']}"
                    code = current.get("weather_code")
                    condition = WEATHER_CODES.get(code, f"Unknown (code {code})")
                    save_history(name, temp, condition)
                source = "live API (forced)" if force_refresh else "live API"

            if data:
                display_weather(name, data, source, temp_unit)
                input("\nPress Enter to return to menu...")
    except (KeyboardInterrupt, EOFError):
        print("\n\nGoodbye!")


if __name__ == "__main__":
    main()
