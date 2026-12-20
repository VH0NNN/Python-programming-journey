books = ["Clean Code", "Python Crash Course"]

def view_books():
    for book in books:
        print(book)

def add_book():
    new_book = input("Enter Book Title: ")
    if title in books:
        books.remove(title)
        print("Removed: ")
    else:
        print("Book not found.")
        

while True:
    print("1. View Books")
    print("2. Add a Book")
    print("3. Remove a Book")
    print("4. Exit")

    choice = input("Choose an option: ")

    if choice == "1":
        for book in books:
            print(book)

    elif choice == "2":
        new_book = input("Enter book title: ")
        books.append(new_book)

    elif choice == "3":
        title = input("Enter book title to remove: ")
        if title in books:
            books.remove(title)
            print("Removed:", title)
        else:
            print("Book not found.")
    
    elif choice == "4":
        print("Goodbye!")
        break

        
    else:
        print("Invalid Option.")
        