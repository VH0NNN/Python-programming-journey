import sqlite3

conn = sqlite3.connect("test.db")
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
    ("Clean Code", "Robert C. Martin")
)

conn.commit()

cursor.execute("SELECT id, title, author FROM books")
rows = cursor.fetchall()

for row in rows:
    print(row)

conn.close()