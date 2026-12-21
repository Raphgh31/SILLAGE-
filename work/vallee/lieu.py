"""Vallée des Dormeurs · géométrie du prototype, V3 (source unique du jeu et du peintre).

Le sol jouable est recopié des trois images de Raph (references/vallee) : chaque falaise, rive, plaque
de glace et la main-pont sont des pièces découpées au pixel près (vallee/extraire.py), posées comme dans
leur image (un pixel dessiné = 2 pixels de l'héroïne). Le dessus de chaque pièce est sa collision, colonne
par colonne : le bord visible est exactement le bord où l'on marche, corniches de neige comprises.

Coordonnées en pixels de l'héroïne, y vers le bas. Les trois tableaux se suivent : Arche, Lagon, Pont.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
ELEM = ICI / 'elements'
FOND = 640

# Place de chaque image dans le monde : x et y du pixel (0, 0) de l'image sur grille (360 × 203).
ARCHE = (-20, -496)
ARCHE_DROITE = (-230, -496)     # la falaise de droite de l'Arche, rapprochée de 210 px (vallon continu)
LAGON = (490, -490)
PONT = (1360, -542)
EAU = LAGON[1] + 2 * 185        # surface du lagon (y du monde)

# Pièces du sol : (élément, (x, y) du monde où tombe le pixel (0, 0) de son image, options).
PIECES = [
    ('sol-arche-gauche', ARCHE, {}),
    ('sol-arche-droite', ARCHE_DROITE, {'prolonge': 13}),   # le fond du vallon rejoint la pente de gauche
    ('sol-lagon-rive', LAGON, {}),
    # Plaques de glace : posées sur l'eau, entre la rive et la falaise du Pont.
    ('plaque-moyenne', (860, EAU - 8), {'flotte': True}),
    ('plaque-grande', (1020, EAU - 8), {'flotte': True}),
    ('plaque-petite', (1180, EAU - 6), {'flotte': True}),
    ('sol-pont-gauche', PONT, {'bord_gauche': True}),
    ('sol-pont-milieu', PONT, {}),
    ('sol-pont-droite', PONT, {}),
    ('main-pont', PONT, {'main': True}),
]
# Décors recopiés à leur place dans leur image (au-dessus du sol, sans collision).
DECORS = [('buisson', LAGON), ('arbre-pont', PONT)]
# Fonds recopiés tels quels, derrière le sol : la paroi aux trois pins, bord gauche du monde.
FONDS = [('paroi-arche', ARCHE)]

# Masses peintes par code, dans le style des images : la paroi lavande à gauche (limite du monde) et la
# falaise où plonge l'avant-bras du géant, qui mène à la sortie.
FIN_MAIN = PONT[0] + 720
MASSES = [
    (-700, ARCHE[0], -440, 'paroi'),      # mur invisible : le bord gauche de l'image est le bord du monde
    (FIN_MAIN, 3200, None, 'falaise'),     # dessus : la hauteur du poignet
]
DEPART = (110, -202)
SORTIE = FIN_MAIN - 40          # on quitte la vallée par le haut de l'avant-bras, au bord de l'image
DECOR = (-700, 3200)
# Bords du monde visibles : du bord gauche de l'Arche au bord droit du Pont, rien au-delà.
CAMERA = (ARCHE[0], FIN_MAIN)

# Rail de la caméra : hauteur placée à 70 % de l'écran, selon x seulement (aucun mouvement vertical
# pendant un saut). Réglé pour retrouver le cadrage de chaque image en vue B.
RAIL = [(-700, -214), (380, -214), (700, -206), (1300, -206), (1520, -252), (1900, -268), (2150, -292),
        (3200, -292)]


def couleurs_decor(rgb):
    """Herbes dorées et stalactites turquoise : du décor, pas du sol."""
    r, g, b = (rgb[..., k].astype(int) for k in range(3))
    herbe = (r > 200) & (g > 150) & (b < 175)
    glacon = (g > 160) & (b > 160) & (r < 120)
    return herbe | glacon


def masque_sol(rgba):
    """Pixels où l'on marche : ni herbe, ni stalactite, ni tige (couleur chaude, ou trait de moins de
    trois pixels de large qui dépasse de la neige)."""
    rgb = rgba[..., :3].astype(int)
    chaud = rgb[..., 0] > rgb[..., 2] + 10
    m = (rgba[..., 3] > 0) & ~couleurs_decor(rgba[..., :3]) & ~chaud
    g = np.pad(m, ((0, 0), (2, 2)))
    trio = g[:, :-4] & g[:, 1:-3] & g[:, 2:-2]          # m[x-2..x]
    centre = g[:, 1:-3] & g[:, 2:-2] & g[:, 3:-1]       # m[x-1..x+1]
    droite = g[:, 2:-2] & g[:, 3:-1] & g[:, 4:]         # m[x..x+2]
    return m & (trio | centre | droite)


def element(nom):
    return np.array(Image.open(ELEM / f'{nom}.png').convert('RGBA'))


def origine(nom):
    return json.loads((ELEM / 'elements.json').read_text())[nom]['origine']


def arrondi_gauche(rgba, n=10):
    """Bord gauche d'une pièce coupée par le cadre de l'image : la neige s'arrondit, la roche suit."""
    h, w, _ = rgba.shape
    out = np.zeros((h, w + n, 4), np.uint8)
    out[:, n:] = rgba
    col0 = rgba[:, 0]
    t0 = np.nonzero(col0[:, 3])[0].min()
    for k in range(n):
        x = n - 1 - k                      # de l'intérieur vers l'extérieur
        chute = (k + 1) ** 2 // 6
        out[t0 + chute:, x] = col0[t0:h - chute]
    return out


