% Knowledge Base JIS - Upgraded (Integrasi Bagian Giza)
% Sumber: case_22_konser_jis.yaml dan maxflow_case22.json
%
% ---------------------------------------------------------------------
% KAMUS PREDIKAT BAGIAN DAVA (nama/jumlah argumen: arti)
%   ruas/3      : ruas(Nama, SimpulAsal, SimpulTujuan)
%   kapasitas/3 : kapasitas(Ruas, Skenario, KendaraanPerJam)
%   max_flow/2  : max_flow(Skenario, KendaraanPerJam), hasil Max-Flow jaringan
% Satuan   : kapasitas dan arus dalam kendaraan/jam.
% Skenario : awal (tanpa gangguan), event1, event2 (event2 melanjutkan event1).
% Catatan  : id data YAML mulai dari 0, sehingga 5 -> 21 berarti v06 -> v22
%            dan 9 -> 8 berarti v10 -> v09.
% ---------------------------------------------------------------------

% F01-F02 | Fakta ruas jalan
ruas(martadinata, v06, v22).
ruas(danau_sunter_barat, v10, v09).

% F03-F08 | Fakta kapasitas jalan (kendaraan/jam)
% Event 2 merupakan kondisi lanjutan dari Event 1.
kapasitas(martadinata, awal, 1500).
kapasitas(martadinata, event1, 0).
kapasitas(martadinata, event2, 0).

kapasitas(danau_sunter_barat, awal, 1600).
kapasitas(danau_sunter_barat, event1, 1600).
kapasitas(danau_sunter_barat, event2, 600).

% Fakta tambahan (Jocelyn)
% F09-F11
skenario(awal).
skenario(event1).
skenario(event2).

% F12-F13 | Asumsi penyebab gangguan pada Event 2
parkir_liar(danau_sunter_barat, event2).
antrean_ojol(danau_sunter_barat, event2).

% F14 | Cuplikan Min-Cut untuk Q4, bukan daftar seluruh ruas
masuk_min_cut(danau_sunter_barat, event2).

% ---- Fakta Baru Dava (F15-F17): max_flow/2 ----
% max_flow(Skenario, Nilai): arus maksimum jaringan V01 ke V22 per skenario.
% Nilai berasal dari output/maxflow_case22.json (Ford-Fulkerson dan Dinic sama).
% Penutupan V06 ke V22 (Event 1) menurunkan arus dari 4600 ke 3100.
% Penyempitan V10 ke V09 (Event 2) menurunkan arus lagi menjadi 2800.
max_flow(awal, 4600).
max_flow(event1, 3100).
max_flow(event2, 2800).

% Catatan: max_flow/2 menyimpan hasil simulasi arus maksimum
% jaringan untuk setiap skenario.
% Data ini digunakan sebagai informasi pendukung analisis
% perubahan arus jaringan, bukan sebagai premis delapan
% aturan inferensi dalam Knowledge Base.

% =====================================================
% F18 - BAGIAN JOCELYN: Predikat dominasi_kendaraan
% =====================================================
% Predikat : dominasi_kendaraan(Ruas, Skenario)
% Arti     : ruas didominasi kendaraan pribadi dan ojol
% Argumen 1: nama ruas (atom)
% Argumen 2: nama skenario (atom)
% Sumber   : akar masalah Fishbone, asumsi simulasi
dominasi_kendaraan(danau_sunter_barat, event2).

% F19-F20 | Ambang penurunan kapasitas kritis
% Menentukan persentase minimum penurunan kapasitas
% dibandingkan dengan kondisi awal.
ambang_penurunan_kritis(event1, 50).
ambang_penurunan_kritis(event2, 50).

% Rule 1: Menentukan ruas yang ditutup total
ditutup_total(X, S) :-
    ruas(X, _, _),
    kapasitas(X, S, 0).

% Rule 2: Perbandingan dengan kondisi awal sesuai formulasi FOL Giza
kapasitas_menurun(X, S) :-
    ruas(X, _, _),
    kapasitas(X, awal, K0),
    kapasitas(X, S, K1),
    K1 < K0.

% Rule 3 (Jocelyn): Parkir liar dan antrean ojol pada ruas dan skenario yang sama
hambatan_samping(X, S) :-
    parkir_liar(X, S),
    antrean_ojol(X, S).

% Rule 4 (Tania): Gangguan kapasitas jika ada hambatan samping dan kapasitas menurun
gangguan_kapasitas(X, S) :-
    hambatan_samping(X, S),
    kapasitas_menurun(X, S).

% Rule 5 (Tania): Prioritas hambatan samping jika ada gangguan kapasitas dan masuk Min-Cut
prioritas_hambatan_samping(X, S) :-
    gangguan_kapasitas(X, S),
    masuk_min_cut(X, S).

% Rule 6 (Giza): Penurunan kapasitas kritis bila turun >= ambang persen dari kondisi awal
% Perkalian silang dipakai agar bebas galat pembulatan float dan bebas pembagian nol.
penurunan_kritis(X, S) :-
    kapasitas_menurun(X, S),
    kapasitas(X, awal, K0),
    kapasitas(X, S, K1),
    ambang_penurunan_kritis(S, Persen),
    100 * (K0 - K1) >= Persen * K0.

% Rule 7 (Jocelyn): Ruas yang memerlukan pengaturan titik jemput ojol
% Syarat 1: Terdapat antrean ojol pada ruas X di skenario S.
% Syarat 2: Ruas X didominasi kendaraan pribadi dan ojol di skenario S.
% Variabel X dan S harus sama pada kedua syarat.
% Hasil yang diharapkan pada event2: X = danau_sunter_barat.
%
% Bentuk FOL:
%   forall X, S (antrean_ojol(X, S) /\ dominasi_kendaraan(X, S)
%                -> perlu_atur_ojol(X, S))
%
% Variabel:
%   X = nama ruas jalan
%   S = skenario gangguan
perlu_atur_ojol(X, S) :-
    antrean_ojol(X, S),
    dominasi_kendaraan(X, S).

% Rule 8 (Tania): Ruas yang kapasitasnya menurun tapi masih bisa dilewati (K > 0)
% Dipakai untuk membedakan ruas yang menyempit parsial (danau_sunter_barat, 600)
% dari ruas yang ditutup total (martadinata, 0) pada skenario event2.
%
% Bentuk FOL:
%   forall X, S, K (kapasitas_menurun(X, S) /\ kapasitas(X, S, K) /\ K > 0
%                   -> ruas_menyempit_aktif(X, S))
%
% Variabel:
%   X = nama ruas jalan (misal: danau_sunter_barat, martadinata)
%   S = nama skenario (awal, event1, event2)
%   K = nilai kapasitas ruas pada skenario S (kendaraan/jam)
%
% Alur pengecekan:
%   1. Cek apakah kapasitas ruas X pada skenario S turun dibanding awal.
%   2. Ambil nilai kapasitas K pada skenario S.
%   3. Pastikan K > 0 supaya ruas yang ditutup total tidak ikut masuk.
ruas_menyempit_aktif(X, S) :-
    kapasitas_menurun(X, S),
    kapasitas(X, S, K),
    K > 0.