from pyswip import Prolog
prolog = Prolog()

prolog.assertz("kantong_parkir_terbatas") # F09 - MATERIAL (Tania)
prolog.assertz("kedatangan_serentak") # F10 - ENVIRONMENT (Tania)

prolog.assertz("kepadatan_akses :- kedatangan_serentak, kapasitas_ruas_jalan_terbatas") # R3 (Tania)