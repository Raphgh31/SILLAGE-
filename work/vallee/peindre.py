"""Vallée des Dormeurs · peinture des plans en pixel art, par code.

Un pixel de décor = un pixel de l'héroïne. Chaque plan est un PNG transparent
dans ses propres coordonnées (u, v), avec sa parallaxe (voir lieu.PLANS).
Couleurs franches, peu de tons par matière, aucune transparence partielle.
Même graine, même image : on corrige le code, jamais les PNG.

    python vallee/lieu.py && python vallee/peindre.py      (depuis work/)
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


def c(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


# ---- Palette ------------------------------------------------------------------
# Ciel rose froid vers l'abricot, soleil crème, lointains lavande, ombres cobalt.
CIEL = [c('#ee98b0'), c('#f2a3b5'), c('#f5afb9'), c('#f8bcbd'), c('#fac8bf'), c('#fbd3c3')]
SOLEIL = c('#fdeaa8')
LOIN = {'corps': c('#ecd0e3'), 'ombre': c('#e3c5df'), 'neige': c('#f6e4ec'), 'neige_o': c('#efd8e6')}
CHAINE = {'corps': c('#d3c9ec'), 'ombre': c('#c0b4e3'), 'creux': c('#b3a6dc'),
          'neige': c('#f2ecfa'), 'neige_o': c('#ddd3f1')}
EAU_LAC = [c('#e2a9c3'), c('#d89fc0'), c('#cc96bd'), c('#bf8db9'), c('#b085b6')]
RIVE_LOIN = c('#9a87c4')
MAIN = {'clair': c('#d4b3d3'), 'corps': c('#b994c1'), 'ombre': c('#9d7db4'), 'pli': c('#84679f'),
        'neige': c('#f0e9f7'), 'neige_o': c('#d6c6e6')}
REFLET_MAIN = {'corps': c('#bb8ebd'), 'ombre': c('#aa82b6'), 'neige': c('#dcbcd6')}
DIGUE = {'clair': c('#ad9ccd'), 'corps': c('#9a89c2'), 'ombre': c('#8a79b6'), 'joint': c('#8473b0'),
         'neige': c('#eee9f9'), 'neige_o': c('#d2c8ea')}
REFLET_DIGUE = c('#b48bbb')
SCHISTE = {'arete': c('#3d4ca2'), 'corps': c('#2a3584'), 'couche': c('#2e3a8d'), 'profond': c('#26307b'), 'strate': c('#212b70'),
           'creux': c('#1a215a'), 'lit': c('#35439a')}
PIERRE = {'clair': c('#6d62a7'), 'corps': c('#574f94'), 'ombre': c('#473f82'), 'joint': c('#3a336d'),
          'creux': c('#2c275c')}
NEIGE = {'haut': c('#f5f2fb'), 'corps': c('#e2dcf3'), 'ombre': c('#bdb5e2')}
GLACE = {'clair': c('#7fdcd6'), 'fonce': c('#33a3b3')}
EAU_JEU = {'surface': c('#efbccb'), 'corps': c('#25316f'), 'fond': c('#1e285f'), 'reflet': c('#1a2258'),
           'ciel': c('#3c4890'), 'tiret': c('#c58db3')}
PIN = {'fut': c('#2a2147'), 'aiguille': c('#1c2547'), 'aiguille_c': c('#273660'), 'neige': c('#eef0fb')}
ROSEAU = {'clair': c('#d1a796'), 'corps': c('#a7808e'), 'fonce': c('#7c6282')}
DEVANT = {'corps': c('#141a45'), 'bord': c('#1f275a')}
OISEAU = '#4a3f7e'


class Plan:
    """Image d'un plan, en coordonnées (u, v) du plan."""

    def __init__(self, nom, u0, v0, u1, v1):
        self.nom, self.u0, self.v0 = nom, u0, v0
        self.w, self.h = u1 - u0, v1 - v0
        self.a = np.zeros((self.h, self.w, 4), np.uint8)
        self.meta = {}

    def masque(self, pts):
        im = Image.new('1', (self.w, self.h), 0)
        ImageDraw.Draw(im).polygon([(u - self.u0, v - self.v0) for u, v in pts], fill=1)
        return np.array(im, bool)

    def rect_m(self, u0, v0, u1, v1):
        m = np.zeros((self.h, self.w), bool)
        a, b = max(0, u0 - self.u0), min(self.w, u1 - self.u0)
        d, e = max(0, v0 - self.v0), min(self.h, v1 - self.v0)
        if a < b and d < e:
            m[d:e, a:b] = True
        return m

    def peindre(self, m, col):
        self.a[m] = col

    def rect(self, u0, v0, u1, v1, col):
        self.peindre(self.rect_m(u0, v0, u1, v1), col)

    def point(self, u, v, col):
        x, y = u - self.u0, v - self.v0
        if 0 <= x < self.w and 0 <= y < self.h:
            self.a[y, x] = col

    def coller(self, sous):
        """Recopie les pixels opaques d'un sous-plan peint à part (plus rapide)."""
        x0, y0 = sous.u0 - self.u0, sous.v0 - self.v0
        a, b = max(0, x0), min(self.w, x0 + sous.w)
        d, e = max(0, y0), min(self.h, y0 + sous.h)
        src = sous.a[d - y0:e - y0, a - x0:b - x0]
        dst = self.a[d:e, a:b]
        op = src[..., 3] > 0
        dst[op] = src[op]

    def grille(self):
        """Coordonnées u et v de chaque pixel."""
        vv, uu = np.mgrid[self.v0:self.v0 + self.h, self.u0:self.u0 + self.w]
        return uu, vv

    def enregistrer(self, fx, fy, **meta):
        SORTIE.mkdir(exist_ok=True)
        Image.fromarray(self.a, 'RGBA').save(SORTIE / f'{self.nom}.png', optimize=True)
        info = {'fx': fx, 'fy': fy, 'u': self.u0, 'v': self.v0, 'w': self.w, 'h': self.h}
        info.update(meta)
        return info


def etendue(fx, fy, marge=12):
    """Zone du plan visible dans les trois vues, pour toute la course de la caméra."""
    cmin, cmax = lieu.CAMERA
    bmin, bmax = -430, 60
    u0 = math.floor(cmin * fx - 480 - marge)
    u1 = math.ceil(cmax * fx + 480 + marge)
    v0 = math.floor(bmin * fy - 378 - marge)
    v1 = math.ceil(162 + bmax * fy + marge)
    return u0, v0, u1, v1


def bords(m):
    haut = m & ~np.roll(m, 1, 0)
    bas = m & ~np.roll(m, -1, 0)
    gauche = m & ~np.roll(m, 1, 1)
    droite = m & ~np.roll(m, -1, 1)
    haut[0] = bas[-1] = False
    gauche[:, 0] = droite[:, -1] = False
    return haut, bas, gauche, droite


