"""Sistem badge dengan inheritance dan polymorphism."""
from models import Pemasukan, Pengeluaran


class Badge:
    """Kelas induk badge."""

    def __init__(self, nama, deskripsi):
        self.nama = nama
        self.deskripsi = deskripsi
        self.terbuka = False

    def cek(self, dompet):
        """Setiap badge turunan mengimplementasikan syaratnya sendiri."""
        return False


class LangkahPertama(Badge):
    def cek(self, dompet):
        return len(dompet.transaksi) >= 1


class RajinMencatat(Badge):
    def cek(self, dompet):
        return len(dompet.transaksi) >= 10


class PenabungCerdas(Badge):
    def cek(self, dompet):
        return (dompet.get_saldo() > 0 and
                len(dompet.transaksi) >= 5)


class TargetTercapai(Badge):
    def cek(self, dompet):
        return dompet.get_target() > 0 and dompet.get_saldo() >= dompet.get_target()


class PengelolaBadge:
    """Mengecek semua badge tanpa perlu mengetahui detail kelas turunannya."""

    def __init__(self):
        self.badges = [
            LangkahPertama("Langkah Pertama", "Mencatat transaksi pertama"),
            RajinMencatat("Rajin Mencatat", "Mencatat 10 transaksi"),
            PenabungCerdas("Penabung Cerdas", "Saldo positif dengan minimal 5 transaksi"),
            TargetTercapai("Target Tercapai", "Saldo mencapai target tabungan"),
        ]

    def sinkronkan(self, dompet, tampilkan_baru=False, parent=None):
        baru = []
        for badge in self.badges:
            if not badge.terbuka and badge.cek(dompet):
                badge.terbuka = True
                baru.append(badge.nama)
        if tampilkan_baru and baru:
            from tkinter import messagebox
            messagebox.showinfo("Badge terbuka!", "Selamat! Kamu membuka:\n" +
                                "\n".join("★ " + nama for nama in baru), parent=parent)
