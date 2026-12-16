"""
models.py - Model inti SakuQuest: Transaksi, Pemasukan, Pengeluaran, dan Dompet.

Konsep OOP yang diterapkan di file ini:
  1. Encapsulation : atribut private (__x), protected (_x), dan public (x)
                     diakses lewat property (getter) dan setter ber-validasi.
  2. Inheritance   : Pemasukan dan Pengeluaran mewarisi kelas induk Transaksi.
  3. Polymorphism  : efek_saldo(), jenis, dan deskripsi() berperilaku berbeda
                     di tiap kelas turunan (method overriding). Selain itu
                     Dompet.hitung_total() meniru method overloading.
  4. Abstraction   : Transaksi adalah abstract class (ABC), tidak bisa dibuat
                     langsung, hanya lewat kelas turunannya.
"""
from abc import ABC, abstractmethod
from datetime import datetime
import uuid


class Transaksi(ABC):
    """
    Kelas induk (abstract) untuk semua transaksi.

    Tingkat akses atribut:
      - private   (__jumlah, __kategori, __keterangan, __tanggal, __id):
                  hanya bisa diakses di dalam kelas ini.
      - protected (_simbol): konvensi untuk dipakai kelas turunan.
      - public    : lewat property dan method (jumlah, kategori, dst.).
    """

    # Atribut protected tingkat kelas. Kelas turunan menimpanya
    # dengan nilainya sendiri (dipakai di deskripsi()).
    _simbol = "?"

    def __init__(self, jumlah, kategori, keterangan="", tanggal=None,
                 id_transaksi=None):
        # Atribut private diberi nilai awal, lalu diisi lewat setter
        # supaya semua nilai awal juga ikut divalidasi.
        self.__jumlah = 0
        self.__kategori = ""
        self.__keterangan = ""
        # Kalau tanggal tidak diberikan, pakai tanggal hari ini.
        self.__tanggal = tanggal or datetime.now().strftime("%Y-%m-%d")
        # ID unik dipakai untuk mengenali transaksi saat dihapus.
        # id_transaksi diisi saat data dimuat ulang dari file JSON.
        self.__id = id_transaksi or str(uuid.uuid4())
        self.set_jumlah(jumlah)
        self.set_kategori(kategori)
        self.set_keterangan(keterangan)

    # ---------- GETTER (hanya baca) lewat @property ----------
    @property
    def id(self):
        return self.__id

    @property
    def jumlah(self):
        return self.__jumlah

    @property
    def kategori(self):
        return self.__kategori

    @property
    def keterangan(self):
        return self.__keterangan

    @property
    def tanggal(self):
        return self.__tanggal

    @property
    @abstractmethod
    def jenis(self):
        """Nama jenis transaksi. Wajib ditentukan oleh kelas turunan."""

    # ---------- SETTER (ubah data dengan validasi) ----------
    def set_jumlah(self, jumlah):
        """Mengubah jumlah. Ditolak bila bukan angka atau tidak positif."""
        jumlah = float(jumlah)
        if jumlah <= 0:
            raise ValueError("Jumlah transaksi harus lebih dari nol.")
        self.__jumlah = jumlah

    def set_kategori(self, kategori):
        """Mengubah kategori. Ditolak bila kosong."""
        if not str(kategori).strip():
            raise ValueError("Kategori tidak boleh kosong.")
        self.__kategori = str(kategori).strip()

    def set_keterangan(self, keterangan):
        """Mengubah keterangan (boleh kosong)."""
        self.__keterangan = str(keterangan).strip()

    # ---------- METHOD POLYMORPHISM ----------
    @abstractmethod
    def efek_saldo(self):
        """
        Pengaruh transaksi terhadap saldo.
        Abstract: tiap kelas turunan wajib menentukan sendiri
        (pemasukan = positif, pengeluaran = negatif).
        """

    def deskripsi(self):
        """
        Ringkasan satu baris, mis. '+ Rp 50.000 (Gaji)'.
        Memakai atribut protected _simbol milik kelas turunan.
        """
        return f"{self._simbol} Rp {self.jumlah:,.0f} ({self.kategori})".replace(",", ".")

    def to_dict(self):
        """Mengubah objek menjadi dictionary agar bisa disimpan ke JSON."""
        return {"id": self.id, "jenis": self.jenis, "jumlah": self.jumlah,
                "kategori": self.kategori, "keterangan": self.keterangan,
                "tanggal": self.tanggal}


