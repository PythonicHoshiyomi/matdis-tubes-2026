import streamlit as st
from pathlib import Path
from pyswip import Prolog

st.set_page_config(layout="wide", page_title="Analisis Inferensi Kebijakan JIS")

# --- 1. SETUP DAN INISIALISASI PROLOG ---
# Bagian Dava: Memuat KB dengan session_state dan pengecekan file.
# Streamlit menjalankan ulang seluruh skrip setiap kali tombol diklik.
# Karena itu, objek Prolog disimpan di st.session_state agar KB tidak
# dimuat berulang kali dan fakta tidak terdaftar ganda.

# Jalur KB dihitung dari lokasi file ini (__file__), bukan dari folder kerja,
# sehingga aplikasi tetap menemukan prolog_kb.pl walaupun file di-rename,
# dipindah folder, atau dijalankan dari direktori lain.
KB_PATH = Path(__file__).parent / "prolog_kb.pl"

# Menyiapkan penanda status di session_state pada kunjungan pertama.
if "prolog" not in st.session_state:
    st.session_state.prolog = None

if "kb_loaded" not in st.session_state:
    st.session_state.kb_loaded = False

# Memeriksa keberadaan file Knowledge Base.
# Jika berkas tidak ada, tampilkan pesan yang jelas lalu hentikan aplikasi.
if not KB_PATH.exists():
    st.error(f"File Knowledge Base tidak ditemukan: {KB_PATH}")
    st.stop()

else:
    # Memuat KB hanya jika belum pernah dimuat pada sesi ini.
    if not st.session_state.kb_loaded or "sumber_kb" not in st.session_state:
        try:
            prolog = Prolog()
            # Isi file dibaca sebagai teks untuk ditampilkan di kolom KB.
            sumber_kb = KB_PATH.read_text(encoding="utf-8")
            # consult memuat fakta dan rules; catcherrors=True menangkap error sintaks.
            prolog.consult(str(KB_PATH), catcherrors=True)
            # Daftar predikat wajib: memastikan KB yang dimuat lengkap dan tidak setengah jadi.
            required_predicates = (
                "ruas/3",
                "kapasitas/3",
                "skenario/1",
                "parkir_liar/2",
                "antrean_ojol/2",
                "masuk_min_cut/2",
                "ditutup_total/2",
                "kapasitas_menurun/2",
                "hambatan_samping/2",
                "gangguan_kapasitas/2",
                "prioritas_hambatan_samping/2",
                "penurunan_kritis/2",
                "ruas_menyempit_aktif/2",
            )
            # Mencari predikat wajib yang tidak ditemukan setelah consult.
            missing_predicates = [
                predicate
                for predicate in required_predicates
                if not list(prolog.query(f"current_predicate({predicate})"))
            ]
            if missing_predicates:
                raise RuntimeError(
                    "Predikat KB tidak termuat: " + ", ".join(missing_predicates)
                )

            # Simpan sumber KB dan objek Prolog agar rerun Streamlit memakai ulang.
            st.session_state.sumber_kb = sumber_kb

            st.session_state.prolog = prolog
            st.session_state.kb_loaded = True

        except Exception as e:
            # Jika gagal, status dikembalikan agar aplikasi tidak memakai KB setengah jadi.
            st.session_state.prolog = None
            st.session_state.kb_loaded = False
            st.error(f"Gagal memuat Knowledge Base: {e}")

# Tanpa KB yang berhasil dimuat, bagian bawah aplikasi tidak boleh dijalankan.
if not st.session_state.kb_loaded:
    st.stop()