def descendre(m, n):
    """Pixels du masque situés à moins de n pixels sous un bord supérieur."""
    out = np.zeros_like(m)
    cur = m & ~np.roll(m, 1, 0)
    cur[0] = m[0]
    for _ in range(n):
        out |= cur
        cur = np.roll(cur, 1, 0) & m
        cur[0] = False
    return out


def marche(rng, n, pas=(3, 8), amp=1, lo=-2, hi=2):
    """Profil en marches irrégulières : paliers francs, jamais de bruit pixel à pixel."""
    out, val = [], 0
    while len(out) < n:
        out += [val] * rng.randint(*pas)
        val = max(lo, min(hi, val + rng.choice([-amp, amp, 0])))
    return out[:n]


# ---- Ciel ---------------------------------------------------------------------
def ciel():
    fx, fy = lieu.PLANS['ciel']
    u0, v0, u1, v1 = etendue(fx, fy)
    p = Plan('ciel', u0, v0, u1, v1)
    uu, vv = p.grille()
    rng = random.Random(7)
    # Bandes larges, limites en longs paliers : grandes zones calmes.
    limites = [-300, -215, -140, -78, -30]
    bande = np.zeros(vv.shape, int)
    for i, lim in enumerate(limites):
        prof = np.array(marche(rng, p.w, (14, 40), 1, -2, 2))
        bande += (vv >= lim + prof[None, :]).astype(int)
    for i, col in enumerate(CIEL):
        p.peindre(bande == i, col)
    # Soleil : disque crème, contour en escalier maîtrisé.
    su, sv, r = 160, -200, 30
    d = (uu - su + .5) ** 2 + (vv - sv + .5) ** 2
    p.peindre(d <= r * r, SOLEIL)
    # Deux traînées de nuage très fines, un cran sous le ciel local.
    for (cu, cv, w) in [(-120, -120, 150), (430, -40, 190), (90, -250, 120)]:
        for k in range(3):
            a = cu + k * 23 - (k == 2) * 61
            b = cv + k * 3
            ww = w - k * 37
            prof = marche(rng, ww, (6, 14), 1, 0, 1)
            for j in range(ww):
                v = b + prof[j]
                i = int(bande[v - v0, min(p.w - 1, max(0, a + j - u0))])
                p.point(a + j, v, CIEL[max(0, i - 1)])
                if j > 6 and j < ww - 9:
                    p.point(a + j, v + 1, CIEL[max(0, i - 1)])
    return p.enregistrer(fx, fy, haut='#%02x%02x%02x' % CIEL[0][:3], bas='#%02x%02x%02x' % CIEL[-1][:3],
                         soleil=[su, sv, r])


# ---- Montagnes ----------------------------------------------------------------
def montagnes(nom, pal, seed, base_v, haut, ampl, secret=None, ombrer=True):
    fx, fy = lieu.PLANS[nom]
    u0, v0, u1, v1 = etendue(fx, fy)
    p = Plan(nom, u0, v0, u1, v1)
    rng = random.Random(seed)
    uu, vv = p.grille()
    crete = haut + profil(rng, p.w, ampl, .52)
    if secret:
        # Une arête couchée, longue et calme. Elle se fond dans la crête voisine
        # (fenêtre douce) : on peut y voir un profil, ou seulement la montagne.
        a, b, relief = secret
        u = np.arange(u0, u1)
        t = np.clip((u - a) / (b - a), 0, 1)
        forme = np.interp(t, [0, .2, .27, .31, .36, .4, .45, .5, .58, .7, 1],
                          [0, -8, -5, -13, -7, -9, -5, -7, 3, 6, 0]) * relief
        fen = np.sin(np.pi * t) ** .6
        niveau = np.interp(t, [0, 1], [crete[max(0, a - u0)], crete[min(p.w - 1, b - u0)]]) - 22
        crete = np.where((u > a) & (u < b), crete * (1 - fen) + (niveau + forme) * fen, crete)
    q = np.round(crete).astype(int)
    out = q.copy()
    i = 0
    while i < p.w:
        n = rng.randint(2, 7)
        out[i:i + n] = q[i]
        i += n
    crete = out
    corps = (vv >= crete[None, :]) & (vv <= base_v + 400)
    p.peindre(corps, pal['corps'])
    sommets = []
    for j in range(40, p.w - 40, 6):
        fen = crete[max(0, j - 60):j + 60]
        if crete[j] == fen.min() and (not sommets or j - sommets[-1] > 60):
            sommets.append(j)
    # Versant à l'ombre : à gauche d'une arête qui descend du sommet en biais,
    # jusqu'au creux voisin, sur une profondeur limitée (pas de longues bandes).
    ombre = np.zeros_like(corps)
    for n, j in enumerate(sommets):
        top = crete[j]
        g = sommets[n - 1] if n else 0
        creux = g + int(np.argmax(crete[g:j])) if j > g else 0
        pente = rng.uniform(.3, .55)
        arete = (u0 + j) + (vv - top) * pente + np.array(marche(rng, p.h, (4, 9), 1, -2, 2))[:, None]
        prof = rng.randint(40, 80)
        zone = (uu < arete) & (uu >= u0 + creux) & (vv > top) & (vv - crete[None, :] < np.minimum(prof, (uu - u0 - creux) * .9))
        ombre |= zone & corps
    if not ombrer:
        ombre[:] = False
    p.peindre(ombre, pal['ombre'])
    for j in sommets:
        top = crete[j]
        ligne = top + rng.randint(12, 24)
        dent = np.array(marche(rng, p.w, (2, 6), 2, -5, 5))[None, :]
        zone = corps & (vv < ligne + dent) & (np.abs(uu - (u0 + j)) < (vv - top) * 2.2 + 8)
        p.peindre(zone & ~ombre, pal['neige'])
        p.peindre(zone & ombre, pal['neige_o'])
    return p, fx, fy


def lointains():
    p, fx, fy = montagnes('loin', LOIN, 11, 60, -178, 64, ombrer=False)
    return p.enregistrer(fx, fy)


def chaine():
    # L'arête couchée se trouve vers u = 560 à 900 : visible depuis le gué et la sortie.
    p, fx, fy = montagnes('chaine', CHAINE, 23, 70, -136, 52, secret=(560, 900, 1.6))
    return p.enregistrer(fx, fy)


# ---- Lac, fragments et main -----------------------------------------------------
LAC_EAU = -70     # surface du lac dans le plan 'lac'


def doigt(u, v_base, largeur, longueur, inclin, seed):
    """Polygone d'un doigt dressé : bord en escalier, bout arrondi."""
    rng = random.Random(seed)
    pts_g, pts_d = [], []
    for k in range(longueur + 1):
        v = v_base - k
        dx = inclin * k
        retrait = 0
        rest = longueur - k
        if rest < 7:
            retrait = [6, 4, 3, 2, 1, 1, 0][rest]
        aff = 0 if k < longueur * .55 else 1
        pts_g.append((u + dx + retrait + aff, v))
        pts_d.append((u + dx + largeur - retrait, v))
    return pts_g + pts_d[::-1], rng


