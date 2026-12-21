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

BAYER = np.array([0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]).reshape(4, 4)


def bayer(x, y):
    return (BAYER[np.asarray(y) & 3, np.asarray(x) & 3] + 0.5) / 16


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


class Plan:
    """Image d'un plan en pixels de grille ; (u0, v0) en pixels de grille aussi."""

    def __init__(self, nom, u0, v0, u1, v1, grain):
        self.nom, self.u0, self.v0, self.grain = nom, u0, v0, grain
        self.w, self.h = u1 - u0, v1 - v0
        self.a = np.zeros((self.h, self.w, 4), np.uint8)

    def grille(self):
        vv, uu = np.mgrid[self.v0:self.v0 + self.h, self.u0:self.u0 + self.w]
        return uu, vv

    def masque(self, pts):
        im = Image.new('1', (self.w, self.h), 0)
        ImageDraw.Draw(im).polygon([(u - self.u0, v - self.v0) for u, v in pts], fill=1)
        return np.array(im, bool)

    def rect(self, u0, v0, u1, v1, col):
        a, b = max(0, u0 - self.u0), min(self.w, u1 - self.u0)
        d, e = max(0, v0 - self.v0), min(self.h, v1 - self.v0)
        if a < b and d < e:
            self.a[d:e, a:b] = col

    def point(self, u, v, col):
        x, y = u - self.u0, v - self.v0
        if 0 <= x < self.w and 0 <= y < self.h:
            self.a[y, x] = col

    def coller(self, rgba, u, v, k=1):
        """Colle une image RGBA (agrandie k fois au plus proche) en (u, v)."""
        if k != 1:
            rgba = np.repeat(np.repeat(rgba, k, 0), k, 1)
        h, w = rgba.shape[:2]
        x0, y0 = u - self.u0, v - self.v0
        a, b = max(0, x0), min(self.w, x0 + w)
        d, e = max(0, y0), min(self.h, y0 + h)
        if a >= b or d >= e:
            return
        src = rgba[d - y0:e - y0, a - x0:b - x0]
        op = src[..., 3] > 0
        self.a[d:e, a:b][op] = src[op]

    def enregistrer(self, fx, fy, **meta):
        SORTIE.mkdir(exist_ok=True)
        Image.fromarray(self.a, 'RGBA').save(SORTIE / f'{self.nom}.png', optimize=True)
        g = self.grain
        info = {'fx': fx, 'fy': fy, 'grain': g, 'u': self.u0 * g, 'v': self.v0 * g, 'w': self.w * g, 'h': self.h * g}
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
    limites = [-74, -67, -60, -53, -47, -41]        # en pixels de grille : le rose juste au-dessus des cimes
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
               {'plan': 'lac', 'u': 0, 'v': 0, 'depart': 1000, 'vite': 80, 'main': True},
               {'plan': 'lac', 'u': 0, 'v': 0, 'depart': 1000, 'retard': .5, 'vite': 92, 'oisillon': True, 'main': True}]
    return p.enregistrer(fx, fy, haut='#%02x%02x%02x' % tuple(c(CIEL[0])[:3]), oiseaux=oiseaux)


def ciel_matin():
    fx, fy, g = 0.02, 0.01, 2
    u0, v0, u1, v1 = etendue(fx, fy, g)
    p = Plan('matin', u0, v0, u1, v1, g)
    uu, vv = p.grille()
    roses = ['#f8a2be', '#f6a7c3', '#f2adc9', '#e9b4d3', '#dcbbe0', '#cdbde5']
    bande = np.zeros(vv.shape, int)
    for i, lim in enumerate([-60, -53, -47, -42, -38]):
        vague = np.round(np.sin(uu / 23 + i * 1.7) * .6 + np.sin(uu / 9 + i) * .4).astype(int)
        bande += (vv >= lim + vague).astype(int)
    for i, h in enumerate(roses):
        p.a[bande == i] = c(h)
    # Le petit soleil du Pont, haut à gauche du cadre.
    d = (uu - (-120)) ** 2 + (vv - (-150)) ** 2
    p.a[d <= 7 * 7] = SOLEIL
    return p.enregistrer(fx, fy, haut='#f8a2be', fondu=[1150, 1650])


