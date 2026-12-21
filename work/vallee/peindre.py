"""Vallée des Dormeurs · peinture des plans (V2), d'après les images de Raph.

Les plans du fond sont peints au grain des références : un pixel dessiné vaut 2 pixels de l'héroïne
(on travaille ici en « pixels de grille »). Couleurs relevées sur references/vallee/grille. Les mains,
les arbres et les pins sont recopiés au pixel près depuis vallee/elements (extraire.py). Le plan de jeu
est au grain fin pour les fûts, mais tout le terrain y est posé sur la grille de 2 px.

    python vallee/lieu.py && python vallee/peindre.py [plan…]        (depuis work/)
"""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import lieu  # noqa: E402
import fin  # noqa: E402

SORTIE = ICI / 'plans'
ELEM = ICI / 'elements'


def c(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)] + [255], np.uint8)


def rampe(*hs):
    return np.array([c(h) for h in hs])


# ---- Palette (relevée sur les références) -------------------------------------
CIEL = ['#8673cb', '#8a76c8', '#9678cd', '#a77dcd', '#bb82ce', '#cf88cf', '#c0c0f4']
ETOILE = c('#f1f4fe')
# Palette relevée sur la référence en blizzard (falaise de droite, brouillard, tours lointaines).
ROC_G = rampe('#2b3648', '#333f51', '#3a4456', '#404b5d', '#4a5467', '#515e72')
ROC_AV = rampe('#1f2836', '#262f3f', '#2b3648', '#333f51', '#3d4859')
NEIGE_G = {'h': c('#fafbfd'), 'b': c('#eef2f7'), 'm': c('#e2e6ed'), 'o': c('#c9d3df'), 'p': c('#b7c5d6')}
BRUME_G = rampe('#e5edf4', '#dde7ef', '#d5e0eb', '#c9d3df', '#c1cbdb')
LOINTAIN = rampe('#93a5ba', '#899db7', '#8094ae', '#768ba6')


SOLEIL, HALO, ARCHE_C, ARCHE_O, ARCHE_F = c('#fee49f'), c('#cd97ce'), c('#d1c0f1'), c('#afa0de'), c('#9790cd')
LOIN_R = rampe('#b9acdc', '#c3b3e8', '#d1c0f1')
LOIN_N = rampe('#dcd3f3', '#e6e8fd')
BRUME = rampe('#afa0de', '#c0c0f4', '#c3b3e8')
ROC = rampe('#8f83c4', '#a099df', '#afa0de', '#b6aeec', '#c6bdf0', '#d1c0f1')
NEIGE_M = rampe('#b9acdc', '#cdcef9', '#e6e8fd', '#fefefe')
GLACE_LAC = rampe('#a29cd5', '#afa0de', '#c3b3e8')
EAU = {'loin': c('#93adef'), 'ligne': c('#d7dffd'), 'corps': c('#7a8ee5'), 'sombre': c('#7083dc'),
       'reflet': c('#4f58ad'), 'clair': c('#8099db')}
NAVY = {'corps': c('#213478'), 'fonce': c('#1a2a63'), 'nuit': c('#162455'), 'arete': c('#2b3f88')}
NEIGE = {'blanc': c('#fefefe'), 'clair': c('#f1f4fe'), 'ombre': c('#cdbde5'), 'bleu': c('#c6c2f3')}
GLACE = {'clair': c('#53ceda'), 'corps': c('#3abfc1'), 'fonce': c('#22949c')}
HERBE = [c('#f1d394'), c('#fee49f'), c('#d9b36f')]
COTEAU = {'corps': c('#9682be'), 'ombre': c('#8675b1'), 'neige': c('#fefefe'), 'neige_o': c('#cdbde5')}
PLAQUE = {'dessus': c('#f1f4fe'), 'flanc': c('#c0c0f4'), 'dessous': c('#93adef')}
PIERRE = {'clair': c('#6d62a7'), 'corps': c('#574f94'), 'ombre': c('#473f82'), 'joint': c('#3a336d'),
          'creux': c('#2c275c')}

# L'horizon (lac, montagnes, ciel) descend de 18 pixels de grille par rapport à la V4 : l'eau reprend la
# place qu'elle a dans les images (l'horizon vers 60 à 70 % de la hauteur de l'écran).
DESCENTE = 18
# Le lac défile par rangées, comme un sol vu en perspective : à l'horizon il suit la chaîne (0,10), au bas
# de l'écran le plan de jeu (1,0) ; entre les deux, en racine de la profondeur (LAC_PROF rangées de grille).
LAC_FX = (0.10, 1.0)
LAC_PROF = 70
EXTRA = {}

BAYER = np.array([0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]).reshape(4, 4)


def bayer(x, y):
    """Trame 4 × 4 au pixel de l'héroïne. Coordonnées entières : pixels ; décimales : grille au demi-pixel."""
    x, y = np.asarray(x), np.asarray(y)
    if x.dtype.kind == 'f':
        x = np.floor(x * 2).astype(np.int64)
    if y.dtype.kind == 'f':
        y = np.floor(y * 2).astype(np.int64)
    return (BAYER[y & 3, x & 3] + 0.5) / 16


def choisir(n, v, x, y, bande=0.3):
    """Indice dans une rampe : aplats francs, passage tramé sur une bande étroite."""
    l = np.clip(v, 0, 0.9999) * n
    i = np.floor(l).astype(int)
    t = (l - i - (0.5 - bande / 2)) / bande
    return np.minimum(n - 1, i + ((i < n - 1) & (t > bayer(x, y))))


