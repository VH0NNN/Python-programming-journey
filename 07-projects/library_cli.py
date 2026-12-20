import json

def load_books():
    try:
        with open("books.json", "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return [
            {"title": "Clean Code", "status": "available"},
            {"title": "Python Crash Course", "status": "available"}
        ]

books = load_books()   

def save_books():
    with open("books.json", "w") as file:
        json.dump(books, file)

def view_books():
    for book in books:
        print(f"{book['title']} - {book['status']}")

def add_book():
    title = input("Enter book title: ")
    books.append({"title": title, "status": "available"})
    save_books()
    print("Added:", title)

def remove_book():
    title = input("Enter book title to remove: ")
    for book in books:
        if book["title"].lower() == title.lower():
            books.remove(book)
            save_books()
            print("Removed:", book["title"])
            return
    print("Book not found.")

def search_books():
    keyword = input("Enter title or keyword to search: ").lower()
    found = False

    for book in books:
        if keyword in book["title"].lower():
            print(f"Found: {book['title']} - {book['status']}")
            found = True

    if not found:
        print("No matching books found.")

def borrow_book():
    title = input("Enter book title to borrow: ")
    for book in books:
        if book["title"].lower() == title.lower():
            if book["status"] == "available":
                book["status"] = "borrowed"
                save_books()
                print("Borrowed:", book["title"])
            else:
                print("That book is already borrowed.")
            return
    print("Book not found.")


def return_book():
    title = input("Enter book title to return: ")
    for book in books:
        if book["title"].lower() == title.lower():
            if book["status"] == "borrowed":
                book["status"] = "available"
                save_books()
                print("Returned:", book["title"])
            else:
                print("That book is already available.")
            return
    print("Book not found.")

while True:
    print("1. View Books")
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
    elif choice == "5": borrow_book()
    elif choice == "6": return_book()
    elif choice == "7":
            print("Goodbye!")
            break
    else:
        print("Invalid Option.")
        