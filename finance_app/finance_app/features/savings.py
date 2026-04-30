"""Logika bisnis target tabungan dan simulasi pertumbuhan tabungan."""

from datetime import datetime, date
from typing import Any, Dict, List
from uuid import uuid4

from core.storage import JsonStorage
from features.transaction import TransactionService, format_rupiah, read_positive_float


DATE_FORMAT = "%d-%m-%Y"
DATE_TIME_FORMAT = "%d-%m-%Y %H:%M:%S"


def read_deadline() -> str:
    """Membaca deadline target tabungan dengan format DD-MM-YYYY."""
    while True:
        value = input("Deadline (DD-MM-YYYY): ").strip()
        try:
            datetime.strptime(value, DATE_FORMAT)
            return value
        except ValueError:
            print("Error: deadline harus berformat DD-MM-YYYY, contoh: 31-12-2026.")


def progress_bar(percentage: float, width: int = 10) -> str:
    """Membuat progress bar ASCII sederhana."""
    capped = max(0.0, min(percentage, 100.0))
    filled = int(width * capped / 100)
    empty = width - filled
    return f"[{'█' * filled}{'░' * empty}] {capped:.0f}%"


class SavingsService:
    """Service untuk mengelola target tabungan dan alokasi dana."""

    def __init__(self, storage: JsonStorage) -> None:
        self.storage = storage
        self.transaction_service = TransactionService(storage)

    def create_goal(self, name: str, target_amount: float, deadline: str) -> Dict[str, Any]:
        """Membuat target tabungan baru."""
        if not name.strip():
            raise ValueError("Nama target tidak boleh kosong.")
        if target_amount <= 0:
            raise ValueError("Nominal tujuan harus lebih besar dari 0.")
        datetime.strptime(deadline, DATE_FORMAT)

        goal = {
            "id": str(uuid4()),
            "name": name.strip(),
            "target_amount": target_amount,
            "current_amount": 0.0,
            "deadline": deadline,
            "created_at": datetime.now().strftime(DATE_TIME_FORMAT)
        }
        data = self.storage.load()
        data["savings_goals"].append(goal)
        self.storage.save(data)
        return goal

    def list_goals(self) -> List[Dict[str, Any]]:
        """Mengambil semua target tabungan."""
        return self.storage.load().get("savings_goals", [])

    def allocate_to_goal(self, goal_id: str, amount: float) -> Dict[str, Any]:
        """Mengalokasikan nominal dari saldo ke target tertentu."""
        if amount <= 0:
            raise ValueError("Nominal alokasi harus lebih besar dari 0.")
        balance = self.transaction_service.calculate_balance()
        if amount > balance:
            raise ValueError(f"Saldo tidak cukup. Saldo saat ini: {format_rupiah(balance)}")

        data = self.storage.load()
        for goal in data.get("savings_goals", []):
            if goal.get("id") == goal_id:
                goal["current_amount"] = float(goal.get("current_amount", 0)) + amount
                self.storage.save(data)
                self.transaction_service.add_transaction(
                    "expense",
                    amount,
                    "lainnya",
                    f"Alokasi tabungan ke target {goal.get('name', '-')}"
                )
                return goal
        raise ValueError("Target tabungan tidak ditemukan.")

    def goal_progress_percentage(self, goal: Dict[str, Any]) -> float:
        """Menghitung persentase progress target tabungan."""
        target_amount = float(goal.get("target_amount", 0))
        if target_amount <= 0:
            return 0.0
        return min(float(goal.get("current_amount", 0)) / target_amount * 100, 100.0)

    def goal_status(self, goal: Dict[str, Any]) -> str:
        """Menentukan status target: ON TRACK, AT RISK, atau COMPLETED."""
        progress = self.goal_progress_percentage(goal)
        if progress >= 100:
            return "COMPLETED"

        deadline = datetime.strptime(str(goal.get("deadline")), DATE_FORMAT).date()
        created_text = str(goal.get("created_at", datetime.now().strftime(DATE_TIME_FORMAT)))
        created = datetime.strptime(created_text, DATE_TIME_FORMAT).date()
        total_days = max((deadline - created).days, 1)
        elapsed_days = max((date.today() - created).days, 0)
        expected_progress = min(elapsed_days / total_days * 100, 100.0)
        return "ON TRACK" if progress + 10 >= expected_progress else "AT RISK"


