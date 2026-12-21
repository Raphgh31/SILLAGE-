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
import sys  # noqa: E402
sys.path.insert(0, str(ICI))   # mains.py, fin.py
ELEM = ICI / 'elements'
FOND = 640

# Place de chaque image dans le monde : x et y du pixel (0, 0) de l'image sur grille (360 × 203).
ARCHE = (-20, -496)
ARCHE_DROITE = (-230, -496)     # la falaise de droite de l'Arche, rapprochée de 210 px (vallon continu)
LAGON = (490, -490)
PONT = (1360, -542)
EAU = LAGON[1] + 2 * 185        # surface du lagon (y du monde)

# Pièces recopiées : (élément, (x, y) du monde où tombe le pixel (0, 0) de son image, options).
# « avant » : falaise tordue de premier plan, peinte devant l'héroïne, sans collision. Les plaques de glace
# restent jouables ; la main-pont est un décor, avec des corniches de neige plates posées sur son dos.
PIECES = [
    ('sol-arche-gauche', ARCHE, {'avant': True}),
    ('sol-arche-droite', ARCHE_DROITE, {'prolonge': 13, 'avant': True}),   # le fond du vallon rejoint la pente de gauche
    ('sol-lagon-rive', LAGON, {'avant': True}),
    # Plaques de glace : posées sur l'eau, entre la rive et la falaise du Pont.
    ('plaque-moyenne', (860, EAU - 8), {'flotte': True}),
    ('plaque-grande', (1020, EAU - 8), {'flotte': True}),
    ('plaque-petite', (1180, EAU - 6), {'flotte': True}),
    ('sol-pont-gauche', PONT, {'bord_gauche': True, 'avant': True}),
    ('sol-pont-milieu', PONT, {'avant': True}),
    ('sol-pont-droite', PONT, {'avant': True}),
    ('main-pont', PONT, {'main': True}),
]
# Décors recopiés à leur place dans leur image, au premier plan avec leur falaise (sans collision).
DECORS = [('buisson', LAGON), ('arbre-pont', PONT)]
# Fonds recopiés tels quels, derrière le sol : la paroi aux trois pins, bord gauche du monde.
FONDS = [('paroi-arche', ARCHE)]

# Masses peintes par code, dans le style des images : la paroi lavande à gauche (limite du monde) et la
# falaise où plonge l'avant-bras du géant, qui mène à la sortie.
FIN_MAIN = PONT[0] + 720
# Corniches jouables, à plat comme dans un jeu de plateforme classique : (gauche, droite, style). Leur dessus
# est calculé juste au-dessus du plus haut relief dessiné devant elles (on voit toujours les pieds).
# « roc » : falaise bleu nuit à chapeau de neige ; « neige » : congère posée sur le dos de la main.
CORNICHES = [
    (ARCHE[0], 168, 'roc'),       # Arche : la falaise du départ
    (168, 412, 'roc'),            # le fond du vallon
    (412, 736, 'roc'),            # la marche aux stalactites et la corniche du Lagon, jusqu'à l'eau
    (1346, 1566, 'roc'),          # Pont : la falaise à l'arbre tordu
    (1608, 1698, 'roc'),          # au pied des doigts
    (1698, FIN_MAIN, 'main'),        # le dos de la main : terrasses de neige plates, découpées seules
    # Le col du blizzard (seconde sous-zone, d'après la référence en blizzard) : de la roche, plus d'eau.
    # Dessus donnés à la main : rien n'est peint devant ces corniches au-dessus de leur bord.
    (FIN_MAIN, 2300, 'gris', -334),   # l'épaule de roche où plonge l'avant-bras
    (2352, 2520, 'gris', -302),
    (2520, 2604, 'gris', -358),
    (2664, 2760, 'paume', None),      # la paume d'une main de pierre tendue vers le ciel
    (2808, 3050, 'gris', -302),
    (3050, 3196, 'gris', -346),
    (3254, 3400, 'gris', -316),
    (3452, None, 'gris', -334),       # jusqu'au bout du monde : la sortie
]
FIN_MONDE = FIN_MAIN + 1660
# La main tendue : coin haut gauche de son image dans le monde ; sa paume enneigée est une corniche.
MAIN_TENDUE = (2600, -480)
PENTE_TERRASSE = 14     # une terrasse couvre au plus 14 px de montée de la main : sa neige reste peu épaisse
MARGE = 4
MASSES = [
    (-700, ARCHE[0], -440, 'paroi'),      # mur invisible : le bord gauche de l'image est le bord du monde
    (FIN_MONDE + 40, FIN_MONDE + 600, None, 'falaise'),   # dessus : la dernière corniche (hors du cadre)
]
DEPART = (110, -206)
SORTIE = FIN_MONDE - 40         # on quitte la vallée au bout du col
DECOR = (-700, FIN_MONDE + 600)
# Bords du monde visibles : du bord gauche de l'Arche au bord droit du Pont, rien au-delà.
CAMERA = (ARCHE[0], FIN_MONDE)

