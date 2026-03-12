
def main_menu():
    print("Main Menu")
    print("====================================================================")
    print("Add a new item? (1)")
    print("Review current menu? (2)")
    print("Edit menu? (3)")
    print("Use menu services? (4)")
    print("Exit? (5)")
    print("Please enter a number corresponding to your choice:")

    while True:
        try:
            choice = int(input("> "))
            if 1 <= choice <= 5:
                return choice
            else:
                print("Please enter a valid number between 1 and 5.")
        except ValueError:
            print("Invalid input. Please enter a number.")


# main code

if __name__ == "__main__":
    main_menu()
