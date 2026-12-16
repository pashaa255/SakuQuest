"""Penyimpanan dan pemuatan data JSON."""
import json
from pathlib import Path
from models import Dompet


class PenyimpananJSON:
    """Menyimpan data dompet agar tetap tersedia setelah aplikasi ditutup."""

    def __init__(self, path):
        self.path = Path(path)

    def simpan(self, dompet):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as file:
            json.dump(dompet.to_dict(), file, ensure_ascii=False, indent=4)

    def muat(self):
        if not self.path.exists():
            return Dompet()
        try:
            with self.path.open("r", encoding="utf-8") as file:
                return Dompet.from_dict(json.load(file))
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            return Dompet()
