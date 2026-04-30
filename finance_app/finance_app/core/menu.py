import os
from typing import Callable, Optional, List


def clear_console() -> None:
    os.system("cls" if os.name == "nt" else "clear")


class MenuOption:
    def __init__(
        self,
        key: str,
        label: str,
        action: Optional[Callable[[], None]] = None,
        next_menu: Optional["Menu"] = None
    ) -> None:
        self.key = key
        self.label = label
        self.action = action
        self.next_menu = next_menu


class Menu:
    def __init__(self, title: str, options: Optional[List[MenuOption]] = None) -> None:
        self.title = title
        self.options = options if options is not None else []

    def display(self, show_back: bool = True) -> None:
        print("=" * 50)
        print(self.title.center(50))
        print("=" * 50)
        for option in self.options:
            print(f"[{option.key}] {option.label}")
        if show_back:
            print("[B] Back")
        print("[Q] Quit")

    def get_choice(self) -> str:
        return input("\nChoose an option: ").strip().upper()

    def find_option(self, choice: str) -> Optional[MenuOption]:
        for option in self.options:
            if option.key.upper() == choice:
                return option
        return None

    def add_option(self, option: MenuOption) -> None:
        self.options.append(option)


class MenuManager:
    def __init__(self, root_menu: Menu) -> None:
        self.current_menu = root_menu
        self.history: List[Menu] = []

    def go_to(self, menu: Menu) -> None:
        self.history.append(self.current_menu)
        self.current_menu = menu
        clear_console()

    def go_back(self) -> None:
        if self.history:
            self.current_menu = self.history.pop()
            clear_console()
        else:
            print("No previous menu available.")

    def run(self) -> None:
        clear_console()
        while True:
            clear_console()
            show_back = len(self.history) > 0
            self.current_menu.display(show_back=show_back)
            choice = self.current_menu.get_choice()

            if choice == "Q":
                clear_console()
                print("Goodbye.")
                break

            if choice == "B":
                if show_back:
                    self.go_back()
                else:
                    print("You are already at the main menu.")
                continue

            option = self.current_menu.find_option(choice)

            if option is None:
                print("Invalid choice. Please try again.")
                input("\nPress Enter to continue...")
                continue

            if option.action is not None:
                clear_console()
                option.action()
                input("\nPress Enter to continue...")

            if option.next_menu is not None:
                self.go_to(option.next_menu)
