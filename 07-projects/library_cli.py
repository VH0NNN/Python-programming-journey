import json

def load_books():
    try:
        with open("books.json", "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return ["Clean Code", "Python Crash Course"]

books = load_books()   

def save_books():
    with open("books.json", "w") as file:
        json.dump(books, file)

def view_books():
    for book in books:
        print(book) 

def add_book():
    new_book = input("Enter book title: ")
    books.append(new_book)
    save_books()  
    print("Added:", new_book)

def remove_book():
    title = input("Enter book title to remove: ")
    if title in books:
        books.remove(title)
        save_books()  
        print("Removed:", title)
    else:
        print("Book not found.")

def search_books():
    keyword = input("Enter title or keyword to search: ").lower()
    found = False

    for book in books:
        if keyword in book.lower():
            print("Found:", book)
            found = True

    if not found:
        print("No matching books found.")


while True:
    print("1. View Books")
    print("2. Add a Book")
    print("3. Remove a Book")
    print("4. Search a Book")
    print("5. Exit")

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
        print("Goodbye!")
        break
    else:
        print("Invalid Option.")
        