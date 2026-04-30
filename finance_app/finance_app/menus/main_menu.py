"""Definisi menu utama aplikasi."""

from core.menu import Menu, MenuOption
from menus.transaction_menu import build_transaction_menu
from menus.savings_menu import build_savings_menu
from menus.analytics_menu import build_analytics_menu
from menus.settings_menu import build_settings_menu


def build_main_menu() -> Menu:
    """Membangun menu utama dan menghubungkannya ke semua sub-menu."""
    transaction_menu = build_transaction_menu()
    savings_menu = build_savings_menu()
    analytics_menu = build_analytics_menu()
    settings_menu = build_settings_menu()

    return Menu(
        "PERSONAL FINANCE MANAGER",
        [
            MenuOption("1", "Transaksi", next_menu=transaction_menu),
            MenuOption("2", "Tabungan", next_menu=savings_menu),
            MenuOption("3", "Analisis", next_menu=analytics_menu),
            MenuOption("4", "Pengaturan", next_menu=settings_menu),
        ]
    )
