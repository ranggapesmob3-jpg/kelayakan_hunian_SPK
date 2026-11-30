"""
Inti perhitungan Fuzzy Tsukamoto (sesuai materi dosen, pertemuan 9-10).

Alur:
 1. Fuzzifikasi   : nilai crisp -> derajat keanggotaan (kurva linear)
 2. Evaluasi rule : operator Zadeh, AND = MIN  -> alpha-predikat tiap rule
 3. Inferensi     : tiap rule menghasilkan nilai tegas z (monoton)
 4. Defuzzifikasi : rata-rata terbobot  z = SUM(alpha * z) / SUM(alpha)
"""
from dataclasses import dataclass
from itertools import product


@dataclass
class Variabel:
    nama: str
    satuan: str
    minimum: float
    maksimum: float
    # (himpunan MENURUN, himpunan MENAIK)
    himpunan: tuple
    # "menurun" -> himpunan[0] menguntungkan, "menaik" -> himpunan[1] menguntungkan
    arah_baik: str = "menurun"

    @property
    def himpunan_baik(self):
        return self.himpunan[0] if self.arah_baik == "menurun" else self.himpunan[1]

    def naik(self, x):
        if self.maksimum <= self.minimum:
            return 0.0
        x = min(max(x, self.minimum), self.maksimum)
        return (x - self.minimum) / (self.maksimum - self.minimum)

    def derajat(self, x):
        """Derajat keanggotaan x pada kedua himpunan."""
        n = self.naik(x)
        return {self.himpunan[0]: 1 - n, self.himpunan[1]: n}


def z_tsukamoto(output, himpunan, alpha):
    """Nilai tegas z dari satu rule (kurva output monoton)."""
    rentang = output.maksimum - output.minimum
    if himpunan == output.himpunan[0]:      # himpunan menurun
        return output.maksimum - alpha * rentang
    return output.minimum + alpha * rentang  # himpunan menaik


def tsukamoto(inputs, output, rules, nilai):
    """
    inputs : list[Variabel]
    output : Variabel
    rules  : list[(tuple label tiap input, label output)]
    nilai  : list[float] nilai crisp tiap input
    """
    derajat = [v.derajat(x) for v, x in zip(inputs, nilai)]
    hasil = []
    for no, (kondisi, konsekuen) in enumerate(rules, 1):
        alpha = min(d[k] for d, k in zip(derajat, kondisi))   # Zadeh AND
        z = z_tsukamoto(output, konsekuen, alpha)
        hasil.append({
            "rule": f"R{no}",
            "kondisi": kondisi,
            "konsekuen": konsekuen,
            "alpha": alpha,
            "z": z,
        })
    total_alpha = sum(h["alpha"] for h in hasil)
    if total_alpha == 0:
        z_akhir = (output.minimum + output.maksimum) / 2
    else:
        z_akhir = sum(h["alpha"] * h["z"] for h in hasil) / total_alpha
    return {"derajat": derajat, "rules": hasil, "z": z_akhir}


def buat_rules_otomatis(inputs, output, min_baik=None):
    """
    Bangkitkan seluruh kombinasi rule (2^n) secara dinamis.
    Default: output bernilai himpunan[1] (menaik/baik) jika minimal mayoritas kondisi
    berada di sisi yang menguntungkan penghuni.
    """
    if not inputs:
        return []
    if min_baik is None:
        min_baik = len(inputs) // 2 + 1
    baik_set = [v.himpunan_baik for v in inputs]
    rules = []
    for kondisi in product(*[v.himpunan for v in inputs]):
        jumlah_baik = sum(k == b for k, b in zip(kondisi, baik_set))
        konsekuen = output.himpunan[1] if jumlah_baik >= min_baik else output.himpunan[0]
        rules.append((kondisi, konsekuen))
    return rules


def kategori_dinamis(z, batas=None):
    """Kelompokkan skor z berdasarkan ambang batas yang dapat dikustomisasi."""
    if batas is None:
        batas = {"sangat_layak": 75.0, "layak": 50.0, "kurang_layak": 25.0}
    if z >= batas["sangat_layak"]:
        return "Sangat Layak"
    if z >= batas["layak"]:
        return "Layak"
    if z >= batas["kurang_layak"]:
        return "Kurang Layak"
    return "Tidak Layak"


