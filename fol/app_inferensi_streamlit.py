import streamlit as st

st.set_page_config(layout="wide", page_title="GUI Inferensi JIS - FOL")

# --- 1. SETUP DAN INISIALISASI PROLOG ---
# [Bagian Dava: pemuatan KB 'prolog_kb.pl' dengan session_state dan cek file]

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

# --- 3. TAMPILAN APLIKASI STREAMLIT ---
st.title("Logic Programming GUI: Analisis Akses Lalu Lintas JIS (FOL)")
st.markdown("---")

col_kb, col_query = st.columns([1, 2])

with col_kb:
    st.header("Knowledge Base (KB)")
    # [Bagian Jocelyn: tampilkan isi file prolog_kb.pl dan status pemuatan]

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