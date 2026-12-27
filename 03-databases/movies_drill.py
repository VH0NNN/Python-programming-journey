import sqlite3

conn = sqlite3.connect("movies.db")
cursor = conn.cursor()

# 1. CREATE
cursor.execute("""
    CREATE TABLE IF NOT EXISTS movies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        rating INTEGER
    )
""")

# 2. INSERT
cursor.execute("INSERT INTO movies (title, rating) VALUES (?, ?)", ("Inception", 9))
cursor.execute("INSERT INTO movies (title, rating) VALUES (?, ?)", ("Interstellar", 10))
conn.commit()

# 3. SELECT
cursor.execute("SELECT id, title, rating FROM movies")
print("After insert:", cursor.fetchall())

# 4. UPDATE
cursor.execute("UPDATE movies SET rating = ? WHERE title = ?", (10, "Inception"))

# 5. DELETE
cursor.execute("DELETE FROM movies WHERE title = ?", ("Interstellar",))
conn.commit()

# 6. SELECT again
cursor.execute("SELECT id, title, rating FROM movies")
print("After update/delete:", cursor.fetchall())

conn.close()