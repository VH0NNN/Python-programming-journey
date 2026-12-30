from datetime import datetime
import json
from pathlib import Path
import sqlite3
import requests

DB_NAME = Path(__file__).resolve().parent / "library.db"
EXPORT_PATH = Path(__file__).resolve().parent / "library_export.json"


def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                year TEXT NOT NULL,
                status TEXT NOT NULL,
                borrower TEXT,
                borrowed_at TEXT
            )
        """)

        cursor.execute("PRAGMA table_info(books)")
        columns = {row[1] for row in cursor.fetchall()}
        if "borrowed_at" not in columns:
            cursor.execute("ALTER TABLE books ADD COLUMN borrowed_at TEXT")

        cursor.execute("SELECT COUNT(*) FROM books")
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                "INSERT INTO books (title, author, year, status, borrower, borrowed_at) VALUES (?, ?, ?, ?, ?, ?)",
                [
                    ("Clean Code", "Robert C. Martin", "2008", "available", None, None),
                    ("Python Crash Course", "Eric Matthes", "2015", "available", None, None),
                ],
            )


SORT_COLUMNS = {
    "id": "id",
    "title": "LOWER(title)",
    "author": "LOWER(author)",
    "year": "year",
}


def get_all_books(status_filter=None, sort_by="id"):
    order_clause = SORT_COLUMNS.get(sort_by, "id")
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        if status_filter:
            cursor.execute(
                f"SELECT id, title, author, year, status, borrower, borrowed_at FROM books WHERE status = ? ORDER BY {order_clause}",
                (status_filter,),
            )
        else:
            cursor.execute(
                f"SELECT id, title, author, year, status, borrower, borrowed_at FROM books ORDER BY {order_clause}"
            )
        return cursor.fetchall()


def get_library_stats():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM books")
        total = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM books WHERE status = 'available'")
        available = cursor.fetchone()[0]
    borrowed = total - available
    return total, available, borrowed


def fetch_book_info(title):
    url = "https://openlibrary.org/search.json"
    params = {
        "q": title,
        "limit": 3,
        "fields": "title,author_name,first_publish_year",
    }

    print(f"Searching Open Library for '{title}'...")
    try:
        response = requests.get(url, params=params, timeout=15)
    except requests.RequestException as err:
        print(f"[!] Network error: {err}")
        return None

    if response.status_code != 200:
        print(f"[!] Request failed with status code: {response.status_code}")
        return None

    docs = response.json().get("docs", [])
    if not docs:
        print("[!] No matching books found.")
        return None

    for i, book in enumerate(docs, start=1):
        title_text = book.get("title", "Unknown")
        authors = book.get("author_name", ["Unknown"])
        year = book.get("first_publish_year", "Unknown")
        print(f"{i}. {title_text} — {authors[0]} ({year})")

    try:
        choice = int(input("Pick a book number (or 0 to cancel): ").strip())
    except ValueError:
        print("[!] Invalid input.")
        return None

    if choice == 0:
        print("Selection cancelled.")
        return None

    if 1 <= choice <= len(docs):
        selected = docs[choice - 1]
        return {
            "title": selected.get("title", title),
            "author": selected.get("author_name", ["Unknown"])[0],
            "year": str(selected.get("first_publish_year", "Unknown")),
        }

    print("[!] Invalid selection.")
    return None


def format_book_line(index, book):
    _, title, author, year, status, borrower, borrowed_at = book
    if status == "borrowed":
        since = f" on {borrowed_at}" if borrowed_at else ""
        return f"{index}. {title} by {author} ({year}) - borrowed by {borrower}{since}"
    return f"{index}. {title} by {author} ({year}) - {status}"


def display_book_list(title_text, books):
    lines = [format_book_line(index, book) for index, book in enumerate(books, start=1)]
    content_width = max(46, len(title_text) + 2, max(len(line) for line in lines))
    border = "=" * (content_width + 4)
    divider = "-" * (content_width + 4)

    print(f"\n{border}")
    print(f"| {title_text.center(content_width)} |")
    print(divider)
    for line in lines:
        print(f"| {line:<{content_width}} |")
    print(border)


def view_books():
    filter_choice = input("Filter ([A]ll / [V]ailable / [B]orrowed, Enter for All): ").strip().lower()
    if filter_choice in ("", "a", "all"):
        status_filter = None
        heading = "Library Catalog (All)"
    elif filter_choice in ("v", "available"):
        status_filter = "available"
        heading = "Library Catalog (Available)"
    elif filter_choice in ("b", "borrowed"):
        status_filter = "borrowed"
        heading = "Library Catalog (Borrowed)"
    else:
        print("[!] Invalid filter. Showing all books.")
        status_filter = None
        heading = "Library Catalog (All)"

    sort_choice = input("Sort by ([I]d / [T]itle / [A]uthor / [Y]ear, Enter for Id): ").strip().lower()
    sort_map = {"": "id", "i": "id", "id": "id", "t": "title", "title": "title", "a": "author", "author": "author", "y": "year", "year": "year"}
    sort_by = sort_map.get(sort_choice, "id")

    books = get_all_books(status_filter=status_filter, sort_by=sort_by)
    if not books:
        print("\nNo books match that filter.")
        return
    display_book_list(f"{heading} - by {sort_by}", books)


def pick_book(prompt, status_filter=None):
    books = get_all_books(status_filter=status_filter)
    if not books:
        if status_filter:
            print(f"\nNo {status_filter} books in the library.")
        else:
            print("\nNo books in the library.")
        return None
    heading = f"Select a Book ({status_filter.title()})" if status_filter else "Select a Book"
    display_book_list(heading, books)
    try:
        choice = int(input(f"{prompt.rstrip(': ')} (0 to cancel): ").strip())
        if choice == 0:
            print("Cancelled.")
            return None
        if 1 <= choice <= len(books):
            return books[choice - 1]
        print("[!] Invalid book number.")
    except ValueError:
        print("[!] Please enter a valid number.")
    return None


def add_book():
    title = input("Enter book title: ").strip()
    if not title:
        print("[!] Title cannot be empty.")
        return

    info = fetch_book_info(title)
    if not info:
        manual = input("Add book details manually instead? (y/n): ").strip().lower()
        if manual != "y":
            print("No book added.")
            return
        author = input("Enter author name: ").strip() or "Unknown"
        year = input("Enter publication year: ").strip() or "Unknown"
        info = {"title": title, "author": author, "year": year}

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM books WHERE LOWER(title) = LOWER(?)", (info["title"],))
        if cursor.fetchone():
            print("[!] That book already exists.")
            return

        cursor.execute(
            "INSERT INTO books (title, author, year, status, borrower, borrowed_at) VALUES (?, ?, ?, ?, ?, ?)",
            (info["title"], info["author"], info["year"], "available", None, None),
        )
    print(f"Added: {info['title']} by {info['author']} ({info['year']})")


def edit_book():
    book = pick_book("Enter book number to edit: ")
    if not book:
        return

    book_id, title, author, year, _, _, _ = book
    print("Leave a field blank to keep its current value.")
    new_title = input(f"Title [{title}]: ").strip() or title
    new_author = input(f"Author [{author}]: ").strip() or author
    new_year = input(f"Year [{year}]: ").strip() or year

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE books SET title = ?, author = ?, year = ? WHERE id = ?",
            (new_title, new_author, new_year, book_id),
        )
    print(f"Updated: {new_title} by {new_author} ({new_year})")


def remove_book():
    book = pick_book("Enter book number to remove: ")
    if book:
        book_id, title = book[0], book[1]
        confirm = input(f"Are you sure you want to remove '{title}'? (y/n): ").strip().lower()
        if confirm != "y":
            print("Cancelled. Book was not removed.")
            return
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))
        print(f"Removed: {title}")


def search_books():
    keyword = input("Enter title, author, or keyword to search: ").strip()
    if not keyword:
        print("[!] Search term cannot be empty.")
        return

    pattern = f"%{keyword}%"
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, title, author, year, status, borrower, borrowed_at
            FROM books
            WHERE LOWER(title) LIKE LOWER(?) OR LOWER(author) LIKE LOWER(?)
            ORDER BY id
            """,
            (pattern, pattern),
        )
        rows = cursor.fetchall()

    if not rows:
        print(f"[!] No matching books found for '{keyword}'.")
        return

    display_book_list(f"Search Results: {keyword}", rows)


