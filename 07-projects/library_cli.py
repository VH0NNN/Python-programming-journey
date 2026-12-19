books = ["Clean Code", "Python Crash Course"]

while True:
    print("1. View Books")
    print("2. Add a Book")
    print("3. Exit")

    choice = input("Choose an option: ")

    if choice == "1":
        for book in books:
            print(book)

    elif choice == "2":
        new_book = input("Enter book title: ")
        books.append(new_book)
        
    elif choice == "3":
        print("Goodbye!")   

        break  
    else:
        print("Invalid Option.")