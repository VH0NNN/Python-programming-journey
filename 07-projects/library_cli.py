book_1 = "Clean Code"
book_2 = "Python Crash Course"

while True:
    print("1. View Books")
    print("2. Exit")

    choice = input("Choose an option: ")

    if choice == "1":
        print("1.", book_1)
        print("2.", book_2)

    elif choice == "2":
        print("Goodbye!")
        
        break
    else:
        print("Invalid Option.")