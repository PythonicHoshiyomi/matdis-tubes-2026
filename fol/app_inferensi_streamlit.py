import streamlit as st
from pathlib import Path
from pyswip import Prolog

st.set_page_config(layout="wide", page_title="GUI Inferensi JIS - FOL")

# --- 1. SETUP DAN INISIALISASI PROLOG ---
# Bagian Dava: Memuat KB dengan session_state dan pengecekan file

KB_PATH = Path(__file__).parent / "prolog_kb.pl"

if "prolog" not in st.session_state:
    st.session_state.prolog = None

if "kb_loaded" not in st.session_state:
    st.session_state.kb_loaded = False

# Memeriksa keberadaan file Knowledge Base
if not KB_PATH.exists():
    st.error(f"File Knowledge Base tidak ditemukan: {KB_PATH}")
    st.stop()

else:
    # Memuat KB jika belum pernah dimuat
    if not st.session_state.kb_loaded or "sumber_kb" not in st.session_state:
        try:
            prolog = Prolog()
            sumber_kb = KB_PATH.read_text(encoding="utf-8")
            prolog.consult(str(KB_PATH), catcherrors=True)
            st.session_state.sumber_kb = sumber_kb

            st.session_state.prolog = prolog
            st.session_state.kb_loaded = True

        except Exception as e:
            st.session_state.prolog = None
            st.session_state.kb_loaded = False
            st.error(f"Gagal memuat Knowledge Base: {e}")

if not st.session_state.kb_loaded:
    st.stop()

# --- 2. DEFINISI INFERENSI/QUERY (Bagian Tania: 5 Tombol Q1-Q5) ---
inferensi_list = [
    {
        "nama": "Q1: Penutupan Total",
        "query": "ditutup_total(X, event2)",
        "deskripsi": "Mencari ruas yang ditutup total (kapasitas 0) pada Event 2.",
    },
    {
        "nama": "Q2: Kapasitas Menurun",
        "query": "kapasitas_menurun(X, event2)",
        "deskripsi": "Membandingkan kapasitas ruas pada Event 2 terhadap kondisi awal.",
    },
    {
        "nama": "Q3: Gangguan Kapasitas",
        "query": "gangguan_kapasitas(X, event2)",
        "deskripsi": "Menguji ruas yang mengalami hambatan samping sekaligus penurunan kapasitas.",
    },
    {
        "nama": "Q4: Prioritas Hambatan Samping (Rantai 3 Langkah)",
        "query": "prioritas_hambatan_samping(X, event2)",
        "deskripsi": "Rantai 3 langkah: hambatan samping -> gangguan kapasitas -> masuk Min-Cut -> prioritas.",
    },
    {
        "nama": "Q5: Uji Negatif Penutupan Total",
        "query": "ditutup_total(danau_sunter_barat, event2)",
        "deskripsi": "Uji negatif: kapasitas Danau Sunter Barat adalah 600 (bukan 0), sehingga diharapkan tidak ada solusi.",
    },
]

# [Bagian Giza: fungsi run_query(query) untuk menampilkan hasil, hasil kosong, dan error]

def run_query(query):
    """Jalankan query Prolog dan kembalikan hasil yang siap ditampilkan."""
    try:
        results = list(st.session_state.prolog.query(query))
        return results if results else "Tidak ada solusi."
    except Exception as e:
        return f"Query gagal: {e}"

# --- 3. TAMPILAN APLIKASI STREAMLIT ---
st.title("Logic Programming GUI: Analisis Akses Lalu Lintas JIS (FOL)")
st.markdown("---")

col_kb, col_query = st.columns([1, 2])

with col_kb:
    st.header("Knowledge Base (KB)")
    # Jocelyn: tampilkan sumber yang sama dengan yang dimuat oleh Prolog.
    st.success(f"{KB_PATH.name} berhasil dimuat.")
    st.code(st.session_state.sumber_kb, language="prolog", wrap_lines=True)

with col_query:
    st.header("Uji Inferensi Rantai Penalaran (FOL)")
    st.info("Pilih salah satu dari 5 Inferensi (Q1–Q5) yang telah dirancang:")

    # Bagian Tania: 5 tombol Q1-Q5
    for i, item in enumerate(inferensi_list):
        with st.expander(f"{item['nama']} (Uji Query)", expanded=False):
            st.markdown(f"**Tujuan:** {item['deskripsi']}")
            st.code(item["query"], language="prolog")

            if st.button(f"UJI INFERENSI {i + 1}", key=f"btn_{i}"):
                result = run_query(item["query"])
                st.markdown(f"**Query:** `{item['query']}`")
                st.markdown(f"**Hasil:** {result}")

    # Bagian Tania: kolom query kustom
    st.markdown("---")
    st.subheader("Uji Query Kustom")
    custom_query = st.text_input(
        "Masukkan Query Prolog Anda (cth: kapasitas(X, event2, C))"
    )
    if st.button("JALANKAN QUERY KUSTOM"):
        if custom_query:
            result = run_query(custom_query)
            st.markdown(f"**Hasil Query Kustom:** {result}")