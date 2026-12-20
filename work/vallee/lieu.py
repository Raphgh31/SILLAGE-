"""Vallée des Dormeurs · géométrie du prototype (source unique du jeu et du peintre).

Coordonnées en pixels de l'héroïne. x vers la droite, y vers le bas ; y = 0 est
le niveau de la grève, les hauteurs sont négatives. Un bloc est un rectangle
plein : son bord visible est exactement sa collision.

Écrit `vallee.json`, lu par `peindre.py` et intégré au jeu par `build.py`.
"""
import json
import math
from pathlib import Path

ICI = Path(__file__).resolve().parent
EAU = 20            # surface de l'eau du plan de jeu
FOND = 640          # bas des masses rocheuses
ARCHE = (2440, 2700)  # ouverture de l'arche au-dessus du chenal
PONT = -224         # dessus du tablier, du belvédère et des culées

# (gauche, droite, dessus, matière). Matières : schiste, dalle, fut, culee, marche, galet.
TERRAIN = [
    (-1000, -260, -330, 'schiste'),  # falaise de départ en gradins, limite gauche :
    (-260, -120, -264, 'schiste'),   # 200 px au plus bas, hors de portée du saut
    (-120, 40, -200, 'schiste'),     # et de la prise de corniche
    (40, 700, 0, 'galet'),           # la grève
    (700, 1060, -56, 'schiste'),     # première strate (voltige en course)
    (1200, 1460, -56, 'schiste'),    # après la première anse
    (1460, 1640, -112, 'schiste'),   # seconde strate
    (1640, 2380, -112, 'dalle'),     # parvis dallé de la colonnade
    (2380, ARCHE[0], PONT, 'culee'),  # culée gauche
    (ARCHE[1], 2760, PONT, 'culee'),  # culée droite
    (2760, 3120, PONT, 'schiste'),   # belvédère, le pin plié
    (3120, 3200, -168, 'marche'),    # marches rongées : 56 px, voltige au retour
    (3200, 3280, -112, 'marche'),
    (3280, 3360, -56, 'marche'),
    (3360, 3540, 0, 'galet'),        # rive, lèvre de glace
    (3680, 3800, -16, 'galet'),      # pierres de gué : larges, un saut bref ou complet
    (3920, 4060, -40, 'galet'),      # depuis le bord y retombe sans viser au pixel
    (4160, 4420, 0, 'galet'),        # grève de sortie, empreintes
    (4420, 4540, -56, 'schiste'),    # entrée du col
    (4540, 5600, -112, 'schiste'),   # le col, au-delà de la sortie
]
# Fûts brisés posés sur le parvis : petit, moyen, grand, moyen, comme quatre doigts.
FUTS = [(1716, 1800, -168), (1876, 1960, -212), (2036, 2120, -232), (2196, 2280, -200)]
# Chenaux et anses : l'eau du plan de jeu. Une chute y ramène sur la rive quittée.
EAUX = [(1060, 1200), (ARCHE[0], ARCHE[1]), (3540, 3680), (3800, 3920), (4060, 4160)]
DEPART = 150
SORTIE = 4660       # passé ce point, la traversée recommence (fondu bref)
DECOR = (-1000, 5700)   # étendue peinte du plan de jeu


def intrados(x):
    """Dessous de l'arche (y) au-dessus du chenal : demi-ellipse posée sur l'eau."""
    a = (ARCHE[1] - ARCHE[0]) / 2
    c = ARCHE[0] + a
    u = min(1, abs(x - c) / a)
    clef = PONT + 34
    return EAU - (EAU - clef) * math.sqrt(1 - u * u)


def blocs():
    out = []
    for l, r, t, m in TERRAIN:
        out.append({'l': l, 'r': r, 't': t, 'b': FOND, 'm': m})
    for l, r, t in FUTS:
        out.append({'l': l, 'r': r, 't': t, 'b': -112, 'm': 'fut'})
    # Tablier en colonnes de 2 px : la marche d'escalier du dessous est celle qu'on voit.
    for x in range(ARCHE[0], ARCHE[1], 2):
        bas = math.floor(max(intrados(x), intrados(x + 2)))
        bas = min(bas, EAU)
        out.append({'l': x, 'r': x + 2, 't': PONT, 'b': bas, 'm': 'arche'})
    return out


def rives():
    """Pour chaque eau : point de reprise à gauche et à droite (x, dessus)."""
    terrain = [(l, r, t) for l, r, t, _ in TERRAIN]
    out = []
    for l, r in EAUX:
        g = max((b for b in terrain if b[1] <= l + 1), key=lambda b: b[1])
        d = min((b for b in terrain if b[0] >= r - 1), key=lambda b: b[0])
        out.append({'l': l, 'r': r, 'gauche': [g[1] - 30, g[2]], 'droite': [d[0] + 30, d[2]]})
    return out


# Plans du décor : (fx, fy), facteurs de parallaxe (1 = plan de jeu). À l'écran,
# x = centre + u - cam·fx et y = ancre + v - base·fy. La parallaxe verticale des
# plans lointains est plus faible : la digue garde ainsi la paume cachée quand on
# grimpe sur les fûts, et le fond bouge peu pendant les sauts.
PLANS = {
    'ciel': (0.03, 0.02), 'loin': (0.08, 0.05), 'chaine': (0.16, 0.10), 'lac': (0.40, 0.30),
    'digue': (0.72, 0.34), 'jeu': (1.0, 1.0), 'devant': (1.28, 1.15),
}
CAMERA = (-300, 4950)     # étendue du centre de la caméra, toutes vues confondues


def donnees():
    return {
        'blocs': blocs(), 'eaux': rives(), 'eau': EAU, 'depart': DEPART, 'sortie': SORTIE,
        'decor': DECOR, 'plans': PLANS, 'camera': CAMERA,
    }


if __name__ == '__main__':
    d = donnees()
    (ICI / 'vallee.json').write_text(json.dumps(d, separators=(',', ':')))
    print(len(d['blocs']), 'blocs,', len(d['eaux']), 'eaux')