def main_geante(p):
    """Main droite dressée hors du lac, paume vers nous, pouce à gauche.

    Dessinée dans un repère de base puis agrandie (S) et enfoncée (D) par le
    calcul des coordonnées, jamais par un agrandissement d'image.
    """
    E = LAC_EAU
    S, D, CU = 1.3, 45, 1330
    tu = lambda u: round(CU + (u - CU) * S)
    tv = lambda v: round(E + (v - E) * S + D)
    T = lambda pts: [(tu(u), tv(v)) for u, v in pts]
    uu, vv = p.grille()

    def trait(pts, col):
        """Polyligne d'un pixel, en coordonnées de base."""
        q = T(pts)
        for (a, b), (c_, d) in zip(q, q[1:]):
            n = max(abs(c_ - a), abs(d - b), 1)
            for k in range(n + 1):
                p.point(round(a + (c_ - a) * k / n), round(b + (d - b) * k / n), col)

    pieces = {}
    pieces['paume'] = p.masque(T([
        (1284, E + 40), (1284, -100), (1278, -114), (1270, -128), (1268, -146), (1270, -166), (1275, -182),
        (1278, -190), (1394, -188), (1396, -172), (1394, -150), (1388, -126), (1382, -108), (1380, E + 40)]))
    doigts = [(1277, -190, 25, 88, .07), (1305, -193, 26, 102, .09), (1334, -191, 25, 94, .11),
              (1362, -187, 21, 72, .15)]
    for i, (u, vb, w, lg, inc) in enumerate(doigts):
        pieces[f'd{i}'] = p.masque(T(contour_doigt(u, vb + 6, w, lg + 6, inc)))
    pieces['pouce'] = p.masque(T([
        (1276, -118), (1262, -126), (1248, -138), (1236, -152), (1229, -166), (1226, -180), (1227, -190),
        (1231, -196), (1238, -197), (1243, -192), (1246, -180), (1252, -166), (1262, -154), (1272, -146),
        (1280, -140)]))
    tot = np.zeros((p.h, p.w), bool)
    for m in pieces.values():
        tot |= m
    tot &= vv <= E
    p.peindre(tot, MAIN['corps'])
    ordre = ['paume', 'pouce', 'd0', 'd1', 'd2', 'd3']
    for nom in ordre:
        m = pieces[nom] & tot
        _, _, g, d = bords(m)
        largeur = 4 if nom != 'paume' else 6
        sh = g.copy()
        cur = g.copy()
        for _ in range(largeur - 1):
            cur = np.roll(cur, 1, 1) & m
            sh |= cur
        p.peindre(sh, MAIN['ombre'])
        lum = d | (np.roll(d, -1, 1) & m) if nom != 'paume' else d
        p.peindre(lum, MAIN['clair'])
    for i in range(4):
        m = pieces[f'd{i}'] & tot
        _, _, g, _ = bords(m)
        p.peindre(g & (vv > tv(-200)), MAIN['pli'])
    mp = pieces['pouce'] & tot
    _, bp, _, dp = bords(mp)
    p.peindre((bp | dp) & pieces['paume'], MAIN['pli'])
    # Plis des phalanges : traits courts et interrompus.
    for i, (u, vb, w, lg, inc) in enumerate(doigts):
        for frac, part in ((.38, .55), (.7, .45)):
            v = vb - lg * frac
            a = u + inc * lg * frac + 3 + (i % 2)
            trait([(a, v), (a + w * part, v)], MAIN['pli'])
    # Ligne de cœur et ligne de vie : deux traits fins, asymétriques.
    trait([(1300, -170), (1340, -164), (1364, -158)], MAIN['pli'])
    trait([(1288, -142), (1300, -136), (1316, -134)], MAIN['ombre'])
    # Neige épaisse sur le bout des doigts et le dessus du pouce.
    neige = np.zeros_like(tot)
    for nom in ordre[1:]:
        m = pieces[nom] & tot
        neige |= descendre(m, 9 if nom != 'pouce' else 6)
    neige &= (vv < tv(-250)) | (pieces['pouce'] & (vv < tv(-176)))
    p.peindre(neige, MAIN['neige'])
    _, nb, ng, _ = bords(neige)
    p.peindre(nb & tot, MAIN['neige_o'])
    # Collerette de glace et de neige au ras de l'eau, là où la paume plonge.
    ligne = tot[E - 1 - p.v0]
    xs = np.nonzero(ligne)[0] + p.u0
    if len(xs):
        a, b = xs.min(), xs.max() + 1
        p.rect(a - 2, E - 3, b + 2, E, MAIN['neige_o'])
        p.rect(a + 4, E - 5, a + 30, E - 3, MAIN['neige'])
        p.rect(b - 40, E - 4, b - 6, E - 3, MAIN['neige'])
    reflet(p, tot, E, {tuple(MAIN['corps']): REFLET_MAIN['corps'], tuple(MAIN['ombre']): REFLET_MAIN['ombre'],
                       tuple(MAIN['clair']): REFLET_MAIN['corps'], tuple(MAIN['pli']): REFLET_MAIN['ombre'],
                       tuple(MAIN['neige']): REFLET_MAIN['neige'], tuple(MAIN['neige_o']): REFLET_MAIN['ombre']},
           profondeur=150, seed=9)
    oiseaux = []
    for i, (u, vb, w, lg, inc) in enumerate(doigts):
        x = tu(u + inc * lg + 7)
        oiseaux.append([x, tv(vb - lg - 6) - 3])
        if i in (1, 2):
            oiseaux.append([x + 12, tv(vb - lg - 5) - 3])
    oiseaux.append([tu(1233), tv(-199) - 3])
    cretes = [[tu(doigts[1][0] + doigts[1][4] * doigts[1][3]) + 30, tv(doigts[1][1] - doigts[1][3] - 4), 3],
              [tu(doigts[3][0] + doigts[3][4] * doigts[3][3]) + 24, tv(doigts[3][1] - doigts[3][3] - 4), 4]]
    return oiseaux, cretes


def reflet(p, m, surface, table, profondeur, seed, decal=True):
    """Recopie en miroir sous la surface : couleurs de reflet, lignes interrompues."""
    rng = random.Random(seed)
    y0 = surface - p.v0
    for k in range(1, profondeur):
        src, dst = y0 - k, y0 + k - 1
        if src < 0 or dst >= p.h:
            break
        if k % 3 == 0 or (k > profondeur * .6 and k % 2 == 0):
            continue
        dx = rng.choice([-1, 0, 0, 1]) if decal and k > 4 else 0
        row = p.a[src].copy()
        mrow = m[src]
        if dx:
            row = np.roll(row, dx, 0)
            mrow = np.roll(mrow, dx, 0)
        for j in np.nonzero(mrow)[0]:
            col = table.get(tuple(row[j]))
            if col is not None:
                p.a[dst, j] = col