class GrowthSimulator:
    """Simulator pertumbuhan tabungan dengan bunga majemuk bulanan."""

    @staticmethod
    def simulate(initial_balance: float, monthly_contribution: float, annual_rate: float, months: int) -> List[Dict[str, float]]:
        """Menghasilkan proyeksi tabungan per bulan."""
        if initial_balance < 0:
            raise ValueError("Saldo awal tidak boleh negatif.")
        if monthly_contribution < 0:
            raise ValueError("Kontribusi bulanan tidak boleh negatif.")
        if annual_rate < 0:
            raise ValueError("Suku bunga tidak boleh negatif.")
        if months <= 0:
            raise ValueError("Durasi bulan harus lebih besar dari 0.")

        monthly_rate = annual_rate / 100 / 12
        total = initial_balance
        rows: List[Dict[str, float]] = []
        for month in range(1, months + 1):
            before_interest = total + monthly_contribution
            interest = before_interest * monthly_rate
            total = before_interest + interest
            rows.append({
                "month": float(month),
                "contribution": monthly_contribution,
                "interest": interest,
                "total": total,
                "without_interest": initial_balance + (monthly_contribution * month)
            })
        return rows


def create_savings_goal() -> None:
    """Action CLI untuk membuat target tabungan."""
    service = SavingsService(JsonStorage())
    print("=== Buat Target Tabungan ===")
    name = input("Nama target: ").strip()
    target_amount = read_positive_float("Nominal tujuan")
    deadline = read_deadline()
    try:
        goal = service.create_goal(name, target_amount, deadline)
        print(f"Target tabungan berhasil dibuat dengan ID {goal['id']}.")
    except ValueError as error:
        print(f"Error: {error}")


def show_savings_goals() -> None:
    """Action CLI untuk menampilkan semua target tabungan."""
    service = SavingsService(JsonStorage())
    goals = service.list_goals()
    print("=== Semua Target Tabungan ===")
    if not goals:
        print("Belum ada target tabungan.")
        return
    print(f"{'ID':36} | {'Nama':18} | {'Deadline':10} | {'Progress':18} | {'Terkumpul':15} | {'Target':15} | Status")
    print("-" * 138)
    for goal in goals:
        percentage = service.goal_progress_percentage(goal)
        print(
            f"{goal.get('id'):36} | "
            f"{str(goal.get('name'))[:18]:18} | "
            f"{str(goal.get('deadline', '-')):10} | "
            f"{progress_bar(percentage):18} | "
            f"{format_rupiah(float(goal.get('current_amount', 0))):15} | "
            f"{format_rupiah(float(goal.get('target_amount', 0))):15} | "
            f"{service.goal_status(goal)}"
        )


def allocate_funds_to_goal() -> None:
    """Action CLI untuk mengalokasikan dana dari saldo ke target."""
    service = SavingsService(JsonStorage())
    show_savings_goals()
    print("\n=== Alokasikan Dana ke Target ===")
    goal_id = input("Masukkan ID target: ").strip()
    amount = read_positive_float("Nominal alokasi")
    try:
        goal = service.allocate_to_goal(goal_id, amount)
        percentage = service.goal_progress_percentage(goal)
        print(f"Alokasi berhasil ke target {goal.get('name')}.")
        print(f"Progress: {progress_bar(percentage)}")
    except ValueError as error:
        print(f"Error: {error}")


def run_growth_simulation() -> None:
    """Action CLI untuk menjalankan simulasi pertumbuhan tabungan."""
    print("=== Simulasi Pertumbuhan Tabungan ===")
    initial_balance = _read_non_negative_float("Saldo awal")
    monthly_contribution = _read_non_negative_float("Kontribusi bulanan")
    annual_rate = read_positive_float("Suku bunga per tahun (%)")
    months = _read_positive_int("Durasi bulan")
    try:
        rows = GrowthSimulator.simulate(initial_balance, monthly_contribution, annual_rate, months)
    except ValueError as error:
        print(f"Error: {error}")
        return

    print(f"\n{'Bulan':5} | {'Kontribusi':15} | {'Bunga':15} | {'Total':15}")
    print("-" * 62)
    for row in rows:
        print(
            f"{int(row['month']):5} | "
            f"{format_rupiah(row['contribution']):15} | "
            f"{format_rupiah(row['interest']):15} | "
            f"{format_rupiah(row['total']):15}"
        )
    final = rows[-1]
    print("-" * 62)
    print(f"Tanpa bunga : {format_rupiah(final['without_interest'])}")
    print(f"Dengan bunga: {format_rupiah(final['total'])}")
    print(f"Selisih     : {format_rupiah(final['total'] - final['without_interest'])}")


def _read_non_negative_float(prompt: str) -> float:
    """Membaca input angka non-negatif dari user."""
    while True:
        raw_value = input(f"{prompt}: ").strip().replace(".", "").replace(",", ".")
        try:
            value = float(raw_value)
            if value < 0:
                print("Error: angka tidak boleh negatif.")
                continue
            return value
        except ValueError:
            print("Error: masukkan angka valid.")


def _read_positive_int(prompt: str) -> int:
    """Membaca input integer positif dari user."""
    while True:
        raw_value = input(f"{prompt}: ").strip()
        try:
            value = int(raw_value)
            if value <= 0:
                print("Error: angka harus lebih besar dari 0.")
                continue
            return value
        except ValueError:
            print("Error: masukkan bilangan bulat valid.")