# Daftar query wajib yang ditampilkan sebagai tombol di Streamlit (Bagian Tania).
# Q1-Q5 menguji rule dasar dan rantai 3 langkah, Q6 menguji Rule 6 (Giza),
# sedangkan Q8 menguji Rule 8 (Tania). Q7 menyusul setelah Rule 7 (Jocelyn) masuk.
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
    # Q6 (menguji Rule 6 - Giza): ruas yang turun >= 50% dari kapasitas awal pada event2.
    {
        "nama": "Q6: Penurunan Kapasitas Kritis",
        "query": "penurunan_kritis(X, event2)",
        "deskripsi": "Mencari ruas dengan penurunan kapasitas >= 50% dibanding kondisi awal pada Event 2.",
    },
    # Q7 menyusul setelah Rule 7 (Jocelyn) ditambahkan ke prolog_kb.pl.

    # Q8 (Tania): menguji rule ruas_menyempit_aktif(X, S) pada event2.
    # Hasil diharapkan: X = danau_sunter_barat (turun ke 600, masih > 0).
    {
        "nama": "Q8: Ruas Menyempit Masih Aktif",
        "query": "ruas_menyempit_aktif(X, event2)",
        "deskripsi": "Mencari ruas yang kapasitasnya turun pada Event 2 namun masih dapat dilalui (K > 0).",
    },
]

# [Bagian Giza: fungsi run_query(query) untuk menampilkan hasil, hasil kosong, dan error]

def run_query(query):
    """Jalankan query Prolog dan kembalikan hasil yang siap ditampilkan."""
    try:
        results = list(st.session_state.prolog.query(query))
        if not results:
            return "TIDAK VALID"

        output = ["VALID"]
        for index, result in enumerate(results):
            bindings = [f"{variable} = {value}" for variable, value in result.items()]
            if bindings:
                if len(results) > 1:
                    output.append(f"Solusi {index + 1}:")
                output.extend(bindings)
        return "\n".join(output)
    except Exception as e:
        if "syntax_error" in str(e):
            return f"Kesalahan sintaks Prolog: {e}"
        return f"Query gagal: {e}"


def tampilkan_hasil(result):
    """Tampilkan hasil query dengan status yang sesuai."""
    if result == "TIDAK VALID":
        st.warning("TIDAK VALID — query tidak menemukan solusi.")
    elif result.startswith(("Kesalahan sintaks Prolog:", "Query gagal:")):
        st.error(result)
    else:
        st.success(result)


# --- 3. TAMPILAN APLIKASI STREAMLIT ---
# Judul halaman utama sesuai format EAS: "Analisis Inferensi Kebijakan Isu [Nama Isu]".
st.title("Analisis Inferensi Kebijakan Isu Kepadatan Akses Konser JIS")
st.markdown("---")

col_kb, col_query = st.columns([1, 2])

with col_kb:
    st.header("Knowledge Base (KB)")
    # Jocelyn: tampilkan sumber yang sama dengan yang dimuat oleh Prolog.
    st.code(st.session_state.sumber_kb, language="prolog", wrap_lines=True)

with col_query:
    st.header("Uji Inferensi Rantai Penalaran (FOL)")
    st.info(f"Pilih salah satu dari {len(inferensi_list)} Inferensi yang telah dirancang:")

    # Bagian Tania: 5 tombol Q1-Q5
    for i, item in enumerate(inferensi_list):
        with st.expander(f"{item['nama']} (Uji Query)", expanded=False):
            st.markdown(f"**Tujuan:** {item['deskripsi']}")
            st.code(item["query"], language="prolog")

            if st.button(f"UJI INFERENSI {i + 1}", key=f"btn_{i}"):
                result = run_query(item["query"])
                st.markdown(f"**Query:** `{item['query']}`")
                st.markdown("**Hasil:**")
                tampilkan_hasil(result)

    # Bagian Tania: kolom query kustom
    st.markdown("---")
    st.subheader("Uji Query Kustom")
    custom_query = st.text_input("Masukkan Query Prolog Anda")
    if st.button("JALANKAN QUERY KUSTOM"):
        if custom_query:
            result = run_query(custom_query)
            st.markdown("**Hasil Query Kustom:**")
            tampilkan_hasil(result)