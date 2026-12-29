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


if __name__ == "__main__":
    prolog = muat_kb()

    uji_q1(prolog)
    uji_q3(prolog)