# ---- Lointains : montagnes pâles, brume, l'arche et le soleil levant -----------
def loin():
    fx, fy, g = 0.05, 0.04, 2
    u0, v0, u1, v1 = etendue(fx, fy, g)
    p = Plan('loin', u0, v0, u1, v1, g)
    uu, vv = p.grille()
    hz = -40                                   # horizon dans ce plan : l'arche repose sur le lac
    xs = np.arange(u0, u1)
    crete = hz - 10 - 18 * fbm1(xs * 0.018, 4, 5) - 14 * np.maximum(0, np.sin(xs / 61.0 + 1.2)) ** 2
    crete = np.round(crete).astype(int)
    m = (vv >= crete[None, :]) & (vv < hz + 30)
    p.a[m] = LOIN_R[1]
    # Versant à l'ombre : à gauche des sommets, par larges pans (pente lissée sur 9 colonnes).
    pente = np.convolve(np.diff(crete, prepend=crete[0]), np.ones(9) / 9, 'same')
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
    xs = np.arange(x0, x1 + 1)
    dx = xs - pk['x']
    R = np.where(dx < 0, pk['rl'], pk['rr'])
    t = np.abs(dx) / R
    forme = .55 * np.clip(1 - t, 0, 1) ** 1.8 + .45 * np.clip(1 - t, 0, 1)
    dent = (fbm1(xs * .09, 4, pk['g']) - .5) * pk['h'] * .16 + (bruit1(xs * .7, pk['g'] + 5) - .5) * 1.6
    haut = pk['h'] * forme + dent * (0.35 + 0.65 * np.clip(1 - t, 0, 1))
    top = np.round(hz - haut).astype(int)
    vmin = int(top.min())
    yy, xx = np.mgrid[vmin:hz + 40, x0:x1 + 1]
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
    y0, x0p = vmin - p.v0, x0 - p.u0
    ya, yb = max(0, y0), min(p.h, y0 + m.shape[0])
    xa, xb = max(0, x0p), min(p.w, x0p + m.shape[1])
    if ya >= yb or xa >= xb:
        return
    sub = p.a[ya:yb, xa:xb]
    mm = m[ya - y0:yb - y0, xa - x0p:xb - x0p]
    sub[mm] = col[ya - y0:yb - y0, xa - x0p:xb - x0p][mm]


