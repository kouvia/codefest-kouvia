"""Storage JSON lokal untuk Personal Finance Manager."""

import json
import os
from typing import Any, Dict


DEFAULT_RECORDS: Dict[str, Any] = {
    "transactions": [],
    "savings_goals": [],
    "reset_logs": []
}


class JsonStorage:
    """Mengelola baca dan tulis data persisten ke file JSON."""

    def __init__(self, file_path: str = "data/records.json") -> None:
        self.file_path = file_path
        self.ensure_file_exists()

    def ensure_file_exists(self) -> None:
        """Membuat folder dan file JSON jika belum tersedia."""
        directory = os.path.dirname(self.file_path)
        if directory:
            os.makedirs(directory, exist_ok=True)
        if not os.path.exists(self.file_path):
            self.save(DEFAULT_RECORDS.copy())

    def load(self) -> Dict[str, Any]:
        """Membaca seluruh data dari file JSON."""
        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, dict):
                raise ValueError("Root JSON harus berupa object.")
            data.setdefault("transactions", [])
            data.setdefault("savings_goals", [])
            data.setdefault("reset_logs", [])
            return data
        except (json.JSONDecodeError, ValueError) as error:
            print(f"File data tidak valid: {error}")
            self.save(DEFAULT_RECORDS.copy())
            return DEFAULT_RECORDS.copy()
        except OSError as error:
            print(f"Gagal membaca data: {error}")
            return DEFAULT_RECORDS.copy()

    def save(self, data: Dict[str, Any]) -> None:
        """Menyimpan seluruh data ke file JSON."""
        directory = os.path.dirname(self.file_path)
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
