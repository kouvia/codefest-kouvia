"""Logika bisnis reset seluruh data aplikasi."""

from datetime import datetime
from typing import Any, Dict

from core.storage import JsonStorage


class ResetService:
    """Service untuk menghapus transaksi, saldo, dan target tabungan."""

    def __init__(self, storage: JsonStorage) -> None:
        self.storage = storage

    def reset_all_data(self) -> Dict[str, Any]:
        """Menghapus semua transaksi dan target tabungan, lalu menulis log reset."""
        reset_time = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        data = {
            "transactions": [],
            "savings_goals": [],
            "reset_logs": [{"reset_at": reset_time}]
        }
        self.storage.save(data)
        return {"reset_at": reset_time}


def reset_all_data_action() -> None:
    """Action CLI dengan konfirmasi 2 langkah untuk reset semua data."""
    print("=== Reset Semua Data & Saldo ===")
    print("PERINGATAN: Semua transaksi, saldo terhitung, dan target tabungan akan dihapus.")
    first_confirmation = input("Apakah kamu yakin? (Y/N): ").strip().upper()
    if first_confirmation != "Y":
        print("Reset dibatalkan.")
        return

    second_confirmation = input("Ketik RESET untuk konfirmasi akhir: ").strip()
    if second_confirmation != "RESET":
        print("Reset dibatalkan karena konfirmasi akhir tidak sesuai.")
        return

    result = ResetService(JsonStorage()).reset_all_data()
    print("Semua data berhasil direset.")
    print(f"Saldo sekarang: Rp 0")
    print(f"Log waktu reset: {result['reset_at']}")