def borrow_book():
    book = pick_book("Enter book number to borrow: ", status_filter="available")
    if book:
        book_id, title, _, _, status, borrower, _ = book
        if status == "available":
            new_borrower = input("Enter borrower's name: ").strip()
            if not new_borrower:
                print("[!] Borrower name cannot be empty.")
                return
            borrowed_at = datetime.now().strftime("%b %d, %Y").replace(" 0", " ")
            with sqlite3.connect(DB_NAME) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE books SET status = ?, borrower = ?, borrowed_at = ? WHERE id = ?",
                    ("borrowed", new_borrower, borrowed_at, book_id),
                )
            print(f"Borrowed: {title} by {new_borrower} ({borrowed_at})")
        else:
            print(f"[!] That book is already borrowed by {borrower}.")


def return_book():
    book = pick_book("Enter book number to return: ", status_filter="borrowed")
    if book:
        book_id, title, _, _, status, _, _ = book
        if status == "borrowed":
            with sqlite3.connect(DB_NAME) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE books SET status = ?, borrower = NULL, borrowed_at = NULL WHERE id = ?",
                    ("available", book_id),
                )
            print("Returned:", title)
        else:
            print("[!] That book is already available.")


def export_catalog_json():
    books = get_all_books()
    payload = [
        {
            "title": title,
            "author": author,
            "year": year,
            "status": status,
            "borrower": borrower,
            "borrowed_at": borrowed_at,
        }
        for _, title, author, year, status, borrower, borrowed_at in books
    ]
    with open(EXPORT_PATH, "w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2)
    print(f"Exported {len(payload)} book(s) to {EXPORT_PATH.name}.")


def import_books_json():
    default_path = Path(__file__).resolve().parents[2] / "books.json"
    raw_path = input(f"JSON file path (Enter for {default_path.name}): ").strip()
    target = Path(raw_path) if raw_path else default_path

    if not target.exists():
        print(f"[!] File not found: {target}")
        return

    try:
        with open(target, "r", encoding="utf-8") as file:
            records = json.load(file)
    except (OSError, ValueError) as err:
        print(f"[!] Failed to read JSON file: {err}")
        return

    if not isinstance(records, list):
        print("[!] JSON file must contain a list of book objects.")
        return

    imported = 0
    skipped = 0
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        for item in records:
            if not isinstance(item, dict) or not item.get("title"):
                skipped += 1
                continue
            title = str(item["title"]).strip()
            cursor.execute("SELECT id FROM books WHERE LOWER(title) = LOWER(?)", (title,))
            if cursor.fetchone():
                skipped += 1
                continue
            author = str(item.get("author", "Unknown"))
            year = str(item.get("year", "Unknown"))
            status = item.get("status", "available")
            if status not in ("available", "borrowed"):
                status = "available"
            borrower = item.get("borrower") if status == "borrowed" else None
            borrowed_at = item.get("borrowed_at") if status == "borrowed" else None
            cursor.execute(
                "INSERT INTO books (title, author, year, status, borrower, borrowed_at) VALUES (?, ?, ?, ?, ?, ?)",
                (title, author, year, status, borrower, borrowed_at),
            )
            imported += 1

    print(f"Imported {imported} book(s), skipped {skipped}.")


def display_menu():
    total, available, borrowed = get_library_stats()
    stats = f"Total: {total} | Available: {available} | Borrowed: {borrowed}"
    width = max(46, len(stats) + 4)
    border = "=" * width
    divider = "-" * width

    print(f"\n{border}")
    print(f"| {'Library CLI (SQLite)'.center(width - 4)} |")
    print(f"| {stats.center(width - 4)} |")
    print(divider)
    print(f"| {'  1. View Books':<{width - 4}} |")
    print(f"| {'  2. Add a Book':<{width - 4}} |")
    print(f"| {'  3. Edit a Book':<{width - 4}} |")
    print(f"| {'  4. Remove a Book':<{width - 4}} |")
    print(f"| {'  5. Search a Book':<{width - 4}} |")
    print(f"| {'  6. Borrow a Book':<{width - 4}} |")
    print(f"| {'  7. Return a Book':<{width - 4}} |")
    print(divider)
    print(f"| {'  8. Export Catalog to JSON':<{width - 4}} |")
    print(f"| {'  9. Import Books from JSON':<{width - 4}} |")
    print(f"| {' 10. Exit':<{width - 4}} |")
    print(border)


def main():
    init_db()

    try:
        while True:
            display_menu()

            choice = input("Choose an option (1-10): ").strip()

            if choice == "1":
                view_books()
            elif choice == "2":
                add_book()
            elif choice == "3":
                edit_book()
            elif choice == "4":
                remove_book()
            elif choice == "5":
                search_books()
            elif choice == "6":
                borrow_book()
            elif choice == "7":
                return_book()
            elif choice == "8":
                export_catalog_json()
            elif choice == "9":
                import_books_json()
            elif choice == "10":
                print("\nGoodbye!")
                break
            else:
                print("[!] Invalid option. Please enter 1-10.")
                continue

            input("\nPress Enter to return to menu...")
    except (KeyboardInterrupt, EOFError):
        print("\n\nGoodbye!")


if __name__ == "__main__":
    main()

