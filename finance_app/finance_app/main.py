"""Entry point aplikasi Personal Finance Manager CLI."""

from core.menu import MenuManager
from menus.main_menu import build_main_menu


if __name__ == "__main__":
    MenuManager(build_main_menu()).run()
