"""Definisi sub-menu tabungan."""

from core.menu import Menu, MenuOption
from features.savings import (
    create_savings_goal,
    show_savings_goals,
    allocate_funds_to_goal,
    run_growth_simulation,
)


def build_savings_menu() -> Menu:
    """Membangun menu tabungan."""
    return Menu(
        "SAVINGS MENU",
        [
            MenuOption("1", "Buat Target Tabungan", action=create_savings_goal),
            MenuOption("2", "Lihat Semua Target", action=show_savings_goals),
            MenuOption("3", "Alokasikan Dana ke Target", action=allocate_funds_to_goal),
            MenuOption("4", "Simulasi Pertumbuhan Tabungan", action=run_growth_simulation),
        ]
    )
