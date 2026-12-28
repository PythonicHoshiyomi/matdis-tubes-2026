


% Rule 4 (Tania): Gangguan kapasitas jika ada hambatan samping dan kapasitas menurun
gangguan_kapasitas(X, S) :-
    hambatan_samping(X, S),
    kapasitas_menurun(X, S).

% Rule 5 (Tania): Prioritas hambatan samping jika ada gangguan kapasitas dan masuk Min-Cut
prioritas_hambatan_samping(X, S) :-
    gangguan_kapasitas(X, S),
    masuk_min_cut(X, S).