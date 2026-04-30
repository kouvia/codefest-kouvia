"""Logika bisnis transaksi pemasukan, pengeluaran, riwayat, dan saldo."""

from datetime import datetime
from typing import Any, Dict, List
from uuid import uuid4

from core.storage import JsonStorage


INCOME_CATEGORIES: List[str] = ["gaji", "freelance", "investasi", "lainnya"]
EXPENSE_CATEGORIES: List[str] = ["makan", "transport", "hiburan", "tagihan", "kesehatan", "lainnya"]
DATE_TIME_FORMAT = "%d-%m-%Y %H:%M:%S"


def format_rupiah(amount: float) -> str:
    """Mengubah angka menjadi format Rupiah."""
    return f"Rp {amount:,.0f}".replace(",", ".")


def read_positive_float(prompt: str) -> float:
    """Membaca input angka positif dari user dengan validasi."""
    while True:
        raw_value = input(f"{prompt}: ").strip().replace(".", "").replace(",", ".")
        try:
            value = float(raw_value)
            if value <= 0:
                print("Error: nominal harus lebih besar dari 0.")
                continue
            return value
        except ValueError:
            print("Error: masukkan angka valid, contoh: 1250000 atau 1.250.000.")


def read_category(categories: List[str]) -> str:
    """Membaca kategori dari user dan memastikan pilihan valid."""
    print(f"Kategori tersedia: {', '.join(categories)}")
    while True:
        category = input("Kategori: ").strip().lower()
        if category in categories:
            return category
        print(f"Error: kategori tidak valid. Pilih salah satu: {', '.join(categories)}")


def parse_transaction_datetime(value: str) -> datetime:
    """Mengubah teks tanggal DD-MM-YYYY HH:MM:SS menjadi datetime."""
    return datetime.strptime(value, DATE_TIME_FORMAT)


class TransactionService:
    """Service untuk mengelola transaksi dan menghitung saldo otomatis."""

    def __init__(self, storage: JsonStorage) -> None:
        self.storage = storage

    def add_transaction(self, transaction_type: str, amount: float, category: str, description: str) -> Dict[str, Any]:
        """Menambahkan transaksi baru ke records.json."""
        if transaction_type not in ["income", "expense"]:
            raise ValueError("Tipe transaksi harus income atau expense.")
        valid_categories = INCOME_CATEGORIES if transaction_type == "income" else EXPENSE_CATEGORIES
        if category not in valid_categories:
            raise ValueError(f"Kategori tidak valid untuk tipe {transaction_type}.")
        if amount <= 0:
            raise ValueError("Jumlah transaksi harus lebih besar dari 0.")

        transaction = {
            "id": str(uuid4()),
            "date": datetime.now().strftime(DATE_TIME_FORMAT),
            "amount": amount,
            "category": category,
            "type": transaction_type,
            "description": description.strip() or "-"
        }
        data = self.storage.load()
        data["transactions"].append(transaction)
        self.storage.save(data)
        return transaction

    def get_transactions(self) -> List[Dict[str, Any]]:
        """Mengambil seluruh transaksi, terbaru di atas."""
        data = self.storage.load()
        transactions = data.get("transactions", [])
        return sorted(transactions, key=self._sort_key, reverse=True)

    def calculate_balance(self) -> float:
        """Menghitung saldo dari akumulasi pemasukan dan pengeluaran."""
        balance = 0.0
        for transaction in self.storage.load().get("transactions", []):
            amount = float(transaction.get("amount", 0))
            if transaction.get("type") == "income":
                balance += amount
            elif transaction.get("type") == "expense":
                balance -= amount
        return balance

    @staticmethod
    def _sort_key(transaction: Dict[str, Any]) -> datetime:
        """Menghasilkan key datetime aman untuk pengurutan transaksi."""
        try:
            return parse_transaction_datetime(str(transaction.get("date", "01-01-1900 00:00:00")))
        except ValueError:
            return datetime.min


def record_income() -> None:
    """Action CLI untuk mencatat pemasukan."""
    service = TransactionService(JsonStorage())
    print("=== Catat Pemasukan ===")
    amount = read_positive_float("Jumlah pemasukan")
    category = read_category(INCOME_CATEGORIES)
    description = input("Deskripsi: ").strip()
    transaction = service.add_transaction("income", amount, category, description)
    print(f"Pemasukan berhasil dicatat dengan ID {transaction['id']}.")
    print(f"Tanggal transaksi: {transaction['date']}")
    print(f"Saldo saat ini: {format_rupiah(service.calculate_balance())}")


def record_expense() -> None:
    """Action CLI untuk mencatat pengeluaran."""
    service = TransactionService(JsonStorage())
    print("=== Catat Pengeluaran ===")
    amount = read_positive_float("Jumlah pengeluaran")
    balance = service.calculate_balance()
    if amount > balance:
        print(f"Peringatan: pengeluaran melebihi saldo saat ini ({format_rupiah(balance)}).")
    category = read_category(EXPENSE_CATEGORIES)
    description = input("Deskripsi: ").strip()
    transaction = service.add_transaction("expense", amount, category, description)
    print(f"Pengeluaran berhasil dicatat dengan ID {transaction['id']}.")
    print(f"Tanggal transaksi: {transaction['date']}")
    print(f"Saldo saat ini: {format_rupiah(service.calculate_balance())}")


def show_transaction_history() -> None:
    """Action CLI untuk menampilkan riwayat transaksi."""
    service = TransactionService(JsonStorage())
    transactions = service.get_transactions()
    print("=== Riwayat Transaksi ===")
    print(f"Saldo saat ini: {format_rupiah(service.calculate_balance())}\n")
    if not transactions:
        print("Belum ada transaksi.")
        return
    print(f"{'Tanggal':19} | {'Tipe':7} | {'Kategori':10} | {'Jumlah':15} | Deskripsi")
    print("-" * 85)
    for trx in transactions:
        print(
            f"{str(trx.get('date', '-')):19} | "
            f"{str(trx.get('type', '-')):7} | "
            f"{str(trx.get('category', '-')):10} | "
            f"{format_rupiah(float(trx.get('amount', 0))):15} | "
            f"{trx.get('description', '-')}"
        )
