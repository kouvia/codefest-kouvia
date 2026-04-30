"""Logika bisnis analisis pengeluaran, skor kesehatan, dan ekspor CSV."""

import csv
import os
from datetime import datetime
from typing import Any, Dict, List, Tuple

from core.storage import JsonStorage
from features.transaction import EXPENSE_CATEGORIES, format_rupiah, parse_transaction_datetime


class AnalyticsService:
    """Service untuk analisis transaksi keuangan personal."""

    def __init__(self, storage: JsonStorage) -> None:
        self.storage = storage

    def current_month_key(self) -> str:
        """Mengambil label bulan saat ini dalam format MM-YYYY."""
        return datetime.now().strftime("%m-%Y")

    def monthly_summary(self) -> Dict[str, float]:
        """Menghitung ringkasan pemasukan, pengeluaran, dan net cashflow bulan ini."""
        income = 0.0
        expense = 0.0
        for trx in self.storage.load().get("transactions", []):
            if not self._is_current_month(str(trx.get("date", ""))):
                continue
            amount = float(trx.get("amount", 0))
            if trx.get("type") == "income":
                income += amount
            elif trx.get("type") == "expense":
                expense += amount
        return {"income": income, "expense": expense, "net_cashflow": income - expense}

    def _is_current_month(self, date_text: str) -> bool:
        """Memeriksa apakah tanggal DD-MM-YYYY HH:MM:SS berada pada bulan berjalan."""
        try:
            parsed_date = parse_transaction_datetime(date_text)
        except ValueError:
            return False
        now = datetime.now()
        return parsed_date.month == now.month and parsed_date.year == now.year

    def expense_breakdown(self) -> Dict[str, Dict[str, float]]:
        """Menghitung breakdown pengeluaran bulan ini per kategori."""
        totals: Dict[str, float] = {category: 0.0 for category in EXPENSE_CATEGORIES}
        for trx in self.storage.load().get("transactions", []):
            if trx.get("type") == "expense" and self._is_current_month(str(trx.get("date", ""))):
                category = str(trx.get("category", "lainnya"))
                totals[category] = totals.get(category, 0.0) + float(trx.get("amount", 0))
        total_expense = sum(totals.values())
        return {
            category: {
                "amount": amount,
                "percentage": (amount / total_expense * 100) if total_expense > 0 else 0.0
            }
            for category, amount in totals.items()
        }

    def top_three_expense_categories(self) -> List[Tuple[str, float]]:
        """Mengambil 3 kategori pengeluaran terbesar bulan ini."""
        breakdown = self.expense_breakdown()
        sorted_items = sorted(
            [(category, data["amount"]) for category, data in breakdown.items()],
            key=lambda item: item[1],
            reverse=True
        )
        return sorted_items[:3]

    def financial_health_score(self) -> Dict[str, Any]:
        """Menghitung skor kesehatan berdasarkan rasio tabungan terhadap pemasukan."""
        summary = self.monthly_summary()
        income = summary["income"]
        savings = summary["net_cashflow"]
        ratio = (savings / income * 100) if income > 0 else 0.0
        if ratio >= 20:
            label = "SEHAT"
        elif ratio >= 10:
            label = "CUKUP"
        else:
            label = "PERLU PERHATIAN"
        return {"ratio": ratio, "label": label, "savings": savings, "income": income}

    def export_transactions_csv(self, output_path: str) -> str:
        """Mengekspor seluruh transaksi ke file CSV di folder data."""
        transactions = self.storage.load().get("transactions", [])
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["id", "date", "type", "category", "amount", "description"])
            for trx in transactions:
                writer.writerow([
                    trx.get("id", ""),
                    trx.get("date", ""),
                    trx.get("type", ""),
                    trx.get("category", ""),
                    trx.get("amount", 0),
                    trx.get("description", "")
                ])
        return output_path


def show_monthly_summary() -> None:
    """Action CLI untuk menampilkan ringkasan bulan ini."""
    service = AnalyticsService(JsonStorage())
    summary = service.monthly_summary()
    print("=== Ringkasan Bulan Ini ===")
    print(f"Bulan              : {service.current_month_key()}")
    print(f"Total pemasukan    : {format_rupiah(summary['income'])}")
    print(f"Total pengeluaran  : {format_rupiah(summary['expense'])}")
    print(f"Net cashflow       : {format_rupiah(summary['net_cashflow'])}")


def show_expense_category_analysis() -> None:
    """Action CLI untuk menampilkan breakdown dan top 3 kategori pengeluaran."""
    service = AnalyticsService(JsonStorage())
    breakdown = service.expense_breakdown()
    top_three = service.top_three_expense_categories()
    print("=== Analisis Pengeluaran per Kategori ===")
    print(f"Bulan: {service.current_month_key()}\n")
    print(f"{'Kategori':12} | {'Nominal':15} | Persentase")
    print("-" * 45)
    for category, data in breakdown.items():
        print(f"{category:12} | {format_rupiah(data['amount']):15} | {data['percentage']:.1f}%")
    print("\n3 kategori pengeluaran terbesar:")
    for index, (category, amount) in enumerate(top_three, start=1):
        print(f"{index}. {category} - {format_rupiah(amount)}")


def show_financial_health_score() -> None:
    """Action CLI untuk menampilkan skor kesehatan keuangan."""
    service = AnalyticsService(JsonStorage())
    score = service.financial_health_score()
    print("=== Skor Kesehatan Keuangan ===")
    print(f"Pemasukan bulan ini : {format_rupiah(score['income'])}")
    print(f"Tabungan/net cashflow: {format_rupiah(score['savings'])}")
    print(f"Rasio tabungan      : {score['ratio']:.1f}%")
    print(f"Status              : {score['label']}")


def export_report_to_csv() -> None:
    """Action CLI untuk ekspor semua transaksi ke CSV."""
    service = AnalyticsService(JsonStorage())
    timestamp = datetime.now().strftime("%d%m%Y_%H%M%S")
    output_path = f"data/transaction_report_{timestamp}.csv"
    exported_path = service.export_transactions_csv(output_path)
    print(f"Laporan berhasil diekspor ke: {exported_path}")
