"""Definisi sub-menu transaksi."""

from core.menu import Menu, MenuOption
from features.transaction import record_income, record_expense, show_transaction_history


def build_transaction_menu() -> Menu:
    """Membangun menu transaksi."""
    return Menu(
        "TRANSACTION MENU",
        [
            MenuOption("1", "Catat Pemasukan", action=record_income),
            MenuOption("2", "Catat Pengeluaran", action=record_expense),
            MenuOption("3", "Lihat Riwayat Transaksi", action=show_transaction_history),
        ]
    )
