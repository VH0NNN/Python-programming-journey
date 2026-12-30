from pathlib import Path
import sqlite3

DB_NAME = Path(__file__).resolve().parent / "test.db"


def run_demo():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL
            )
        """)

        cursor.execute(
            "INSERT INTO books (title, author) VALUES (?, ?)",
            ("Clean Code", "Robert C. Martin"),
        )
        book_id = cursor.lastrowid

        cursor.execute(
            "SELECT id, title, author FROM books WHERE id = ?",
            (book_id,),
        )
        print("Before update:", cursor.fetchone())

        cursor.execute(
            "UPDATE books SET title = ? WHERE id = ?",
            ("Clean Code (Updated)", book_id),
        )

        cursor.execute(
            "SELECT id, title, author FROM books WHERE id = ?",
            (book_id,),
        )
        print("After update:", cursor.fetchone())

        cursor.execute("SELECT COUNT(*) FROM books")
        print("Row count before delete:", cursor.fetchone()[0])

        cursor.execute(
            "DELETE FROM books WHERE id = ?",
            (book_id,),
        )

        cursor.execute("SELECT COUNT(*) FROM books")
        print("Row count after delete:", cursor.fetchone()[0])

        cursor.execute("SELECT id, title, author FROM books ORDER BY id")
        print("Remaining rows:", cursor.fetchall())


if __name__ == "__main__":
    run_demo()

