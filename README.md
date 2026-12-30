# Python Programming Journey

My hands-on journey learning Python by building practical projects—progressing from fundamentals to APIs, databases, machine learning, and full development.

## Learning Roadmap
- [x] **01 - Fundamentals** (variables, input, conditionals, loops, functions)
- [x] **02 - APIs & Automation** (`requests`, JSON parsing, timeouts, error handling, Open Library & Open-Meteo APIs)
- [x] **03 - Databases** (SQLite `CREATE`, `INSERT`, `SELECT`, `UPDATE`, `DELETE`, parameterized queries, context managers)
- [ ] **04 - Machine Learning**
- [ ] **05 - Development**
- [x] **07 - Projects**

## Practice Drills
- `02-apis-and-automation/first_api.py` — First HTTP GET request using the Cat Facts API
- `02-apis-and-automation/book_lookup.py` — Open Library search script
- `03-databases/sqlite_basics.py` — Self-contained SQLite CRUD demo
- `03-databases/movies_drill.py` — SQLite movies table CRUD drill

## Completed Projects

### CLI Library Management System (`07-projects/02-apis-and-automation/library_cli.py`)
A command-line library app with persistent SQLite storage (`library.db`) and live Open Library API lookup.

**Features:**
- Bordered terminal menu with live catalog stats (`Total | Available | Borrowed`)
- View books with optional status filter (`All`, `Available`, `Borrowed`)
- Add books via Open Library API lookup (with duplicate-title detection)
- Remove (with confirmation), borrow, and return books with `0` to cancel
- Case-insensitive title and author search using SQL `LIKE`
- Persistent SQLite storage with script-relative `library.db` path and context managers

**Concepts Practiced:**
- SQLite CRUD (`CREATE TABLE`, `INSERT`, `SELECT`, `UPDATE`, `DELETE`) & parameterized `?` queries
- HTTP API calls with `requests` (`timeout`, `RequestException` handling)
- Reusable helper functions (`pick_book()`, `display_book_list()`)
- Entry-point guards (`if __name__ == "__main__":`) and graceful `Ctrl+C` exit

### Philippine Weather CLI (`07-projects/02-apis-and-automation/weather_cli.py`)
A terminal weather dashboard powered by Open-Meteo and OpenStreetMap Nominatim with in-memory TTL caching and persistent SQLite lookup history (`weather.db`).

**Features:**
- Preset Philippine cities with live `[cached Xs]` badges and `r` force-refresh flag
- City name search and custom latitude/longitude lookup with reverse geocoding
- Readable 12-hour timestamps, WMO weather code descriptions, and bordered card UI
- Persistent SQLite history (`view_history` & `clear_history`)

## How to Run
```bash
pip install -r requirements.txt
python 07-projects/02-apis-and-automation/library_cli.py
python 07-projects/02-apis-and-automation/weather_cli.py
```