def fragment(p, cu, largeur, hauteur, seed, nb_bosses=1):
    """Masse arrondie qui affleure du lac : épaule, genou ou rocher ? Neige dessus."""
    rng = random.Random(seed)
    uu, vv = p.grille()
    m = np.zeros((p.h, p.w), bool)
    for k in range(nb_bosses):
        a = cu + (k - (nb_bosses - 1) / 2) * largeur * .62 / max(1, nb_bosses - 1 or 1)
        w = largeur / (1.6 if nb_bosses > 1 else 1) / 2
        h = hauteur * (1 - .15 * abs(k - (nb_bosses - 1) / 2))
        d = ((uu - a) / w) ** 2 + ((vv - LAC_EAU) / h) ** 2
        m |= (d <= 1) & (vv <= LAC_EAU)
    # Bord en escalier : arrondi pixel art, pas d'anticrénelage.
    p.peindre(m, MAIN['corps'])
    h_, b_, g_, d_ = bords(m)
    p.peindre(g_ | (np.roll(g_, 1, 1) & m), MAIN['ombre'])
    p.peindre(d_, MAIN['clair'])
    dent = np.array(marche(rng, p.w, (2, 5), 1, 0, 2))[None, :]
    neige = descendre(m, 4) | (descendre(m, 6) & (dent > 0))
    p.peindre(neige & (vv < LAC_EAU - 3), MAIN['neige'])
    _, nb, _, _ = bords(neige & (vv < LAC_EAU - 3))
    p.peindre(nb & m, MAIN['neige_o'])
    # Ourlet de glace au contact de l'eau.
    p.rect(int(cu - largeur / 2) + 2, LAC_EAU - 1, int(cu + largeur / 2) - 2, LAC_EAU, MAIN['neige_o'])
    reflet(p, m, LAC_EAU, {tuple(MAIN['corps']): REFLET_MAIN['corps'], tuple(MAIN['ombre']): REFLET_MAIN['ombre'],
                           tuple(MAIN['clair']): REFLET_MAIN['corps'], tuple(MAIN['neige']): REFLET_MAIN['neige'],
                           tuple(MAIN['neige_o']): REFLET_MAIN['ombre']}, hauteur, seed)


