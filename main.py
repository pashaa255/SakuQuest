"""
SakuQuest - Manajemen Keuangan Gamified
Aplikasi desktop Python + Tkinter untuk proyek UAS Pemrograman Berorientasi Objek.

Jalankan dengan: python main.py
Data otomatis disimpan pada data/sakuquest.json.
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from pathlib import Path
import csv

from models import Pemasukan, Pengeluaran, Dompet
from badges import PengelolaBadge
from storage import PenyimpananJSON


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "sakuquest.json"

BG = "#F4F7F0"
GREEN = "#245C43"
DARK = "#183D2E"
LIGHT_GREEN = "#E4F0E5"
GOLD = "#D6A84F"
WHITE = "#FFFFFF"
RED = "#C85C5C"
MUTED = "#718078"


class SakuQuestApp:
    """Mengatur tampilan Tkinter dan menghubungkan UI dengan objek-objek aplikasi."""

    def __init__(self, root):
        self.root = root
        self.root.title("SakuQuest | Manajemen Keuangan")
        self.root.geometry("1120x720")
        self.root.minsize(940, 620)
        self.root.configure(bg=BG)

        DATA_DIR.mkdir(exist_ok=True)
        self.storage = PenyimpananJSON(DATA_FILE)
        self.dompet = self.storage.muat()
        self.pengelola_badge = PengelolaBadge()
        self.pengelola_badge.sinkronkan(self.dompet, tampilkan_baru=False)

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("Treeview", rowheight=30, font=("Segoe UI", 10),
                             background=WHITE, fieldbackground=WHITE)
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                             background=LIGHT_GREEN, foreground=DARK)
        self.style.configure("TCombobox", padding=7)

        self._build_layout()
        self.tampilkan_dashboard()

    def rupiah(self, angka):
        return "Rp " + f"{angka:,.0f}".replace(",", ".")

    def simpan(self):
        self.storage.simpan(self.dompet)

    def _build_layout(self):
        header = tk.Frame(self.root, bg=DARK, height=76)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="◈  SakuQuest", bg=DARK, fg=WHITE,
                 font=("Segoe UI", 22, "bold")).pack(side="left", padx=26)
        tk.Label(header, text="HEMAT ITU SERU", bg=DARK, fg="#E8C778",
                 font=("Segoe UI", 10, "bold")).pack(side="right", padx=28)

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True)
        self.sidebar = tk.Frame(body, bg=GREEN, width=205)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        menu = [
            ("⌂   Dashboard", self.tampilkan_dashboard),
            ("＋   Catat Transaksi", self.tampilkan_form),
            ("▤   Riwayat", self.tampilkan_riwayat),
            ("◎   Target Tabungan", self.tampilkan_target),
            ("★   Badge Prestasi", self.tampilkan_badge),
            ("▥   Statistik", self.tampilkan_statistik),
        ]
        tk.Label(self.sidebar, text="MENU UTAMA", bg=GREEN, fg="#C9DDCF",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=20, pady=(24, 12))
        for label, command in menu:
            btn = tk.Button(self.sidebar, text=label, command=command, anchor="w",
                            bg=GREEN, fg=WHITE, activebackground="#347657",
                            activeforeground=WHITE, relief="flat", bd=0,
                            font=("Segoe UI", 10), padx=20, pady=13, cursor="hand2")
            btn.pack(fill="x")

        footer = tk.Frame(self.sidebar, bg=GREEN)
        footer.pack(side="bottom", fill="x", pady=16)
        tk.Button(footer, text="⇩  Ekspor CSV", command=self.ekspor_csv,
                  bg=GOLD, fg=DARK, relief="flat", font=("Segoe UI", 10, "bold"),
                  padx=12, pady=10, cursor="hand2").pack(fill="x", padx=14)
        tk.Label(footer, text="Python • Tkinter • OOP", bg=GREEN, fg="#C9DDCF",
                 font=("Segoe UI", 8)).pack(pady=(12, 0))

        self.content = tk.Frame(body, bg=BG)
        self.content.pack(side="left", fill="both", expand=True, padx=26, pady=22)

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def page_title(self, title, subtitle=""):
        tk.Label(self.content, text=title, bg=BG, fg=DARK,
                 font=("Segoe UI", 21, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(self.content, text=subtitle, bg=BG, fg=MUTED,
                     font=("Segoe UI", 10)).pack(anchor="w", pady=(3, 18))
        else:
            tk.Frame(self.content, bg=BG, height=18).pack()

    def card(self, parent, title, value, color=GREEN):
        box = tk.Frame(parent, bg=WHITE, highlightbackground="#E1E9E1",
                       highlightthickness=1, padx=18, pady=16)
        tk.Label(box, text=title.upper(), bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(box, text=value, bg=WHITE, fg=color,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", pady=(9, 0))
        return box

    def tampilkan_dashboard(self):
        self.clear_content()
        self.page_title("Dashboard", "Ringkasan kondisi keuanganmu hari ini.")
        saldo = self.dompet.get_saldo()
        pemasukan = sum(t.jumlah for t in self.dompet.transaksi if isinstance(t, Pemasukan))
        pengeluaran = sum(t.jumlah for t in self.dompet.transaksi if isinstance(t, Pengeluaran))
        row = tk.Frame(self.content, bg=BG)
        row.pack(fill="x")
        cards = [
            ("Saldo saat ini", self.rupiah(saldo), GREEN),
            ("Total pemasukan", self.rupiah(pemasukan), "#39835B"),
            ("Total pengeluaran", self.rupiah(pengeluaran), RED),
            ("Jumlah transaksi", str(len(self.dompet.transaksi)), GOLD),
        ]
        for title, value, color in cards:
            c = self.card(row, title, value, color)
            c.pack(side="left", fill="both", expand=True, padx=(0, 10))

        target_box = tk.Frame(self.content, bg=WHITE, padx=20, pady=18,
                              highlightbackground="#E1E9E1", highlightthickness=1)
        target_box.pack(fill="x", pady=20)
        tk.Label(target_box, text="TARGET TABUNGAN", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        target = self.dompet.get_target()
        progress = min(100, int((saldo / target) * 100)) if target > 0 else 0
        tk.Label(target_box, text=f"{self.rupiah(saldo)} dari {self.rupiah(target)}",
                 bg=WHITE, fg=DARK, font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=7)
        bar = ttk.Progressbar(target_box, maximum=100, value=progress, length=500)
        bar.pack(fill="x", pady=4)
        tk.Label(target_box, text=f"{progress}% tercapai", bg=WHITE, fg=GREEN,
                 font=("Segoe UI", 9, "bold")).pack(anchor="e")

        tk.Label(self.content, text="Transaksi Terbaru", bg=BG, fg=DARK,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(3, 10))
        self._buat_tabel(self.content, self.dompet.transaksi[-5:][::-1], height=5)

    def _buat_tabel(self, parent, transaksi, height=10):
        cols = ("tanggal", "jenis", "kategori", "keterangan", "jumlah")
        table = ttk.Treeview(parent, columns=cols, show="headings", height=height)
        headings = {"tanggal": "Tanggal", "jenis": "Jenis", "kategori": "Kategori",
                    "keterangan": "Keterangan", "jumlah": "Jumlah"}
        widths = {"tanggal": 110, "jenis": 110, "kategori": 130,
                  "keterangan": 250, "jumlah": 150}
        for col in cols:
            table.heading(col, text=headings[col])
            table.column(col, width=widths[col], anchor="w")
        for t in transaksi:
            table.insert("", "end", iid=t.id,
                         values=(t.tanggal, t.jenis, t.kategori, t.keterangan,
                                 self.rupiah(t.jumlah)))
        table.pack(fill="both", expand=True)
        return table

    def tampilkan_form(self):
        self.clear_content()
        self.page_title("Catat Transaksi", "Masukkan pemasukan atau pengeluaranmu.")
        form = tk.Frame(self.content, bg=WHITE, padx=24, pady=22,
                        highlightbackground="#E1E9E1", highlightthickness=1)
        form.pack(anchor="nw", fill="x")
        self.jenis_var = tk.StringVar(value="Pengeluaran")
        self.kategori_var = tk.StringVar(value="Makanan")
        self.jumlah_var = tk.StringVar()
        self.keterangan_var = tk.StringVar()
        self.tanggal_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))

        def field(label, widget):
            tk.Label(form, text=label, bg=WHITE, fg=DARK,
                     font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8, 5))
            widget.pack(fill="x", ipady=7)

        field("Jenis transaksi", ttk.Combobox(form, textvariable=self.jenis_var,
              values=["Pemasukan", "Pengeluaran"], state="readonly"))
        field("Kategori", ttk.Combobox(form, textvariable=self.kategori_var,
              values=["Makanan", "Transportasi", "Kuliah", "Belanja", "Hiburan",
                      "Gaji/Uang saku", "Tabungan", "Lainnya"], state="readonly"))
        field("Jumlah (Rupiah)", ttk.Entry(form, textvariable=self.jumlah_var))
        field("Tanggal (YYYY-MM-DD)", ttk.Entry(form, textvariable=self.tanggal_var))
        field("Keterangan", ttk.Entry(form, textvariable=self.keterangan_var))
        tk.Button(form, text="Simpan Transaksi", command=self.tambah_transaksi,
                  bg=GREEN, fg=WHITE, activebackground=DARK, relief="flat",
                  font=("Segoe UI", 10, "bold"), padx=18, pady=11,
                  cursor="hand2").pack(anchor="w", pady=(20, 0))

    def tambah_transaksi(self):
        try:
            jumlah = float(self.jumlah_var.get().replace(".", "").replace(",", "."))
            if jumlah <= 0:
                raise ValueError
            datetime.strptime(self.tanggal_var.get(), "%Y-%m-%d")
            jenis = self.jenis_var.get()
            cls = Pemasukan if jenis == "Pemasukan" else Pengeluaran
            transaksi = cls(jumlah, self.kategori_var.get(),
                            self.keterangan_var.get().strip(), self.tanggal_var.get())
            self.dompet.tambah_transaksi(transaksi)
            self.pengelola_badge.sinkronkan(self.dompet, tampilkan_baru=True,
                                            parent=self.root)
            self.simpan()
            messagebox.showinfo("Berhasil", "Transaksi berhasil disimpan.")
            self.tampilkan_dashboard()
        except ValueError:
            messagebox.showerror("Input tidak valid",
                                 "Jumlah harus lebih dari 0 dan tanggal harus berformat YYYY-MM-DD.")

    def tampilkan_riwayat(self):
        self.clear_content()
        self.page_title("Riwayat Transaksi", "Kelola semua catatan pemasukan dan pengeluaran.")
        if not self.dompet.transaksi:
            tk.Label(self.content, text="Belum ada transaksi. Yuk, catat transaksi pertamamu!",
                     bg=BG, fg=MUTED, font=("Segoe UI", 11)).pack(anchor="w")
            return
        table = self._buat_tabel(self.content, self.dompet.transaksi[::-1], height=13)
        tk.Button(self.content, text="Hapus Transaksi Terpilih",
                  command=lambda: self.hapus_transaksi(table),
                  bg=RED, fg=WHITE, relief="flat", padx=14, pady=10,
                  font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=14)

    def hapus_transaksi(self, table):
        selected = table.selection()
        if not selected:
            messagebox.showwarning("Pilih transaksi", "Pilih satu transaksi yang ingin dihapus.")
            return
        if messagebox.askyesno("Konfirmasi", "Yakin ingin menghapus transaksi terpilih?"):
            self.dompet.hapus_transaksi(selected[0])
            self.pengelola_badge.sinkronkan(self.dompet, tampilkan_baru=False)
            self.simpan()
            self.tampilkan_riwayat()

    def tampilkan_target(self):
        self.clear_content()
        self.page_title("Target Tabungan", "Buat tujuan dan pantau perkembangan tabunganmu.")
        target = self.dompet.get_target()
        saldo = self.dompet.get_saldo()
        box = tk.Frame(self.content, bg=WHITE, padx=24, pady=22,
                       highlightbackground="#E1E9E1", highlightthickness=1)
        box.pack(fill="x")
        tk.Label(box, text="Target tabungan (Rupiah)", bg=WHITE, fg=DARK,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.target_entry = tk.Entry(box, font=("Segoe UI", 12))
        self.target_entry.insert(0, str(int(target)))
        self.target_entry.pack(fill="x", ipady=8, pady=8)
        tk.Button(box, text="Simpan Target", command=self.simpan_target,
                  bg=GREEN, fg=WHITE, relief="flat", padx=15, pady=10).pack(anchor="w")
        progress = min(100, int(saldo / target * 100)) if target > 0 else 0
        tk.Label(box, text=f"Saldo: {self.rupiah(saldo)}  |  Target: {self.rupiah(target)}",
                 bg=WHITE, fg=DARK, font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(24, 8))
        ttk.Progressbar(box, maximum=100, value=progress).pack(fill="x")
        tk.Label(box, text=f"{progress}% tercapai", bg=WHITE, fg=GREEN,
                 font=("Segoe UI", 10, "bold")).pack(anchor="e", pady=(6, 0))

    def simpan_target(self):
        try:
            nilai = float(self.target_entry.get().replace(".", "").replace(",", "."))
            self.dompet.set_target(nilai)
            self.pengelola_badge.sinkronkan(self.dompet, tampilkan_baru=True, parent=self.root)
            self.simpan()
            messagebox.showinfo("Berhasil", "Target tabungan berhasil diperbarui.")
            self.tampilkan_target()
        except ValueError:
            messagebox.showerror("Tidak valid", "Target harus berupa angka lebih dari 0.")

    def tampilkan_badge(self):
        self.clear_content()
        self.page_title("Badge Prestasi", "Setiap kebiasaan baik layak mendapat apresiasi.")
        for badge in self.pengelola_badge.badges:
            opened = badge.terbuka
            box = tk.Frame(self.content, bg=WHITE, padx=18, pady=14,
                           highlightbackground=GOLD if opened else "#E1E9E1",
                           highlightthickness=2 if opened else 1)
            box.pack(fill="x", pady=6)
            status = "✓ TERBUKA" if opened else "BELUM TERBUKA"
            tk.Label(box, text=f"{'🏆' if opened else '◇'}  {badge.nama}",
                     bg=WHITE, fg=GREEN if opened else MUTED,
                     font=("Segoe UI", 12, "bold")).pack(side="left")
            tk.Label(box, text=f"{badge.deskripsi}   •   {status}",
                     bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(side="right")

    def tampilkan_statistik(self):
        self.clear_content()
        self.page_title("Statistik Pengeluaran", "Ringkasan pengeluaran berdasarkan kategori.")
        totals = {}
        for t in self.dompet.transaksi:
            if isinstance(t, Pengeluaran):
                totals[t.kategori] = totals.get(t.kategori, 0) + t.jumlah
        if not totals:
            tk.Label(self.content, text="Belum ada data pengeluaran untuk ditampilkan.",
                     bg=BG, fg=MUTED, font=("Segoe UI", 11)).pack(anchor="w")
            return
        total_all = sum(totals.values())
        canvas = tk.Canvas(self.content, bg=WHITE, height=390, highlightthickness=0)
        canvas.pack(fill="x", pady=8)
        max_value = max(totals.values()) or 1
        y = 35
        for category, value in sorted(totals.items(), key=lambda item: item[1], reverse=True):
            canvas.create_text(22, y + 10, text=category, anchor="w",
                               fill=DARK, font=("Segoe UI", 10, "bold"))
            x0, x1 = 180, 760
            canvas.create_rectangle(x0, y, x1, y + 22, fill="#E8EFE8", outline="")
            canvas.create_rectangle(x0, y, x0 + (x1 - x0) * value / max_value,
                                    y + 22, fill=GREEN, outline="")
            canvas.create_text(780, y + 10, text=self.rupiah(value), anchor="w",
                               fill=DARK, font=("Segoe UI", 9))
            y += 55
        tk.Label(self.content, text=f"Total pengeluaran: {self.rupiah(total_all)}",
                 bg=BG, fg=GREEN, font=("Segoe UI", 12, "bold")).pack(anchor="e", pady=10)

    def ekspor_csv(self):
        if not self.dompet.transaksi:
            messagebox.showinfo("Belum ada data", "Belum ada transaksi untuk diekspor.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                    filetypes=[("CSV", "*.csv")], initialfile="laporan_sakuquest.csv")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["Tanggal", "Jenis", "Kategori", "Keterangan", "Jumlah"])
            for t in self.dompet.transaksi:
                writer.writerow([t.tanggal, t.jenis, t.kategori, t.keterangan, t.jumlah])
        messagebox.showinfo("Ekspor berhasil", f"Laporan disimpan di:\n{path}")


if __name__ == "__main__":
    root = tk.Tk()
    app = SakuQuestApp(root)
    root.mainloop()
