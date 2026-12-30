from pathlib import Path
import sqlite3

DB_NAME = Path(__file__).resolve().parent / "movies.db"

with sqlite3.connect(DB_NAME) as conn:
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            rating INTEGER
        )
    """)
    cursor.execute("DELETE FROM movies")

    cursor.executemany(
        "INSERT INTO movies (title, rating) VALUES (?, ?)",
        [
            ("Inception", 9),
            ("Interstellar", 10),
        ],
    )

    cursor.execute("SELECT id, title, rating FROM movies ORDER BY id")
    print("After insert:", cursor.fetchall())

    cursor.execute("UPDATE movies SET rating = ? WHERE title = ?", (10, "Inception"))
    cursor.execute("DELETE FROM movies WHERE title = ?", ("Interstellar",))

    cursor.execute("SELECT id, title, rating FROM movies ORDER BY id")
    print("After update/delete:", cursor.fetchall())
