% Knowledge Base JIS - Bagian Dava (Modul 8 Tugas B)
% Sumber: case_22_konser_jis.yaml dan maxflow_case22.json

% Fakta ruas jalan
ruas(martadinata, v06, v22).
ruas(danau_sunter_barat, v10, v09).

% Fakta kapasitas jalan (kendaraan/jam)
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