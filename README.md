# SakuQuest — Manajemen Keuangan Gamified

Aplikasi desktop pencatat keuangan mahasiswa menggunakan **Python 3 + Tkinter**.

## Cara menjalankan
1. Pastikan Python 3 sudah terpasang.
2. Ekstrak folder proyek.
3. Buka terminal di folder `SakuQuest`.
4. Jalankan:
   ```bash
   python main.py
   ```
   Di Windows, bisa juga:
   ```bash
   py main.py
   ```

Tidak membutuhkan instalasi library tambahan karena memakai modul bawaan Python.

## Fitur
- Dashboard saldo, pemasukan, pengeluaran, dan jumlah transaksi.
- Catat transaksi pemasukan/pengeluaran.
- Riwayat dan hapus transaksi.
- Target tabungan dan progress bar.
- Empat badge prestasi.
- Statistik pengeluaran per kategori.
- Ekspor laporan CSV.
- Penyimpanan otomatis ke `data/sakuquest.json`.

## Penerapan OOP
- **Encapsulation:** atribut transaksi dan data dompet menggunakan atribut private (`__jumlah`, `__kategori`, `__transaksi`, `__target`) dengan property/getter dan setter tervalidasi.
- **Inheritance:** `Pemasukan` dan `Pengeluaran` mewarisi `Transaksi`. Kelas badge khusus mewarisi `Badge`.
- **Polymorphism:** `efek_saldo()` dioverride oleh `Pemasukan` dan `Pengeluaran`; `cek()` dioverride oleh setiap jenis badge.

## Struktur folder
```text
SakuQuest/
├── main.py
├── models.py
├── badges.py
├── storage.py
├── README.md
└── data/
    └── (dibuat otomatis saat aplikasi menyimpan data)
```

## Catatan demo UAS
1. Tambahkan pemasukan, lalu tunjukkan saldo bertambah.
2. Tambahkan pengeluaran, lalu tunjukkan saldo berkurang.
3. Tambahkan beberapa transaksi untuk membuka badge.
4. Atur target tabungan dan tunjukkan progress.
5. Buka statistik dan ekspor CSV.
6. Tutup lalu jalankan kembali aplikasi untuk membuktikan data JSON tersimpan.
