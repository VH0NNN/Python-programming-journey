from pathlib import Path
import sqlite3

DB_NAME = Path(__file__).resolve().parent / "test.db"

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

    cursor.execute(
        "DELETE FROM books WHERE id = ?",
        (book_id,),
    )

    cursor.execute("SELECT id, title, author FROM books ORDER BY id")
    print("After delete:", cursor.fetchall())