# ----------------------------------------------------------------------
# KASUS DEFAULT: kelayakan kos dekat kampus UPNVY (tetap dipertahankan)
# ----------------------------------------------------------------------
JARAK = Variabel("Jarak", "km", 0.0, 5.0, ("DEKAT", "JAUH"), "menurun")
HARGA = Variabel("Harga", "Rp juta/bulan", 0.5, 1.5, ("MURAH", "MAHAL"), "menurun")
FASILITAS = Variabel("Fasilitas", "skor 0-100", 0.0, 100.0, ("KURANG", "LENGKAP"), "menaik")
KELAYAKAN = Variabel("Kelayakan", "skor 0-100", 0.0, 100.0, ("RENDAH", "TINGGI"), "menaik")

INPUTS_KOS = [JARAK, HARGA, FASILITAS]
BAIK = {"DEKAT", "MURAH", "LENGKAP"}


def buat_rules_kos():
    """8 rule: TINGGI jika minimal 2 dari 3 kondisi menguntungkan, selain itu RENDAH."""
    return buat_rules_otomatis(INPUTS_KOS, KELAYAKAN, min_baik=2)


RULES_KOS = buat_rules_kos()

DATA_KOS = [
    ("A1", "Kost Hijau", 5, 0.7, 50),
    ("A2", "Kost Ndoro Cokro", 3.5, 0.9, 90),
    ("A3", "Kost Puri Phunix", 1.5, 0.9, 30),
    ("A4", "Kost Langgeng Putra", 0.5, 1.4, 100),
]


def kategori(z):
    return kategori_dinamis(z)


