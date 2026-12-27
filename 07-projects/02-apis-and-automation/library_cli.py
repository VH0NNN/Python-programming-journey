import sqlite3
import requests

DB_NAME = "library.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            year TEXT NOT NULL,
            status TEXT NOT NULL,
            borrower TEXT
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM books")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO books (title, author, year, status, borrower) VALUES (?, ?, ?, ?, ?)",
            [
                ("Clean Code", "Robert C. Martin", "2008", "available", None),
                ("Python Crash Course", "Eric Matthes", "2015", "available", None),
            ],
        )

    conn.commit()
    conn.close()


def get_all_books():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, author, year, status, borrower FROM books ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    return rows


def fetch_book_info(title):
    url = "https://openlibrary.org/search.json"
    params = {
        "q": title,
        "limit": 3,
        "fields": "title,author_name,first_publish_year",
    }

    try:
        response = requests.get(url, params=params, timeout=15)
    except requests.RequestException as err:
        print("Network error:", err)
        return None

    if response.status_code != 200:
        print("Request failed with status code:", response.status_code)
        return None

    docs = response.json().get("docs", [])
    if not docs:
        print("No matching books found.")
        return None

    for i, book in enumerate(docs, start=1):
        title_text = book.get("title", "Unknown")
        authors = book.get("author_name", ["Unknown"])
        year = book.get("first_publish_year", "Unknown")
        print(f"{i}. {title_text} — {authors[0]} ({year})")

    try:
        choice = int(input("Pick a book number (or 0 to cancel): "))
    except ValueError:
        print("Invalid input.")
        return None

    if 1 <= choice <= len(docs):
        selected = docs[choice - 1]
        return {
            "title": selected.get("title", title),
            "author": selected.get("author_name", ["Unknown"])[0],
            "year": str(selected.get("first_publish_year", "Unknown")),
        }

    return None


def view_books():
    books = get_all_books()
    if not books:
        print("No books in the library.")
        return
    for index, (_, title, author, year, status, borrower) in enumerate(books, start=1):
        if status == "borrowed":
            print(f"{index}. {title} by {author} ({year}) - borrowed by {borrower}")
        else:
            print(f"{index}. {title} by {author} ({year}) - {status}")


def pick_book(prompt):
    books = get_all_books()
    if not books:
        print("No books in the library.")
        return None
    for index, (_, title, author, year, status, borrower) in enumerate(books, start=1):
        if status == "borrowed":
            print(f"{index}. {title} by {author} ({year}) - borrowed by {borrower}")
        else:
            print(f"{index}. {title} by {author} ({year}) - {status}")
    try:
        choice = int(input(prompt))
        if 1 <= choice <= len(books):
            return books[choice - 1]
        print("Invalid book number.")
    except ValueError:
        print("Please enter a valid number.")
    return None


def add_book():
    title = input("Enter book title: ").strip()
    if not title:
        print("Title cannot be empty.")
        return

    info = fetch_book_info(title)
    if not info:
        print("No book added.")
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM books WHERE LOWER(title) = LOWER(?)", (info["title"],))
    if cursor.fetchone():
        conn.close()
        print("That book already exists.")
        return

    cursor.execute(
        "INSERT INTO books (title, author, year, status, borrower) VALUES (?, ?, ?, ?, ?)",
        (info["title"], info["author"], info["year"], "available", None),
    )
    conn.commit()
    conn.close()
    print(f"Added: {info['title']} by {info['author']} ({info['year']})")


def remove_book():
    book = pick_book("Enter book number to remove: ")
    if book:
        book_id, title = book[0], book[1]
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))
        conn.commit()
        conn.close()
        print("Removed:", title)


def search_books():
    keyword = input("Enter title, author, or keyword to search: ").strip()
    if not keyword:
        print("Search term cannot be empty.")
        return

    pattern = f"%{keyword}%"
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT title, author, year, status, borrower
        FROM books
        WHERE LOWER(title) LIKE LOWER(?) OR LOWER(author) LIKE LOWER(?)
        ORDER BY id
        """,
        (pattern, pattern),
    )
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No matching books found.")
        return

    for index, (title, author, year, status, borrower) in enumerate(rows, start=1):
        if status == "borrowed":
            print(f"Found: {index}. {title} by {author} ({year}) - borrowed by {borrower}")
        else:
            print(f"Found: {index}. {title} by {author} ({year}) - {status}")


def borrow_book():
    book = pick_book("Enter book number to borrow: ")
    if book:
        book_id, title, _, _, status, borrower = book
        if status == "available":
            new_borrower = input("Enter borrower's name: ").strip()
            if not new_borrower:
                print("Borrower name cannot be empty.")
                return
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE books SET status = ?, borrower = ? WHERE id = ?",
                ("borrowed", new_borrower, book_id),
            )
            conn.commit()
            conn.close()
            print(f"Borrowed: {title} by {new_borrower}")
        else:
            print(f"That book is already borrowed by {borrower}.")


def return_book():
    book = pick_book("Enter book number to return: ")
    if book:
        book_id, title, _, _, status, _ = book
        if status == "borrowed":
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE books SET status = ?, borrower = NULL WHERE id = ?",
                ("available", book_id),
            )
            conn.commit()
            conn.close()
            print("Returned:", title)
        else:
            print("That book is already available.")


init_db()

while True:
    print("\n1. View Books")
    print("2. Add a Book")
    print("3. Remove a Book")
    print("4. Search a Book")
    print("5. Borrow a Book")
    print("6. Return a Book")
    print("7. Exit")

    choice = input("Choose an option: ")

    if choice == "1":
        view_books()
    elif choice == "2":
        add_book()
    elif choice == "3":
        remove_book()
    elif choice == "4":
        search_books()
    elif choice == "5":
        borrow_book()
    elif choice == "6":
        return_book()
    elif choice == "7":
        print("Goodbye!")
        break
    else:
        print("Invalid Option.")