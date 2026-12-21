import json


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
        if book["status"] == "borrowed":
            print(f"{index}. {book['title']} - borrowed by {book['borrower']}")
        else:
            print(f"{index}. {book['title']} - {book['status']}")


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
    for book in books:
        if book["title"].lower() == title.lower():
            print("That book already exists.")
            return
    books.append({"title": title, "status": "available", "borrower": None})
    save_books()
    print("Added:", title)


def remove_book():
    book = pick_book("Enter book number to remove: ")
    if book:
        books.remove(book)
        save_books()
        print("Removed:", book["title"])


def search_books():
    keyword = input("Enter title or keyword to search: ").lower()
    found = False
    for index, book in enumerate(books, start=1):
        if keyword in book["title"].lower():
            if book["status"] == "borrowed":
                print(f"Found: {index}. {book['title']} - borrowed by {book['borrower']}")
            else:
                print(f"Found: {index}. {book['title']} - {book['status']}")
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