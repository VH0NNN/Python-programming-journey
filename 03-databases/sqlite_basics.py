import sqlite3

conn = sqlite3.connect("test.db")
cursor = conn.cursor()

cursor.execute(
    "SELECT id, title, author FROM books WHERE id = ?",
    (1,)
)
print("Before update:", cursor.fetchone())

cursor.execute(
    "UPDATE books SET title = ? WHERE id = ?",
    ("Clean Code (Updated)", 1)
)

cursor.execute(
    "SELECT id, title, author FROM books WHERE id = ?",
    (1,)
)
print("After update:", cursor.fetchone())

cursor.execute(
    "DELETE FROM books WHERE id = ?",
    (1,)
)

conn.commit()

cursor.execute("SELECT id, title, author FROM books")
print("After delete:", cursor.fetchall())

conn.close()