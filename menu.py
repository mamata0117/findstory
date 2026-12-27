"""The findstory menu. Run it with: python menu.py"""

from getpass import getpass

from findstory import StoryError, find_story, hide_story


def ask_path(question):
    return input(question).strip().strip('"')


def hide():
    picture = ask_path("Picture file: ")
    story = input("Your story: ")
    password = getpass("Password (you won't see it): ")
    if getpass("Password again: ") != password:
        raise StoryError("The two passwords are different.")
    new_picture = ask_path("Name for the new picture: ")
    print("Saved:", hide_story(picture, story, password, new_picture))


def find():
    picture = ask_path("Picture file: ")
    password = getpass("Password (you won't see it): ")
    print("The story is:\n" + find_story(picture, password))


def main():
    while True:
        print("\n1. Hide a story\n2. Find a story\n3. Quit")
        choice = input("Choose 1, 2 or 3: ").strip()
        try:
            if choice == "1":
                hide()
            elif choice == "2":
                find()
            elif choice == "3":
                break
            else:
                print("Please type 1, 2 or 3.")
        except StoryError as error:
            print("Sorry:", error)


if __name__ == "__main__":
    main()