class Pemasukan(Transaksi):
    """Transaksi pemasukan: menambah saldo."""

    _simbol = "+"   # protected: menimpa nilai milik kelas induk

    @property
    def jenis(self):
        return "Pemasukan"

    def efek_saldo(self):
        # Override: pemasukan menambah saldo.
        return self.jumlah


class Pengeluaran(Transaksi):
    """Transaksi pengeluaran: mengurangi saldo."""

    _simbol = "-"   # protected: menimpa nilai milik kelas induk

    @property
    def jenis(self):
        return "Pengeluaran"

    def efek_saldo(self):
        # Override: pengeluaran mengurangi saldo.
        return -self.jumlah


class Dompet:
    """
    Mengelola kumpulan transaksi dan target tabungan.
    Hubungan antar kelas: Dompet memiliki banyak Transaksi (agregasi).
    """

    def __init__(self, transaksi=None, target=1000000):
        self.__transaksi = transaksi or []   # private: list objek Transaksi
        self.__target = float(target)        # private: target tabungan

    @property
    def transaksi(self):
        # Mengembalikan SALINAN list supaya list asli tidak bisa
        # diubah dari luar (menjaga encapsulation).
        return list(self.__transaksi)

    def tambah_transaksi(self, transaksi):
        """Menambah transaksi. Hanya objek Transaksi yang diterima."""
        if not isinstance(transaksi, Transaksi):
            raise TypeError("Data harus berupa objek Transaksi.")
        self.__transaksi.append(transaksi)

    def hapus_transaksi(self, transaksi_id):
        """Menghapus transaksi berdasarkan ID uniknya."""
        self.__transaksi = [t for t in self.__transaksi if t.id != transaksi_id]

    def get_saldo(self):
        # Polymorphism: efek_saldo() berbeda sesuai kelas objek transaksi.
        # Dompet tidak perlu tahu apakah objeknya Pemasukan atau Pengeluaran.
        return sum(t.efek_saldo() for t in self.__transaksi)

    def hitung_total(self, jenis=None):
        """
        Meniru METHOD OVERLOADING (Python tidak punya overloading asli,
        jadi dipakai argumen default):
          hitung_total()              -> jumlah semua transaksi
          hitung_total("Pemasukan")   -> total pemasukan saja
          hitung_total("Pengeluaran") -> total pengeluaran saja
        """
        return sum(t.jumlah for t in self.__transaksi
                   if jenis is None or t.jenis == jenis)

    def get_target(self):
        return self.__target

    def set_target(self, target):
        """Mengubah target tabungan. Harus lebih dari nol."""
        target = float(target)
        if target <= 0:
            raise ValueError("Target harus lebih dari nol.")
        self.__target = target

    def to_dict(self):
        """Mengubah seluruh dompet menjadi dictionary untuk disimpan."""
        return {"target": self.__target,
                "transaksi": [t.to_dict() for t in self.__transaksi]}

    @classmethod
    def from_dict(cls, data):
        """Membangun kembali objek Dompet dari dictionary hasil muat JSON."""
        transaksi = []
        for item in data.get("transaksi", []):
            # Memilih kelas turunan sesuai jenis yang tersimpan.
            tipe = Pemasukan if item.get("jenis") == "Pemasukan" else Pengeluaran
            transaksi.append(tipe(item["jumlah"], item["kategori"],
                                  item.get("keterangan", ""),
                                  item.get("tanggal"),
                                  id_transaksi=item.get("id")))
        return cls(transaksi, data.get("target", 1000000))