def adoucir(rgba, creux=2, profond=6, trou=3):
    """Sol propre à la marche, sans trahir l'image : un creux d'une ou deux colonnes dans la neige
    (moins de `profond` pixels) est comblé à la hauteur du plus bas de ses deux bords, en recopiant la
    colonne voisine ; les petits jours entre la neige et la roche sont bouchés. Les vraies marches
    restent : on les saute, comme dans l'image."""
    img = rgba.copy()
    h, w, _ = img.shape
    sol = masque_sol(img)
    t = np.array([np.nonzero(sol[:, i])[0].min() if sol[:, i].any() else h for i in range(w)])
    for i in range(1, w - 1):
        for n in range(1, creux + 1):
            if i + n >= w:
                break
            g, d = t[i - 1], t[i + n]
            bord = max(g, d)                                  # le plus bas des deux bords
            fond = t[i:i + n].min()
            if fond > bord and fond - bord <= profond and g < h and d < h:
                src = i - 1 if g == bord else i + n
                for k in range(i, i + n):
                    for r in range(bord, t[k]):
                        if img[r, k, 3] == 0:
                            img[r, k] = img[r, src]
                    t[k] = bord
                break
    # Jours sous la neige : un vide court entre deux pixels pleins d'une même colonne.
    for i in range(w):
        plein = np.nonzero(img[:, i, 3])[0]
        for r0, r1 in zip(plein, plein[1:]):
            if 1 < r1 - r0 <= trou + 1:
                img[r0 + 1:r1, i] = img[r1, i]
    return img


def placements():
    """(nom, image RGBA, x, y du coin haut gauche dans le monde, options)."""
    out = []
    for nom, (fx, fy), opt in PIECES:
        img = element(nom)
        gx, gy = origine(nom)
        if opt.get('flotte'):
            out.append((nom, img, fx, fy, opt))
            continue
        if not opt.get('main'):
            img = adoucir(img)
        if opt.get('prolonge'):
            # La falaise continue vers la gauche, sous le versant aux pins (sa première colonne, répétée).
            n = opt['prolonge']
            img = np.concatenate([np.repeat(img[:, :1], n, 1), img], 1)
            gx -= n
        if opt.get('bord_gauche'):
            img = arrondi_gauche(img)
            gx -= 10
        out.append((nom, img, fx + 2 * gx, fy + 2 * gy, opt))
    return out


