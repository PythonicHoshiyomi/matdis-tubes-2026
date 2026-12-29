"""Pengujian inferensi JIS. Jalankan dari root repo dengan python fol/modul8/modul8_inferensi.py."""

from pathlib import Path

from pyswip import Prolog

KB_FILE = Path(__file__).resolve().parents[1] / "prolog_kb.pl"
Q3 = "gangguan_kapasitas(X, event2)"


def muat_kb():
    if not KB_FILE.is_file():
        raise FileNotFoundError(f"Berkas KB tidak ditemukan di {KB_FILE}")
    prolog = Prolog()
    prolog.consult(KB_FILE.as_posix(), catcherrors=True)
    return prolog

def uji_q1(prolog):
    # Pengujian Rule 1: ditutup_total
    pengujian = [
        ("ditutup_total(X, event2)", [{"X": "martadinata"}]),
        ("ditutup_total(danau_sunter_barat, event2)", []),
        ("kapasitas(X, event2, K)", [
            {"X": "martadinata", "K": 0},
            {"X": "danau_sunter_barat", "K": 600},
        ]),
        ("kapasitas(X, awal, K)", [
            {"X": "martadinata", "K": 1500},
            {"X": "danau_sunter_barat", "K": 1600},
        ]),
    ]

    for query, prediksi in pengujian:
        aktual = list(prolog.query(query))
        print(f"{query} -> {aktual}")

        if aktual != prediksi:
            raise AssertionError(
                f"Hasil berbeda dari prediksi {prediksi}"
            )

    print(f"Q1 dan pemeriksaan pendukung lulus ({len(pengujian)} uji).")

def uji_q3(prolog):
    # Periksa premis dan hasil inferensi secara terpisah.
    pengujian = [
        ("hambatan_samping(X, event2)", [{"X": "danau_sunter_barat"}]),
        ("kapasitas(danau_sunter_barat, awal, K0), "
         "kapasitas(danau_sunter_barat, event2, K1)", [{"K0": 1600, "K1": 600}]),
        ("kapasitas_menurun(danau_sunter_barat, event2)", [{}]),
        (Q3, [{"X": "danau_sunter_barat"}]),
        ("gangguan_kapasitas(X, event1)", []),
        ("gangguan_kapasitas(martadinata, event2)", []),
    ]
    for query, prediksi in pengujian:
        aktual = list(prolog.query(query))
        print(f"{query} -> {aktual}")
        if aktual != prediksi:
            raise AssertionError(f"Hasil berbeda dari prediksi {prediksi}")
    print(f"Q3 dan pemeriksaan pendukung lulus ({len(pengujian)} uji).")


def uji_inferensi_tambahan(prolog):
    # Pengujian tambahan untuk memenuhi ketentuan EAS.
    # Setiap query dibandingkan dengan hasil yang diharapkan.

    pengujian = [
        # Q2: Ruas yang mengalami penurunan kapasitas
        (
            "Q2",
            "kapasitas_menurun(X, event2)",
            [{"X": "martadinata"}, {"X": "danau_sunter_barat"}],
        ),

        # Q4: Prioritas penanganan hambatan samping
        (
            "Q4",
            "prioritas_hambatan_samping(X, event2)",
            [{"X": "danau_sunter_barat"}],
        ),

        # Q5: Pengujian negatif penutupan total
        (
            "Q5",
            "ditutup_total(danau_sunter_barat, event2)",
            [],
        ),

        # Q6: Penurunan kapasitas kritis (Giza)
        (
            "Q6",
            "penurunan_kritis(X, event2)",
            [{"X": "martadinata"}, {"X": "danau_sunter_barat"}],
        ),

        # Q7: Pengaturan titik jemput ojol (Jocelyn)
        (
            "Q7",
            "perlu_atur_ojol(X, event2)",
            [{"X": "danau_sunter_barat"}],
        ),

        # Q8: Ruas menyempit yang masih aktif (Tania)
        (
            "Q8",
            "ruas_menyempit_aktif(X, event2)",
            [{"X": "danau_sunter_barat"}],
        ),

        # Query kustom: kapasitas ruas pada Event 2
        (
            "Kustom",
            "kapasitas(X, event2, C)",
            [
                {"X": "martadinata", "C": 0},
                {"X": "danau_sunter_barat", "C": 600},
            ],
        ),
    ]

    # Menjalankan setiap query dan memvalidasi hasilnya
    for nomor, query, prediksi in pengujian:
        aktual = list(prolog.query(query))
        print(f"{nomor}: {query} -> {aktual}")

        if aktual != prediksi:
            raise AssertionError(
                f"{nomor} gagal. Prediksi: {prediksi}, aktual: {aktual}"
            )

    print(f"Pengujian tambahan lulus ({len(pengujian)} uji).")

if __name__ == "__main__":
    prolog = muat_kb()

    uji_q1(prolog)
    uji_q3(prolog)
    uji_inferensi_tambahan(prolog)

    print("\nSeluruh pengujian Q1-Q8 dan query kustom lulus.")
