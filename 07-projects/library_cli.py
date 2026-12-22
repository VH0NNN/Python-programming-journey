import json 
import requests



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
            "year": selected.get("first_publish_year", "Unknown"),
        }

    return None

def load_books():
    try:
        with open("books.json", "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return [
            {"title": "Clean Code", "status": "available", "borrower": None},
            {"title": "Python Crash Course", "status": "available", "borrower": None}
        ]


books = load_books()


def save_books():
    with open("books.json", "w") as file:
        json.dump(books, file, indent=2)


def view_books():
    if not books:
        print("No books in the library.")
        return
    for index, book in enumerate(books, start=1):
        author = book.get("author", "Unknown")
        year = book.get("year", "Unknown")
        if book["status"] == "borrowed":
            print(f"{index}. {book['title']} by {author} ({year}) - borrowed by {book['borrower']}")
        else:
            print(f"{index}. {book['title']} by {author} ({year}) - {book['status']}")


def pick_book(prompt):
    view_books()
    if not books:
        return None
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

    for book in books:
        if book["title"].lower() == info["title"].lower():
            print("That book already exists.")
            return

    books.append({
        "title": info["title"],
        "author": info["author"],
        "year": info["year"],
        "status": "available",
        "borrower": None,
    })
    save_books()
    print(f"Added: {info['title']} by {info['author']} ({info['year']})")


def remove_book():
    book = pick_book("Enter book number to remove: ")
    if book:
        books.remove(book)
        save_books()
        print("Removed:", book["title"])


def search_books():
    keyword = input("Enter title, author, or keyword to search: ").strip().lower()
    if not keyword:
        print("Search term cannot be empty.")
        return
    found = False
    for index, book in enumerate(books, start=1):
        author = book.get("author", "Unknown")
        year = book.get("year", "Unknown")
        if keyword in book["title"].lower() or keyword in author.lower():
            if book["status"] == "borrowed":
                print(f"Found: {index}. {book['title']} by {author} ({year}) - borrowed by {book['borrower']}")
            else:
                print(f"Found: {index}. {book['title']} by {author} ({year}) - {book['status']}")
            found = True
    if not found:
        print("No matching books found.")


def borrow_book():
    book = pick_book("Enter book number to borrow: ")
    if book:
        if book["status"] == "available":
            borrower = input("Enter borrower's name: ").strip()
            if not borrower:
                print("Borrower name cannot be empty.")
                return
            book["status"] = "borrowed"
            book["borrower"] = borrower
            save_books()
            print(f"Borrowed: {book['title']} by {borrower}")
        else:
            print(f"That book is already borrowed by {book['borrower']}.")


def return_book():
    book = pick_book("Enter book number to return: ")
    if book:
        if book["status"] == "borrowed":
            book["status"] = "available"
            book["borrower"] = None
            save_books()
            print("Returned:", book["title"])
        else:
            print("That book is already available.")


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