def colonnes():
    """x → (dessus, dessous, matière), par colonnes de 2 px."""
    cols = {}

    def poser(x, t, b, m):
        if x in cols:
            t0, b0, m0 = cols[x]
            if t0 <= t:
                cols[x] = (t0, max(b0, b), m0)
                return
            b = max(b, b0)
        cols[x] = (t, b, m)

    for nom, img, x0, y0, opt in placements():
        sol = masque_sol(img)
        h, w = sol.shape
        for i in range(w):
            ys = np.nonzero(sol[:, i])[0]
            if not len(ys):
                continue
            top = ys.min()
            fin = top
            while fin + 1 < h and sol[fin + 1, i]:
                fin += 1
            if opt.get('flotte'):
                b = y0 + 2 * (fin + 1)
            elif opt.get('main'):
                b = y0 + 2 * (ys.max() + 1)
            elif ys.max() + 1 >= h:
                b = FOND
            else:
                b = y0 + 2 * (fin + 1)       # corniche : seule la neige déborde
            m = 'main' if opt.get('main') else 'glace' if opt.get('flotte') else 'falaise'
            poser(int(x0 + 2 * i), int(y0 + 2 * top), int(b), m)
    poignet = cols[FIN_MAIN - 2][0]
    for l, r, top, m in MASSES:
        t = poignet if top is None else top
        for x in range(l, r, 2):
            poser(x, t, FOND, m)
    return cols


def blocs():
    out, cur = [], None
    cols = colonnes()
    for x in sorted(cols):
        t, b, m = cols[x]
        if cur and cur['r'] == x and cur['t'] == t and cur['b'] == b and cur['m'] == m:
            cur['r'] = x + 2
        else:
            cur = {'l': x, 'r': x + 2, 't': t, 'b': b, 'm': m}
            out.append(cur)
    return out


def vides():
    """L'eau du lagon et le gouffre du Pont : une chute y ramène sur le dernier appui sûr."""
    cols = colonnes()
    plein = sorted(x for x, (t, b, m) in cols.items() if b >= FOND - 1)
    rive = max(x for x in plein if x < 1000) + 2
    pont_g = min(x for x in plein if x > 1000)
    gouffre_g = max(x for x in plein if pont_g <= x < PONT[0] + 230) + 2
    gouffre_d = min(x for x in plein if x > gouffre_g)

    def sol(x):
        return min(cols[c][0] for c in range(x - 18, x + 18, 2) if c in cols)
    out = [{'l': rive, 'r': pont_g, 'type': 'eau', 'limite': EAU + 28},
           {'l': gouffre_g, 'r': gouffre_d, 'type': 'gouffre', 'limite': PONT[1] + 2 * 203 - 40}]
    for v in out:
        v['gauche'] = [v['l'] - 24, sol(v['l'] - 24)]
        v['droite'] = [v['r'] + 24, sol(v['r'] + 24)]
    return out


# Plans du décor : (fx, fy, grain). Les plans du fond sont au grain des références.
PLANS = {
    'ciel': (0.02, 0.01, 2), 'loin': (0.05, 0.04, 2), 'chaine': (0.10, 0.08, 2), 'lac': (0.60, 0.20, 2),
    'coteau': (0.75, 0.50, 2), 'jeu': (1.0, 1.0, 1),
}


def donnees():
    return {'blocs': blocs(), 'vides': vides(), 'eau': EAU, 'depart': list(DEPART), 'sortie': SORTIE,
            'decor': list(DECOR), 'camera': list(CAMERA), 'rail': RAIL,
            'plans': {k: {'fx': v[0], 'fy': v[1], 'grain': v[2]} for k, v in PLANS.items()}}


if __name__ == '__main__':
    d = donnees()
    (ICI / 'vallee.json').write_text(json.dumps(d, separators=(',', ':')))
    print(len(d['blocs']), 'blocs ;', [(v['type'], v['l'], v['r'], v['gauche'], v['droite']) for v in d['vides']])