# Rail de la caméra : hauteur placée à 70 % de l'écran, par paliers (un par grand tableau), rejoints en
# douceur au-dessus de l'eau. Aucun mouvement vertical pendant un saut ni d'une corniche à l'autre.
RAIL = [(-700, -212), (1240, -212), (1460, -258), (2060, -258), (2280, -306), (FIN_MONDE + 600, -306)]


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


def profil():
    """x → (dessus, dessous, matière) des pièces dessinées (falaises, plaques, main), par colonnes de 2 px."""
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
                b = y0 + 2 * (fin + 1)
            m = 'main' if opt.get('main') else 'glace' if opt.get('flotte') else 'falaise'
            poser(int(x0 + 2 * i), int(y0 + 2 * top), int(b), m)
    return cols


def plateformes():
    """Les corniches jouables : dessus plat, au-dessus du relief dessiné (falaise devant, ou main dessous)."""
    prof = profil()
    out = []

    def dessus(l, r):
        # Tout ce qui est peint devant (falaise ou main) reste sous le bord où l'on marche.
        return [prof[x][0] for x in range(l, r, 2) if x in prof and prof[x][2] != 'glace']

    for l, r, style, *fixe in CORNICHES:
        r = FIN_MONDE + 40 if r is None else r
        if style == 'gris':
            out.append({'l': l, 'r': r, 't': fixe[0], 'style': style})
            continue
        if style == 'paume':
            import mains
            hx, hy = MAIN_TENDUE
            out.append({'l': l, 'r': r, 't': hy + mains.PLATEAU_TENDUE[2], 'style': style})
            continue
        if style != 'main':
            top = min(dessus(l, r)) - MARGE
            out.append({'l': l, 'r': r, 't': int(top - top % 2), 'style': style})
            continue
        # Le dos de la main monte : on le couvre de terrasses de neige plates, chacune assez courte pour
        # que la neige reste mince ; d'une terrasse à l'autre, une marche de 8 px au plus (on la monte en
        # marchant).
        x = l
        while x < r:
            w = 24
            while x + w < r and dessus(x, x + w + 2) and \
                    max(dessus(x, x + w + 2)) - min(dessus(x, x + w + 2)) <= PENTE_TERRASSE:
                w += 2
            seg = dessus(x, min(r, x + w)) or [out[-1]['t'] + MARGE]
            top = min(seg) - MARGE
            fin = r if not dessus(x + w, r) else x + w
            out.append({'l': x, 'r': fin, 't': int(top - top % 2), 'style': 'neige'})
            x = fin
    return out


def colonnes():
    """Collision, x → (dessus, dessous, matière) par colonnes de 2 px : corniches, plaques, masses."""
    cols = {}
    for p in plateformes():
        for x in range(p['l'], p['r'], 2):
            cols[x] = (p['t'], FOND, 'falaise')
    for x, (t, b, m) in profil().items():
        if m == 'glace' and x not in cols:
            cols[x] = (t, b, m)
    fin = plateformes()[-1]['t']
    for l, r, top, m in MASSES:
        t = fin if top is None else top
        for x in range(l, r, 2):
            if x not in cols:
                cols[x] = (t, FOND, m)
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
    """Les trous entre corniches : l'eau du lagon et le gouffre du Pont. Une chute y ramène sur le
    dernier appui sûr."""
    ps = plateformes()
    out = []
    for a, b in zip(ps, ps[1:]):
        if b['l'] <= a['r']:
            continue
        eau = a['r'] < LAGON[0] + 400 < b['l']
        out.append({'l': a['r'], 'r': b['l'], 'type': 'eau' if eau else 'gouffre',
                    'limite': EAU + 28 if eau else max(a['t'], b['t']) + 60,
                    'gauche': [a['r'] - 24, a['t']], 'droite': [b['l'] + 24, b['t']]})
    return out


def filet():
    """Sous la plus basse corniche : aucune chute ne dure."""
    return max(t for t, b, m in colonnes().values()) + 160


# Plans du décor : (fx, fy, grain). Les plans du fond sont au grain des références.
PLANS = {
    'ciel': (0.02, 0.01, 2), 'loin': (0.05, 0.04, 2), 'chaine': (0.10, 0.08, 2), 'lac': (0.80, 0.20, 2),
    'coteau': (0.75, 0.50, 2), 'jeu': (1.0, 1.0, 1), 'avant': (1.0, 1.0, 1),
}


def donnees():
    return {'blocs': blocs(), 'vides': vides(), 'filet': filet(), 'eau': EAU, 'depart': list(DEPART), 'sortie': SORTIE,
            'decor': list(DECOR), 'camera': list(CAMERA), 'rail': RAIL,
            'plans': {k: {'fx': v[0], 'fy': v[1], 'grain': v[2]} for k, v in PLANS.items()}}


if __name__ == '__main__':
    d = donnees()
    (ICI / 'vallee.json').write_text(json.dumps(d, separators=(',', ':')))
    print(len(d['blocs']), 'blocs ;', [(v['type'], v['l'], v['r'], v['gauche'], v['droite']) for v in d['vides']])