# ----------------------------------------------------------------------
# PRESET STUDI KASUS GENERALISASI (Apartemen, Kos, Rumah/Kontrakan)
# ----------------------------------------------------------------------
PRESETS = {
    "Apartemen": {
        "judul": "Kelayakan Apartemen",
        "deskripsi": "Evaluasi kelayakan unit apartemen berdasarkan akses, biaya sewa, fasilitas, dan luas unit.",
        "inputs": [
            Variabel("Jarak ke Pusat", "km", 0.0, 15.0, ("DEKAT", "JAUH"), "menurun"),
            Variabel("Harga Sewa", "Rp juta/bln", 2.0, 15.0, ("MURAH", "MAHAL"), "menurun"),
            Variabel("Fasilitas", "skor 0-100", 0.0, 100.0, ("KURANG", "LENGKAP"), "menaik"),
            Variabel("Luas Unit", "m²", 18.0, 90.0, ("SEMPIT", "LUAS"), "menaik"),
        ],
        "output": Variabel("Kelayakan", "skor 0-100", 0.0, 100.0, ("RENDAH", "TINGGI"), "menaik"),
        "objek": [
            {"Kode": "AP1", "Nama Objek": "Apartemen A", "Jarak ke Pusat": 2.5, "Harga Sewa": 5.5, "Fasilitas": 85.0, "Luas Unit": 45.0},
            {"Kode": "AP2", "Nama Objek": "Apartemen B", "Jarak ke Pusat": 6.0, "Harga Sewa": 3.8, "Fasilitas": 70.0, "Luas Unit": 36.0},
            {"Kode": "AP3", "Nama Objek": "Apartemen C", "Jarak ke Pusat": 1.2, "Harga Sewa": 11.5, "Fasilitas": 95.0, "Luas Unit": 72.0},
            {"Kode": "AP4", "Nama Objek": "Apartemen D", "Jarak ke Pusat": 10.5, "Harga Sewa": 3.0, "Fasilitas": 45.0, "Luas Unit": 24.0},
        ],
    },
    "Kos Mahasiswa": {
        "judul": "Kelayakan Kos Mahasiswa",
        "deskripsi": "Studi kasus awal kelayakan kos di sekitar kampus UPN Veteran Yogyakarta.",
        "inputs": [
            Variabel("Jarak", "km", 0.0, 5.0, ("DEKAT", "JAUH"), "menurun"),
            Variabel("Harga", "Rp juta/bln", 0.5, 1.5, ("MURAH", "MAHAL"), "menurun"),
            Variabel("Fasilitas", "skor 0-100", 0.0, 100.0, ("KURANG", "LENGKAP"), "menaik"),
        ],
        "output": Variabel("Kelayakan", "skor 0-100", 0.0, 100.0, ("RENDAH", "TINGGI"), "menaik"),
        "objek": [
            {"Kode": kode, "Nama Objek": nama, "Jarak": float(j), "Harga": float(h), "Fasilitas": float(f)}
            for kode, nama, j, h, f in DATA_KOS
        ],
    },
    "Rumah / Kontrakan": {
        "judul": "Kelayakan Rumah & Kontrakan",
        "deskripsi": "Evaluasi kelayakan hunian keluarga berdasarkan lokasi, biaya tahunan, luas bangunan, dan keamanan.",
        "inputs": [
            Variabel("Jarak ke Jalan Utama", "km", 0.0, 10.0, ("DEKAT", "JAUH"), "menurun"),
            Variabel("Harga Sewa", "Rp juta/thn", 10.0, 60.0, ("MURAH", "MAHAL"), "menurun"),
            Variabel("Luas Bangunan", "m²", 36.0, 150.0, ("KECIL", "BESAR"), "menaik"),
            Variabel("Keamanan Lingkungan", "skor 0-100", 0.0, 100.0, ("RAWAN", "AMAN"), "menaik"),
        ],
        "output": Variabel("Kelayakan", "skor 0-100", 0.0, 100.0, ("RENDAH", "TINGGI"), "menaik"),
        "objek": [
            {"Kode": "RM1", "Nama Objek": "Kontrakan Melati", "Jarak ke Jalan Utama": 1.5, "Harga Sewa": 22.0, "Luas Bangunan": 60.0, "Keamanan Lingkungan": 80.0},
            {"Kode": "RM2", "Nama Objek": "Rumah Cluster A", "Jarak ke Jalan Utama": 3.0, "Harga Sewa": 42.0, "Luas Bangunan": 110.0, "Keamanan Lingkungan": 95.0},
            {"Kode": "RM3", "Nama Objek": "Rumah Type 45", "Jarak ke Jalan Utama": 5.5, "Harga Sewa": 18.0, "Luas Bangunan": 45.0, "Keamanan Lingkungan": 65.0},
            {"Kode": "RM4", "Nama Objek": "Kontrakan Harmoni", "Jarak ke Jalan Utama": 0.8, "Harga Sewa": 30.0, "Luas Bangunan": 75.0, "Keamanan Lingkungan": 75.0},
        ],
    },
}


if __name__ == "__main__":
    # --- Tes dengan contoh dosen (produksi makanan ABC) ---
    permintaan = Variabel("Permintaan", "kemasan/hari", 1000, 5000, ("TURUN", "NAIK"))
    persediaan = Variabel("Persediaan", "kemasan/hari", 100, 600, ("SEDIKIT", "BANYAK"))
    produksi = Variabel("Produksi", "kemasan/hari", 2000, 7000, ("BERKURANG", "BERTAMBAH"))
    rules = [(("TURUN", "BANYAK"), "BERKURANG"), (("TURUN", "SEDIKIT"), "BERKURANG"),
             (("NAIK", "BANYAK"), "BERTAMBAH"), (("NAIK", "SEDIKIT"), "BERTAMBAH")]
    r = tsukamoto([permintaan, persediaan], produksi, rules, [4000, 300])
    print("Contoh dosen (ABC): z =", round(r["z"], 2), "-> dibulatkan", round(r["z"]))
    assert round(r["z"]) == 4983
    print("TES LULUS (4983)\n")
    print("Kasus kos:")
    for kode, nama, j, h, f in DATA_KOS:
        z = tsukamoto(INPUTS_KOS, KELAYAKAN, RULES_KOS, [j, h, f])["z"]
        print(f"  {kode} {nama:22s} z = {z:6.2f}  {kategori(z)}")
