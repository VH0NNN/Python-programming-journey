from pathlib import Path
import sqlite3

DB_NAME = Path(__file__).resolve().parent / "movies.db"


def run_drill():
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
                ("The Matrix", 9),
            ],
        )

        cursor.execute("SELECT id, title, rating FROM movies ORDER BY rating DESC, title")
        print("After insert (by rating):", cursor.fetchall())

        cursor.execute("SELECT AVG(rating) FROM movies")
        avg_rating = cursor.fetchone()[0]
        print(f"Average rating: {avg_rating:.2f}")

        cursor.execute("UPDATE movies SET rating = ? WHERE title = ?", (10, "Inception"))
        cursor.execute("DELETE FROM movies WHERE title = ?", ("Interstellar",))

        cursor.execute("SELECT id, title, rating FROM movies ORDER BY rating DESC, title")
        print("After update/delete:", cursor.fetchall())


if __name__ == "__main__":
    run_drill()