def chaine():
    fx, fy, g = 0.10, 0.08, 2
    u0, v0, u1, v1 = etendue(fx, fy, g)
    p = Plan('chaine', u0, v0, u1, v1, g)
    hz = -40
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
    hz = -56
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
            if glace[min(max(v_ - p.v0, 0), p.h - 1), min(max(u_ - p.u0, 0), p.w - 1)]:
                p.point(u_, v_, GLACE_LAC[1])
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
        for k in range(n):
            x, y = u_ + k - p.u0, v_ - p.v0
            if 0 <= x < p.w and 0 <= y < p.h and libre[y, x] and not sous[y, x]:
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
        x, y = u_ - p.u0, v_ - p.v0
        if not (0 <= x < p.w and 0 <= y < p.h) or not libre[y, x]:
            continue
        w = 3 + d * .16 * rng.uniform(.5, 1.5)
        plaque(u_, v_, w)
    # La main ouverte du Lagon, recopiée au pixel près ; son reflet sombre et brisé en dessous.
    main = sprite('main-lagon')
    mh, mw = main.shape[:2]
    mu, mv = 400 - mw // 2, 0 - mh + 1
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
                        p.point(mu + j + ondule, mv + mh - 1 + k, c('#4298cd') if cyan[src, j] else sombre)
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
    reflets = [[0, u1 * g, (3 + k * 5 + rng.randint(0, 2)) * g, (3 + k) * g, rng.randint(-4, 4) * g,
                round(rng.random(), 3)] for k in range(10)]
    return p.enregistrer(fx, fy, eau=hz * g, reflets=reflets, oiseau=oiseau,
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


def congere(p, c_, prof, rng):
    """Congère plate posée sur le dos de la main, peinte comme la neige des images : une mince couche
    blanche au soleil, puis l'ombre lavande qui descend jusqu'à la main ; les faces latérales taillées
    par le vent (bord irrégulier), une lèvre qui déborde et goutte, le contact sombre avec la main."""
    t = c_['t']
    blanc, clair, voile = c('#fefefe'), c('#f1f4fe'), c('#dfe0fb')
    ombre, ombre2, fond = c('#cdcef9'), c('#c6c2f3'), c('#b6aeec')
    l, r = c_['l'], c_['r']
    # Sur une face latérale, la neige recule d'une colonne ou deux selon la hauteur (taille du vent).
    def retrait(y, cote):
        return int(bruit1(y * .45, 7 + cote) * 2.2) if y >= 3 else 0
    for x in range(l - 2, r + 2, 2):
        cote = 0 if x < (l + r) // 2 else 1
        main = prof.get(min(max(x, l), r - 2))
        base = (main[0] if main and main[2] == 'main' else t + 40) + 4
        haut = (base - t) // 2
        for y in range(haut):
            v = t + 2 * y
            g = retrait(y, cote)
            if x < l + 2 * g or x >= r - 2 * g:
                continue
            face = x < l + 2 * g + 2 or x >= r - 2 * g - 2
            dehors = x < l or x >= r
            if dehors and y > 1:
                # La lèvre de neige déborde sur deux rangées ; dessous, une goutte de temps en temps.
                if y == 2 and ih(x, 3, 5) > .55:
                    p.rect(x, v, x + 2, v + 2, ombre)
                continue
            k = y / max(1, haut - 1)
            if y == 0:
                col = blanc
            elif y == 1:
                col = blanc if not face else clair
            elif y == haut - 1:
                col = fond
            elif face:
                col = ombre2 if bayer(x // 2, y) < .6 + k * .4 else ombre
            elif y == 2:
                col = clair
            elif k < .35:
                col = voile if bayer(x // 2, y) > k * 2.2 else ombre
            elif k < .8:
                col = ombre if bayer(x // 2, y) > (k - .35) * 1.6 else ombre2
            else:
                col = ombre2
            p.rect(x, v, x + 2, v + 2, col)
    # Petites traînées de vent dans l'ombre.
    for _ in range((r - l) // 20):
        x = rng.randrange(l + 6, r - 8) // 2 * 2
        main = prof.get(x)
        if not main or main[2] != 'main' or main[0] - t < 16:
            continue
        v = rng.randrange(t + 6, main[0] - 4) // 2 * 2
        p.rect(x, v, x + 2 * rng.randint(2, 4), v + 2, voile)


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
        else:
            congere(p, c_, prof, rng)
    for nom, img, x, y, opt in places:
        if opt.get('flotte'):
            p.coller(np.repeat(np.repeat(img, 2, 0), 2, 1), x, y)
    # Paroi de gauche et falaise de sortie (hors du cadre, pour les vues larges).
    masses = [b for b in blocs if b['m'] == 'paroi' or (b['m'] == 'falaise' and b['l'] >= lieu.FIN_MAIN + 40)]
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
        big = np.repeat(np.repeat(img, 2, 0), 2, 1)
        bas = big[-1]
        sombre = (bas[:, 3] > 0) & (bas[:, :3].mean(1) < 90)
        ext = np.repeat(bas[None], 320, 0)
        ext[:, ~sombre] = 0
        p.coller(np.concatenate([big, ext], 0), x, y)
    # La main-pont entière, devant : les congères où l'on marche s'appuient derrière l'arête de neige
    # de son dos, et ses doigts restent posés sur la falaise comme dans l'image.
    for nom, img, x, y, opt in places:
        if opt.get('main'):
            p.coller(np.repeat(np.repeat(img, 2, 0), 2, 1), x, y)
    for nom, (fx_, fy_) in lieu.DECORS:
        gx, gy = lieu.origine(nom)
        p.coller(sprite(nom), fx_ + 2 * gx, fy_ + 2 * gy, k=2)
    rgb = lambda k: '#%02x%02x%02x' % tuple(k[:3])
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
    for f in (ciel, ciel_matin, loin, chaine, lac, coteau, jeu, avant):
        if choix and f.__name__ not in choix and not (f.__name__ == 'ciel_matin' and 'matin' in choix):
            continue
        nom = 'matin' if f.__name__ == 'ciel_matin' else f.__name__
        plans[nom] = f()
        print(nom, plans[nom]['w'], '×', plans[nom]['h'])
    if 'lac' in plans and 'ciel' in plans:
        for o in plans['ciel']['oiseaux']:
            if o.get('main'):
                o['u'], o['v'] = plans['lac']['oiseau']
                if o.get('oisillon'):
                    o['u'] += 8
    (SORTIE / 'plans.json').write_text(json.dumps(plans, separators=(',', ':')))
    apercu()
