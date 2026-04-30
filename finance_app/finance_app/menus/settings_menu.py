"""Definisi sub-menu pengaturan."""

from core.menu import Menu, MenuOption
from features.reset import reset_all_data_action


def build_settings_menu() -> Menu:
    """Membangun menu pengaturan."""
    return Menu(
        "SETTINGS MENU",
        [
            MenuOption("1", "Reset Semua Data & Saldo", action=reset_all_data_action),
        ]
    )