def ih(x, y, s):
    x = np.asarray(x, np.int64)
    y = np.asarray(y, np.int64)
    h = (x * 374761393 + y * 668265263 + s * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 4294967296.0


def bruit1(x, s=0):
    x = np.asarray(x, float)
    i = np.floor(x)
    f = x - i
    f = f * f * (3 - 2 * f)
    i = i.astype(np.int64)
    return ih(i, 0, s) + (ih(i + 1, 0, s) - ih(i, 0, s)) * f


def bruit2(x, y, s=0):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    ix, iy = ix.astype(np.int64), iy.astype(np.int64)
    a, b = ih(ix, iy, s), ih(ix + 1, iy, s)
    cc, d = ih(ix, iy + 1, s), ih(ix + 1, iy + 1, s)
    return a + (b - a) * fx + (cc - a) * fy + (a - b - cc + d) * fx * fy


def fbm1(x, o=4, s=0):
    v, amp, tot, f = 0.0, .5, 0.0, 1.0
    for k in range(o):
        v = v + bruit1(np.asarray(x) * f, s + k * 17) * amp
        tot += amp
        amp *= .5
        f *= 2.03
    return v / tot


def fbm2(x, y, o=4, s=0):
    v, amp, tot, f = 0.0, .5, 0.0, 1.0
    for k in range(o):
        v = v + bruit2(np.asarray(x) * f, np.asarray(y) * f, s + k * 31) * amp
        tot += amp
        amp *= .5
        f *= 2.03
    return v / tot


def agrandir(rgba, fois=1):
    """Une image dessinée au pixel des références, au grain de l'héroïne : Scale2x puis traits affinés."""
    for _ in range(fois):
        rgba = fin.affiner(fin.scale2x(rgba))
    return rgba


def lisse2(x, y, e, s):
    return bruit2(np.asarray(x) / e, np.asarray(y) / e, s)


class Plan:
    """Image d'un plan. Les coordonnées (u, v) sont en pixels de grille (ceux des références, 2 pixels de
    l'héroïne pour les plans du fond) ; l'image, elle, est peinte au grain de l'héroïne : un pixel de
    grille y compte `f` × `f` pixels, et les formes se calculent au demi-pixel de grille."""

    def __init__(self, nom, u0, v0, u1, v1, grain):
        self.nom, self.u0, self.v0, self.grain = nom, u0, v0, grain
        self.f = grain                      # finesse : l'image est toujours au pixel de l'héroïne
        self.w, self.h = u1 - u0, v1 - v0
        self.W, self.H = self.w * self.f, self.h * self.f
        self.a = np.zeros((self.H, self.W, 4), np.uint8)

    def grille(self):
        vv, uu = np.mgrid[0:self.H, 0:self.W]
        if self.f == 1:
            return uu + self.u0, vv + self.v0
        return self.u0 + uu / self.f, self.v0 + vv / self.f

    def ix(self, u):
        return int(round((u - self.u0) * self.f))

    def iy(self, v):
        return int(round((v - self.v0) * self.f))

    def masque(self, pts):
        im = Image.new('1', (self.W, self.H), 0)
        ImageDraw.Draw(im).polygon([((u - self.u0) * self.f, (v - self.v0) * self.f) for u, v in pts], fill=1)
        return np.array(im, bool)

    def rect(self, u0, v0, u1, v1, col):
        a, b = max(0, self.ix(u0)), min(self.W, self.ix(u1))
        d, e = max(0, self.iy(v0)), min(self.H, self.iy(v1))
        if a < b and d < e:
            self.a[d:e, a:b] = col

    def point(self, u, v, col):
        """Un pixel de l'héroïne (le plus petit trait possible), au coin haut gauche de (u, v)."""
        x, y = self.ix(u), self.iy(v)
        if 0 <= x < self.W and 0 <= y < self.H:
            self.a[y, x] = col

    def lire(self, m, u, v):
        """Valeur d'un masque du plan au point (u, v) de la grille (False hors du plan)."""
        x, y = self.ix(u), self.iy(v)
        return bool(0 <= x < self.W and 0 <= y < self.H and m[y, x])

    def coller(self, rgba, u, v, k=1):
        """Colle une image RGBA dessinée à k pixels de grille par pixel (k = 1 : un sprite des références)."""
        fois = {1: 0, 2: 1, 4: 2}[k * self.f]
        rgba = agrandir(rgba, fois)
        h, w = rgba.shape[:2]
        x0, y0 = self.ix(u), self.iy(v)
        a, b = max(0, x0), min(self.W, x0 + w)
        d, e = max(0, y0), min(self.H, y0 + h)
        if a >= b or d >= e:
            return
        src = rgba[d - y0:e - y0, a - x0:b - x0]
        op = src[..., 3] > 0
        self.a[d:e, a:b][op] = src[op]

    def enregistrer(self, fx, fy, **meta):
        SORTIE.mkdir(exist_ok=True)
        Image.fromarray(self.a, 'RGBA').save(SORTIE / f'{self.nom}.png', optimize=True)
        g = self.grain
        info = {'fx': fx, 'fy': fy, 'grain': 1, 'u': self.u0 * g, 'v': self.v0 * g, 'w': self.w * g, 'h': self.h * g}
        info.update(meta)
        return info


def sprite(nom):
    return np.array(Image.open(ELEM / f'{nom}.png').convert('RGBA'))


def etendue(fx, fy, g, marge=16):
    """Zone visible du plan pour toute la course de la caméra et du rail, en pixels de grille."""
    cmin, cmax = lieu.CAMERA
    rails = [r for _, r in lieu.RAIL]
    bmin, bmax = min(rails), max(rails)
    u0 = math.floor((cmin * fx - 480 - marge) / g)
    u1 = math.ceil((cmax * fx + 480 + marge) / g)
    v0 = math.floor((bmin * fy - 378 - marge) / g)
    v1 = math.ceil((162 + bmax * fy + marge) / g)
    return u0, v0, u1, v1


def bords(m):
    haut = m & ~np.roll(m, 1, 0)
    bas = m & ~np.roll(m, -1, 0)
    g = m & ~np.roll(m, 1, 1)
    d = m & ~np.roll(m, -1, 1)
    haut[0] = bas[-1] = False
    g[:, 0] = d[:, -1] = False
    return haut, bas, g, d


def profondeur(m, n):
    """Nombre de pixels sous le bord supérieur (0 sur le bord), borné à n."""
    out = np.full(m.shape, n, int)
    cur = m & ~np.roll(m, 1, 0)
    cur[0] = m[0]
    for k in range(n):
        out[cur] = np.minimum(out[cur], k)
        cur = np.roll(cur, 1, 0) & m
        cur[0] = False
    return out


# ---- Ciel ---------------------------------------------------------------------
def ciel():
    fx, fy, g = 0.02, 0.01, 2
    u0, v0, u1, v1 = etendue(fx, fy, g)
    p = Plan('ciel', u0, v0, u1, v1, g)
    uu, vv = p.grille()
    # Bandes : violet en haut, puis rose au-dessus des montagnes, comme dans l'Arche et le Lagon.
    limites = [v + DESCENTE for v in (-74, -67, -60, -53, -47, -41)]   # le rose juste au-dessus des cimes
    bande = np.zeros(vv.shape, int)
    for i, lim in enumerate(limites):
        vague = np.round(np.sin(uu / 23 + i * 1.7) * .6 + np.sin(uu / 9 + i) * .4).astype(int)
        bande += (vv >= lim + vague).astype(int)
    for i, h in enumerate(CIEL):
        p.a[bande == i] = c(h)
    # Étoiles : rares, un pixel, quelques-unes en croix.
    rng = random.Random(3)
    for _ in range(int(p.w * 0.25)):
        x, y = rng.randrange(u0, u1), rng.randrange(v0, -72)
        p.point(x, y, ETOILE)
        if rng.random() < .08:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p.point(x + dx, y + dy, c('#b6aeec'))
    # Oiseaux crème (Arche) : trois, très haut, qui partiront vers l'est quand on avance.
    oiseaux = [{'plan': 'ciel', 'u': 80, 'v': -230, 'depart': 200, 'vite': 34},
               {'plan': 'ciel', 'u': 118, 'v': -214, 'depart': 200, 'retard': .3, 'vite': 34},
               {'plan': 'ciel', 'u': 150, 'v': -224, 'depart': 200, 'retard': .6, 'vite': 36},
               # L'oiseau du Lagon, posé sur le pouce de la main (plan du lac), et son oisillon.
               {'plan': 'mainlac', 'u': 0, 'v': 0, 'depart': 1000, 'vite': 80, 'main': True},
               {'plan': 'mainlac', 'u': 0, 'v': 0, 'depart': 1000, 'retard': .5, 'vite': 92, 'oisillon': True, 'main': True}]
    return p.enregistrer(fx, fy, haut='#%02x%02x%02x' % tuple(c(CIEL[0])[:3]), oiseaux=oiseaux)


def ciel_matin():
    fx, fy, g = 0.02, 0.01, 2
    u0, v0, u1, v1 = etendue(fx, fy, g)
    p = Plan('matin', u0, v0, u1, v1, g)
    uu, vv = p.grille()
    roses = ['#f8a2be', '#f6a7c3', '#f2adc9', '#e9b4d3', '#dcbbe0', '#cdbde5']
    bande = np.zeros(vv.shape, int)
    for i, lim in enumerate([v + DESCENTE for v in (-60, -53, -47, -42, -38)]):
        vague = np.round(np.sin(uu / 23 + i * 1.7) * .6 + np.sin(uu / 9 + i) * .4).astype(int)
        bande += (vv >= lim + vague).astype(int)
    for i, h in enumerate(roses):
        p.a[bande == i] = c(h)
    # Le petit soleil du Pont, haut à gauche du cadre.
    d = (uu - (-120)) ** 2 + (vv - (-150)) ** 2
    p.a[d <= 7 * 7] = SOLEIL
    return p.enregistrer(fx, fy, haut='#f8a2be', fondu=[1150, 1650])


def ciel_blizzard():
    """Le ciel du col : un blanc bleuté de brouillard, plus clair vers le bas (la neige soulevée)."""
    fx, fy, g = 0.02, 0.01, 2
    u0, v0, u1, v1 = etendue(fx, fy, g)
    p = Plan('blizzard', u0, v0, u1, v1, g)
    uu, vv = p.grille()
    t = np.clip((vv - (-150)) / 130, 0, .999)
    p.a[...] = BRUME_G[choisir(len(BRUME_G), 1 - t, uu, vv, .5)]
    return p.enregistrer(fx, fy, haut='#c9d3df', fondu=[2120, 2520])


def estomper(rgba, k, vers='#d5e0eb'):
    """Perspective atmosphérique : mêle l'image à la couleur du brouillard (k = 0 : rien, 1 : tout)."""
    out = rgba.copy()
    cible = c(vers)[:3].astype(float)
    out[..., :3] = np.round(out[..., :3] * (1 - k) + cible * k).astype(np.uint8)
    return out


def tete_couchee(p, u, v, r, graine):
    """Une tête de géant couchée sur la joue, à demi enfouie : front, arcade, nez, paupière close."""
    uu, vv = p.grille()
    x, y = (uu - u) / r, (vv - v) / r
    crane = (x / 1.15) ** 2 + (y / .8) ** 2 < 1
    nez = ((x - .95) / .22) ** 2 + ((y - .18) / .16) ** 2 < 1
    m = (crane | nez) & (y < .35 + .08 * np.sin(uu / 3.0))     # la neige l'enterre jusqu'à la joue
    lum = .55 + .3 * (lisse2(uu, vv, 4, graine) - .5) - .25 * y + .15 * x
    col = LOINTAIN[choisir(len(LOINTAIN), np.clip(1 - lum, 0, .999), uu, vv, .3)]
    paupiere = m & (np.abs(y - (-.08 + .05 * (x - .45) ** 2)) < .035) & (x > .25) & (x < .75)
    arcade = m & (np.abs(y - (-.22)) < .03) & (x > .2) & (x < .8)
    col = np.where((paupiere | arcade)[..., None], c('#6c7f9a'), col)
    dessus = m & ~np.roll(m, 1, 0)
    col = np.where(dessus[..., None], c('#dbe3ec'), col)
    p.a[m] = col[m]


def brume():
    """Le lointain du col : bancs de brouillard, géants de pierre endormis, un poing posé dans la neige."""
    fx, fy, g = 0.30, 0.10, 2
    u0, v0, u1, v1 = etendue(fx, fy, g)
    p = Plan('brume', u0, v0, u1, v1, g)
    uu, vv = p.grille()
    # Une main géante qui sort du brouillard, très loin (ramenée à la grille du plan, puis estompée),
    # une tête de géant couchée, et un poing de pierre posé dans la neige.
    import mains
    main = estomper(mains.main_tendue('pierre', 13), .5)
    p.coller(main, 470, -40 - main.shape[0] // 2 - 30)
    tete_couchee(p, 360, -12, 34, 3)
    poing = estomper(mains.poing('pierre', 9), .35)
    p.coller(poing[::2, ::2], 590, -8 - poing.shape[0] // 4)
    # Bancs de brouillard au ras du sol, en bandes ondulées.
    for k, (dy, col) in enumerate([(-30, BRUME_G[3]), (-18, BRUME_G[2]), (-6, BRUME_G[1]), (6, BRUME_G[0])]):
        b = vv >= dy + 3 * np.sin(uu / 19 + k) + 2 * np.sin(uu / 7 + k * 2)
        voile = b & ((vv > dy + 4) | (bayer(uu, vv) < .5))
        p.a[voile & (p.a[..., 3] == 0) | voile & (k >= 2)] = col
    return p.enregistrer(fx, fy, bas='#e5edf4', zone=[1900, lieu.FIN_MONDE + 600])


def aiguilles():
    """Plan moyen du col : aiguilles de roche à demi dans le brouillard."""
    fx, fy, g = 0.55, 0.25, 2
    u0, v0, u1, v1 = etendue(fx, fy, g)
    p = Plan('aiguilles', u0, v0, u1, v1, g)
    uu, vv = p.grille()
    rng = random.Random(41)
    u = 560
    while u < u1:
        larg, h = rng.randint(14, 34), rng.randint(40, 110)
        x = (uu - u) / larg
        top = -h * (1 - np.abs(x) ** 1.6) + 6 * (lisse2(uu, uu * 0, 4, u) - .5)
        m = (np.abs(x) < 1) & (vv > top) & (vv < 40)
        lum = .55 - .35 * x + .3 * (lisse2(uu, vv, 5, u) - .5)
        col = rampe('#5c6d86', '#66789a', '#768ba6', '#8094ae')[choisir(4, np.clip(lum, 0, .999), uu, vv, .3)]
        neige = m & (vv < top + 2 + 2 * lisse2(uu, vv, 3, u + 1)) & (np.abs(x) < .8)
        col = np.where(neige[..., None], c('#dbe3ec'), col)
        brume = np.clip((vv - (-10)) / 40, 0, 1)
        pas = np.floor(brume * 3 + bayer(uu, vv) - .5) / 3
        col = np.where((pas > .66)[..., None], BRUME_G[2], np.where((pas > .33)[..., None], BRUME_G[4], col))
        p.a[m] = col[m]
        u += rng.randint(50, 120)
    return p.enregistrer(fx, fy, zone=[1900, lieu.FIN_MONDE + 600])


# ---- Lointains : montagnes pâles, brume, l'arche et le soleil levant -----------
def loin():
    fx, fy, g = 0.05, 0.04, 2
    u0, v0, u1, v1 = etendue(fx, fy, g)
    p = Plan('loin', u0, v0, u1, v1, g)
    uu, vv = p.grille()
    hz = -40 + DESCENTE                        # horizon dans ce plan : l'arche repose sur le lac
    xs = uu[0]
    crete = hz - 10 - 18 * fbm1(xs * 0.018, 4, 5) - 14 * np.maximum(0, np.sin(xs / 61.0 + 1.2)) ** 2
    crete = np.round(crete * p.f) / p.f
    m = (vv >= crete[None, :]) & (vv < hz + 30)
    p.a[m] = LOIN_R[1]
    # Versant à l'ombre : à gauche des sommets, par larges pans (pente lissée sur 9 colonnes).
    pente = np.convolve(np.diff(crete, prepend=crete[0]) * p.f, np.ones(9 * p.f) / (9 * p.f), 'same')
    p.a[m & (pente < -.25)[None, :]] = LOIN_R[0]
    neige = m & (vv < crete[None, :] + 2) & (crete[None, :] < hz - 27)
    p.a[neige] = LOIN_N[1]
    # Brume en bandes au ras de l'horizon.
    for k, (dy, col) in enumerate([(-6, BRUME[2]), (-3, BRUME[1]), (0, BRUME[0])]):
        b = (vv >= hz + dy + np.round(np.sin(uu / 17 + k) * .7).astype(int)) & (vv < hz + 30)
        p.a[b] = col
    # L'arche lointaine et, dans son ouverture, le soleil qui se lève.
    au, r_out, r_in = 60, 17, 11
    d = np.sqrt((uu - au) ** 2 + ((vv - hz) * 1.05) ** 2)
    sous = vv <= hz
    p.a[sous & (d < r_in)] = HALO
    p.a[sous & (d < 6)] = SOLEIL
    anneau = sous & (d >= r_in) & (d < r_out)
    p.a[anneau] = ARCHE_O
    p.a[anneau & (vv < hz - 9)] = ARCHE_C
    p.a[anneau & (d < r_in + 2) & (uu < au)] = ARCHE_F
    p.a[sous & (d >= r_in) & (d < r_in + 1)] = ARCHE_F
    return p.enregistrer(fx, fy, soleil=[au * g, hz * g, 12], horizon=hz * g)


# ---- La chaîne : grands sommets travaillés -------------------------------------
def sommet(p, pk, hz):
    """Un sommet peint par la forme : arête serpentine, flanc droit éclairé, neige dans les couloirs."""
    x0, x1 = pk['x'] - pk['rl'], pk['x'] + pk['rr']
    f = p.f
    xs = np.arange(x0 * f, (x1 + 1) * f) / f
    dx = xs - pk['x']
    R = np.where(dx < 0, pk['rl'], pk['rr'])
    t = np.abs(dx) / R
    forme = .55 * np.clip(1 - t, 0, 1) ** 1.8 + .45 * np.clip(1 - t, 0, 1)
    dent = (fbm1(xs * .09, 4, pk['g']) - .5) * pk['h'] * .16 + (bruit1(xs * .7, pk['g'] + 5) - .5) * 1.6
    haut = pk['h'] * forme + dent * (0.35 + 0.65 * np.clip(1 - t, 0, 1))
    top = np.round((hz - haut) * f) / f
    vmin = int(np.floor(top.min()))
    yy, xx = np.mgrid[vmin * f:(hz + 40) * f, x0 * f:(x1 + 1) * f] / f
    m = (yy >= top[None, :]) & (haut[None, :] > 0)
    sY = hz - pk['h']
    prof = np.clip((yy - sY) / pk['h'], 0, 1.4)
    xr = pk['x'] + (fbm1(yy * .06, 3, pk['g'] + 9) - .5) * pk['h'] * .55 * np.minimum(1, prof * 1.6)
    lit = xx > xr
    k = np.where(lit, -.8, .8)
    stries = fbm2((xx + (yy - sY) * k) * .11, yy * .018, 3, pk['g'] + 1)
    v = np.where(lit, .7, .22) + (stries - .5) * .5
    v = v + np.where(lit & (xx - xr < 1.5), .18, 0) - np.where(~lit & (xr - xx < 1), .12, 0)
    v = v + np.where(yy - top[None, :] < 1, np.where(lit, .2, .1), 0)
    ligne = sY + pk['h'] * (pk.get('neige', .34) + .12 * fbm1(xx * .04, 2, pk['g'] + 3))
    doigts = np.maximum(0, stries - .55) * pk['h'] * 1.2
    neige = (yy < ligne + doigts) & ~((stries < .33) & (yy - top[None, :] > 2))
    xi, yi = xx + 4096, yy + 4096
    col = ROC[choisir(len(ROC), v, xi, yi)]
    coln = NEIGE_M[choisir(len(NEIGE_M), v + .12, xi, yi)]
    col = np.where(neige[..., None], coln, col)
    # Pied dans la brume : paliers tramés vers le ton de la brume.
    hb = np.clip((yy - (hz - pk['h'] * .35)) / (pk['h'] * .35 + 1), 0, 1)
    pas = np.floor(hb * 3 + bayer(xi, yi) - .5) / 3
    brume = np.clip(pas, 0, 1)[..., None]
    col = np.where(brume > .66, BRUME[1], np.where(brume > .33, np.where(lit[..., None], col, BRUME[0]), col))
    y0, x0p = (vmin - p.v0) * f, (x0 - p.u0) * f
    ya, yb = max(0, y0), min(p.H, y0 + m.shape[0])
    xa, xb = max(0, x0p), min(p.W, x0p + m.shape[1])
    if ya >= yb or xa >= xb:
        return
    sub = p.a[ya:yb, xa:xb]
    mm = m[ya - y0:yb - y0, xa - x0p:xb - x0p]
    sub[mm] = col[ya - y0:yb - y0, xa - x0p:xb - x0p][mm]


def chaine():
    fx, fy, g = 0.10, 0.08, 2
    u0, v0, u1, v1 = etendue(fx, fy, g)
    p = Plan('chaine', u0, v0, u1, v1, g)
    hz = -40 + DESCENTE
    rng = random.Random(23)
    pics = []
    u = u0 + 10
    i = 0
    # Une chaîne qui respire : grands sommets et épaulements, jamais deux pareils.
    while u < u1 + 40:
        grand = i % 3 != 1
        h = rng.randint(36, 52) if grand else rng.randint(24, 32)
        rl, rr = int(h * rng.uniform(1.4, 1.9)), int(h * rng.uniform(1.3, 1.8))
        if u - rl < 86 and u + rr > 44:
            if u < 65:
                rr = max(4, 44 - u)
            else:
                u = 86 + rl
        pics.append(dict(x=u, h=h, rl=rl, rr=rr, g=40 + i, neige=rng.uniform(.28, .42)))
        u += int(h * rng.uniform(1.4, 2.1))
        i += 1
    for pk in sorted(pics, key=lambda q: q['h']):
        sommet(p, pk, hz)
    return p.enregistrer(fx, fy, cretes=[[pics[k]['x'] * g + 4, (hz - pics[k]['h']) * g, 3 + k] for k in (2, 5, 9)
                                         if k < len(pics)])


# ---- Lac : glace et sentier (Arche), eau libre et main ouverte (Lagon) -----------
def lac():
    fx, fy, g = 0.80, 0.20, 2       # assez proche pour que la main du Lagon soit sortie du cadre au Pont
    u0, v0, u1, v1 = etendue(fx, fy, g)
    p = Plan('lac', u0, v0, u1, v1, g)
    uu, vv = p.grille()
    hz = -56 + DESCENTE
    rng = random.Random(31)
    eau = vv >= hz
    prof = vv - hz
    # Glace : le lac gelé de l'Arche s'ouvre en s'éloignant de la falaise du départ ; son bord fuit
    # vers l'horizon en perspective (les rangées proches s'ouvrent d'abord), par paliers nets.
    t = np.clip(prof[:, :1] / 58.0, 0, 1)
    bord = 262 - 96 * t ** .8 + (fbm1(vv[:, :1] * .3, 3, 4) - .5) * 9
    glace = eau & (prof >= 1) & (uu < bord.astype(int))
    # Banquise lointaine : la longue bande pâle posée sur l'horizon du Lagon, coupée par endroits.
    epais = 3 + (bruit1(uu * .045, 12) > .55)
    bande = eau & (prof >= 1) & (prof <= epais) & (fbm1(uu * .02, 3, 13) > .3)
    libre = eau & ~glace & ~bande
    p.a[libre] = EAU['corps']
    p.a[libre & (prof <= 1)] = EAU['loin']
    p.a[bande] = c('#d7dffd')
    p.a[bande & (prof == 1)] = c('#e6e8fd')
    p.a[bande & (prof == epais)] = c('#cdcef9')
    sous = libre & np.roll(bande, 1, 0)
    p.a[sous] = EAU['loin']
    # Lac gelé et sentier enneigé qui serpente vers l'horizon.
    p.a[glace] = GLACE_LAC[0]
    p.a[glace & (prof < 4)] = GLACE_LAC[2]
    tt = prof / 70.0
    axe = 112 + 36 * np.sin(tt * 7.5) * np.clip(tt * 1.6, .1, 1) - 30 * tt
    larg = 1 + 3.2 * np.clip(tt, 0, 1)
    sentier = glace & (np.abs(uu - axe) < larg) & (prof > 2)
    p.a[sentier] = GLACE_LAC[2]
    p.a[sentier & (np.abs(uu - axe) < larg - 1.2) & (prof > 20)] = c('#d1c0f1')
    for _ in range(14):
        a, b = rng.randrange(u0, 200), rng.randrange(hz + 8, hz + 90)
        for j in range(rng.randint(5, 12)):
            u_, v_ = a + j, b + (j // 3) * rng.choice((-1, 0, 1))
            if p.lire(glace, u_, v_):
                p.rect(u_, v_, u_ + 1, v_ + .5, GLACE_LAC[1])
    # Glace mince près du bord : elle prend le bleu de l'eau qu'on devine dessous (passage tramé).
    reste = bord.astype(int) - uu
    mince = glace & (reste <= 10) & ~sentier
    melange = mince & ((reste <= 4) | (bayer(uu, vv) > (reste - 4) / 6.0))
    p.a[melange] = c('#8f98df')
    p.a[mince & (reste <= 2)] = c('#8792dd')
    # Bord de la glace : un liseré clair, puis l'ombre de l'épaisseur sur l'eau.
    fin = glace & ~np.roll(glace, -1, 1)
    p.a[fin | (glace & ~np.roll(glace, -2, 1))] = c('#d7dffd')
    p.a[libre & np.roll(fin, 1, 1)] = c('#5969c5')
    p.a[libre & np.roll(fin, 1, 1) & np.roll(np.roll(fin, 1, 1), 1, 0)] = c('#5969c5')
    # Rides : petits traits clairs, plus serrés vers l'horizon (la perspective les tasse).
    for _ in range(260):
        d = int(2 + rng.random() ** 2.2 * 118)
        v_ = hz + d
        u_ = rng.randrange(160, u1)
        n = 2 + int(d * .07 * rng.uniform(.4, 1.6))
        col = c('#d7dffd') if d < 14 and rng.random() < .4 else EAU['loin']
        # Un trait d'un pixel de haut, au grain de l'héroïne.
        for k in range(2 * n):
            x, y = p.ix(u_) + k, p.iy(v_)
            if 0 <= x < p.W and 0 <= y < p.H and libre[y, x] and not sous[y, x]:
                p.a[y, x] = col
    # Plaques dérivantes : dessus blanc, flanc lavande, liseré bleu ciel (comme dans le Lagon).
    def plaque(u, v, w):
        hh = max(2, round(w / 5.5))
        for y in range(hh):
            k = (y + .5) / hh
            demi = w / 2 * math.sqrt(max(0.0, 1 - (1 - k) ** 2 * .55)) * (1 - .25 * k)
            a = int(round(u - demi + rng.choice((0, 0, 1)))) 
            b = int(round(u + demi - rng.choice((0, 0, 1))))
            col = c('#f1f4fe') if k < .5 else c('#cdcef9')
            p.rect(a, v + y, b, v + y + 1, col)
        p.rect(int(u - w * .3), v + hh, int(u + w * .3), v + hh + 1, c('#93c7f6'))
    for _ in range(70):
        d = int(4 + rng.random() ** 1.4 * 112)
        v_ = hz + d
        u_ = rng.randrange(150, u1)
        if not p.lire(libre, u_, v_):
            continue
        w = 3 + d * .16 * rng.uniform(.5, 1.5)
        plaque(u_, v_, w)
    # La main ouverte du Lagon, recopiée au pixel près, et son reflet sombre et brisé : un plan à elle,
    # rigide, qui glisse à la vitesse de l'eau où elle baigne (défilement par rangées du lac).
    ligne = {'haut': hz * g, 'fx0': LAC_FX[0], 'fx1': LAC_FX[1], 'prof': LAC_PROF * g}
    main = sprite('main-lagon')
    mh, mw = main.shape[:2]
    fxm = round(LAC_FX[0] + (LAC_FX[1] - LAC_FX[0]) * math.sqrt(min(1, (DESCENTE - hz) / LAC_PROF)), 4)
    lac_p = p
    um0, vm0, um1, vm1 = etendue(fxm, fy, g)
    p = Plan('mainlac', um0, vm0, um1, vm1, g)
    # Centre de la main au même endroit de l'écran qu'avant, quand la caméra est au milieu du Lagon.
    centre = (480 - 360 + 850 * fxm) / g
    mu, mv = int(round(centre - mw / 2)), DESCENTE - mh + 1
    plein = main[..., 3] > 0
    cyan = plein & (main[..., 1] > 150) & (main[..., 0] < 130)
    for k in range(1, 24, 2):
        src = mh - 1 - int(k * 2.2)
        if src < 0:
            break
        cols = np.nonzero(plein[src])[0]
        if not len(cols):
            continue
        ondule = int(round(math.sin(k * 1.7) * 1.4))
        sombre = c('#4f58ad') if k < 15 else c('#5969c5')
        trou = .12 + k * .03
        x = cols.min()
        while x <= cols.max():
            n = rng.randint(3, 10)
            if rng.random() > trou:
                for j in range(x, min(x + n, cols.max() + 1)):
                    if plein[src, j]:
                        p.rect(mu + j + ondule, mv + mh - 1 + k, mu + j + ondule + 1, mv + mh - .5 + k,
                               c('#4298cd') if cyan[src, j] else sombre)
            x += n + rng.randint(1, 2 + k // 6)
    # L'oiseau du pouce sera dessiné par le jeu (posé puis en vol) : on le retire du sprite.
    jaune = (main[..., 0] > 200) & (main[..., 1] > 150) & (main[..., 2] < 175) & (main[..., 3] > 0)
    pos = np.argwhere(jaune)
    if len(pos):
        by, bx = pos.max(0)[0], int(pos[:, 1].mean())
        oiseau = [int(mu + bx) * g, int(mv + by) * g]
        main = main.copy()
        # L'oiseau et le ciel découpé avec lui : tout ce qui est au-dessus de la neige du pouce.
        y1 = pos[:, 0].max()
        x0, x1 = pos[:, 1].min() - 4, pos[:, 1].max() + 4
        main[:y1 + 1, max(0, x0):x1 + 1] = 0
    else:
        oiseau = [mu * g, mv * g]
    p.coller(main, mu, mv)
    EXTRA['mainlac'] = p.enregistrer(fxm, fy, oiseau=oiseau)
    p = lac_p
    reflets = [[0, u1 * g, (3 + k * 5 + rng.randint(0, 2)) * g, (3 + k) * g, rng.randint(-4, 4) * g,
                round(rng.random(), 3)] for k in range(10)]
    return p.enregistrer(fx, fy, eau=hz * g, reflets=reflets, ligne=ligne,
                         bas='#%02x%02x%02x' % tuple(EAU['corps'][:3]))


# ---- Coteau : le versant enneigé aux pins morts, derrière le départ ---------------
def coteau():
    fx, fy, g = 0.75, 0.50, 2
    u0, v0, u1, v1 = etendue(fx, fy, g)
    p = Plan('coteau', u0, v0, u1, v1, g)
    uu, vv = p.grille()
    # Vide depuis que la paroi de l'Arche (recopiée) ferme le monde à gauche : le plan reste pour
    # garder l'ordre des calques.
    return p.enregistrer(fx, fy)
    m = np.zeros((p.h, p.w), bool)
    for k in range(6):
        y0 = -14 - k * 12
        bord = 76 - k * 15 - int(bruit1(k * 2.3, 4) * 6)
        m |= (vv >= y0) & (uu < bord) & (vv < 120)
    p.a[m] = COTEAU['corps']
    hh, _, _, d = bords(m)
    pr = profondeur(m, 6)
    p.a[m & (pr < 3)] = COTEAU['neige']
    p.a[m & (pr == 3)] = COTEAU['neige_o']
    p.a[m & d & (pr >= 3)] = COTEAU['ombre']
    for nom, u in [('pin-1', -30), ('pin-2', 34), ('pin-3', -2)]:
        s_ = sprite(nom)
        ys = np.nonzero(s_[..., 3].any(1))[0]
        col = m[:, u + s_.shape[1] // 2 - p.u0]
        sol = int(np.argmax(col)) + p.v0
        p.coller(s_, u, sol - ys.max())
    return p.enregistrer(fx, fy)


# ---- Plan de jeu ---------------------------------------------------------------
def terrain(p, blocs, rng):
    """Falaises bleu nuit, chapeau de neige épais, corniches, stalactites, herbes dorées."""
    uu, vv = p.grille()
    solide = np.zeros((p.h, p.w), bool)
    mat = np.zeros((p.h, p.w), np.uint8)
    codes = {'falaise': 1, 'paroi': 2, 'glace': 3}
    for b in blocs:
        if b['m'] not in codes:
            continue
        a, bb = max(b['l'], p.u0), min(b['r'], p.u0 + p.w)
        d, e = max(b['t'], p.v0), min(b['b'], p.v0 + p.h)
        if a < bb and d < e:
            solide[d - p.v0:e - p.v0, a - p.u0:bb - p.u0] = True
            mat[d - p.v0:e - p.v0, a - p.u0:bb - p.u0] = codes[b['m']]
    pr = profondeur(solide, 40)
    _, bas, gauche, droite = bords(solide)
    roc = solide & (mat == 1)
    p.a[roc] = NAVY['corps']
    for k in range(0, 600, 46):
        ligne = roc & (pr > 24) & (((vv - k) % 300) == 0) & (bruit1(uu * .04, k) > .45)
        p.a[ligne] = NAVY['fonce']
    p.a[roc & (pr >= 8) & (pr < 10)] = NAVY['arete']
    p.a[roc & gauche & (pr > 9)] = NAVY['fonce']
    p.a[roc & bas] = NAVY['nuit']
    par = solide & (mat == 2)
    p.a[par] = COTEAU['corps']
    # Replats : chaque gradin recule vers la gauche ; neige posée sur le replat, ombre dessous.
    for k in range(9):
        y0 = -420 + k * 40
        retrait = -40 - k * 26 - int(bruit1(k * 3.1, 5) * 14) // 2 * 2
        replat = par & (vv >= y0) & (vv < y0 + 6) & (uu < retrait)
        p.a[replat] = COTEAU['neige']
        p.a[par & (vv >= y0 + 6) & (vv < y0 + 8) & (uu < retrait)] = COTEAU['neige_o']
        p.a[par & (vv >= y0 + 8) & (vv < y0 + 40) & (uu >= retrait - 4) & (uu < retrait)] = COTEAU['ombre']
    gl = solide & (mat == 3)
    # Plaque mince : 4 px de neige, la tranche de glace, puis l'eau ; bouts arrondis d'un cran.
    p.a[gl] = PLAQUE['flanc']
    p.a[gl & (pr < 4)] = PLAQUE['dessus']
    p.a[gl & (pr >= 4) & (pr < 6)] = NEIGE['ombre']
    p.a[gl & (vv >= lieu.EAU)] = EAU['ligne']
    p.a[gl & (vv >= lieu.EAU + 2)] = EAU['sombre']
    p.a[gl & (vv >= lieu.EAU + 6)] = EAU['corps']
    epais = 8 + 2 * (bruit1(uu * .09, 7) > .62).astype(int) + 2 * (bruit1(uu * .05, 8) > .78).astype(int)
    neige = solide & (mat != 3) & (pr < epais)
    p.a[neige] = NEIGE['blanc']
    p.a[neige & (pr >= epais - 2)] = NEIGE['ombre']
    lips = [b for b in blocs if b['m'] == 'falaise' and b['b'] - b['t'] <= 14]
    for b in lips:
        p.rect(b['l'], b['t'], b['r'], b['b'] - 2, NEIGE['blanc'])
        p.rect(b['l'], b['b'] - 2, b['r'], b['b'], NEIGE['ombre'])
    for b in lips:
        if rng.random() < .8:
            n = rng.choice((8, 12, 16, 22))
            x = b['l'] + (b['r'] - b['l']) // 4 * 2
            p.rect(x, b['b'], x + 2, b['b'] + n, GLACE['corps'])
            p.rect(x, b['b'] + n - 4, x + 2, b['b'] + n, GLACE['fonce'])
            p.rect(x, b['b'], x + 2, b['b'] + 4, GLACE['clair'])
    # Stalactites le long des arêtes, seulement au bord d'un vide.
    for b in blocs:
        if b['m'] != 'falaise' or b['b'] < 600:
            continue
        for x in range(b['l'] + 10 - b['l'] % 2, b['r'] - 10, 2):
            if bruit1(x * .3, 11) > .86 and any(v['l'] - 40 < x < v['r'] + 40 for v in lieu.vides()):
                y = b['t'] + 10 + rng.randint(0, 1) * 2
                n = rng.choice((6, 8, 10))
                p.rect(x, y, x + 2, y + n, GLACE['corps'])
                p.rect(x, y + n - 2, x + 2, y + n, GLACE['fonce'])
    # Herbes dorées sur la neige, en petites touffes, loin des bords.
    for b in blocs:
        if b['m'] != 'falaise' or b['r'] - b['l'] < 40 or b['b'] < 600:
            continue
        for x in range(b['l'] + 20 - b['l'] % 2, b['r'] - 20, 2):
            if bruit1(x * .21, 13) > .9:
                for j, hgt in enumerate((4, 6, 4, 8, 4)):
                    if rng.random() < .8:
                        p.rect(x + j * 2 - 4, b['t'] - hgt, x + j * 2 - 2, b['t'], HERBE[(j + x // 2) % 3])
    return solide


def fut(p, b, rng):
    """Fût brisé (comme en V1, apprécié) : cylindre en trois valeurs, cassure sous la neige."""
    x0, x1, t = b['l'], b['r'], b['t']
    w = x1 - x0
    for x in range(x0, x1):
        k = x - x0
        col = PIERRE['corps']
        if k < w * .22:
            col = PIERRE['ombre']
        if k < 2:
            col = PIERRE['creux']
        if w * .62 <= k < w * .8:
            col = PIERRE['clair']
        if k >= w - 3:
            col = PIERRE['ombre']
        if k in (int(w * .36), int(w * .5)):
            col = PIERRE['ombre']
        p.rect(x, t, x + 1, lieu.EAU, col)
    v = t + 26 + rng.randint(0, 12)
    while v < lieu.EAU - 4:
        p.rect(x0 + 2, v, x1, v + 1, PIERRE['joint'])
        v += rng.randint(30, 46)
    for k in range(w):
        p.point(x0 + k, t + 8 + (k // 5) % 3, PIERRE['joint'])
    for k in range(w):
        ep = 6 + ((k // 7) % 3 == 1)
        p.rect(x0 + k, t, x0 + k + 1, t + ep, NEIGE['blanc'])
        p.point(x0 + k, t + ep, NEIGE['ombre'])


# ---- Corniches jouables : plates, dans la matière des falaises recopiées -----------
def texture_corniche():
    """La falaise la plus plate du Pont, chaque colonne recalée pour que la neige soit d'un seul niveau
    (8 rangées de marge au-dessus pour les herbes). Bords : sa face gauche, et la même en miroir."""
    src = sprite('sol-pont-droite')
    sol = lieu.masque_sol(src)
    h, w, _ = src.shape
    out = np.zeros((h + 8, w, 4), np.uint8)
    for i in range(w):
        t = int(np.nonzero(sol[:, i])[0].min())
        out[8:8 + h - t, i] = src[t:, i]
        out[:8, i][8 - min(8, t):] = src[max(0, t - 8):t, i]
        out[8 + h - t:, i] = src[-1, i]
    return out


def corniche_roc(largeur, rng):
    """Une corniche de `largeur` pixels de grille : bord gauche, tuiles du milieu (une sur deux en miroir,
    départ tiré au hasard), bord droit en miroir ; la roche continue sous le cadre."""
    t = texture_corniche()
    bord, milieu = t[:, :7], t[:, 7:]
    n = milieu.shape[1]
    reste = max(0, largeur - 14)
    cols, k = [], rng.randrange(n)
    while len(cols) < reste:
        tuile = milieu if (k // n) % 2 == 0 else milieu[:, ::-1]
        cols.append(tuile[:, k % n])
        k += 1
    corps = np.stack(cols, 1) if cols else np.zeros((t.shape[0], 0, 4), np.uint8)
    img = np.concatenate([bord, corps, bord[:, ::-1]], 1)[:, :max(largeur, 1)]
    bas = img[-1:]
    return np.concatenate([img, np.repeat(bas, 160, 0)], 0)


def neige_sur_main(p, rng):
    """La neige tassée par le vent sur le dos de la main-pont, au premier plan. Son dessus est le bord plat
    où l'on marche ; dessous, elle épouse la main. Couleurs de la neige de la main (image du Pont) : blanc
    au soleil, bleu très pâle dans le corps, lavande au contact. Chaque congère a des bouts arrondis et,
    au-dessus d'une marche, une lèvre qui déborde et s'enroule ; dessous, des grumeaux sur la peau."""
    blanc, clair, bleu = c('#fefefe'), c('#f0f5fd'), c('#dee9fc')
    voile, lav, ombre, creux = c('#d5ccf3'), c('#c6c2f3'), c('#b9acdc'), c('#a9aadd')
    peau_o = c('#9274a3')
    alpha = p.a[..., 3] > 0
    toutes = lieu.plateformes()
    neiges = [q for q in toutes if q['style'] == 'neige']

    def surface(x, t):
        col = alpha[:, x - p.u0]
        ys = np.nonzero(col[t - p.v0:])[0]
        return t + (int(ys[0]) if len(ys) else 60)

    def poser(x, y, col):
        if 0 <= x - p.u0 < p.W and 0 <= y - p.v0 < p.H:
            p.a[y - p.v0, x - p.u0] = col

    for n, q in enumerate(neiges):
        t, l, r = q['t'], q['l'], q['r']
        voisin_g = next((o for o in toutes if o['r'] == l), None)
        voisin_d = next((o for o in toutes if o['l'] == r), None)
        marche_g = voisin_g is not None and voisin_g['t'] > t          # à gauche, plus bas : une face
        marche_d = voisin_d is not None and voisin_d['t'] > t
        for x in range(l - 3, r + 3):
            dans = l <= x < r
            dg, dd = x - l, r - 1 - x
            # Arrondi des bouts : seulement aux faces (au-dessus d'une marche), jamais au milieu.
            R = 5
            arr = 0
            if marche_g and dg < R:
                arr = R - int(math.sqrt(max(0, R * R - (R - dg) ** 2)))
            if marche_d and dd < R:
                arr = max(arr, R - int(math.sqrt(max(0, R * R - (R - dd) ** 2))))
            if not dans:
                # Lèvre qui déborde au-dessus d'une marche : 1 à 2 pixels, sur trois rangées.
                ext = -dg if x < l else -dd
                if ext > 2 or not (marche_g if x < l else marche_d):
                    continue
                y0 = t + 2 + ext
                for y in range(y0, y0 + 3 - ext):
                    poser(x, y, blanc if y == y0 else lav)
                continue
            s_ = surface(x, t)
            haut = t + arr
            fond = s_ + 2
            for y in range(haut, fond):
                k, reste = y - haut, fond - y
                if k == 0:
                    col = blanc
                elif reste <= 1:
                    col = creux
                elif reste <= 2:
                    col = ombre
                elif reste <= 4:
                    col = lav if bayer(x, y) < .55 else voile
                elif k < 3:
                    col = blanc
                elif k < 6:
                    col = clair if bayer(x, y) < .75 else blanc
                elif reste <= 7:
                    col = bleu if bayer(x, y) < .6 else voile
                else:
                    col = clair if bayer(x, y) < .5 else bleu
                # Face au-dessus d'une marche : à l'ombre.
                if (marche_g and dg < 2) or (marche_d and dd < 2):
                    if k > 1 and reste > 2:
                        col = voile if bayer(x, y) < .5 else lav
                poser(x, y, col)
            # Un petit creux, d'un pixel, dans la lumière du dessus (jamais au-dessus du bord).
            if 3 < min(dg, dd) and ih(x // 3, t, 17) > .88:
                poser(x, t + 1, clair)
            # Ombre portée sur la peau juste sous la neige.
            if alpha[fond - p.v0, x - p.u0] and p.a[fond - p.v0, x - p.u0, 0] < 200:
                poser(x, fond, peau_o)
            # Grumeaux qui pendent sous le bord de la neige, ici et là.
            if ih(x // 2, n, 23) > .8:
                for y in range(fond, fond + 1 + int(ih(x, n, 3) * 3)):
                    if alpha[y - p.v0, x - p.u0]:
                        poser(x, y, lav if y > fond else voile)
    # Plaques de neige éparses sur la main, sous les congères.
    for _ in range(30):
        q = rng.choice(neiges)
        x = rng.randrange(q['l'], q['r'])
        s_ = surface(x, q['t'])
        y = s_ + rng.randint(6, 18)
        w = rng.randint(2, 6)
        for k in range(w):
            if alpha[y - p.v0, x + k - p.u0] and p.a[y - p.v0, x + k - p.u0, 0] < 200:
                p.a[y - p.v0, x + k - p.u0] = voile if 0 < k < w - 1 else blanc


# ---- Le col du blizzard : roche sombre striée de neige, brouillard, géants de pierre ----------
def roche(p, x0, x1, haut, bas, rng, rampe_roc, eclat=1.0, graine=0, epais=(5, 3), pied=(130, BRUME_G[4])):
    """Une masse de roche du col, au pixel du monde : dessus = haut(x) (tableau), jusqu'à bas.
    Chapeau de neige d'épaisseur variable, faces qui reculent sous la corniche, fissures verticales,
    traînées de neige plaquées par le vent en diagonale (comme sur la falaise de la référence)."""
    xs = np.arange(x0, x1)
    ya, yb = int(min(haut)) - 4, bas
    yy, xx = np.mgrid[ya:yb, x0:x1]
    top = np.asarray(haut, float)[None, :]
    k = yy - top
    # Faces latérales : la roche recule sous la neige du bord, en dents irrégulières.
    retrait = np.clip(k - 5, 0, None) * .12 + 3 * lisse2(yy, xx * 0 + graine, 7, graine + 1)
    dedans = (k >= 0) & (xx >= x0 + retrait) & (xx < x1 - retrait)
    n = len(rampe_roc)
    # Grands volumes arrondis (lumière à gauche), puis le grain de la pierre.
    lum = .42 + .45 * (lisse2(xx, yy, 46, graine + 2) - .5) + .18 * (lisse2(xx, yy, 11, graine + 9) - .5) \
        + .22 * (xx - x0 < retrait + 4) - .22 * (x1 - xx < retrait + 4)
    idx = choisir(n, np.clip(lum, 0, .999), xx, yy, .25)
    col = rampe_roc[idx]
    fissure = (lisse2(xx, xx * 0, 2.6, graine + 3) > .9) & (k > 9) & (k < 70) & (lisse2(xx, yy, 30, graine + 4) > .55)
    col = np.where(fissure[..., None], rampe_roc[0], col)
    # Traînées de neige plaquées par le vent : quelques longs coups de pinceau courbes, rares, surtout
    # dans le haut des faces (comme sur la grande falaise de la référence) ; cœur clair, bord gris-bleu.
    rs = random.Random(graine * 7919 + x0)
    H_, W_ = m_ = col.shape[:2]
    for _ in range(int((x1 - x0) * eclat / 70)):
        cx, cy = rs.uniform(0, W_), rs.uniform(8, 70) + int(min(haut)) - ya
        ang, courb = math.radians(rs.uniform(30, 55)) * rs.choice((1, -1)), rs.uniform(-.025, .025)
        L, ep_ = rs.randint(24, 70), rs.choice((2, 3, 3))
        for j in range(L):
            a_ = ang + courb * j
            px_, py_ = int(cx + j * math.cos(a_) * .7), int(cy + j * math.sin(abs(a_)))
            for e in range(ep_ + (1 if L // 3 < j < 2 * L // 3 else 0)):
                if 0 <= py_ < H_ and 0 <= px_ + e < W_ and dedans[py_, px_ + e] and k[py_, px_ + e] > 6:
                    col[py_, px_ + e] = NEIGE_G['m'] if e == 1 and j % 4 else NEIGE_G['o'] if e < 2 else NEIGE_G['p']
    # Chapeau de neige : épaisseur variable, dessous irrégulier qui goutte.
    ep = epais[0] + epais[1] * lisse2(xx, xx * 0, 9, graine + 7)
    goutte = (lisse2(xx, xx * 0, 2.2, graine + 8) > .78) * 3
    neige = (k >= 0) & (k < ep + goutte) & (xx >= x0 - 2) & (xx < x1 + 2)
    nc = np.where((k == 0)[..., None], NEIGE_G['h'], np.where((k < 3)[..., None], NEIGE_G['b'],
                  np.where((k >= ep - 1)[..., None], NEIGE_G['o'], NEIGE_G['m'])))
    nc = np.where(((k >= ep) & (goutte > 0))[..., None], NEIGE_G['p'], nc)
    col = np.where(neige[..., None], nc, col)
    # Le pied se noie : brouillard (corniches) ou congère (premier plan), par paliers tramés.
    hb = np.clip((k - pied[0]) / 60, 0, 1) + .25 * (lisse2(xx, yy, 13, graine + 10) - .5)
    pas = np.floor(np.clip(hb, 0, 1) * 3 + bayer(xx, yy) - .5) / 3
    col = np.where((pas > .66)[..., None], pied[1], np.where((pas > .33)[..., None],
                   np.where((bayer(xx, yy) < .5)[..., None], pied[1], col), col))
    m = dedans | neige
    a, b = x0 - p.u0, ya - p.v0
    sub = p.a[max(0, b):b + m.shape[0], a:a + m.shape[1]]
    mm = m[max(0, -b):]
    sub[mm[:sub.shape[0]]] = col[max(0, -b):][:sub.shape[0]][mm[:sub.shape[0]]]


def corniches_col(p, rng):
    for q in lieu.plateformes():
        if q['style'] == 'gris':
            haut = np.full(q['r'] - q['l'], q['t'])
            roche(p, q['l'], q['r'], haut, 300, rng, ROC_G, graine=q['l'] % 97)


def avant_col(p, rng):
    """Premier plan du col : rochers tordus devant l'héroïne (sans collision), toujours sous le bord
    des corniches ; bas dans les gouffres pour qu'on les lise. Un rocher avale l'avant-bras du géant."""
    ps = lieu.plateformes()
    x0, x1 = lieu.FIN_MAIN - 30, lieu.FIN_MONDE + 400
    xs = np.arange(x0, x1)
    haut = np.zeros(len(xs))
    for i, x in enumerate(xs):
        q = next((o for o in ps if o['l'] <= x < o['r']), None)
        if q is not None:
            bord = min(x - q['l'], q['r'] - 1 - x)
            haut[i] = q['t'] + 8 + 30 * bruit1(x / 37.0, 61) + (40 if bord < 6 else 0) * 0
        else:
            g_ = max(o['t'] for o in ps if o['r'] <= x + 120 and o['r'] > x - 200) if any(
                o['r'] <= x + 120 and o['r'] > x - 200 for o in ps) else -280
            haut[i] = g_ + 90 + 20 * bruit1(x / 13.0, 62)
    # L'avant-bras du géant entre dans la roche : ici le rocher monte jusque sous la corniche.
    entree = (xs >= lieu.FIN_MAIN - 30) & (xs < lieu.FIN_MAIN + 70)
    haut[entree] = np.minimum(haut[entree], ps[[o['l'] for o in ps].index(lieu.FIN_MAIN)]['t'] + 5)
    haut = np.round(np.convolve(haut, np.ones(9) / 9, 'same'))
    haut[:5], haut[-5:] = haut[5], haut[-6]
    roche(p, x0, x1, haut, 300, rng, ROC_AV, eclat=1.6, graine=7, epais=(4, 4), pied=(80, c('#dbe3ec')))


def jeu():
    """Plan de jeu, derrière l'héroïne : la paroi aux pins, les corniches plates jouables,
    les plaques de glace. L'eau n'est pas peinte ici : celle du lac descend jusqu'au bas de l'écran."""
    fx, fy = 1.0, 1.0
    u0, u1 = lieu.DECOR
    p = Plan('jeu', u0, -760, u1, 300, 1)
    rng = random.Random(101)
    blocs = lieu.blocs()
    prof = lieu.profil()
    for nom, (fx_, fy_) in lieu.FONDS:
        gx, gy = lieu.origine(nom)
        p.coller(sprite(nom), fx_ + 2 * gx, fy_ + 2 * gy, k=2)
    places = lieu.placements()
    for c_ in lieu.plateformes():
        if c_['style'] == 'roc':
            p.coller(corniche_roc((c_['r'] - c_['l']) // 2, rng), c_['l'], c_['t'] - 16, k=2)
        # « neige » : peinte sur la main, au premier plan (avant).
    for nom, img, x, y, opt in places:
        if opt.get('flotte'):
            p.coller(agrandir(img), x, y)
    # Le col du blizzard : corniches de roche, et la main de pierre tendue (sa paume enneigée se marche).
    corniches_col(p, rng)
    import mains
    hx, hy = lieu.MAIN_TENDUE
    p.coller(mains.main_tendue(), hx, hy)
    # Paroi de gauche et falaise de sortie (hors du cadre, pour les vues larges).
    masses = [b for b in blocs if b['m'] == 'paroi' or (b['m'] == 'falaise' and b['l'] >= lieu.FIN_MONDE + 40)]
    terrain(p, masses, rng)
    rgb = lambda k: '#%02x%02x%02x' % tuple(k[:3])
    return p.enregistrer(fx, fy, miroir=rgb(EAU['reflet']), ombre='#7c87c9',
                         cretes=[[lieu.FIN_MAIN + 120, lieu.colonnes()[lieu.FIN_MAIN][0] + 1, 2]])


def avant():
    """Premier plan, devant l'héroïne et sans collision : les falaises tordues recopiées des images, le
    la main-pont, l'arbre tordu et l'arbuste du Lagon."""
    u0, u1 = lieu.DECOR
    p = Plan('avant', u0, -760, u1, 300, 1)
    places = lieu.placements()
    for nom, img, x, y, opt in places:
        if not opt.get('avant'):
            continue
        big = agrandir(img)
        bas = big[-1]
        sombre = (bas[:, 3] > 0) & (bas[:, :3].mean(1) < 90)
        ext = np.repeat(bas[None], 320, 0)
        ext[:, ~sombre] = 0
        p.coller(np.concatenate([big, ext], 0), x, y)
    # La main-pont entière, devant : les congères où l'on marche s'appuient derrière l'arête de neige
    # de son dos, et ses doigts restent posés sur la falaise comme dans l'image.
    for nom, img, x, y, opt in places:
        if opt.get('main'):
            p.coller(agrandir(img), x, y)
    neige_sur_main(p, random.Random(7))
    avant_col(p, random.Random(8))
    for nom, (fx_, fy_) in lieu.DECORS:
        gx, gy = lieu.origine(nom)
        p.coller(sprite(nom), fx_ + 2 * gx, fy_ + 2 * gy, k=2)
    return p.enregistrer(1.0, 1.0)


def apercu():
    """Coupe : hauteurs et distances du plan de jeu (1/4)."""
    blocs = lieu.blocs()
    k = .25
    W, H = int((lieu.DECOR[1] - lieu.DECOR[0]) * k) + 40, 260
    im = Image.new('RGB', (W, H), (246, 240, 236))
    d = ImageDraw.Draw(im)
    X = lambda u: int((u - lieu.DECOR[0]) * k) + 20
    Y = lambda v: int(v * k) + 200
    for v in lieu.vides():
        if v['type'] == 'eau':
            d.rectangle((X(v['l']), Y(lieu.EAU), X(v['r']), Y(200)), fill=(150, 170, 214))
    for b in blocs:
        col = {'falaise': (40, 60, 130), 'paroi': (150, 130, 190), 'glace': (190, 200, 240), 'main': (176, 141, 179)}[b['m']]
        d.rectangle((X(b['l']), Y(b['t']), max(X(b['l']), X(b['r']) - 1), Y(min(b['b'], 200))), fill=col)
    im.save(SORTIE / 'coupe.png')


if __name__ == '__main__':
    plans = {}
    choix = sys.argv[1:]
    ancien = SORTIE / 'plans.json'
    if ancien.exists():
        plans.update({k: v for k, v in json.loads(ancien.read_text()).items() if (SORTIE / f'{k}.png').exists()})
    for f in (ciel, ciel_matin, ciel_blizzard, loin, chaine, lac, brume, aiguilles, coteau, jeu, avant):
        nom = {'ciel_matin': 'matin', 'ciel_blizzard': 'blizzard'}.get(f.__name__, f.__name__)
        if choix and nom not in choix:
            continue
        plans[nom] = f()
        print(nom, plans[nom]['w'], '×', plans[nom]['h'])
    plans.update(EXTRA)
    if 'mainlac' in plans and 'ciel' in plans:
        for o in plans['ciel']['oiseaux']:
            if o.get('main'):
                o['plan'] = 'mainlac'
                o['u'], o['v'] = plans['mainlac']['oiseau']
                if o.get('oisillon'):
                    o['u'] += 8
    (SORTIE / 'plans.json').write_text(json.dumps(plans, separators=(',', ':')))
    apercu()
