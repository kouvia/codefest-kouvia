# Personal Finance Manager CLI

Aplikasi CLI Python 3.10+ untuk manajemen keuangan pribadi dengan arsitektur modular.

## Jalankan

```bash
cd finance_app_v2
python main.py
```

Aplikasi hanya memakai library standar Python: `json`, `datetime`, `os`, `csv`, `math`, dan `uuid`.

## Struktur

```text
finance_app/
├── main.py
├── core/
├── features/
├── menus/
└── data/
```

## Catatan Arsitektur

- `core/menu.py` berisi class menu yang diberikan tanpa modifikasi.
- `features/` berisi logika transaksi, tabungan, analisis, dan reset.
- `menus/` berisi definisi objek `Menu` dan `MenuOption`.
- `main.py` hanya menginisialisasi menu utama dan menjalankan `MenuManager`.
