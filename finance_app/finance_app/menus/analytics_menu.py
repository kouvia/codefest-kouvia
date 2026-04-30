"""Definisi sub-menu analisis."""

from core.menu import Menu, MenuOption
from features.analytics import (
    show_monthly_summary,
    show_expense_category_analysis,
    show_financial_health_score,
    export_report_to_csv,
)


def build_analytics_menu() -> Menu:
    """Membangun menu analisis."""
    return Menu(
        "ANALYTICS MENU",
        [
            MenuOption("1", "Ringkasan Bulan Ini", action=show_monthly_summary),
            MenuOption("2", "Analisis Pengeluaran per Kategori", action=show_expense_category_analysis),
            MenuOption("3", "Skor Kesehatan Keuangan", action=show_financial_health_score),
            MenuOption("4", "Ekspor Laporan ke CSV", action=export_report_to_csv),
        ]
    )