def lac():
    fx, fy = lieu.PLANS['lac']
    u0, v0, u1, v1 = etendue(fx, fy)
    p = Plan('lac', u0, v0, u1, v1)
    rng = random.Random(31)
    uu, vv = p.grille()
    # Eau : bandes du lointain (clair) au proche (plus sombre), limites en paliers.
    limites = [LAC_EAU, LAC_EAU + 14, LAC_EAU + 40, LAC_EAU + 80, LAC_EAU + 140]
    bande = np.full(vv.shape, -1)
    for i, lim in enumerate(limites):
        prof = np.array(marche(rng, p.w, (20, 60), 1, -1, 1)) if i else np.zeros(p.w, int)
        bande += (vv >= lim + prof[None, :]).astype(int)
    for i, col in enumerate(EAU_LAC):
        p.peindre(bande == i, col)
    # Rive lointaine : un trait sombre en paliers, neige au-dessus par endroits.
    prof = np.array(marche(rng, p.w, (18, 70), 1, -2, 0))
    for j in range(p.w):
        v = LAC_EAU - 1 + prof[j]
        p.a[v - v0, j] = RIVE_LOIN
        if prof[j] < -1:
            p.a[v - v0 + 1, j] = RIVE_LOIN
    # Reflets de la chaîne : larges taches plus sombres juste sous la rive (lignes sautées).
    for k in range(1, 22):
        if k % 3 == 0:
            continue
        v = LAC_EAU + k
        for j in range(p.w):
            if prof[j] < -1 and (j // 37 + k // 7) % 3 == 0:
                p.a[v - v0, j] = EAU_LAC[1] if k < 12 else EAU_LAC[2]
    oiseaux, cretes = main_geante(p)
    # Fragments d'autres dormeurs : une épaule près du départ, trois jointures plus loin.
    fragment(p, 260, 96, 30, 61)
    fragment(p, 820, 120, 22, 62, nb_bosses=3)
    fragment(p, 2050, 70, 16, 63)
    # Tirets de reflet sous le soleil, animés par le jeu : (dy, largeur, décalage, phase).
    rng2 = random.Random(77)
    reflets = []
    for k in range(9):
        dy = 3 + k * 6 + rng2.randint(0, 3)
        reflets.append([dy, 4 + k * 2 + rng2.randint(0, 4), rng2.randint(-8, 8), round(rng2.random(), 3)])
    return p.enregistrer(fx, fy, eau=LAC_EAU, oiseaux=oiseaux, reflets=reflets, cretes=cretes)


# ---- Digue en ruine (plan intermédiaire) ----------------------------------------
DIGUE_EAU = -76


def colonne(p, u, top, largeur, seed, base=-150):
    rng = random.Random(seed)
    m = p.rect_m(u, top, u + largeur, base)
    for k in range(largeur):
        cut = int(abs(k - largeur * .6) * .35) + (2 if k % 7 == 0 else 0)
        m[max(0, top - p.v0): max(0, top - p.v0) + cut, u - p.u0 + k] = False
    p.peindre(m, DIGUE['corps'])
    uu, vv = p.grille()
    p.peindre(m & (uu < u + 3), DIGUE['ombre'])
    p.peindre(m & (uu == u + 9), DIGUE['ombre'])
    p.peindre(m & (uu >= u + largeur - 2), DIGUE['clair'])
    for v in range(top + 24 + rng.randint(0, 8), base, 28):
        p.peindre(m & (vv == v) & (uu > u + 2), DIGUE['joint'])
    neige = descendre(m, 4)
    p.peindre(neige, DIGUE['neige'])
    _, nb, _, _ = bords(neige)
    p.peindre(nb, DIGUE['neige_o'])
    return m


def digue():
    fx, fy = lieu.PLANS['digue']
    u0, v0, u1, v1 = etendue(fx, fy)
    p = Plan('digue', u0, v0, u1, v1)
    rng = random.Random(41)
    uu, vv = p.grille()
    total = np.zeros((p.h, p.w), bool)
    E = DIGUE_EAU
    # Le môle : bas, long, ajouré de deux petites arches, extrémités effondrées.
    mole = [(1640, E + 40), (1640, -118), (1652, -118), (1652, -130), (1666, -130), (1666, -140),
            (1902, -140), (1906, -146), (1990, -146), (1994, -140), (2040, -140), (2040, -132),
            (2050, -132), (2050, -122), (2060, -122), (2060, E + 40)]
    m = p.masque(mole) & (vv <= E)
    for (a, w) in [(1720, 26), (1800, 26)]:
        cu = a + w / 2
        ouv = ((uu - cu) / (w / 2)) ** 2 + ((vv - (E + 2)) / 30) ** 2 <= 1
        m &= ~ouv
    p.peindre(m, DIGUE['corps'])
    for k, v in enumerate(range(-128, E, 15)):
        p.peindre(m & (vv == v) & ((uu + k * 31) % 97 < 64), DIGUE['joint'])
    _, bm, gch, dr = bords(m)
    p.peindre(dr | (np.roll(dr, -1, 1) & m), DIGUE['clair'])
    p.peindre(gch | (np.roll(gch, 1, 1) & m), DIGUE['ombre'])
    # Dessous des petites arches : une ligne d'ombre.
    p.peindre(bm & (vv < E - 1), DIGUE['joint'])
    total |= m
    # Colonnade sur le môle : même rythme que les doigts (période 31 px).
    for i, (u, top) in enumerate([(1876, -222), (1907, -244), (1938, -232), (1969, -212)]):
        total |= colonne(p, u, top, 24, 80 + i, base=-146)
    for i, (u, top) in enumerate([(1700, -184), (1752, -168)]):
        total |= colonne(p, u, top, 22, 90 + i, base=-140)
    neige = descendre(m, 5)
    p.peindre(neige & m, DIGUE['neige'])
    _, nb, _, _ = bords(neige & m)
    p.peindre(nb & m, DIGUE['neige_o'])
    # Près du départ : un tambour couché, à moitié dans l'eau.
    t = p.masque([(326, E), (326, E - 14), (330, E - 18), (368, E - 18), (372, E - 14), (372, E)])
    p.peindre(t, DIGUE['corps'])
    p.peindre(t & (uu < 331), DIGUE['ombre'])
    p.peindre(t & ((uu == 343) | (uu == 357)), DIGUE['joint'])
    p.peindre(descendre(t, 4), DIGUE['neige'])
    total |= t
    # Le col de sortie : deux éperons et un sentier enneigé qui s'y glisse.
    for (a, b, top) in [(3300, 3420, -240), (3470, 3600, -276)]:
        rm = p.masque([(a, E + 30), (a + 8, top + 40), (a + 26, top + 8), (a + 44, top),
                       (b - 40, top + 14), (b - 16, top + 52), (b, E + 30)]) & (vv <= E)
        p.peindre(rm, DIGUE['ombre'])
        p.peindre(rm & (uu > (a + b) / 2 + (vv - top) * .2), DIGUE['corps'])
        n = descendre(rm, 5)
        p.peindre(n, DIGUE['neige'])
        _, nb, _, _ = bords(n)
        p.peindre(nb & rm, DIGUE['neige_o'])
        total |= rm
    sentier = p.masque([(3405, E), (3436, -150), (3462, -186), (3476, -186), (3452, -150), (3424, E)])
    p.peindre(sentier & (vv <= E), DIGUE['neige_o'])
    reflet(p, total, E, {tuple(DIGUE[k]): REFLET_DIGUE for k in DIGUE}, 90, 43)
    return p.enregistrer(fx, fy, cretes=[[1920, -244, 5], [3530, -276, 7]])


# ---- Plan de jeu -----------------------------------------------------------------
def couvert(blocs, u, v):
    return any(b['l'] <= u < b['r'] and b['t'] <= v < b['b'] for b in blocs)


def neige_dessus(p, m, rng, epais=5, ruptures=True):
    """Bandeau de neige sur le dessus d'une masse : lisière en paliers, quelques ruptures."""
    uu, vv = p.grille()
    prof = np.array(marche(rng, p.w, (3, 9), 1, -1, 2))[None, :]
    zone = descendre(m, epais + 3)
    prof_px = np.zeros_like(vv)
    # Profondeur de chaque pixel sous le dessus de sa colonne.
    top = np.where(m.any(0), m.argmax(0), 0)
    haut = descendre(m, 1)
    depth = np.zeros(m.shape, int)
    cur = haut.copy()
    for k in range(epais + 4):
        depth[cur] = k
        nxt = np.roll(cur, 1, 0) & m
        nxt[0] = False
        cur = nxt & ~haut
    n = zone & (depth < epais + prof)
    if ruptures:
        trou = np.array(marche(rng, p.w, (10, 60), 1, 0, 1))[None, :] & (np.arange(p.w)[None, :] % 97 < 13)
        n &= ~((depth >= 2) & (trou > 0))
    p.peindre(n & (depth == 0), NEIGE['haut'])
    p.peindre(n & (depth > 0), NEIGE['corps'])
    bas = n & ~(np.roll(n, -1, 0))
    p.peindre(bas & (depth > 1), NEIGE['ombre'])
    return n


def schiste(p, m, rng, galets=False, falaise=False):
    """Schiste : masse calme et sombre, détails seulement près des arêtes."""
    uu, vv = p.grille()
    p.peindre(m, SCHISTE['corps'])
    rows = np.nonzero(m.any(1))[0]
    if not len(rows):
        return
    v_haut = rows[0] + p.v0
    # Profondeur sous le dessus : le cœur de la masse est plus sombre, d'un cran.
    p.peindre(m & (vv > v_haut + 64), SCHISTE['profond'])
    # Strates : longues, presque continues, de plus en plus espacées vers le bas.
    v = v_haut + 12
    pas = 9
    fin = v_haut + (520 if falaise else 60)
    while v < fin:
        u = p.u0 - rng.randint(0, 40)
        prof = 0
        while u < p.u0 + p.w:
            seg = rng.randint(60, 220)
            p.rect(u, v + prof, u + seg, v + prof + 1, SCHISTE['strate'])
            # La couche au-dessus de la strate prend un peu de lumière, par pans.
            if v < v_haut + 50 and rng.random() < .55:
                p.rect(u + 3, v + prof - 2, u + seg - 3, v + prof, SCHISTE['couche'])
            if falaise and rng.random() < .35 and seg > 50:
                # Une couche plus claire, en pan, sous la strate : la falaise se lit en feuillets.
                p.rect(u + 4, v + prof + 1, u + seg - 6, v + prof + rng.randint(4, 9), SCHISTE['couche'])
            u += seg + rng.randint(3, 10)
            prof = max(-2, min(2, prof + rng.choice([-1, 1])))
        pas = min(30, pas + rng.randint(2, 7))
        v += pas
    h, b, g, d = bords(m)
    lit = d.copy()
    cur = d.copy()
    for _ in range(2):
        cur = np.roll(cur, -1, 1) & m
        lit |= cur
    p.peindre(lit & (vv < v_haut + 90), SCHISTE['lit'])
    p.peindre(d & (vv < v_haut + 90), SCHISTE['arete'])
    p.peindre(g, SCHISTE['creux'])
    p.peindre(descendre(m, 10) & ~descendre(m, 7), SCHISTE['arete'])
    if galets:
        # Gros galets pris sous la neige, espacés : pas de semis régulier.
        u = p.u0 + rng.randint(10, 60)
        while u < p.u0 + p.w - 20:
            w, hh = rng.randint(10, 20), rng.randint(6, 9)
            top = v_haut + 2
            pm = p.masque([(u, top + hh), (u + 1, top + 3), (u + 3, top + 1), (u + 5, top), (u + w - 4, top),
                           (u + w - 1, top + 2), (u + w, top + hh)]) & m
            p.peindre(pm, SCHISTE['lit'])
            _, pb, pg, _ = bords(pm)
            p.peindre(pg | pb, SCHISTE['strate'])
            u += w + rng.randint(40, 130)


def appareil(p, m, rng, assise=18, joint_v=True, lit=True):
    """Pierre taillée : assises inégales, joints décalés, détail près du dessus seulement."""
    uu, vv = p.grille()
    p.peindre(m, PIERRE['corps'])
    rows = np.nonzero(m.any(1))[0]
    if not len(rows):
        return
    v_haut = rows[0] + p.v0
    v = v_haut + assise
    k = 0
    while v < v_haut + 150:
        h = assise + rng.choice([-4, 0, 0, 3, 6])
        p.rect(p.u0, v, p.u0 + p.w, v + 1, PIERRE['joint'])
        if joint_v:
            u = p.u0 + rng.randint(4, 40)
            while u < p.u0 + p.w:
                p.rect(u, v + 1, u + 1, v + h, PIERRE['joint'])
                w = rng.randint(30, 70)
                if lit and rng.random() < .3:
                    p.rect(u + 1, v + 1, u + w, v + 2, PIERRE['clair'])
                if rng.random() < .05:
                    p.rect(u + 1, v + 1, u + w, v + h, PIERRE['ombre'])
                u += w
        v += h
        k += 1
    p.peindre(m & (vv >= v_haut + 150), PIERRE['ombre'])
    h_, b_, g, d = bords(m)
    p.peindre(d | (np.roll(d, -1, 1) & m), PIERRE['clair'])
    p.peindre(g | (np.roll(g, 1, 1) & m), PIERRE['ombre'])


def fut(p, b, rng):
    """Fût brisé : cylindre en trois valeurs, deux cannelures, une cassure sous la neige."""
    m = p.rect_m(b['l'], b['t'], b['r'], b['b'])
    uu, vv = p.grille()
    w = b['r'] - b['l']
    x = uu - b['l']
    p.peindre(m, PIERRE['corps'])
    p.peindre(m & (x < w * .22), PIERRE['ombre'])
    p.peindre(m & (x < 2), PIERRE['creux'])
    p.peindre(m & (x >= w * .62) & (x < w * .8), PIERRE['clair'])
    p.peindre(m & (x >= w - 3), PIERRE['ombre'])
    for k in (.36, .5):
        p.peindre(m & (x == int(w * k)), PIERRE['ombre'])
    # Joints de tambours, irréguliers.
    v = b['t'] + 26 + rng.randint(0, 12)
    while v < b['b'] - 10:
        p.peindre(m & (vv == v) & (x > 1), PIERRE['joint'])
        v += rng.randint(30, 46)
    prof = marche(rng, w, (2, 5), 1, 0, 3)
    for k in range(w):
        p.point(b['l'] + k, b['t'] + 8 + prof[k], PIERRE['joint'])
    p.peindre(m & (vv >= b['b'] - 3), PIERRE['ombre'])
    return m


def arche(p, blocs, rng):
    cols = [b for b in blocs if b['m'] == 'arche']
    m = np.zeros((p.h, p.w), bool)
    for b in cols:
        m |= p.rect_m(b['l'], b['t'], b['r'], b['b'])
    uu, vv = p.grille()
    a0, a1 = lieu.ARCHE
    cu = (a0 + a1) / 2
    p.peindre(m, PIERRE['corps'])
    # Écoinçons : assises horizontales au-dessus de l'anneau des claveaux.
    ext = np.array([lieu.intrados(u) - 24 for u in range(p.u0, p.u0 + p.w)])[None, :]
    spandrel = m & (vv < ext)
    for v in range(lieu.PONT + 16, lieu.EAU, 16):
        p.peindre(spandrel & (vv == v), PIERRE['joint'])
    # Anneau des claveaux : joints rayonnants depuis le centre de l'ellipse.
    anneau = m & (vv >= ext)
    p.peindre(anneau & (vv < ext + 2), PIERRE['joint'])
    ang = np.arctan2(lieu.EAU - vv, (uu - cu) * 1.2)
    k = np.floor(ang / (math.pi / 15))
    joint = anneau & (k != np.roll(k, 1, 1))
    p.peindre(joint, PIERRE['joint'])
    p.peindre(anneau & ~joint & ((k % 2) == 0) & (vv < ext + 6), PIERRE['clair'])
    # Dessous de l'arche : ombre sur 4 px le long de l'intrados en escalier, arête sombre.
    _, bas, _, _ = bords(m)
    ombre = np.zeros_like(m)
    cur = bas.copy()
    for _ in range(5):
        ombre |= cur
        cur = np.roll(cur, -1, 0) & m
    p.peindre(ombre, PIERRE['ombre'])
    p.peindre(bas, PIERRE['creux'])
    # Glaçons rares sous la clef : turquoise, un ou deux pixels de large.
    for (du, lg) in [(-22, 5), (-9, 9), (-4, 4), (7, 7), (19, 4)]:
        u = int(cu + du)
        v = int(math.floor(max(lieu.intrados(u), lieu.intrados(u + 2))))
        for j in range(lg):
            p.point(u, v + j, GLACE['clair'] if j < lg - 2 else GLACE['fonce'])
            if j < lg // 2 and lg > 6:
                p.point(u + 1, v + j, GLACE['fonce'])
    return m


def eau_jeu(p, blocs, rng, haut):
    """Anses et chenal : eau sombre, reflets des berges et de l'arche, lignes sautées."""
    uu, vv = p.grille()
    E = lieu.EAU
    for e in lieu.EAUX:
        l, r = e
        m = p.rect_m(l, E, r, p.v0 + p.h) & ~haut
        p.peindre(m, EAU_JEU['corps'])
        p.peindre(m & (vv > E + 60), EAU_JEU['fond'])
        p.peindre(m & (vv == E), EAU_JEU['surface'])
        # Reflets du ciel : longs tirets roses sous la surface, de plus en plus rares.
        for k in range(2, 40, 3):
            for _ in range(max(0, 3 - k // 12)):
                a = rng.randint(l, r - 10)
                w = rng.randint(4, 16 - k // 4)
                p.peindre(m & (vv == E + k) & (uu >= a) & (uu < a + w), EAU_JEU['tiret'] if k < 14 else EAU_JEU['ciel'])
    # Miroir des masses voisines (arche, berges) sous la surface.
    eau_m = np.zeros((p.h, p.w), bool)
    for l, r in lieu.EAUX:
        eau_m |= p.rect_m(l, E + 1, r, p.v0 + p.h)
    y0 = E - p.v0
    for k in range(1, 150):
        src, dst = y0 - k, y0 + k
        if src < 0 or dst >= p.h:
            break
        if k % 3 == 0:
            continue
        dx = rng.choice([-1, 0, 0, 1]) if k > 6 else 0
        solid = np.roll(haut[src], dx)
        p.a[dst][eau_m[dst] & solid] = EAU_JEU['reflet']
    # Lèvre de glace turquoise : là où l'eau touche une berge, un trait de 2 px.
    for l, r in lieu.EAUX:
        for (u, s) in [(l, 1), (r - 1, -1)]:
            if couvert(blocs, u - s, E - 1):
                for j in range(6 if s > 0 else 4):
                    p.point(u + s * j, E, GLACE['clair'])
                    if j < 3:
                        p.point(u + s * j, E + 1, GLACE['fonce'])
    return eau_m


def pin(p, u, v, rng):
    """Pin plié par le vent : fût penché vers l'est, branches du côté sous le vent."""
    tronc = []
    for k in range(0, 94):
        x = u + int((k / 94) ** 1.7 * 28)
        ep = 4 if k < 26 else 3 if k < 60 else 2
        p.rect(x - 1, v - k - 1, x - 1 + ep, v - k, PIN['fut'])
        tronc.append((x, v - k))
    uu, vv = p.grille()
    masses = []
    # Étages : des branches qui partent du fût et filent vers l'est, irrégulières.
    for (k, w, h, chute) in [(40, 30, 6, 3), (52, 44, 8, 5), (64, 40, 8, 4), (76, 34, 7, 3), (86, 24, 6, 2), (93, 12, 4, 1)]:
        x, y = tronc[min(k, len(tronc) - 1)]
        pts = [(x - 3, y + 1)]
        n = max(6, w // 3)
        for j in range(1, n + 1):
            t = j / n
            haut = y - h * (1 - t) ** .5 * (0.6 + .4 * math.sin(t * 9 + k)) + chute * t * t
            pts.append((round(x - 3 + w * t), round(haut - (1 if j % 3 == 0 else 0))))
        for j in range(n, -1, -1):
            t = j / n
            bas = y + 2 + chute * t * t + (2 if j % 2 else 0) * (t > .2)
            pts.append((round(x - 3 + w * t), round(bas)))
        m = p.masque(pts)
        p.peindre(m, PIN['aiguille'])
        masses.append((m, x - 3, y, w, h))
    for m, x, y, w, h in masses:
        hh, _, _, _ = bords(m)
        p.peindre(hh & (uu > x + w * .35), PIN['aiguille_c'])
        # Neige en coussinets courts, posés sur le dessus, jamais en barres.
        cols = np.nonzero(hh.any(0))[0]
        if len(cols) < 6:
            continue
        for frac, lg in ((.2, 4), (.55, 6)):
            j = cols[int(len(cols) * frac)]
            for k in range(lg):
                jj = min(j + k, p.w - 1)
                ys = np.nonzero(hh[:, jj])[0]
                if len(ys):
                    p.a[ys[0], jj] = PIN['neige']
                    if 0 < k < lg - 1:
                        p.a[ys[0] - 1, jj] = PIN['neige']
    return tronc[-1]


def roseaux(p, u0, u1, v, rng, dens=3):
    for u in range(u0, u1, dens):
        if rng.random() < .35:
            continue
        h = rng.randint(7, 17)
        pench = rng.random() * .3 + .1
        for k in range(h):
            x = u + int(k * k * pench / h)
            col = ROSEAU['fonce'] if k < h * .4 else ROSEAU['corps']
            p.point(x, v - k - 1, col)
        x = u + int(h * pench)
        if rng.random() < .5:
            p.point(x, v - h - 1, ROSEAU['clair'])
            p.point(x, v - h - 2, ROSEAU['clair'])


def jeu():
    fx, fy = lieu.PLANS['jeu']
    u0, u1 = lieu.DECOR
    p = Plan('jeu', u0, -440, u1, 300)
    rng = random.Random(101)
    blocs = lieu.blocs()
    terrain = [b for b in blocs if b['m'] not in ('arche', 'fut')]
    haut = np.zeros((p.h, p.w), bool)
    bas_img = p.v0 + p.h
    for b in terrain:
        q = Plan('bloc', max(b['l'], p.u0), b['t'], min(b['r'], p.u0 + p.w), min(b['b'], bas_img))
        m = np.ones((q.h, q.w), bool)
        if b['m'] in ('schiste', 'galet'):
            schiste(q, m, rng, galets=b['m'] == 'galet', falaise=b['t'] < -190)
        else:
            appareil(q, m, rng, assise=18 if b['m'] != 'marche' else 14)
        ep = 6 if b['m'] in ('schiste',) else 4 if b['m'] == 'galet' else 5
        neige_dessus(q, m, random.Random(b['l']), epais=ep, ruptures=b['m'] != 'marche')
        if b['m'] == 'marche':
            # Marches rongées : nez usé, plus sombre, sous la neige.
            for k in range(6):
                q.point(b['r'] - 1 - k // 2, b['t'] + 6 + k, PIERRE['creux'])
        p.coller(q)
        haut |= p.rect_m(b['l'], b['t'], b['r'], b['b'])
    for b in blocs:
        if b['m'] == 'fut':
            q = Plan('fut', b['l'], b['t'], b['r'], b['b'])
            m = fut(q, b, rng)
            neige_dessus(q, m, random.Random(b['l']), epais=6, ruptures=False)
            p.coller(q)
            haut |= p.rect_m(b['l'], b['t'], b['r'], b['b'])
    a0, a1 = lieu.ARCHE
    q = Plan('arche', a0, lieu.PONT, a1, lieu.EAU + 1)
    am = arche(q, blocs, rng)
    neige_dessus(q, am, random.Random(7), epais=5)
    p.coller(q)
    for b in blocs:
        if b['m'] == 'arche':
            haut |= p.rect_m(b['l'], b['t'], b['r'], b['b'])
    eau_jeu(p, blocs, rng, haut)
    immerger(p, terrain)
    # Pin plié sur le belvédère, côté arche : la main reste dégagée à droite.
    pin(p, 2786, lieu.PONT, rng)
    # Roseaux secs : la grève, les rives du gué.
    roseaux(p, 300, 470, 0, random.Random(3))
    roseaux(p, 3460, 3536, 0, random.Random(4), 4)
    roseaux(p, 4166, 4230, 0, random.Random(5), 4)
    # Empreintes vers le col : paires de points dans la neige.
    for i, u in enumerate(range(4236, 4418, 15)):
        p.point(u + (i % 2) * 3, 2 if i % 2 else 1, NEIGE['ombre'])
        p.point(u + (i % 2) * 3 + 1, 2 if i % 2 else 1, NEIGE['ombre'])
    for u in range(4428, 4540, 15):
        p.point(u, -55, NEIGE['ombre'])
        p.point(u + 1, -55, NEIGE['ombre'])
    rgb = lambda k: '#%02x%02x%02x' % k[:3]
    return p.enregistrer(fx, fy, dessous=rgb(SCHISTE['corps']), miroir=rgb(EAU_JEU['reflet']),
                         ombre=rgb(c('#3c3f8e')), cretes=[[3110, lieu.PONT + 1, 2], [2118, -231, 11]])


def devant():
    fx, fy = lieu.PLANS['devant']
    u0, v0, u1, v1 = etendue(fx, fy)
    p = Plan('devant', u0, 60, u1, 260)
    # Rares blocs sombres au ras du bas du cadre, sur la grève, loin des réceptions.
    for (a, w, h) in [(560, 130, 24), (5560, 170, 30)]:
        top = 118 - h
        pts = [(a, 140), (a + 6, top + 8), (a + 14, top + 2), (a + 30, top), (a + w - 34, top + 3),
               (a + w - 12, top + 10), (a + w, 140)]
        m = p.masque(pts)
        p.peindre(m, DEVANT['corps'])
        hh, _, _, _ = bords(m)
        p.peindre(hh, DEVANT['bord'])
    return p.enregistrer(fx, fy)


def croquis(plans):
    """Coupe de travail : hauteurs et distances du plan de jeu, à l'échelle 1/4."""
    blocs = lieu.blocs()
    k = .25
    W, H = int((lieu.DECOR[1] - lieu.DECOR[0]) * k) + 40, 200
    im = Image.new('RGB', (W, H), (246, 240, 236))
    d = ImageDraw.Draw(im)
    X = lambda u: int((u - lieu.DECOR[0]) * k) + 20
    Y = lambda v: int(v * k) + 140
    for l, r in lieu.EAUX:
        d.rectangle((X(l), Y(lieu.EAU), X(r), Y(160)), fill=(150, 170, 214))
    for b in blocs:
        col = (60, 70, 150) if b['m'] in ('schiste', 'galet') else (110, 96, 170)
        d.rectangle((X(b['l']), Y(b['t']), max(X(b['l']), X(b['r']) - 1), Y(min(b['b'], 160))), fill=col)
    d.line((X(lieu.DEPART), Y(-30), X(lieu.DEPART), Y(0)), fill=(200, 60, 60), width=2)
    d.line((X(lieu.SORTIE), Y(-150), X(lieu.SORTIE), Y(-112)), fill=(200, 60, 60), width=2)
    for b in lieu.TERRAIN[1:-1]:
        d.text((X(b[0]) + 2, Y(b[2]) - 12), str(-b[2]), fill=(40, 40, 40))
    im.save(SORTIE / 'coupe.png')


def profil(rng, n, amplitude, rugosite=.55, pas=64):
    """Ligne de crête par déplacement du point milieu, puis quantifiée en paliers."""
    pts = {0: 0.0, n: 0.0}
    a = amplitude
    taille = 1
    while taille < n:
        taille *= 2
    pts = [0.0] * (taille + 1)
    pts[0] = rng.uniform(-a, a)
    pts[taille] = rng.uniform(-a, a)
    seg = taille
    while seg > 1:
        for i in range(0, taille, seg):
            pts[i + seg // 2] = (pts[i] + pts[i + seg]) / 2 + rng.uniform(-a, a)
        a *= rugosite
        seg //= 2
    return np.array(pts[:n])


def contour_doigt(u, v_base, w, lg, inc, eff=.8):
    """Doigt dressé : s'affine vers le bout, léger renflement aux articulations."""
    g, d = [], []
    for k in range(lg + 1):
        t = k / lg
        ww = w * (1 - (1 - eff) * t)
        bosse = 1 if abs(t - .36) < .03 or abs(t - .68) < .03 else 0
        reste = lg - k
        arr = [6, 4, 3, 2, 1, 1, 0][reste] if reste < 7 else 0
        x = u + inc * k + (w - ww) / 2
        g.append((round(x + arr - bosse), v_base - k))
        d.append((round(x + ww - arr + bosse), v_base - k))
    return g + d[::-1]


def touffe(p, u, v, w, h, rng, col):
    """Masse d'aiguilles : silhouette hérissée, bord inférieur qui pend."""
    pts = []
    n = max(6, w // 3)
    for k in range(n + 1):
        x = u + k * w / n
        haut = v - h * max(0.0, math.sin(math.pi * k / n)) ** .7 - (rng.randint(0, 2) if 0 < k < n else 0)
        pts.append((round(x), round(haut)))
    for k in range(n, -1, -1):
        x = u + k * w / n
        pts.append((round(x), round(v + (2 if k % 2 else 0) + (1 if 0 < k < n else 0))))
    m = p.masque(pts)
    p.peindre(m, col)
    return m


def immerger(p, blocs):
    """Les pierres du gué et les culées plongent : sous la surface, on voit l'eau."""
    E = lieu.EAU
    for b in blocs:
        bordee = [e for e in lieu.EAUX if e[1] == b['l'] or e[0] == b['r']]
        if not bordee or b['m'] == 'arche':
            continue
        isolee = len(bordee) == 2
        l, r = b['l'], b['r']
        if not isolee:
            # Une berge : seule une bande de 6 px au ras de l'eau se fond dans le reflet.
            continue
        p.rect(l, E + 1, r, p.v0 + p.h, EAU_JEU['corps'])
        p.rect(l, E + 61, r, p.v0 + p.h, EAU_JEU['fond'])
        p.rect(l, E, r, E + 1, EAU_JEU['surface'])
        # Silhouette immergée de la pierre : un ton, lignes sautées, qui s'efface.
        for k in range(1, 14):
            if k % 3 == 0:
                continue
            retrait = k // 4
            p.rect(l + retrait, E + k, r - retrait, E + k + 1, EAU_JEU['reflet'])
        # Lèvre de glace autour de la pierre, au ras de l'eau.
        p.rect(l - 3, E, l + 2, E + 1, GLACE['clair'])
        p.rect(r - 2, E, r + 3, E + 1, GLACE['clair'])
        p.rect(l - 1, E + 1, l + 1, E + 2, GLACE['fonce'])


if __name__ == '__main__':
    plans = {}
    choix = sys.argv[1:]
    ancien = SORTIE / "plans.json"
    if ancien.exists():
        plans.update({k: v for k, v in json.loads(ancien.read_text()).items() if (SORTIE / f"{k}.png").exists()})
    for f in (ciel, lointains, chaine, lac, digue, jeu):
        if choix and f.__name__ not in choix:
            continue
        info = f()
        nom = f.__name__ if f.__name__ != 'lointains' else 'loin'
        plans[nom] = info
        print(nom, info['w'], '×', info['h'])
    (SORTIE / 'plans.json').write_text(json.dumps(plans, separators=(',', ':')))
    croquis(plans)
