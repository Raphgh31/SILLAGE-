"""Sillage · Reel « Évolution » : découpage commun (120 BPM, 60 i/s, 1 temps = 30 images).
Les prises de l'héroïne seule suivent la MÊME ligne de temps globale G : mêmes sauts aux mêmes
instants, si bien qu'à chaque coupe elle garde sa foulée et sa place ; seule la version change.
Les prises d'ennemis sont filmées dans le mode de chaque arène (?boss, ?duel…), caméra fixe
cadrant l'héroïne et l'ennemi, même sol, même taille de pixel ; l'héroïne décolle à la coupe.
"""
FPS, BEAT = 60, 30
TOTAL = 42 * BEAT            # 21 s
def b(x): return int(round(x * BEAT))

# sauts communs aux prises de l'héroïne seule (image G de l'appui)
JUMPS = [6, 96] + [180 + 60 * i for i in range(5)] + [786, 876, 966, 1046]

# version · fenêtre [a, e) · geste propre à la version
# px_shift : décalage du fond au début de la prise (Fury et dash changent la vitesse) pour que
# le quadrillage ne saute pas à la coupe ; calculé depuis les relevés des prises voisines.
SHOTS = [
    dict(name='A_v1',  v='saut-v1', a=0,    e=180,  label='1'),
    dict(name='B_v21', v='v21',     a=180,  e=240,  label='21', salto=180),
    dict(name='B_v38', px_shift=24.175, v='v38',     a=240,  e=300,  label='38', fury=210),
    dict(name='B_v42', px_shift=15.0, v='v42',     a=300,  e=360,  label='42'),
    dict(name='B_v44', px_shift=15.0, v='v44',     a=360,  e=420,  label='44', dash=374),
    dict(name='B_v55', px_shift=10.455, v='v55',     a=420,  e=480,  label='55', spin=428),
    # ennemis : q = mode de l'arène, run = images de course avant l'arrêt, at = image locale du saut
    # at = image locale du début de la prise, jump = image locale du saut, cam = centre fixe du cadre
    # (unités du monde), setup = mise en place
    dict(name='N_v57', v='v57', a=480, e=540, label='57', q='boss',      run=64, at=192, jump=194, cam=2770),   # après le clignotement blanc (photosensibilité)
    dict(name='N_v60', v='v60', a=540, e=600, label='60', q='duel',      run=0,  at=40,  jump=50,  cam=3900, setup='px=3840'),
    dict(name='N_v62', v='v62', a=600, e=660, label='62', q='scarabees', run=0,  at=50,  jump=78,  cam=1350,
         setup="blocks.splice(1);px=1290;const s=scarabs[0];s.x=1440;s.dir=-1;s.from=1440"),
    dict(name='N_v63', v='v63', a=660, e=720, label='63', q='fauche',    run=40, at=96,  jump=96,  cam=4940),
    dict(name='N_v66', v='v66', a=720, e=780, label='66', q='bastion',   run=40, at=118, jump=124, cam=5775),
    dict(name='C_v67', v='v67',     a=780,  e=960,  label='67', fury=780, dash=(800, 890)),
    dict(name='D_v1',  v='saut-v1', a=960,  e=1110, label='1'),
    dict(name='D_v67', v='v67',     a=960,  e=1110, label='67'),
    dict(name='E_v67', v='v67',     a=1110, e=1260, label='67', px_at=(1110, -33787.2)),   # fond recalé : boucle sur A (calage.py)
]
SECTIONS = dict(A=(0, 180), B=(180, 480), N=(480, 780), C=(780, 960), D=(960, 1110), E=(1110, 1260))
