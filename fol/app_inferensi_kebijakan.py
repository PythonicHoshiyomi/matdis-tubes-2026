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
                "dominasi_kendaraan/2",
                "perlu_atur_ojol/2",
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
# Q1-Q5 menguji rule dasar dan rantai inferensi 3 langkah.
# Q6 menguji penurunan kapasitas kritis (Giza).
# Q7 menguji rekomendasi pengaturan titik jemput ojol (Jocelyn).
# Q8 menguji ruas menyempit yang masih aktif (Tania).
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
        "deskripsi": "Rantai 3 langkah: hambatan samping → gangguan kapasitas → prioritas penanganan berdasarkan keanggotaan Min-Cut.",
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

    # Q7 (Jocelyn): menguji Rule 7 perlu_atur_ojol(X, S).
    # Menentukan ruas yang memerlukan pengaturan titik jemput ojol.
    # Hasil yang diharapkan: X = danau_sunter_barat.
    {
        "nama": "Q7: Pengaturan Titik Jemput Ojol",
        "query": "perlu_atur_ojol(X, event2)",
        "deskripsi": "Menentukan ruas yang memerlukan pengaturan titik jemput ojol berdasarkan adanya antrean ojol dan dominasi kendaraan pribadi serta ojol pada Event 2.",
    },

    # Q8 (Tania): menguji rule ruas_menyempit_aktif(X, S) pada event2.
    # Hasil diharapkan: X = danau_sunter_barat (turun ke 600, masih > 0).
    {
        "nama": "Q8: Ruas Menyempit Masih Aktif",
        "query": "ruas_menyempit_aktif(X, event2)",
        "deskripsi": "Mencari ruas yang kapasitasnya turun pada Event 2 namun masih dapat dilalui (K > 0).",
    },
]

# Bagian Giza: fungsi run_query untuk menangani hasil, hasil kosong, dan error.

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

# Status keberhasilan pemuatan Knowledge Base
st.success("Status KB: prolog_kb.pl berhasil dimuat.")

# --- RINGKASAN 8 RULES (Jocelyn) ---
# Ketentuan: 
# halaman utama menampilkan ringkasan 8 rules.
# Setiap baris berisi nama rule dan penjelasan singkat.
# Nama rule disesuaikan dengan file prolog_kb.pl.
# X mewakili ruas jalan dan S mewakili skenario.

ringkasan_rules = [
    # Rule 1 dan 2: kondisi kapasitas ruas jalan
    ("ditutup_total(X,S)",
     "Kapasitas ruas jalan bernilai 0."),

    ("kapasitas_menurun(X,S)",
     "Kapasitas ruas jalan lebih rendah dari kondisi awal."),

    # Rule 3-5: rantai inferensi tiga langkah
    ("hambatan_samping(X,S)",
     "Terdapat parkir liar dan antrean ojol."),

    ("gangguan_kapasitas(X,S)",
     "Terdapat hambatan samping dan penurunan kapasitas."),

    ("prioritas_hambatan_samping(X,S)",
     "Ruas mengalami gangguan kapasitas dan masuk Min-Cut."),

    # Rule 6: penurunan kapasitas kritis (Giza)
    ("penurunan_kritis(X,S)",
     "Persentase penurunan kapasitas mencapai atau melebihi ambang kritis."),

    # Rule 7: rekomendasi pengaturan ojol (Jocelyn)
    ("perlu_atur_ojol(X,S)",
     "Terdapat antrean ojol dan dominasi kendaraan pribadi serta ojol."),

    # Rule 8: penyempitan ruas jalan (Tania)
    ("ruas_menyempit_aktif(X,S)",
     "Kapasitas ruas menurun tetapi masih lebih dari 0."),
]

# Menampilkan judul ringkasan aturan
st.subheader("Ringkasan 8 Rules")

# Menampilkan setiap rule secara berurutan dan bernomor
for nomor, (rule, arti) in enumerate(ringkasan_rules, start=1):
    st.markdown(f"{nomor}. `{rule}`: {arti}")

st.markdown("---")

col_kb, col_query = st.columns([1, 2])

with col_kb:
    st.header("Knowledge Base (KB)")
    # Jocelyn: tampilkan sumber yang sama dengan yang dimuat oleh Prolog.
    st.code(st.session_state.sumber_kb, language="prolog", wrap_lines=True)

with col_query:
    st.header("Uji Inferensi Rantai Penalaran (FOL)")
    st.info(f"Pilih salah satu dari {len(inferensi_list)} Inferensi yang telah dirancang:")

    # Bagian Tania: 8 tombol inferensi Q1-Q8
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