"""Le Village, posé à même la terre et serré autour de son Grand Poêle (docs/direction-decors.md).

    python chapitre/peindre_village.py        (depuis work/, écrit dans chapitre/peint/)

Tout compte en pixels de l'image (unités du moteur ÷ 2). Un plan n'a que trois tons, plus un reflet : la profondeur
vient de l'écart entre les plans, pas du détail. Les appuis viennent de lieux/01-village.json et ne bougent pas.
Le jeu (chapitre_peint.js) assemble les plans et anime ce qui vit entre eux.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent/'vallee')]
from trame import Toile, VIDE, bruit

SORTIE = ICI/'peint'
# Tons d'un plan : creux, ombre, jour, reflet, neige, neige à l'ombre.
CREUX, OMBRE, JOUR, REFLET, NEIGE, NEIGE_O = range(6)
FEU_O, FEU, FEU_C, ROUGE_O, ROUGE, ECRU, ECRU_O, PEAU, BRAISE = range(6, 15)
ACCENTS = ['#a65f38', '#efa654', '#ffe6ae', '#683736', '#a35246', '#cfc3ae', '#9b8d80', '#c99c80', '#452726']
# Matières des façades : ombre, jour, reflet. La pierre porte, le bois monte, le reste vient des ruines ; la brique est réservée au feu.
MATIERES = {'bois': ['#43332f', '#624a40', '#a28465'], 'gris': ['#4b4445', '#6d615c', '#a69686'], 'brique': ['#4e312e', '#6e463b', '#b08062'], 'ocre': ['#665140', '#8c7050', '#c8a97c'],
            'vert': ['#3a4642', '#526258', '#8fa089'], 'cuivre': ['#643f31', '#965f41', '#d79c6c'], 'bleu': ['#3d4757', '#576477', '#9aa6b2'], 'pierre': ['#463d3f', '#5e5151', '#9b8878'],
            'chaux': ['#887b72', '#b9ab9b', '#ddd0bd'], 'rose': ['#80615a', '#ae877a', '#d3b3a0'], 'azur': ['#5b6a77', '#82939d', '#b3c0c3'], 'miel': ['#80663f', '#b18f5c', '#d8bb88'], 'clair': ['#6d6563', '#938986', '#bdb3a9'],
            'tuile': ['#5e322e', '#8c493c', '#bd7560'], 'ardoise': ['#33415a', '#4b5f7e', '#7f96ae'], 'chaume': ['#6f573c', '#9b7d54', '#c8a97a'], 'mousse': ['#3c4c40', '#5a6d58', '#8d9f7f'],
            'loin_r': ['#6b5355', '#8b6d69', '#5f3f41'], 'loin_b': ['#525c6a', '#717d89', '#434f64'], 'loin_o': ['#70624f', '#907f65', '#5d4f3d'],
            'moutarde': ['#855e2a', '#b9873d', '#dfb86c'], 'prune': ['#4a3145', '#6d4a63', '#9d7a90'], 'sarcelle': ['#28525a', '#3f7b7f', '#7dada7']}
MAT = {}
for _n, _c in MATIERES.items():
    MAT[_n] = [len(ACCENTS)+6+q for q in range(3)]; ACCENTS += _c
FEUILLE_O, FEUILLE, FEUILLE_C, EAU_O, EAU, EAU_C, CHAUD, CHAUD_O = range(len(ACCENTS)+6, len(ACCENTS)+14)
ACCENTS += ['#3c5138', '#66824a', '#a9b868', '#2f6468', '#55989a', '#bfe3d3', '#e8cda8', '#93705a']
CIEL_H, CIEL_B, AIR = '#a7b5c2', '#eee0cf', '#e2d8ce'
TONS = {
    'couronne': ['#b2a5a6', '#b5a9aa', '#c0b4b2', '#fff1d3', '#fff6e0', '#dccfc8'],
    'colosses': ['#b5b3b9', '#bcb9bd', '#c9c2c1', '#dfd3c9', '#ecdfd0', '#d2c8c3'],
    'cite':     ['#a39ea6', '#aea6ab', '#bcb0b0', '#d3c2b6', '#e4d2c2', '#c8b7b0'],
    'ruines':   ['#857b85', '#91858c', '#a2938f', '#c3ada0', '#e0cab7', '#b9a499'],
    'arriere':  ['#584a52', '#68575c', '#80706d', '#ae9785', '#e9dfd4', '#b9aaa5'],
    'muraille': ['#4d4147', '#5d5053', '#716260', '#97836f', '#cfc4b9', '#a89b95'],
    'bourg':    ['#251a20', '#3a2c30', '#54413f', '#9c7d64', '#eee8df', '#b8aaa8'],
    'tour':     ['#4a434e', '#5b5159', '#72635f', '#a88e7c', '#e8d3bd', '#a8958c'],
    'village':  ['#251a20', '#3a2c30', '#54413f', '#9c7d64', '#eee8df', '#b8aaa8'],
    'sol':      ['#251a1e', '#392a2c', '#4e3b38', '#876a55', '#f0eae1', '#baaca9'],
    'voute':    ['#1a1318']*6,
}
FEUX, FUMEES, GENS, BALISES, TISSUS, VAPEURS = [], [], [], [], [], []
FEUX_BOURG = []


def rvb(c):
    return np.array([int(c[i:i+2], 16) for i in (1, 3, 5)], float)


def alea(g):
    return np.random.default_rng(abs(int(g)))


# ---- La facture ---------------------------------------------------------------------
def tour(t, x, w, haut, bas, g, jour=.55, etage=(7, 13), usure=1., penche=0., trous=.3, neige=True, cime=True):
    """Une masse des références : deux pans à la limite brisée, des étages dits par quelques tirets, des bords rongés,
    et le ciel au travers. L'intérieur reste calme. x : axe ; w : demi-largeur. Peinte droite, puis couchée d'un bloc."""
    r = alea(g)
    H = bas-haut
    s = Toile(-w-14, -H-30, w+14, 6)
    y, lim, manque = -H, round(-w+2*w*jour), 0
    gauche = r.random() < .5                                            # le côté qui a cédé, en haut
    while y < 6:
        h = int(r.integers(*etage))
        k = (y+H)/max(1, H)
        manque = int(w*.8*max(0, 1-k*6)*r.uniform(.3, 1.)*usure) if cime else 0
        a = -w+int(r.integers(0, 2+round(usure)))+(manque if gauche else 0)
        b = w-int(r.integers(0, 2+round(usure)))-(0 if gauche else manque)
        lim = int(np.clip(lim+r.integers(-2, 3), -w*.5, w*.6))
        s.boite(OMBRE, a, y, b-a, h)
        s.boite(JOUR, a, y, max(0, lim-a), h)
        for q in range(0, h, 3):                                        # la limite avance par paquets, jamais droite
            d = int(r.integers(-2, 3))
            s.boite(JOUR if d > 0 else OMBRE, lim+min(0, d), y+q, abs(d), 3)
        # Plancher : une ombre longue, un reflet en tirets près du jour, une dalle qui dépasse.
        if r.random() < .8:
            u = a+int(r.integers(0, max(1, w//2)))
            s.boite(OMBRE, u, y+h-1, int(r.integers(w//2, max(w//2+1, w+4))), 1)
        if r.random() < .55:
            u = a-int(r.integers(0, 2))
            for _ in range(int(r.integers(1, 4))):
                l = int(r.integers(2, 6)); s.boite(REFLET, u, y, l, 1); u += l+int(r.integers(1, 3))
        if r.random() < .35*usure:
            l = int(r.integers(2, 4+w//5))
            c = a-l if r.random() < .55 else b
            s.boite(JOUR if c < 0 else OMBRE, c, y, l, 1+(r.random() < .3))
            if r.random() < .5:
                s.boite(OMBRE, c+(0 if c < 0 else l-1), y+1, 1, int(r.integers(2, 6)))
        if r.random() < trous and b-a > 9 and h > 6:                      # le ciel passe, par petits groupes
            u = int(r.integers(a+2, max(a+3, b-9)))
            for _ in range(int(r.integers(2, 5))):
                l = int(r.integers(1, 4))
                if u+l < b-1:
                    s.boite(VIDE, u, y+2, l, int(r.integers(2, 4)))
                u += l+1
        elif r.random() < .22 and b-lim > 6:
            s.boite(CREUX, lim+2, y+2, int(r.integers(2, max(3, b-lim-2))), h-3)
        y += h
    haut_ = np.where((s.a != VIDE).any(0), (s.a != VIDE).argmax(0), 10**6)
    for _ in range(1+w//9 if cime else 0):                              # fers et mâts au sommet
        u = int(r.integers(4, s.w-4))
        if haut_[u] < 60:
            l = int(r.integers(3, 6+w//3)); s.a[max(0, haut_[u]-l):haut_[u]+1, u] = OMBRE
    if r.random() < .7:                                                 # une conduite détachée du mur
        c, v, l = (w+2)*(1 if r.random() < .6 else -1), int(-H*r.uniform(.55, .9)), int(H*r.uniform(.15, .4))
        s.boite(OMBRE, c, v, 1, l); s.boite(OMBRE, min(c, c-2*np.sign(c)), v, 3, 1); s.boite(OMBRE, min(c, c-2*np.sign(c)), v+l, 3, 1)
    if neige:
        poudrer(s, g)
    coucher(t, s, x, bas, penche)


def poudrer(s, g, mini=3, part=.8):
    """La neige n'est qu'un trait clair sur ce qui regarde le ciel, interrompu, doublé d'ombre."""
    r = alea(g+99)
    P = s.a != VIDE
    H = P.copy(); H[1:] &= ~P[:-1]; H[:-2] &= P[1:-1] & P[2:]; H[0] = False
    for j, i in zip(*np.nonzero(H)):
        if i and H[j, i-1]:
            continue
        n = 1
        while i+n < s.w and H[j, i+n]:
            n += 1
        if n >= mini and r.random() < part:
            s.a[j, i:i+n] = NEIGE
            if n > 5 and j+1 < s.h:
                a = int(r.integers(0, n//2)); s.a[j+1, i+a:i+a+int(r.integers(n//3, n))] = NEIGE_O


def coucher(t, s, x, y, ang=0.):
    """Pose une toile, tournée autour de son pied, au plus proche pixel."""
    if not ang:
        s.l, s.t = s.l+round(x), s.t+round(y); t.coller(s); return
    c, d = math.cos(ang), math.sin(ang)
    gx, gy = t.grille()
    u, v = gx-x, gy-y
    a, b = np.floor(u*c+v*d+.5).astype(int)-s.l, np.floor(-u*d+v*c+.5).astype(int)-s.t
    ok = (a >= 0) & (a < s.w) & (b >= 0) & (b < s.h)
    m = np.where(ok, s.a[np.clip(b, 0, s.h-1), np.clip(a, 0, s.w-1)], VIDE)
    t.a[m != VIDE] = m[m != VIDE]


def treillis(t, x0, y0, x1, y1, h, pas, c=OMBRE, casse=()):
    """Tablier : deux longerons, des croisillons, et des manques."""
    n = max(1, round(abs(x1-x0)/pas))
    for i in range(n):
        if i in casse:
            continue
        a, b = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n
        p, q = y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n
        t.trait(c, [(a, p), (b, q)], 2); t.trait(c, [(a, p+h), (b, q+h)], 1)
        t.trait(c, [(a, p), (a, p+h)], 1); t.trait(c, [(a, p+h), (b, q)] if i % 2 else [(a, p), (b, q+h)], 1)


def fenetre(t, x, y, n=1, pas=4, w=2, h=3, force=.5, r=12):
    for i in range(n):
        t.boite(FEU, x+i*pas, y, w, h); t.boite(FEU_C, x+i*pas, y+1, max(1, w-1), max(1, h-2))
    FEUX.append([x+((n-1)*pas+w)/2, y+h/2, r+n*3, force])


def lanterne(t, x, y, l=4, r=24, force=.8):
    t.boite(CREUX, x, y, 1, l); t.boite(CREUX, x-1, y+l, 3, 1)
    t.boite(FEU, x-1, y+l+1, 3, 3); t.boite(FEU_C, x, y+l+1, 1, 3); t.boite(CREUX, x-1, y+l+4, 3, 1)
    FEUX.append([x+.5, y+l+2.5, r, force])


def mat(t, x, y, h, c=OMBRE, balise=False, bras=0):
    t.boite(c, x, y-h, 1, h)
    for i in range(bras):
        l = 5-i; t.boite(c, x-l//2, y-h+3+i*4, l, 1)
    if balise:
        BALISES.append([x, y-h-1, len(BALISES)*1.7])


# ---- Les plans du fond ----------------------------------------------------------------
def nuages(t, x, y, w, h, g, c):
    """Des nuages bourgeonnants, à plat, comme ceux de l'anneau brisé."""
    r = alea(g); gx, gy = t.grille(); m = np.zeros(gx.shape, bool)
    for _ in range(int(w/3)):
        u = r.uniform(-1, 1); haut = h*(1-abs(u)**1.5)*r.uniform(.45, 1)
        R = r.uniform(5, 13)*(1-.5*abs(u))
        m |= (np.hypot(gx-x-u*w/2, (gy-y+haut)*1.15) < R)
        m |= (np.abs(gx-x-u*w/2) < R*.9) & (gy > y-haut)
    m &= gy < y+60
    t.a[m] = c


def colosses():
    """Presque de l'air : le mont de la Couronne, une épave tombée du ciel, des fûts qui pendent dans les nuées."""
    t = Toile(-140, -190, 640, 170); r = alea(2)
    nuages(t, 20, 30, 190, 92, 3, REFLET); nuages(t, 430, 26, 260, 118, 4, REFLET); nuages(t, 250, 46, 200, 50, 5, NEIGE)
    # Le mont : une seule arête franche, un pan d'ombre.
    xs = np.arange(t.l, t.l+t.w)
    pts = [(-140, 110), (0, 72), (52, 44), (84, 34), (112, 2), (128, -8), (146, -34), (158, -38), (166, -30), (180, -26), (204, 6), (226, 14), (262, 46), (330, 66), (640, 110)]
    h = np.rint(np.interp(xs, *zip(*pts))+2.6*bruit(xs/8, 0*xs, 3)+1.4*bruit(xs/2.6, 0*xs, 4))
    x, y = t.grille()
    m = y >= h[None]
    t.a[m] = JOUR
    t.a[m & (x > 158+.42*(y+38)+7*bruit(x/9, y/7, 6))] = OMBRE
    for _ in range(60):                                                 # névés : de courts tirets couchés dans la pente
        a = int(r.integers(70, 158)); b = int(h[a-t.l]+r.integers(2, 40)); l = int(r.integers(3, 9))
        if a+l < 156+.42*(b+38):
            t.boite(REFLET, a, b, l, 1)
    # L'épave : une coque de deux cents pas, plantée de travers.
    s = Toile(-20, -30, 230, 30)
    s.forme(OMBRE, [(0, -4), (24, -15), (70, -18), (150, -14), (214, 0), (150, 9), (60, 15), (18, 9)])
    s.forme(JOUR, [(0, -4), (24, -15), (70, -18), (150, -14), (214, 0), (120, -4), (40, -2)])
    for a, b, w, k in ((40, -25, 26, 9), (74, -23, 14, 6), (110, 8, 30, 8), (30, 12, 18, 9)):
        s.boite(OMBRE, a, b, w, k)
    for a in range(24, 190, 17):
        if r.random() < .6:
            s.boite(VIDE, a, int(r.integers(-6, 5)), int(r.integers(3, 8)), 2)
        s.boite(OMBRE, a+int(r.integers(0, 9)), int(r.integers(8, 14)), 1, int(r.integers(4, 13)))
    coucher(t, s, 262, -62, .42)
    # Les fûts suspendus : le haut du cadre les coupe toujours.
    for a, w, bas, g in ((-52, 26, -46, 21), (232, 13, -92, 22), (506, 30, -30, 24), (400, 26, -44, 26), (452, 11, -86, 25)):
        t.forme(JOUR, [(a-w, -190), (a+w, -190), (a+w, bas-w*.5), (a+w*.6, bas), (a-w*.6, bas), (a-w, bas-w*.5)])
        t.forme(OMBRE, [(a+w*.2, -190), (a+w, -190), (a+w, bas-w*.5), (a+w*.6, bas), (a+w*.3, bas)])
        for q in (-w-3, w+2, w+5):
            t.boite(OMBRE, a+q, -190, 1, 190+bas-int(alea(g+q).integers(14, 60)))
        for q in range(3):
            t.boite(OMBRE, a-w*.4+q*w*.4, bas, 1, int(alea(g+q).integers(4, 18)))
    t.l -= 143                                                          # la Couronne tombe entre la halle et la forge, puis à gauche de la tour
    return t


def couronne():
    """L'anneau brisé du sommet, et le soleil qu'il encadre."""
    t = Toile(-60, -160, 100, 20); x, y = t.grille(); cx, cy = 15, -80
    d = np.hypot(x-cx, y-cy); a = np.degrees(np.arctan2(y-cy, x-cx)) % 360
    t.a[d < 27.5] = REFLET
    n = bruit(a/9, 0*a, 3)*1.6
    m = (d > 35) & (d < 41.5+n) & ~((a > 40) & (a < 141)) & ~((a > 222) & (a < 227)) & ~((a > 296) & (a < 307)) & ~((a > 338) & (a < 341))
    t.a[m] = JOUR; t.a[m & (d < 37)] = NEIGE; t.a[m & (a > 300)] = OMBRE; t.a[m & (np.abs(a % 19-9) < 1)] = OMBRE
    for u, v, w in ((-3, -44, 3), (30, -34, 2), (34, -38, 3), (-31, 28, 3), (29, 30, 3), (34, 25, 2)):
        t.boite(JOUR, cx+u, cy+v, w, 2)
    return t


def cite():
    """La ville d'avant, au loin : tours tronquées, une dalle immense couchée contre une autre."""
    t = Toile(-400, -190, 760, 170)
    for a in ((-330, 14, -66, 150, 301, .5), (-292, 7, -20, 150, 302, .5), (-236, 11, -84, 150, 303, .5), (-196, 6, -30, 150, 304, .5), (-150, 9, -44, 150, 305, .4), (-96, 15, -58, 150, 31, .5), (-58, 7, -18, 150, 32, .4), (20, 6, -14, 150, 33, .6), (58, 10, 2, 150, 34, .5), (104, 6, -8, 150, 35, .5),
              (222, 9, -58, 150, 36, .6), (262, 16, -98, 150, 37, .5), (290, 6, -40, 150, 38, .5), (366, 14, -70, 150, 381, .5), (380, 8, -30, 150, 39, .4), (520, 12, -76, 150, 40, .5),
              (546, 6, -34, 150, 41, .5), (640, 18, -50, 150, 42, .5), (700, 9, -88, 150, 43, .5)):
        tour(t, *a, trous=.2)
    tour(t, 158, 19, -10, 130, 44, .55, penche=.62); tour(t, 446, 21, -46, 150, 45, .55, penche=-.5)
    tour(t, 210, 10, 14, 140, 46, .55, penche=-.75)
    r = alea(47)
    for x in range(-390, 750, 9):                                        # un fouillis de poutres au pied
        y = 36+int(9*bruit(x/40, 0, 5)); t.trait(OMBRE, [(x, y+r.integers(-7, 8)), (x+r.integers(8, 34), y+r.integers(-7, 8))], 1+int(r.random() < .3))
        if r.random() < .3:
            t.boite(OMBRE, x, y-int(r.integers(4, 18)), 1, 30)
    return t


def ruines():
    """La ligne morte : un viaduc rompu qui montait vers la Couronne, et ce qui s'est écroulé dessus."""
    t = Toile(-480, -190, 1000, 170); r = alea(5)
    tour(t, -420, 22, -90, 160, 501, .5); tour(t, -330, 12, -48, 160, 502, .5, penche=-.2); tour(t, -250, 26, -64, 160, 503, .5); tour(t, -150, 11, -92, 160, 504, .5, penche=.08)
    tour(t, -34, 24, -78, 160, 51, .5); tour(t, 340, 13, -60, 160, 52, .6, penche=.10)
    tour(t, 566, 28, -108, 160, 53, .5, etage=(8, 15)); tour(t, 604, 9, -44, 160, 54, .4)
    tour(t, 806, 25, -70, 160, 55, .5, penche=-.34); tour(t, 930, 15, -100, 160, 56, .5)
    for i, x in enumerate((60, 148, 236, 330, 420, 508, 690, 760)):     # piles en A, tablier, câbles
        z = 2-round(i*3.2)
        for d in (-1, 1):
            t.forme(JOUR if d < 0 else OMBRE, [(x+d*13-3, 160), (x+d*3-2, z), (x+d*3+2, z), (x+d*13+3, 160)])
        for v, l in ((z+22, 7), (z+58, 11)):
            t.boite(OMBRE, x-l, v, 2*l, 3); t.boite(REFLET, x-l, v, l, 1)
        t.forme(OMBRE, [(x-6, z), (x-3, z-24), (x+3, z-24), (x+6, z)]); t.boite(JOUR, x-3, z-22, 2, 22); mat(t, x, z-24, 9)
    xs = (60, 148, 236, 330, 420, 508)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        p, q = 2-round(i*3.2), 2-round((i+1)*3.2)
        treillis(t, a, p, b, q, 7, 11, OMBRE, (4, 5, 6) if i == 2 else ())
        t.trait(REFLET, [(a+5, p-1), (a+34, p-1+(q-p)*.35)], 1)
        if i != 2:
            t.cable(OMBRE, (a, p-23), (b, q-23), 9)
            for u in range(12, b-a-8, 12):
                k = u/(b-a); v = p-23+(q-p)*k+36*k*(1-k); t.boite(OMBRE, a+u, v, 1, p+(q-p)*k-v)
    t.trait(OMBRE, [(273, -4), (290, 14), (296, 40)], 2); t.trait(OMBRE, [(276, 3), (286, 22)], 1)   # le tablier pend dans le vide
    treillis(t, 508, -14, 690, -20, 7, 11, OMBRE, (6, 7, 8, 9, 10))
    for _ in range(40):
        x = int(r.integers(-470, 990)); y = 60+int(r.integers(-10, 30))
        t.trait(OMBRE, [(x, y), (x+r.integers(-22, 22), y-r.integers(6, 30))], 1+int(r.random() < .4))
    poudrer(t, 57, 6, .6)
    return t


def colline(x):
    """Hauteur de la pente où s'accroche le quartier de derrière."""
    return 6-(x+70)*.0185-9*np.sin(np.asarray(x)/83.)-4*np.sin(np.asarray(x)/31.+1)


def sapin(t, x, y, h, c, g, neige=True):
    r = alea(g); t.boite(c, x, y-h, 1, h+3)
    for q in range(3, h-3, 3):
        w = (q*.36+1)*r.uniform(.75, 1.1); v = y-h+q
        t.forme(c, [(x-w, v+4), (x, v-1), (x+w, v+4)])
        if neige and r.random() < .75:
            t.trait(NEIGE, [(x-w*.9, v+3), (x-w*.25, v+1)], 1)


def arriere():
    """Derrière la rue : des maisons qui montent la pente, à même la neige, entre les sapins."""
    t = Toile(-560, -260, 1500, 210); r = alea(6)
    xs = np.arange(t.l, t.l+t.w); sol_ = np.rint(colline(xs)+1.2*bruit(xs/6, 0*xs, 8)).astype(int)
    for x in range(-548, 1500, 19):                                       # la lisière, plus haut que les toits du fond
        if r.random() < .62:
            x += int(r.integers(-6, 7)); sapin(t, x, int(colline(x))+2, int(r.integers(22, 58)), OMBRE if r.random() < .6 else JOUR, x+900)
    fond_ = t
    lots = [(-520, 20, 40), (-476, 26, 62), (-430, 15, 42), (-356, 28, 54), (-318, 14, 78), (-262, 23, 46), (-196, 27, 66), (-158, 14, 40), (-88, 25, 72), (-46, 15, 44), (30, 24, 58), (66, 14, 82), (150, 27, 50), (190, 14, 74), (258, 28, 56), (300, 15, 84),
            (352, 20, 42), (446, 26, 66), (482, 13, 40), (560, 22, 50), (596, 27, 80), (640, 14, 52), (724, 25, 46), (766, 14, 70), (846, 26, 74), (884, 16, 46), (962, 28, 56), (1070, 24, 66), (1110, 14, 42), (1208, 27, 80), (1262, 18, 46), (1360, 26, 60), (1440, 20, 82)]
    for i, (x, w, h) in enumerate(lots):
        b = int(colline(x))+6; h = b-h; t = Toile(fond_.l, fond_.t, fond_.l+fond_.w, fond_.t+fond_.h)
        tour(t, x, w, h+6, b, 60+i, .5, (7, 12), .35, 0, 0, False, False)
        for u in range(int(x-w)+3, int(x+w)-1, 4 if i % 3 else 7):           # bardages, planches, volets
            for v in range(h+8, b-2, 9):
                if r.random() < .5:
                    t.boite(OMBRE if u < x else CREUX, u, v, 1, int(r.integers(4, 9)))
        p = int(r.integers(9, 17))                                         # deux vrais versants, chargés de neige
        f = x+(w*.35 if i % 2 else -w*.35)
        t.forme(CREUX, [(x-w-4, h+9), (f, h-p), (x+w+4, h+9), (x+w+1, h+11), (x-w-1, h+11)])
        for e in range(4):
            t.trait(NEIGE if e < 3 else NEIGE_O, [(x-w-4, h+8-e), (f, h-p-1-e), (x+w+4, h+8-e)], 1)
        for v in range(h+16, b-6, 13):
            for u in range(int(x-w+5), int(x+w-6), 9):
                if r.random() < .52:
                    t.boite(CREUX, u-1, v-1, 5, 6); t.boite(FEU, u, v, 3, 4); t.boite(FEU_C, u, v+1, 1, 2)
        if i % 2 == 0:
            c = int(x+w*.45); t.boite(OMBRE, c, h-p-5, 5, p+8); t.boite(NEIGE, c-1, h-p-6, 7, 1); FUMEES.append(['arriere', c+2, h-p-7, .7])
        teinte = (None, 'loin_r', 'loin_b', 'loin_o')[i*7 % 4]                    # chaque maison du fond a son enduit et son toit
        if teinte:
            a = t.a.copy(); o_, j_, k_ = MAT[teinte]; gy = t.grille()[1]; t.a[a == OMBRE] = o_; t.a[a == JOUR] = j_; t.a[(a == CREUX) & (gy < h+12)] = k_
        fond_.coller(t)
    t = fond_
    for i, x in enumerate(xs):                                             # la pente couvre tous les pieds
        t.boite(JOUR, x, sol_[i], 1, 230)
        k = bruit(x/26, 0, 21); t.boite(NEIGE, x, sol_[i], 1, max(2, round(7+5*k)))
        t.boite(NEIGE_O, x, sol_[i]+max(2, round(7+5*k)), 1, max(1, round(4+3*bruit(x/9, 0, 22))))
    for _ in range(420):
        x = int(r.integers(-556, 1480)); y = int(colline(x)+r.integers(16, 120)); t.boite(NEIGE_O if r.random() < .5 else REFLET, x, y, int(r.integers(4, 22)), 1)
    for a, b in ((-476, -356), (-262, -158), (-46, 66), (190, 300), (446, 596), (766, 884), (962, 1110), (1262, 1440)):
        p, q = int(colline(a))-44, int(colline(b))-46; t.cable(CREUX, (a, p), (b, q), 12)
        for u in range(10, b-a-6, 11):
            k = u/(b-a); t.boite(FEU, a+u, round(p+(q-p)*k+48*k*(1-k))+1, 2, 2)
    return t


# ---- La tour-relais -------------------------------------------------------------------
def tour_relais():
    """Elle ne tient pas dans l'image. Elle traverse le village et continue dessous, dans la brume."""
    t = Toile(940, -500, 1150, 260); r = alea(8)
    a, b, lim = 984, 1096, 1040
    for y in range(-500, 260, 6):
        lim = int(np.clip(lim+r.integers(-2, 3), 1034, 1052))
        g, d = a+int(r.integers(0, 2)), b-int(r.integers(0, 2))
        t.boite(JOUR, g, y, lim-g, 6); t.boite(OMBRE, lim, y, d-lim, 6)
    # Grandes plaques : un ton d'écart, de rares arrêtes claires.
    for x, y, w, h, c in ((984, -430, 30, 64, OMBRE), (1016, -350, 20, 90, OMBRE), (990, -262, 24, 40, OMBRE), (1010, -196, 28, 30, OMBRE), (1060, -400, 30, 80, CREUX),
                          (1056, -290, 22, 56, CREUX), (1066, -206, 26, 64, CREUX), (992, -120, 20, 46, OMBRE), (1058, -104, 18, 40, CREUX), (996, 60, 26, 70, OMBRE), (1060, 40, 24, 90, CREUX)):
        t.boite(c, x, y, w, h)
        if r.random() < .7:
            t.boite(REFLET, x, y, int(r.integers(5, 14)), 1)
    t.boite(CREUX, 1036, -500, 7, 440); t.boite(OMBRE, 1036, -500, 2, 440)     # la fente du signal
    for y in (-392, -286, -186):
        for j in range(-15, 16):
            w = round(3*(1-abs(j)/15)); t.boite(REFLET, 1039-w, y+j, 2*w+1, 1)
    for y, d in ((-446, 16), (-322, 20), (-232, 14), (-150, 22)):              # ceintures : elles font l'échelle
        t.boite(OMBRE, a-6, y, b-a+12, 4); t.boite(REFLET, a-6, y, 40, 1); t.boite(NEIGE, a-6, y-1, 22, 1); t.boite(NEIGE, a+40, y-1, 60, 1)
        t.boite(CREUX, a, y+4, b-a, 2)
        c = a-6-d if d > 15 else b+6
        t.boite(OMBRE, c, y+1, d, 2); t.boite(NEIGE, c, y, d, 1)
        for q in range(0, d, 4):
            t.boite(OMBRE, c+q, y-5, 1, 5)
        t.boite(OMBRE, c, y-5, d, 1)
        t.trait(OMBRE, [(c+(3 if c < a else d-3), y+3), (a if c < a else b, y+3+d*.8)], 2)
    for pts in (((978, -500), (978, -356), (984, -350)), ((1101, -500), (1101, -240), (1096, -234)), ((980, -140), (980, -40), (984, -36)), ((1099, -120), (1099, 260))):
        t.trait(CREUX, pts, 3); t.trait(REFLET, [(x-1, y) for x, y in pts], 1)
    for _ in range(34):                                                        # tirets de jour, serrés vers la gauche
        x, y = int(985+abs(r.normal(0, 17))), int(r.integers(-490, 200)); t.boite(REFLET, x, y, int(r.integers(2, 7)), 1)
    for y in range(-138, -30, 6):                                              # échelle des gens du village
        t.boite(CREUX, 1078, y, 8, 1)
    t.boite(CREUX, 1078, -142, 1, 114); t.boite(CREUX, 1085, -142, 1, 114)
    fenetre(t, 1002, -92, 2, 5, 2, 3, .45, 10)
    BALISES.append([1103, -232, 2.2]); BALISES.append([962, -324, 5.1])
    # Porte scellée.
    t.boite(CREUX, 1012, -60, 38, 32); t.boite(OMBRE, 1015, -57, 32, 29); t.boite(REFLET, 1010, -62, 42, 1); t.boite(NEIGE, 1010, -63, 30, 1)
    t.boite(CREUX, 1030, -57, 2, 29)
    for q in (-1, 1):
        t.trait(CREUX, [(1013, -43-q*12), (1049, -43+q*12)], 3); t.trait(REFLET, [(1015, -44-q*11), (1034, -44+q*1)], 1)
    for x, k in ((1007, 3), (1010, 5), (1052, 4), (1055, 2)):                  # bougies de ceux qui partent
        t.boite(ECRU, x, -28-k, 1, k); t.boite(FEU_C, x, -29-k, 1, 1); FEUX.append([x+.5, -29-k, 7, .5])
    return t


# ---- Le village -------------------------------------------------------------------------
def mur(t, x, y, w, h, g, jour=.4, bandes=11):
    """Façade : deux tons, des joints rares, un reflet en tirets."""
    r = alea(g); lim = x+round(w*jour)
    t.boite(OMBRE, x, y, w, h)
    for q in range(0, h, 4):
        lim = int(np.clip(lim+r.integers(-2, 3), x+w*.15, x+w*.85)); t.boite(JOUR, x, y+q, lim-x, min(4, h-q))
    for q in range(bandes, h-3, bandes):
        a = x+int(r.integers(0, w//3+1)); t.boite(CREUX, a, y+q, int(r.integers(w//4, w//2+2)), 1)
        if r.random() < .6:
            t.boite(REFLET, x+int(r.integers(0, 5)), y+q+1, int(r.integers(3, 8)), 1)
    for _ in range(w//26):
        a = x+int(r.integers(4, w-3)); t.boite(CREUX, a, y+int(r.integers(0, h//2)), 1, int(r.integers(5, max(6, h//2))))


def planches(t, x, y, w, h, g, m='bois', peinture=None, couche=False, masque=None):
    """Des planches de récupération : largeurs inégales, bouts qui dépassent, une fente, un clou, un reste de peinture."""
    r = alea(g); s = Toile(x-3, y-3, x+w+3, y+h+3); L, H = (h, w) if couche else (w, h); u = 0
    def b(c, a, d, l, e):
        s.boite(c, *((x+d, y+a, e, l) if couche else (x+a, y+d, l, e)))
    b(CREUX, 0, 0, L, H)
    while u < L:
        l = min(int(r.integers(4, 8)), L-u); a = int(r.integers(-1, 2)) if r.random() < .35 else 0; f = MAT[m]; fonce = r.random() < (.28 if u < L*.55 else .62)
        d = 0
        while d < H:                                                        # une planche, ou deux bouts mis à la suite
            e = H-d if r.random() < .55 else min(H-d, int(r.integers(14, 34))); k = MAT[peinture] if peinture and r.random() < .5 else f
            c = k[0] if fonce else k[1]; b(c, u, d+(a if d == 0 else 0), max(1, l-1), e-(1 if d+e < H else 0))
            if r.random() < .5:
                q = int(r.integers(2, max(3, min(12, e)))); b(k[2], u, d+int(r.integers(0, max(1, e-q))), 1, q)
            if e > 12 and l > 4:
                q = d+int(r.integers(4, e-6)); b(k[0] if not fonce else CREUX, u+1+int(r.integers(0, l-3)), q, 1, int(r.integers(3, 9)))
            if l > 4 and e > 9:
                b(CREUX, u+l//2-1, d+2, 1, 1); b(CREUX, u+l//2-1, d+e-3, 1, 1)
            if peinture and k is not f and e > 10:                             # la peinture s'écaille par le bas
                q = int(r.integers(3, 9)); b(f[0] if fonce else f[1], u, d+e-q, max(1, l-1-int(r.integers(0, 3))), q-1)
            d += e
        if h > 24 and w > 24 and r.random() < .07:                             # une planche manque : du noir, et une traverse
            q = int(r.integers(6, 14)); b(CREUX, u, int(r.integers(3, max(4, H-q))), l, q)
        u += l
    if masque is not None:
        j, i = s.t-t.t, s.l-t.l; s.a[~masque[j:j+s.h, i:i+s.w]] = VIDE
    t.coller(s)


def rapiecer(t, x, y, w, h, g, m='gris'):
    """Une réparation clouée en travers."""
    r = alea(g); n = max(1, h//5)
    for i in range(n):
        a, d = int(r.integers(-2, 3)), int(r.integers(-2, 3)); v = y+i*5; t.boite(CREUX, x+a-1, v-1, w+d+2, 6); t.boite(MAT[m][1 if r.random() < .6 else 0], x+a, v, w+d, 4); t.boite(MAT[m][2], x+a, v, max(2, (w+d)//3), 1)
        t.boite(CREUX, x+a+1, v+2, 1, 1); t.boite(CREUX, x+a+w+d-2, v+2, 1, 1)


USEES = {'rouge': (ROUGE_O, ROUGE), 'ecru': (ECRU_O, ECRU), 'vert': (MAT['vert'][0], MAT['vert'][1]), 'bleu': (MAT['bleu'][0], MAT['bleu'][1]), 'ocre': (MAT['ocre'][0], MAT['ocre'][1]), **{n: (MAT[n][0], MAT[n][1]) for n in ('moutarde', 'prune', 'sarcelle', 'tuile', 'chaux')}}


def bache(t, haut, chute, c, g, raye=None, trous=3, neige=False):
    """Une toile usée : elle suit `haut`, pend de `chute`, s'effiloche, se troue, et on l'a recousue."""
    r = alea(g); xs = np.arange(round(haut[0][0]), round(haut[-1][0])+1); ys = np.rint(np.interp(xs, *zip(*haut))).astype(int); s = Toile(xs[0]-2, ys.min()-3, xs[-1]+3, ys.max()+chute+12)
    for x, y in zip(xs, ys):
        o, j = USEES[raye] if raye and ((x-xs[0])//8) % 2 else USEES[c]; pli = bruit(x/5, 0, g) < -.15
        b = chute+round(2.2*bruit(x/6, 0, g+1)+1.8*bruit(x/1.7, 0, g+2)); s.boite(CREUX, x, y, 1, max(2, b)+1); s.boite(o if pli else j, x, y, 1, max(2, b))
        if r.random() < .07:
            s.boite(o, x, y+b, 1, int(r.integers(2, 6)))                          # fil qui pend
    n = len(xs)
    for _ in range(trous):
        i = int(r.integers(4, max(5, n-6))); y = ys[i]+int(r.integers(3, max(4, chute-4))); s.boite(CREUX, xs[i]-1, y, int(r.integers(2, 5)), int(r.integers(1, 4))); s.boite(CREUX, xs[i], y-1, 2, 1)
    for _ in range(max(1, n//34)):                                                # pièces, à grands points
        i = int(r.integers(3, max(4, n-11))); y = ys[i]+int(r.integers(2, max(3, chute-7))); k = ['ecru', 'bleu', 'ocre', 'vert', 'rouge'][int(r.integers(0, 5))]; w, h = int(r.integers(5, 9)), int(r.integers(4, 7))
        s.boite(USEES[k][0], xs[i], y, w, h)
        for q in range(0, w, 2):
            s.boite(ECRU, xs[i]+q, y-1, 1, 1); s.boite(ECRU, xs[i]+q, y+h, 1, 1)
    t.coller(s)
    if neige:
        toit(t, haut, 1, g+5)


def echelle(t, x, y0, y1, m='bois'):
    t.boite(CREUX, x-1, y0, 9, 1)
    for y in range(y0+2, y1, 4):
        t.boite(MAT[m][1], x, y, 6, 1)
    for u in (x, x+6):
        t.boite(CREUX, u, y0-3, 1, y1-y0+3); t.boite(MAT[m][0], u-1, y0-3, 1, y1-y0+3)


def toit(t, pts, ep, g):
    """Versants couverts de neige : un seul trait clair, épais, et son ombre rongée."""
    r = alea(g); xs = np.arange(round(pts[0][0]), round(pts[-1][0])+1); ys = np.rint(np.interp(xs, *zip(*pts))).astype(int)
    e = np.rint(ep+1.3*bruit(xs/8, 0*xs, g)+.8*bruit(xs/3, 0*xs, g+1)).astype(int)
    e[:2], e[-2:] = 1, 1
    for x, y, k in zip(xs, ys, np.maximum(1, e)):
        t.boite(CREUX, x, y+k, 1, 3); t.boite(NEIGE_O, x, y+1, 1, k); t.boite(NEIGE, x, y, 1, max(1, k-1))
        if r.random() < .05:
            t.boite(NEIGE_O, x, y+k, 1, int(r.integers(2, 6)))


def appui(t, nom, g, ep=16, tuiles=None):
    """Un toit où l'on marche : dalle sombre, arête blanche nette, dessous qui porte."""
    l, r_, h, _ = appuis(nom)
    t.boite(CREUX, l, h, r_-l, ep); t.boite(OMBRE, l+1, h+4, r_-l-2, ep-7); r = alea(g)
    for _ in range(6):
        t.boite(JOUR, l+2+int(r.integers(0, r_-l-24)), h+5+int(r.integers(0, ep-9)), int(r.integers(8, 22)), 1)
    if tuiles:                                                              # la rive est tuilée : chaque toit a sa couleur
        gx, gy = t.grille(); tuilage(t, (gx > l) & (gx < r_-1) & (gy >= h+4) & (gy < h+ep-2), tuiles, g+7, 4); t.boite(CREUX, l, h+3, r_-l, 1)
    neige_plate(t, l, r_, h, g)


def neige_plate(t, l, r_, h, g):
    r = alea(g)
    for x in range(l, r_):
        t.boite(NEIGE, x, h, 1, 1+(bruit(x/7, 0, g) > -.2)); 
        if bruit(x/11, 0, g+1) > -.1:
            t.boite(NEIGE_O, x, h+1+(bruit(x/7, 0, g) > -.2), 1, 1)
        if r.random() < .045:
            t.boite(NEIGE_O, x, h+2, 1, int(r.integers(2, 6)))


def porte(t, x, y, w=13, h=27, feu=True):
    t.boite(CREUX, x-2, y-h-2, w+4, h+2); t.boite(OMBRE, x, y-h, w, h); t.boite(REFLET, x-2, y-h-3, w+4, 1); t.boite(NEIGE, x-2, y-h-4, w+2, 1)
    t.boite(CREUX, x+w//2, y-h, 1, h)
    if feu:
        t.boite(FEU_O, x+2, y-h+4, w-4, 4); t.boite(FEU, x+3, y-h+5, w-6, 2); FEUX.append([x+w/2, y-h+6, 16, .6])


def assombrir(t, x, y, w, h):
    """L'ombre portée d'un toit, d'une poutre ou d'une toile : chaque matière descend d'un ton."""
    a = t.a[max(0, y-t.t):max(0, y+h-t.t), max(0, x-t.l):max(0, x+w-t.l)]; b = a.copy()
    for o, j, c in ((OMBRE, JOUR, REFLET), *MAT.values()):
        a[b == c] = j; a[b == j] = o


def voussoirs(t, cx, cy, ri, re, m, g, n=9, manque=(), clef=2):
    """Un arc appareillé : des coins de pierre, leurs joints vers le centre, une clef qui dépasse."""
    gx, gy = t.grille(); X, Y = gx+.5-cx, gy+.5-cy; d = np.hypot(X, Y); a = np.degrees(np.arctan2(Y, X)) % 360; u = (a-180)/180*n; i = np.floor(u).astype(int)
    r = alea(g); o, j, c = MAT[m]; haut = Y < 0
    for q in range(n):
        if q in manque:
            continue
        k = haut & (i == q); R = re+(clef if q == n//2 else 0); f = r.random()
        t.a[k & (d > ri-1) & (d < R+1)] = CREUX; p = k & (d >= ri) & (d < R) & (np.minimum(u-i, 1-u+i)*math.pi/n*d > .5)
        t.a[p] = j if q < n*.62 and f < .8 or q == n//2 else o
        t.a[p & (d > R-1.1) & (q < n*.7)] = c if f < .7 else j
        t.a[p & (d < ri+1.1)] = o


def solin(t, x0, x1, pts):
    """La feuille de plomb qui ceinture un conduit à la sortie du toit : elle suit la pente et recouvre la neige fondue."""
    for x in range(x0-3, x1+3):
        y = round(np.interp(x, *zip(*pts))); t.boite(CREUX, x, y-3, 1, 9); t.boite(MAT['gris'][1 if x < (x0+x1)/2 else 0], x, y-2, 1, 4); t.boite(MAT['gris'][2], x, y-2, 1, int(x < x0+4))


def cheminee(t, x, haut, pied, w, g, pots=1, force=1.):
    """Souche de brique : elle part de dessous le toit, s'évase en couronne, noircit en haut."""
    o, j, c = MAT['brique']; r = alea(g); t.boite(CREUX, x-1, haut, w+2, pied-haut); t.boite(o, x, haut, w, pied-haut); t.boite(j, x, haut, round(w*.55), pied-haut)
    for v in range(haut+6, pied, 3):                                          # assises : un joint sombre, quelques briques qui prennent le jour
        t.boite(CREUX if r.random() < .25 else o, x, v+2, w, 1)
        for u in range(x+(v//3 % 2)*2, x+w-3, 5):
            if r.random() < .5:
                t.boite(c if u < x+w*.35 and r.random() < .45 else j, u, v, 4, 2)
            t.boite(o, u+4, v, 1, 2)
    t.boite(OMBRE, x, haut+6, w, int(r.integers(2, 4)))
    for e, v, h in ((2, haut+3, 3), (3, haut, 3)):                             # couronne
        t.boite(CREUX, x-e-1, v-1, w+2*e+2, h+2); t.boite(o, x-e, v, w+2*e, h-1); t.boite(j, x-e, v, round(w*.6), h-1); t.boite(c, x-e, v, round(w*.4), 1)
    for i in range(pots):                                                     # mitrons
        u = round(x+w*(i+.5)/pots)-2; t.boite(CREUX, u-1, haut-7, 6, 7); t.boite(MAT['cuivre'][0], u, haut-6, 4, 6); t.boite(MAT['cuivre'][1], u, haut-6, 2, 6); t.boite(CREUX, u-1, haut-7, 6, 1); FUMEES.append(['village', u+2, haut-8, force/pots**.5])
    t.boite(NEIGE, x-3, haut-1, 3, 1); t.boite(NEIGE_O, x+w, haut-1, 3, 1)


def tole(t, x, haut, pied, w=5):
    """Conduit de tôle : des viroles, un chapeau sur ses pattes."""
    o, j, c = MAT['gris']; t.boite(CREUX, x-1, haut, w+2, pied-haut); t.boite(o, x, haut, w, pied-haut); t.boite(j, x, haut, w//2, pied-haut); t.boite(c, x, haut+4, 1, (pied-haut)//2)
    for v in range(haut+7, pied, 9):
        t.boite(CREUX, x-2, v, w+4, 2); t.boite(j, x-1, v, w-1, 1)
    t.boite(CREUX, x-1, haut-3, 1, 3); t.boite(CREUX, x+w, haut-3, 1, 3); t.forme(CREUX, [(x-3, haut-3), (x+w//2, haut-6), (x+w+2, haut-3)]); t.boite(NEIGE_O, x-1, haut-5, 3, 1); FUMEES.append(['village', x+w//2, haut-5, .8])


def cabine(t, x, y, w, h, g, vitres='FFVF', porte_=None, neige=False):
    """Une cabine de la ligne, toujours la même : coque ronde, bandeau vitré, porte à soufflet, bande rouge, châssis d'acier. y : dessous."""
    o, j, c = MAT['vert']; go, gj, gc = MAT['gris']; r = alea(g); H = y-h
    f = lambda e: [(x-e, y-9), (x-e, H+9-e), (x+2-e, H+4-e), (x+5-e, H+1-e), (x+9, H-e), (x+w-10, H-e), (x+w-6+e, H+1-e), (x+w-3+e, H+4-e), (x+w-1+e, H+9-e), (x+w-1+e, y-9), (x+w-4+e, y-4), (x+w-7, y-4+e), (x+6, y-4+e), (x+3-e, y-4)]
    m = t.masque(f(0)); t.forme(CREUX, f(1)); gx, gy = t.grille()
    lim = x+w*.6+3*bruit(gy/5, 0*gx, g)+(gy-H)*.08; t.a[m] = o; t.a[m & (gx < lim)] = j
    t.a[m & (gy < H+7)] = o; t.a[m & (gy < H+7) & (gx < x+w*.4)] = j; t.boite(c, x+9, H, round(w*.45), 1); t.boite(CREUX, x+1, H+7, w-2, 1); t.boite(c, x+2, H+8, round(w*.5), 1)      # pavillon et gouttière
    for u in range(x+10, x+w-8, 9):
        t.boite(CREUX, u, H+3, 1, 1)
    n = len(vitres); a, b = x+4, x+w-4; pas = (b-a)/n; hv = round(h*.32); v = H+11
    t.boite(CREUX, a-1, v-1, b-a+2, hv+2)                                      # un seul bandeau : les vitres se touchent presque
    for i, k in enumerate(vitres):
        u0, u1 = round(a+i*pas), round(a+(i+1)*pas)-1; l = u1-u0
        if k == 'F':
            t.boite(FEU_O, u0, v, l, hv); t.boite(FEU, u0+1, v+2, l-1, hv-2); t.boite(FEU_C, u0+2, v+hv//2, max(2, l-5), hv//2-1); t.boite(ROUGE_O, u0, v, 2, hv); t.boite(ROUGE_O, u1-2, v, 2, hv); FEUX.append([u0+l/2, v+hv/2, 17, .5])
        elif k == 'V':
            t.boite(OMBRE, u0, v, l, hv); t.boite(CREUX, u0, v+hv-4, l, 4); t.trait(c, [(u0+2, v+hv-5), (u0+min(l-3, 7), v+2)], 1); t.boite(c, u0+l-3, v+2, 1, 3)
        else:
            t.boite(CREUX, u0, v, l, hv)
            for q in range(3):
                d = int(r.integers(-1, 2)); t.boite(gj if q % 2 else go, u0-1, v+1+q*(hv//3), l+2+d, hv//3-1); t.boite(gc, u0-1, v+1+q*(hv//3), l//2, 1); t.boite(CREUX, u0, v+2+q*(hv//3), 1, 1); t.boite(CREUX, u1-1, v+2+q*(hv//3), 1, 1)
        for q, z in ((u0, v), (u1-1, v), (u0, v+hv-1), (u1-1, v+hv-1)):
            t.boite(CREUX, q, z, 1, 1)
    t.boite(j, a-1, v+hv+1, b-a+2, 1); t.boite(c, a-1, v+hv+1, round(w*.5), 1); t.boite(CREUX, a, v+hv+2, b-a, 1)
    R = v+hv+5; k = m & (gy >= R) & (gy < R+4); t.a[k] = ROUGE_O; t.a[k & (gx < lim) & (gy < R+2)] = ROUGE; t.a[k & (bruit(gx/2, gy/2, g+3) > .62)] = MAT['cuivre'][0]        # la bande de la ligne
    for u in range(x+round(w/3), x+w-6, round(w/3)):                            # tôles jointes, rivets
        t.boite(o if u < x+w*.6 else CREUX, u, R+4, 1, y-R-9)
        for z in range(R+6, y-6, 4):
            t.boite(o, u-2, z, 1, 1)
    for _ in range(w//9):                                                     # coulures de rouille, sous un joint
        u = int(r.integers(x+3, x+w-4)); z = R+4 if r.random() < .6 else v+hv+3; l = int(r.integers(2, 7))
        if m[min(z+l-t.t, t.h-1), u-t.l]:
            t.boite(MAT['cuivre'][0], u, z, 1, l); t.boite(MAT['cuivre'][1], u, z, 1, 1)
    if porte_ is not None:
        u = x+porte_; t.boite(CREUX, u-1, H+9, 16, y-H-11); t.boite(o, u, H+10, 14, y-H-13); t.boite(j, u, H+10, 6, y-H-13)
        for z in (u+1, u+8):
            t.boite(CREUX, z, v, 5, hv+3); t.boite(FEU_O, z+1, v+1, 3, hv+1); t.boite(FEU, z+1, v+4, 2, hv-4)
        t.boite(CREUX, u+6, H+10, 2, y-H-13); t.boite(c, u+5, R+1, 1, 4); t.boite(c, u+8, R+1, 1, 4); t.boite(ROUGE_O, u, R, 6, 3); t.boite(ROUGE_O, u+8, R, 6, 3)
    t.boite(CREUX, x+5, y-4, w-10, 4); t.boite(gj, x+6, y-3, round(w*.5), 1)      # châssis et patins
    for u in (x+8, x+w-15):
        t.boite(CREUX, u, y-6, 8, 6); t.boite(gj, u+1, y-5, 5, 2); t.boite(gc, u+1, y-5, 2, 1)
    if neige:
        toit(t, [(x+2, H+3), (x+7, H-1), (x+w-8, H-1), (x+w-3, H+3)], 3, g+9)


def chevalet(t, x, y0, y1):
    """Le poteau de bois qui porte une conduite : semelle, tête et deux jambes de force."""
    o, j, c = MAT['bois']; t.boite(CREUX, x-1, y0, 5, y1-y0); t.boite(o, x, y0, 3, y1-y0); t.boite(j, x, y0, 1, y1-y0); t.trait(CREUX, [(x-5, y0+2), (x, y0+9)], 2); t.trait(CREUX, [(x+7, y0+2), (x+3, y0+9)], 2)
    t.boite(CREUX, x-6, y0-1, 15, 4); t.boite(j, x-5, y0, 13, 1); t.boite(c, x-5, y0, 6, 1); t.boite(CREUX, x-3, y1-4, 9, 4); t.boite(MAT['pierre'][1], x-2, y1-3, 6, 2); t.boite(MAT['pierre'][2], x-2, y1-3, 3, 1)


def bride(t, x, y, ep=9):
    """Là où une conduite entre dans un mur : une platine boulonnée."""
    t.boite(CREUX, x-2, y-ep//2-1, 5, ep+2); t.boite(MAT['cuivre'][1], x-1, y-ep//2, 3, ep); t.boite(MAT['cuivre'][2], x-1, y-ep//2, 1, ep-3); t.boite(CREUX, x, y-ep//2+1, 1, 1); t.boite(CREUX, x, y+ep//2-1, 1, 1)


def hutte(t):
    """Le médecin : une cabine de la ligne, couchée sur ses cales, qu'un grand toit a fini par avaler."""
    planches(t, 74, -52, 118, 52, 11, 'bois')
    cheminee(t, 147, -112, -62, 11, 125)
    t.boite(CREUX, 114, -47, 86, 46); cabine(t, 117, -1, 78, 45, 126, 'FFVV'); FEUX.append([140, -26, 34, .6])
    t.boite(CREUX, 141, -29, 2, 7); t.boite(CREUX, 145, -27, 2, 5); t.boite(CREUX, 149, -28, 3, 6)                                         # fioles au bord
    porte(t, 90, -2, 14, 28); t.boite(CREUX, 84, -2, 26, 2); t.boite(NEIGE, 84, -3, 26, 1)
    for x in (64, 70, 196, 201):
        t.boite(CREUX, x, -46, 2, 46)
    ligne = [(50, -40), (62, -49), (88, -78), (104, -93), (120, -96), (138, -90), (168, -64), (198, -47), (212, -41)]
    t.forme(CREUX, [*ligne, (208, -36), (196, -41), (66, -42), (54, -36)])
    t.forme(OMBRE, [(66, -47), (90, -74), (106, -89), (120, -92), (138, -86), (166, -61), (192, -47)])
    t.forme(JOUR, [(66, -47), (90, -74), (106, -89), (112, -84), (104, -66), (108, -47)])
    planches(t, 62, -94, 134, 48, 121, 'gris', None, True, t.masque([(66, -47), (90, -74), (106, -89), (120, -92), (138, -86), (166, -61), (192, -47)])); rapiecer(t, 142, -66, 17, 10, 122, 'bois'); rapiecer(t, 78, -30, 11, 10, 123, 'gris')
    t.boite(CREUX, 109, -76, 13, 14); t.boite(FEU_O, 111, -74, 9, 10); t.boite(FEU, 112, -72, 7, 7); t.boite(CREUX, 115, -74, 1, 10); FEUX.append([115, -69, 20, .6])
    toit(t, [(105, -79), (115, -85), (126, -78)], 2, 13); assombrir(t, 72, -42, 120, 4); toit(t, ligne, 4, 14); bache(t, [(170, -63), (198, -47), (207, -44)], 11, 'bleu', 124, None, 2); solin(t, 147, 158, ligne)
    mat(t, 86, -76, 34, CREUX, True, 3); t.cable(CREUX, (86, -108), (145, -106), 7)
    t.boite(CREUX, 46, -34, 20, 2); t.boite(CREUX, 52, -32, 1, 4); t.boite(CREUX, 49, -28, 7, 9); t.boite(ROUGE, 50, -25, 5, 5); t.boite(ECRU, 51, -27, 3, 2)   # la fiole
    for i in range(4):
        for x in range(208+i*3, 236-i*3, 5):
            t.boite(CREUX, x, -4-i*4, 5, 4); t.boite(JOUR, x+1, -3-i*4, 3, 2); t.boite(REFLET, x+1, -3-i*4, 1, 1)
    t.boite(NEIGE, 217, -17, 11, 1)


def conduit(t):
    """La maison basse : un tronçon des grandes conduites, muré de planches."""
    x, y, R = 330, -30, 35; tole(t, 344, -81, -50); gx, gy = t.grille(); d = np.hypot(gx+.5-x, gy+.5-y); s = gy < 0
    t.a[(d < R) & s] = CREUX; t.a[(d < R-1) & (d > R-6) & s] = OMBRE; t.a[(d < R-1) & (d > R-6) & s & (gx < x-3+3*bruit(gx/3, gy/4, 2))] = JOUR
    t.a[(d < R-1) & (d > R-2.2) & s & (gx < x) & (gy < y+4)] = REFLET
    a = np.degrees(np.arctan2(gy-y, gx-x)) % 30
    t.a[(d < R-1) & (d > R-6) & s & (a < 2)] = CREUX
    m = (d < R-8) & s; t.a[m] = OMBRE; planches(t, x-28, y-28, 56, 58, 131, 'gris', 'ocre', False, m); rapiecer(t, x-2, y-8, 15, 5, 132, 'bois')
    porte(t, x-17, 0, 13, 25, False); fenetre(t, x+5, y+8, 2, 6, 4, 6, .7, 16); fenetre(t, x-6, y-17, 2, 5, 3, 4, .5, 12)
    planches(t, 360, -26, 20, 26, 15, 'bois'); t.boite(CREUX, 365, -17, 9, 17); t.boite(MAT['gris'][0], 366, -16, 7, 16); t.boite(MAT['gris'][1], 366, -16, 3, 16); toit(t, [(354, -33), (386, -23)], 2, 16)
    rond = [(x+R*math.cos(math.radians(q)), y+R*math.sin(math.radians(q))) for q in range(222, 322, 5)]; toit(t, rond, 2, 17); solin(t, 344, 349, rond)
    t.boite(CREUX, 195, -42, 4, 3); t.cable(CREUX, (198, -41), (297, -44), 7)
    for u, w, h, c in ((216, 8, 13, ECRU), (228, 6, 16, ROUGE), (238, 7, 12, MAT['ocre'][1]), (252, 9, 11, ROUGE_O), (266, 7, 15, ECRU), (278, 6, 10, MAT['vert'][1])):
        k = (u-200)/97; TISSUS.append([u, round(-35-8*k+28*k*(1-k)), w, h, c])


def arbre(t):
    r = alea(7)

    def branche(x, y, a, l, e):
        pts = [(x, y)]
        for _ in range(max(2, int(l/4))):
            a += r.uniform(-.3, .3); x, y = x+4*math.cos(a), y+4*math.sin(a); pts.append((x, y))
        t.trait(CREUX, pts, max(1, round(e)))
        for p, q in zip(pts, pts[1:]):
            if abs(q[1]-p[1]) < 2.6 and e < 4 and r.random() < .7:
                t.trait(NEIGE, [(p[0], p[1]-1-e//2), (q[0], q[1]-1-e//2)], 1)
        if l > 9:
            for i in range(2 if e < 4 else 3):
                s = pts[int(len(pts)*(.5+.17*i))]; branche(*s, a+(-1)**i*r.uniform(.4, 1.), l*r.uniform(.55, .75), e*.6)
    t.forme(CREUX, [(440, 1), (446, -6), (447, -30), (451, -30), (453, -6), (462, 1)])
    branche(449, -26, -1.5, 34, 4.4); branche(448, -34, -2.6, 28, 3); branche(450, -42, -.6, 26, 3)
    for x, y, h in ((430, -50, 9), (468, -56, 8)):
        TISSUS.append([x, y, 2, h, ROUGE])
    for x, y in ((421, -44), (434, -62), (443, -40), (458, -70), (463, -46), (477, -58)):                 # une lanterne par marcheur parti
        j = next((q for q in range(y, y+34) if t.a[q-t.t, x-t.l] != VIDE), y); lanterne(t, x, j+1, 3+x % 4, 15, .7)
    t.boite(CREUX, 436, -7, 28, 2); t.boite(REFLET, 436, -7, 16, 1); t.boite(CREUX, 439, -5, 2, 5); t.boite(CREUX, 459, -5, 2, 5)


# ---- Le cœur du village -------------------------------------------------------------------
def guirlande(t, a, b, fleche, pas=11, force=.42):
    """Un fil de petites lampes, d'un toit à l'autre."""
    t.cable(CREUX, a, b, fleche); n = max(2, int((b[0]-a[0])/pas))
    for i in range(1, n):
        k = i/n; x, y = round(a[0]+(b[0]-a[0])*k), round(a[1]+(b[1]-a[1])*k+4*fleche*k*(1-k))
        if alea(x*7+pas).random() < .24:
            continue
        t.boite(CREUX, x, y+1, 2, 1); t.boite(FEU, x, y+2, 2, 2); t.boite(FEU_C, x, y+2, 1, 2); FEUX.append([x+1, y+3, 9, force])


def tuyau(t, pts, ep=4):
    """La chaleur du poêle court d'une maison à l'autre dans du cuivre."""
    o, j, c = MAT['cuivre']
    t.trait(CREUX, pts, ep+2); t.trait(o, pts, ep); t.trait(j, [(x-.4, y-1) for x, y in pts], max(1, ep-2)); t.trait(c, [(x-1, y-1) for x, y in pts], 1)
    for (a, b), (d, e) in zip(pts, pts[1:]):
        L = math.hypot(d-a, e-b)
        for k in np.arange(12, L-4, 26):
            x, y = a+(d-a)*k/L, b+(e-b)*k/L; h = abs(d-a) > abs(e-b)
            t.boite(CREUX, x-1, y-ep/2-1, 3 if h else ep+3, ep+3 if h else 3); t.boite(j, x, y-ep/2, 1 if h else ep, ep if h else 1)


def appareil(t, x, y, w, h, m, g, rang=6):
    """Mur de pierres : des blocs lisibles près du jour, un fond calme ailleurs."""
    o, j, c = MAT[m]; r = alea(g); t.boite(o, x, y, w, h)
    for v in range(0, h, rang):
        u = int(r.integers(-9, 0))
        while u < w:
            l = int(r.integers(8, 17)); a, b = max(0, u), min(w, u+l-1)
            if b > a and r.random() < .42:
                t.boite(j, x+a, y+v, b-a, min(rang-1, h-v))
                if r.random() < .3:
                    t.boite(c, x+a, y+v, max(1, (b-a)//2), 1)
            u += l
        if r.random() < .5:
            a = int(r.integers(0, max(1, w-14))); t.boite(CREUX, x+a, y+min(h-1, v+rang-1), int(r.integers(6, 14)), 1)


def niche(t, x, y, w, h, fond=FEU_O):
    """Une ouverture en plein cintre, éclairée du dedans. y : le bas."""
    gx, gy = t.grille(); R = w/2; cx = x+R
    d = lambda e: ((np.abs(gx+.5-cx) < R+e) & (gy < y) & (gy >= y-h+R)) | ((np.hypot(gx+.5-cx, gy+.5-(y-h+R)) < R+e) & (gy < y-h+R))
    t.a[d(2)] = CREUX; t.a[d(0)] = fond
    return d(0)


def muraille():
    """Derrière la place : ce qui reste d'une arcade des anciens. Elle ne porte rien et doit le dire de loin : elle glisse à part,
    pâlit dans la vapeur, laisse voir la pente au travers, et sa crête rompue n'offre aucun rebord plat ni trait clair."""
    t = Toile(-480, -90, 80, 130); r = alea(202); gx, gy = t.grille()
    crete = [(-460, 40), (-428, 22), (-420, 8), (-404, 2), (-398, -9), (-384, -6), (-378, -15), (-362, -11), (-350, -17), (-338, -9), (-330, -12), (-316, -3), (-306, -7), (-296, 4), (-282, -2), (-262, -10), (-236, -4), (-206, -12), (-194, -5), (-184, -13), (-168, -8), (-160, -16), (-146, -7), (-136, -10), (-128, 3), (-120, 1), (-113, 14), (-104, 19), (-98, 34), (-86, 38), (-80, 50), (-60, 58), (-40, 74), (60, 90)]
    xs = np.arange(t.l, t.l+t.w); h = np.interp(xs, *zip(*crete)); b = np.repeat(r.integers(-3, 4, t.w//5+1), 5)[:t.w]; h = np.rint(h+b).astype(int)      # la crête casse par blocs
    m = gy >= h[None]; t.a[m] = OMBRE; t.a[m & (bruit(gx/19, gy/23, 206)+.35*bruit(gx/5, gy/4, 207) > .05)] = JOUR
    for v in range(-20, 100, 7):                                               # assises effacées : on n'en devine que des morceaux
        u = -470+int(r.integers(0, 12))
        while u < 60:
            l = int(r.integers(9, 19)); z = t.a[v-t.t:v-t.t+7, max(0, u-t.l):u-t.l+l]
            if z.size and r.random() < .34 and (z != VIDE).all():
                z[-1:, :] = CREUX if r.random() < .3 else OMBRE; z[:, -1:] = OMBRE
                if r.random() < .22:
                    z[0, :l//2] = REFLET
            u += l
    for cx, ri in ((-370, 21), (-314, 21), (-258, 21), (-202, 21), (-146, 21)):   # baies : le jour passe, l'épaisseur se voit à droite
        d = np.hypot(gx+.5-cx, gy+.5-24); o = (d < ri) & (gy < 24) | (np.abs(gx+.5-cx) < ri) & (gy >= 24) & (gy < 54)
        a = np.degrees(np.arctan2(gy+.5-24, gx+.5-cx)) % 180; anneau = (gy < 24) & (d < ri+7) & m
        t.a[anneau] = JOUR; t.a[anneau & (a % 20 < 1.8)] = OMBRE; t.a[anneau & (d > ri+6)] = OMBRE
        ep = (np.hypot(gx+.5-cx+5, gy+.5-25) >= ri) & (gx > cx) & (gy < 25) | (gx+.5-cx > ri-5) & (gy >= 24); t.a[o] = VIDE; t.a[o & ep] = CREUX
        t.boite(OMBRE, cx-ri-1, 54, 2*ri+3, 2)
        for q in (-ri-6, ri):
            t.boite(OMBRE, cx+q, 23, 7, 2); t.boite(REFLET, cx+q, 22, 4, 1)
    for x, w, k in ((-352, 9, 5), (-300, 7, 4), (-228, 8, 5), (-168, 9, 5), (-126, 6, 4)):   # pierres tombées sur les appuis
        t.forme(OMBRE, [(x, 54), (x+1, 54-k), (x+w-2, 54-k-1), (x+w, 54)])
    for i in range(3, t.w-4):                                                  # la neige : quelques miettes, jamais une ligne
        if h[i] == h[i+2] and h[i-1] != h[i] and r.random() < .6 and h[i] < 60:
            t.boite(NEIGE_O, xs[i], h[i], int(r.integers(2, 5)), 1)
    t.l += 28                                                                  # d'aplomb quand l'héroïne est au milieu de la place
    return t


def fond_place(t):
    """La place est creusée : chacun y a monté son abri, contre la chaleur."""
    r = alea(202); o, j, c = MAT['bois']
    # Le bûcher : quatre poteaux, un toit de planches en pente, des rondins vus en bout.
    t.boite(CREUX, -324, 44, 40, 40); t.boite(o, -322, 50, 36, 34); assombrir(t, -322, 48, 36, 5)
    for k in range(6):
        for i in range(6):
            x, y = -322+i*6+(k % 2)*3, 79-k*5
            if (k, i) not in ((5, 0), (5, 1), (5, 5), (4, 5)) and x < -290:
                t.boite(CREUX, x-1, y-1, 6, 6); t.boite(o if r.random() < .3 else j, x, y, 4, 4); t.boite(c, x+1, y+1, 2, 2)
    for x in (-326, -285):
        t.boite(CREUX, x, 43 if x < -300 else 48, 4, 41); t.boite(j, x+1, 46 if x < -300 else 51, 1, 36)
    t.forme(CREUX, [(-331, 40), (-277, 47), (-277, 51), (-331, 44)]); t.trait(j, [(-330, 41), (-279, 48)], 2); t.trait(c, [(-330, 41), (-306, 44)], 1)
    # Le comptoir à soupe : une échoppe de planches, ouverte devant.
    t.boite(CREUX, -176, 33, 62, 51); planches(t, -174, 36, 58, 48, 203, 'bois'); t.boite(CREUX, -169, 41, 48, 31); t.boite(FEU_O, -167, 43, 44, 29); gx, gy = t.grille()
    k = (gx >= -167) & (gx < -123) & (gy >= 43) & (gy < 72); t.a[k & (np.hypot((gx+145)/21., (gy-62)/15.)+.14*bruit(gx/4, gy/4, 208) < 1)] = FEU
    for v in (51, 60):
        t.boite(o, -167, v, 44, 1)
        for x in range(-164, -126, 6):
            if r.random() < .8:
                q = int(r.integers(3, 6)); t.boite([MAT['cuivre'][1], ECRU, MAT['vert'][1], ROUGE][int(r.integers(0, 4))], x, v-q, 3, q)
    t.boite(CREUX, -179, 70, 66, 3); t.boite(c, -179, 70, 34, 1); planches(t, -176, 73, 60, 11, 209, 'bois'); assombrir(t, -176, 73, 60, 2)
    t.boite(CREUX, -140, 61, 13, 9); t.boite(MAT['cuivre'][1], -139, 62, 6, 7); t.boite(CREUX, -142, 60, 17, 2); VAPEURS.append([-134, 58, 20, .55, 1])
    for x in (-178, -115):
        t.boite(CREUX, x, 33, 4, 51); t.boite(j, x+1, 36, 1, 46)
    t.boite(CREUX, -181, 31, 72, 3); bache(t, [(-184, 37), (-177, 31), (-114, 32), (-107, 38)], 10, 'rouge', 204, 'ecru', 4)
    FEUX.append([-145, 60, 40, .9]); lanterne(t, -120, 43, 4, 24, .8)


def poele(t):
    """Le Grand Poêle : une chambre de pression des anciens, retournée, bourrée de braises. Tout le village y est branché."""
    o, j, c = MAT['cuivre']; x, y, R = -235, 34, 41; gx, gy = t.grille(); d = np.hypot(gx+.5-x, gy+.5-y)
    tuyau(t, [(-268, 20), (-300, 20), (-300, -20), (-406, -20)], 5); tuyau(t, [(-203, 20), (-186, 20), (-186, -22), (8, -22)], 5)
    tuyau(t, [(-300, 18), (-300, 31), (-352, 31)], 4)                          # le départ vers les bains
    for u, v, w in ((-346, -17, 84), (-378, -17, 28), (-103, -19, 56), (-52, -19, 28)):   # des chevalets portent la conduite, chacun les pieds sur son palier
        chevalet(t, u, v, w)
    bride(t, 6, -22); bride(t, -406, -20)
    for q in (-1, 1):                                                          # pattes
        t.forme(CREUX, [(x+q*20-5, y+28), (x+q*20+5, y+28), (x+q*31+5, 84), (x+q*31-6, 84)]); t.boite(c, x+q*29-3, 80, 3, 1)
    # La cheminée traverse la passerelle.
    t.boite(CREUX, x-10, -166, 20, 170); t.boite(o, x-8, -166, 16, 170); t.boite(j, x-8, -166, 8, 170); t.boite(c, x-7, -160, 1, 150)
    for v in (-154, -118, -84, -30):
        t.boite(CREUX, x-12, v, 24, 4); t.boite(j, x-11, v+1, 12, 2); t.boite(c, x-11, v+1, 6, 1)
    t.forme(CREUX, [(x-17, -166), (x-10, -178), (x+10, -178), (x+17, -166)]); t.boite(j, x-10, -172, 12, 2); t.boite(CREUX, x-6, -186, 12, 8); FUMEES.append(['village', x, -188, 1.8])
    # La sphère : tons par bandes brisées, joints rivetés.
    t.a[d < R+2] = CREUX; t.a[d < R] = o
    l = ((gx-x)*-.55+(gy-y)*-.65)/R+.16*bruit(gx/6, gy/3, 220)
    t.a[(d < R) & (l > -.05)] = j; t.a[(d < R-2) & (l > .62)] = c
    for a in (-24, 0, 24):
        m = (d < R) & (np.abs(gx-x-a*np.sqrt(np.clip(1-((gy-y)/R)**2, 0, 1))) < .8); t.a[m] = CREUX if a else o
    for v in (-17, 26):
        w = math.sqrt(R*R-v*v); t.boite(CREUX, x-w, y+v, 2*w, 2); t.boite(c, x-w+4, y+v-1, w*.8, 1)
        for u in range(int(-w)+4, int(w)-2, 6):
            t.boite(c if u < 0 else j, x+u, y+v+3, 1, 1)
    # Le temps : vert-de-gris sous les joints, suie autour de la gueule, plaques rapportées.
    v_ = bruit(gx/5, gy/9, 222)+.5*bruit(gx/2, gy/3, 223)
    t.a[(d < R-1) & (l < .45) & (v_ > .72) & (gy > y-17)] = MAT['vert'][1]; t.a[(d < R-1) & (np.abs(gy-y+13) < 3) & (v_ > .35)] = MAT['vert'][0]
    t.a[(d < R-1) & (np.hypot(gx-x, gy-y-1) < 25+5*bruit(gx/4, gy/4, 224)) & (gy < y+4)] = o
    for u, v, w, h in ((14, -28, 12, 9), (-31, 9, 9, 11)):
        t.boite(CREUX, x+u-1, y+v-1, w+2, h+2); t.boite(MAT['gris'][1], x+u, y+v, w, h); t.boite(MAT['gris'][2], x+u, y+v, w//2, 1)
        for a, b_ in ((0, 0), (w-1, 0), (0, h-1), (w-1, h-1)):
            t.boite(CREUX, x+u+a, y+v+b_, 1, 1)
    # La gueule.
    t.a[np.hypot(gx+.5-x, gy+.5-y-7) < 20] = CREUX; t.a[np.hypot(gx+.5-x, gy+.5-y-7) < 18] = j; t.a[(np.hypot(gx+.5-x, gy+.5-y-7) < 18) & (gy < y+2) & (gx < x)] = c
    f = np.hypot(gx+.5-x, gy+.5-y-7); t.a[f < 15] = CREUX
    b = np.hypot((gx+.5-x)*.8, gy+.5-y-15)+2*bruit(gx/3, gy/3, 221)
    for lim, q in ((30, BRAISE), (17, ROUGE_O), (13, FEU_O), (9, FEU), (5, FEU_C)):
        t.a[(f < 14) & (b < lim)] = q
    for u in range(-9, 10, 6):
        t.boite(CREUX, x+u, y-8, 1, 30)
    t.boite(CREUX, x-14, y+6, 28, 1); FEUX.append([x, y+12, 96, .85])
    # Cadran, vannes, soupape.
    t.a[np.hypot(gx+.5-x+24, gy+.5-y+4) < 5.4] = CREUX; t.a[np.hypot(gx+.5-x+24, gy+.5-y+4) < 4] = ECRU; t.trait(ROUGE, [(x-24, y-4), (x-22, y-6)], 1)
    for u, v in ((-33, -14), (32, -14)):
        t.boite(CREUX, x+u-4, y+v-7, 9, 2); t.boite(ROUGE, x+u-3, y+v-7, 7, 1); t.boite(CREUX, x+u, y+v-6, 1, 6)
    t.boite(CREUX, x+19, y-46, 5, 12); t.boite(c, x+20, y-45, 1, 9); VAPEURS.append([x+21, y-48, 34, .7, 1])
    # Autour : la marmite, un banc courbe, le bois du soir.
    t.boite(CREUX, -196, 74, 12, 10); t.boite(j, -195, 75, 4, 7); t.boite(CREUX, -198, 73, 16, 2); VAPEURS.append([-190, 71, 16, .4, 1])
    for a in (-326, -292):
        t.boite(CREUX, a, 77, 26, 2); t.boite(MAT['bois'][2], a, 77, 15, 1); t.boite(CREUX, a+3, 79, 2, 5); t.boite(CREUX, a+21, 79, 2, 5)


def passerelle(t):
    l, r_, h, b = SOL['Passerelle du poêle']
    for x in (l+20, l+62, r_-62, r_-8):
        t.trait(CREUX, [(x, b), (-235+(-10 if x < -235 else 10), -28)], 2)
    appui(t, 'Passerelle du poêle', 231, 12); planches(t, l+2, h+4, r_-l-4, 6, 232, 'gris'); echelle(t, l+7, b+3, 84)
    k = (t.a == NEIGE) | (t.a == NEIGE_O); gx, gy = t.grille(); k &= (np.abs(gx+235) < 27+4*bruit(gx/3, 0, 233)); t.a[k & (gy == h)] = CHAUD; t.a[k & (gy > h)] = CREUX
    for x in range(l+2, r_-1, 14):                                              # garde-corps de corde
        if abs(x+235) > 14:
            t.boite(CREUX, x, h-13, 2, 13)
    t.boite(CREUX, l+2, h-13, r_-l-3, 1); t.boite(MAT['bois'][2], l+2, h-13, 60, 1); t.boite(CREUX, -244, h-14, 18, 3)
    for u, w, k, c in ((l+20, 11, 15, ROUGE), (l+36, 9, 12, MAT['ocre'][1]), (r_-58, 10, 16, MAT['vert'][1]), (r_-42, 12, 13, ECRU), (r_-24, 8, 15, ROUGE_O)):   # couvertures qui sèchent
        TISSUS.append([u, h-12, w, k, c])
    lanterne(t, l+22, b, 6, 28, .8); lanterne(t, r_-14, b, 8, 28, .8)


def bains(t):
    """Sous la hutte : l'eau du poêle finit ici."""
    appareil(t, -600, 26, 250, 58, 'brique', 241, 5); gx, gy = t.grille(); o, j, c = MAT['brique']
    t.boite(o, -600, 26, 250, 9); assombrir(t, -600, 35, 250, 4); po, pj, pc = MAT['pierre']
    for i in range(4):                                                          # quatre travées : arc de pierre, fond de brique plus sombre, pile à base et chapiteau
        cx = -569+i*62; e = np.hypot(gx+.5-cx, (gy+.5-58)*1.45); t.a[(e < 27) & (gy < 58) & (e > 24)] = o
        voussoirs(t, cx, 58, 22, 27, 'pierre', 246+i, 9, (), 1)
        k = (np.abs(gx+.5-cx) < 31) & (gy >= 38) & (gy < 58) & (np.hypot(gx+.5-cx, gy+.5-58) > 28); t.a[k & (t.a == j)] = o
    for x in (-600, -538, -476, -414, -352):
        t.boite(CREUX, x-3, 57, 9, 27); t.boite(po, x-2, 58, 7, 26); t.boite(pj, x-2, 58, 4, 26); t.boite(pc, x-2, 60, 1, 14)
        for v in (66, 74):
            t.boite(CREUX, x-2, v, 7, 1)
        t.boite(CREUX, x-5, 54, 13, 4); t.boite(pj, x-4, 55, 11, 2); t.boite(pc, x-4, 55, 5, 1); t.boite(CREUX, x-5, 80, 13, 4); t.boite(pj, x-4, 81, 9, 2)
    t.boite(CREUX, -432, 64, 14, 20); planches(t, -431, 65, 12, 19, 245, 'bois'); t.boite(CREUX, -590, 66, 154, 18); t.boite(MAT['pierre'][0], -592, 69, 2, 15); t.boite(MAT['pierre'][0], -438, 69, 3, 15); t.boite(EAU_O, -588, 69, 150, 15); r = alea(242)     # le bassin
    for _ in range(46):
        x, y = int(r.integers(-588, -450)), int(r.integers(69, 84)); t.boite(EAU if r.random() < .7 else EAU_C, x, y, int(r.integers(5, 20)), 1)
    t.boite(EAU_C, -588, 69, 150, 1); t.boite(MAT['pierre'][2], -592, 66, 158, 2); t.boite(CREUX, -592, 68, 158, 1)
    for x in (-560, -500):                                                       # bouches de cuivre
        tuyau(t, [(x, 27), (x, 45), (x+8, 45)], 3); t.boite(EAU, x+9, 47, 1, 19); t.boite(EAU_C, x+9, 49, 1, 4); t.boite(EAU_C, x+9, 58, 1, 3); t.boite(EAU_C, x+6, 66, 8, 2); VAPEURS.append([x+10, 64, 40, .6, 2])
    VAPEURS.append([-530, 66, 50, .55, 2]); VAPEURS.append([-464, 66, 40, .5, 2]); tuyau(t, [(-600, 31), (-346, 31)], 4)
    for x, s_ in ((-574, 1), (-484, -1)):                                        # deux baigneurs, épaules dans l'eau
        t.boite(PEAU, x-4, 63, 9, 6); t.boite(PEAU, x-2, 56, 5, 7); t.boite(CREUX, x-3, 54, 7, 4); t.boite(CREUX, x-3 if s_ > 0 else x+3, 56, 1, 4); t.boite(ECRU, x-3, 53, 7, 2)
    for u, w, k, c_ in ((-402, 8, 15, ECRU), (-391, 7, 12, MAT['bleu'][2]), (-376, 8, 16, ECRU)):
        TISSUS.append([u, 61, w, k, c_])
    t.boite(CREUX, -407, 60, 50, 1); t.boite(CREUX, -402, 78, 38, 2); t.boite(MAT['bois'][2], -402, 78, 22, 1); t.boite(CREUX, -399, 80, 2, 4); t.boite(CREUX, -369, 80, 2, 4)
    t.a[(gx >= -400) & (gy < 38)] = VIDE; tuyau(t, [(-400, 31), (-346, 31)], 4)                 # au-delà de la voûte, c'est le palier
    for x in (-569, -507, -445, -383):
        lanterne(t, x, 36, 7, 30, .9)


def serre(t):
    """Une verrière ronde : des légumes, de la mousse, et la seule verdure du village."""
    x, R = -428, 23; gx, gy = t.grille(); d = np.hypot(gx+.5-x, (gy+14)*1.02); m = ((d < R) & (gy < -14)) | ((np.abs(gx+.5-x) < R) & (gy >= -14) & (gy < 0)); e = ((d < R+2) & (gy < -14)) | ((np.abs(gx+.5-x) < R+2) & (gy >= -14) & (gy < 0))
    t.a[e] = CREUX; t.a[m] = MAT['ocre'][2]; t.a[m & (d > R-6) & (gx > x)] = MAT['ocre'][1]; r = alea(251)
    for _ in range(46):
        u, v = int(r.integers(x-R+2, x+R-4)), int(r.integers(-27, -7))
        if m[v-t.t, u-t.l] and m[v-t.t, u+3-t.l]:
            t.boite([FEUILLE_O, FEUILLE, FEUILLE, FEUILLE_C][int(r.integers(0, 4))], u, v, int(r.integers(2, 6)), int(r.integers(2, 5)))
    for u in (-15, -5, 6, 15):
        t.boite(FEUILLE_O, x+u, -30+abs(u)//2, 1, 25); t.boite([ROUGE, FEU, ROUGE, FEU][u % 4], x+u-1, -22, 2, 2); t.boite(ROUGE, x+u+2, -15, 2, 2)
    t.boite(MAT['bois'][0], x-R, -7, 2*R, 7); t.boite(MAT['bois'][2], x-R, -7, R, 1)
    for a in (-1, 0, 1):
        q = np.abs(gx-x-a*9*np.sqrt(np.clip(1-((gy+14)/R)**2, 0, 1))) < .6; t.a[m & q & (gy < -7)] = CREUX
    t.boite(CREUX, x-R, -20, 2*R, 1); t.boite(CREUX, x-2, -41, 5, 5); toit(t, [(x-14, -33), (x, -39), (x+9, -37)], 1, 252); FEUX.append([x, -18, 40, .9])


def auberge(t):
    """L'auberge des Cabines : deux nacelles de la ligne, hissées sur une salle de brique."""
    l, r_, h, b = SOL["Toit de l'auberge"]
    enduit(t, 6, -58, 190, 50, 'rose', 261); colombage(t, 6, -58, 190, 50, 10, 262, 'bois', (8,)); appareil(t, 6, -10, 190, 10, 'pierre', 265, 5); o, j, c = MAT['bois']
    for x in (6, 186):
        appareil(t, x, -58, 10, 58, 'pierre', 266+x)
    rapiecer(t, 146, -52, 16, 10, 267, 'gris')
    t.boite(CREUX, 0, -62, 200, 5); t.boite(REFLET, 0, -62, 90, 1); t.boite(NEIGE, 0, -63, 26, 1); t.boite(NEIGE, 168, -63, 32, 1)
    # La grande salle, ouverte par trois baies.
    gx, gy = t.grille()
    for i, x in enumerate((18, 62, 106)):
        m = niche(t, x, -8, 36, 42, FEU_O); z = .1*bruit(gx/4, gy/4, 262+i)
        t.a[m & (gy > -44) & (np.hypot((gx-x-18)/15., (gy+20)/19.)+z < 1)] = FEU; t.a[m & (np.hypot((gx-x-18)/8., (gy+26)/9.)+z < 1)] = FEU_C
        for u in (9, 18, 27):
            t.boite(CREUX, x+u, -48, 1, 40)
        t.boite(CREUX, x, -28, 36, 1); FEUX.append([x+18, -24, 46, .85]); voussoirs(t, x+18, -32, 18, 22, 'pierre', 280+i, 9, (), 2)
    for x in (12, 54, 98, 142):                                                # piles entre les baies, avec imposte et base
        w = 6 if x == 12 else 8; t.boite(CREUX, x-1, -32, w+2, 32); appareil(t, x, -31, w, 31, 'pierre', 290+x, 5); t.boite(CREUX, x-2, -34, w+4, 4); t.boite(MAT['pierre'][1], x-1, -33, w+2, 2); t.boite(MAT['pierre'][2], x-1, -33, w//2+1, 1)
    t.boite(CREUX, 12, -8, 140, 3); t.boite(NEIGE, 18, -9, 36, 1); t.boite(NEIGE, 64, -9, 32, 1); t.boite(NEIGE, 106, -9, 36, 1)
    for x, k, q in ((27, 13, 0), (42, 11, 1), (70, 12, 0), (80, 14, 1), (92, 11, 0), (118, 13, 1), (133, 12, 0)):          # des dos, des chopes
        t.boite(CREUX, x-3, -9-k+4, 7, k-4); t.boite(CREUX, x-2, -9-k, 5, 5)
        if q:
            t.boite(CREUX, x+4, -9-k+7, 4, 1); t.boite(MAT['cuivre'][2], x+7, -9-k+4, 2, 3)
    porte(t, 166, 0, 16, 32); t.boite(CREUX, 160, -3, 28, 3); t.boite(NEIGE, 160, -4, 28, 1)
    # L'étage : deux cabines calées entre le plancher et le toit, serrées par la charpente, les jours bouchés de planches.
    planches(t, 30, b, 160, -62-b, 262, 'gris'); assombrir(t, 28, b, 164, 62); assombrir(t, 28, b, 164, 10)
    cabine(t, 35, -64, 68, -64-b, 270, 'FVF', 50); cabine(t, 109, -64, 76, -64-b, 344, 'FFBF')
    for x, w in ((35, 68), (109, 76)):
        t.boite(CREUX, x-3, -65, w+6, 3); t.boite(MAT['bois'][1], x-2, -64, w+4, 1); t.boite(MAT['bois'][2], x-2, -64, w//2, 1)     # la sole, sous les patins
        for q, d in ((x-1, 1), (x+w-1, -1)):                                      # cornières boulonnées
            t.boite(CREUX, q if d > 0 else q-7, -72, 9, 3); t.boite(MAT['cuivre'][1], q+1 if d > 0 else q-6, -71, 6, 1)
    rapiecer(t, 114, -77, 13, 5, 269, 'bois'); assombrir(t, 34, b, 152, 3)
    for x, w in ((30, 4), (103, 6), (186, 4)):                                  # poteaux, goussets sous la poutre
        t.boite(CREUX, x-1, b, w+2, -62-b); t.boite(o, x, b, w, -62-b); t.boite(j, x, b, w//2, -62-b); t.boite(c, x, b+8, 1, 30)
        for d in (-1, 1):
            if 30 < x+d*20 < 190:
                t.trait(CREUX, [(x+w//2+d*3, b+11), (x+w//2+d*11, b+1)], 3); t.trait(j, [(x+w//2+d*3, b+10), (x+w//2+d*10, b+1)], 1)
    appui(t, "Balcon de l'auberge", 263, 12); x0, x1, h1, b1 = SOL["Balcon de l'auberge"]
    t.boite(CREUX, -1, b1, 8, 18); planches(t, 0, b1, 6, 16, 273, 'bois'); t.trait(CREUX, [(x0+20, b1), (4, -56)], 4); t.trait(MAT['bois'][1], [(x0+20, b1), (4, -57)], 1); t.boite(CREUX, x0+2, h1-12, 1, 12); t.boite(CREUX, x0+2, h1-12, 26, 1); t.boite(CREUX, x0+26, h1-12, 1, 12); planches(t, 9, h1+3, 21, -62-h1-3, 274, 'gris'); t.boite(CREUX, 8, h1+2, 23, 3); t.boite(CREUX, 8, h1+2, 2, -62-h1-2); t.trait(CREUX, [(10, -63), (28, h1+6)], 2)
    for x in (x0+6, x0+14):                                                       # des sacs de grain
        t.boite(CREUX, x-1, h1-7, 8, 7); t.boite(ECRU_O, x, h1-6, 6, 6); t.boite(ECRU, x, h1-6, 3, 3); t.boite(CREUX, x+2, h1-8, 2, 2)
    cheminee(t, 146, h-30, h+4, 20, 275, 2, 1.3); t.boite(CREUX, 142, h-6, 28, 8); appareil(t, 143, h-5, 26, 7, 'pierre', 276, 4); t.boite(MAT['pierre'][2], 143, h-5, 14, 1); appui(t, "Toit de l'auberge", 264, 12, 'mousse')
    t.boite(CREUX, 96, h-7, 24, 2); t.boite(MAT['bois'][2], 96, h-7, 13, 1); t.boite(CREUX, 99, h-5, 2, 5); t.boite(CREUX, 115, h-5, 2, 5)
    echelle(t, -6, b1+3, -62); bache(t, [(36, b), (82, b+1)], 6, 'ocre', 271, None, 2); bache(t, [(161, -43), (188, -43)], 6, 'rouge', 272, None, 1)
    # L'enseigne : une petite cabine de cuivre.
    t.boite(CREUX, -16, -52, 24, 2); t.trait(CREUX, [(6, -44), (-4, -51)], 2); t.boite(CREUX, -9, -50, 1, 4); t.forme(CREUX, [(-17, -44), (-14, -47), (-3, -47), (0, -44), (0, -34), (-17, -34)]); t.boite(MAT['cuivre'][1], -15, -44, 13, 8)
    for x in (-14, -10, -6):
        t.boite(FEU_C, x, -42, 3, 3)
    FEUX.append([-8, -40, 20, .7]); lanterne(t, 156, -57, 7, 26, .8); lanterne(t, 197, -57, 6, 26, .8)
    for x, v, w, k in ((188, 0, 12, 14), (202, 0, 11, 12), (195, -13, 10, 11)):                                       # tonneaux
        t.boite(CREUX, x, v-k, w, k); t.boite(MAT['bois'][1], x+1, v-k+1, w-6, k-2); t.boite(MAT['bois'][0], x+w-5, v-k+1, 4, k-2); t.boite(REFLET, x+1, v-k+3, w-3, 1); t.boite(CREUX, x, v-4, w, 1)


def maison_quai(t):
    y = -56; cheminee(t, 1233, y-99, y-52, 9, 277, 1, .9)
    t.forme(CREUX, [(1192, y-41), (1223, y-88), (1254, y-41), (1250, y-39), (1223, y-80), (1196, y-39)]); planches(t, 1200, y-80, 46, 80, 271, 'gris', 'ocre', False, t.masque([(1200, y), (1200, y-42), (1223, y-79), (1245, y-42), (1245, y)])); appareil(t, 1200, y-8, 46, 8, 'pierre', 274, 4); rapiecer(t, 1230, y-42, 13, 10, 275, 'bois')
    toit(t, [(1191, y-41), (1223, y-90), (1255, y-41)], 4, 273); solin(t, 1233, 1242, [(1223, y-90), (1255, y-41)]); porte(t, 1204, y, 12, 26); fenetre(t, 1224, y-26, 2, 9, 7, 10, .8, 20); fenetre(t, 1218, y-60, 2, 6, 4, 8, .6, 16)
    t.boite(CREUX, 1222, y-15, 22, 2); t.boite(NEIGE, 1222, y-16, 22, 1)


def halle(t):
    y = -28; l, r_, h, b = appuis('Auvent de la pesée')
    for x in (622, 694):
        t.boite(CREUX, x, h+10, 4, y-h-10); t.boite(REFLET, x, h+18, 1, 36); t.boite(CREUX, x-2, y-5, 8, 5)
        d = 1 if x < 650 else -1; t.trait(CREUX, [(x+2, y-40), (x+2+d*20, b)], 2)
    appui(t, 'Auvent de la pesée', 31, 16, 'chaume')
    t.forme(CREUX, [(l-10, h+9), (l, h+3), (l, b), (l-10, b-1)]); t.forme(CREUX, [(r_, h+3), (r_+10, h+9), (r_+10, b-1), (r_, b)])
    bache(t, [(l-9, b-2), (l+30, b), (r_-26, b), (r_+9, b-2)], 9, 'rouge', 33, None, 5)
    # Le fléau : un rail de la ligne, deux plateaux, visible de loin.
    t.boite(CREUX, 659, b, 3, 14); t.trait(CREUX, [(634, b+15), (687, b+10)], 2); t.trait(REFLET, [(636, b+14), (660, b+12)], 1)
    for x, v in ((635, b+16), (686, b+11)):
        t.trait(CREUX, [(x, v), (x-6, v+15)], 1); t.trait(CREUX, [(x, v), (x+6, v+15)], 1); t.boite(CREUX, x-8, v+15, 17, 2); t.boite(REFLET, x-7, v+15, 8, 1)
    t.boite(CREUX, 632, b+27, 6, 4); t.boite(JOUR, 633, b+28, 2, 2); t.boite(FEU_O, 685, b+23, 3, 3)
    planches(t, 632, y-14, 56, 14, 32, 'gris'); t.boite(CREUX, 629, y-17, 62, 3); t.boite(REFLET, 629, y-17, 30, 1)
    for x, w, k in ((700, 11, 12), (709, 8, 8), (612, 9, 9)):
        t.forme(CREUX, [(x, y), (x+1, y-k+2), (x+w*.5, y-k), (x+w-1, y-k+3), (x+w, y)]); t.boite(JOUR, x+2, y-k+3, 3, k-5)
    lanterne(t, 646, b, 7, 34, .9)


def forge(t):
    y = -28; l, r_, h, b = appuis('Toit des armes')
    mur(t, 762, b-2, 96, y-b+2, 41, .35, 13); cheminee(t, 857, h-24, y, 13, 278, 2, 1.3)      # le conduit de la forge monte du sol, contre le mur
    t.forme(CREUX, [(856, y), (856, y-62), (870, y-62), (877, y-52), (877, y)]); appareil(t, 857, y-52, 19, 52, 'brique', 279, 4); t.forme(MAT['brique'][1], [(857, y-53), (857, y-60), (869, y-60), (874, y-53)]); t.trait(MAT['pierre'][2], [(870, y-61), (876, y-53)], 1); t.boite(CREUX, 856, y-7, 23, 7); appareil(t, 857, y-6, 21, 6, 'pierre', 280, 6)
    for x in (756, 850):
        t.forme(CREUX, [(x, y), (x+3, y-52), (x+11, y-52), (x+14, y)]); t.boite(REFLET, x+3, y-50, 1, 22); t.boite(NEIGE, x+3, y-53, 8, 1)
    gx, gy = t.grille(); g = np.hypot((gx-798), (gy-y+18)*1.05) < 27                                      # la gueule
    t.a[(np.hypot((gx-798), (gy-y+18)*1.05) < 30) & (gy < y)] = CREUX
    f = np.hypot((gx-792)*.62, (gy-y+10)*.9)+1.6*bruit(gx/3, gy/3, 3)
    for lim, c in ((99, CREUX), (18, BRAISE), (13, ROUGE_O), (9, FEU_O)):
        t.a[g & (gy < y) & (f < lim)] = c
    t.forme(CREUX, [(778, y), (780, y-9), (806, y-9), (808, y)])
    t.forme(FEU, [(783, y-9), (786, y-15), (789, y-12), (792, y-20), (796, y-12), (799, y-15), (802, y-9)]); t.boite(FEU_C, 789, y-13, 6, 4)
    FEUX.append([793, y-14, 58, 1.1])
    t.boite(CREUX, 813, y-7, 7, 7); t.forme(CREUX, [(807, y-12), (826, y-12), (820, y-7), (811, y-7)]); t.boite(REFLET, 807, y-12, 15, 1)
    for x, k in ((834, 24), (839, 30), (844, 21)):
        t.boite(REFLET, x, y-38, 1, k); t.boite(CREUX, x-1, y-40, 3, 2)
    t.boite(CREUX, 831, y-42, 18, 2)
    enduit(t, 762, b, 96, 34, 'chaux', 43); colombage(t, 762, b, 96, 34, 6, 46, 'bois', (0, 2, 4)); rapiecer(t, 806, y-66, 14, 5, 44, 'gris'); bache(t, [(760, y-55), (775, y-58), (838, y-57), (854, y-54)], 7, 'ocre', 45, None, 4)
    fenetre(t, 778, y-72, 2, 6, 4, 6, .5, 14); t.boite(CREUX, 826, y-74, 11, 9); t.trait(REFLET, [(828, y-67), (832, y-72)], 1)
    appui(t, 'Toit des armes', 42, 16, 'tuile'); t.forme(CREUX, [(l-9, h+7), (l, h+3), (l, b), (l-4, b)]); t.boite(CREUX, r_, h+4, 3, 10); assombrir(t, l+2, b, 96, 5)
    for x in range(l+3, r_-3, 12):
        t.boite(CREUX, x, b, 3, 4)
    t.boite(ROUGE_O, l+34, h+6, 18, 5); t.boite(ECRU_O, l+37, h+8, 7, 1)
    t.boite(CREUX, 740, y-60, 20, 2); t.boite(CREUX, 744, y-58, 14, 11); t.trait(ECRU_O, [(747, y-50), (754, y-56)], 1); t.trait(ECRU_O, [(747, y-56), (754, y-50)], 1)


def etoffes(t):
    y = -28; l, r_, h, b = appuis('Toit du guetteur')
    planches(t, 919, y-48, 81, 48, 51, 'gris', 'bleu'); enduit(t, 919, b, 81, y-48-b, 'azur', 57); appareil(t, 919, y-10, 81, 10, 'pierre', 53, 5); rapiecer(t, 966, y-64, 22, 10, 54, 'bois'); rapiecer(t, 926, y-104, 16, 10, 55, 'gris')
    for v in (y-48, y-86):
        t.boite(CREUX, 914, v, 90, 4); t.boite(REFLET, 914, v, 34, 1); t.boite(NEIGE, 914, v-1, 12, 1); t.boite(NEIGE, 990, v-1, 14, 1)
    for x in (918, 960, 998):
        t.boite(CREUX, x, b, 3, y-b)
    t.trait(CREUX, [(921, y-50), (959, y-82)], 2); t.trait(CREUX, [(998, y-50), (963, y-82)], 2)
    t.boite(CREUX, 927, y-38, 30, 26); t.boite(FEU_O, 928, y-37, 28, 24); t.boite(FEU, 930, y-34, 24, 18)
    for x, w, k, c in ((931, 4, 17, ROUGE_O), (936, 5, 13, CREUX), (942, 4, 18, ECRU_O), (947, 6, 11, ROUGE)):
        t.boite(c, x, y-13-k, w, k)
    FEUX.append([942, y-25, 36, .8]); porte(t, 972, y, 14, 28)
    fenetre(t, 932, y-72, 2, 6, 4, 7, .55, 16); t.boite(CREUX, 974, y-74, 12, 11); fenetre(t, 976, y-108, 2, 5, 3, 5, .5, 14)
    appui(t, 'Toit du guetteur', 52, 16, 'ardoise'); t.forme(CREUX, [(l-8, h+9), (l, h+4), (l, b), (l-8, b-1)]); t.forme(CREUX, [(r_-1, h+4), (r_+7, h+9), (r_+7, b-1), (r_-1, b)]); assombrir(t, l, b, r_-l, 5)
    for x in range(l-2, r_+2, 13):
        t.boite(CREUX, x, b, 3, 5)
    t.boite(CREUX, 943, h-8, 26, 2); t.boite(REFLET, 943, h-8, 14, 1); t.boite(CREUX, 946, h-6, 2, 6); t.boite(CREUX, 964, h-6, 2, 6); t.boite(CREUX, 943, h-15, 2, 8)
    bache(t, [(921, y-42), (928, y-46), (960, y-45)], 9, 'ocre', 56, None, 2)
    lanterne(t, 914, b-1, 6, 26, .8); mat(t, 996, h, 30, CREUX, True, 3)
    t.cable(CREUX, (869, -96), (917, -112), 7)
    for u, w, k, c in ((880, 8, 24, ROUGE), (891, 6, 31, ECRU_O), (901, 7, 20, ROUGE_O)):
        q = (u-872)/45; TISSUS.append([u, round(-95-16*q+28*q*(1-q)), w, k, c])


def etal(t):
    y = -28
    for x in (1056, 1132):
        t.boite(CREUX, x, y-50, 3, 50); t.boite(REFLET, x, y-44, 1, 20)
    t.boite(CREUX, 1059, y-54, 73, 38); r = alea(6)
    for v in (y-32, y-20):
        x = 1063
        while x < 1127:
            w, k = int(r.integers(2, 6)), int(r.integers(3, 8)); t.boite([JOUR, OMBRE, ROUGE_O, JOUR, ECRU_O, FEU_O][int(r.integers(0, 6))], x, v-k, w, k); x += w+int(r.integers(1, 5))
        t.boite(REFLET, 1061, v, 70, 1)
    planches(t, 1058, y-14, 76, 14, 61, 'gris', 'vert'); t.boite(CREUX, 1055, y-17, 82, 3); t.boite(REFLET, 1055, y-17, 36, 1)
    haut = [(1050, y-48), (1060, y-59), (1094, y-56), (1132, y-60), (1142, y-48)]; bache(t, haut, 13, 'rouge', 62, 'vert', 5); toit(t, [(1060, y-60), (1078, y-58)], 1, 63); toit(t, [(1104, y-58), (1132, y-61)], 1, 64)
    lanterne(t, 1076, y-43, 5, 26, .8); lanterne(t, 1114, y-43, 7, 24, .7)
    for x, v, w, k in ((1139, y, 14, 12), (1142, y-12, 9, 7), (1040, y, 9, 11)):
        t.boite(CREUX, x, v-k, w, k); t.boite(OMBRE, x+1, v-k+2, w-2, k-3); t.boite(REFLET, x, v-k, w//2, 1)


def quai(t):
    y = -56
    t.boite(CREUX, 1267, y-68, 2, 68); t.boite(CREUX, 1264, y-3, 8, 3); t.trait(CREUX, [(1268, y-68), (1274, y-72), (1282, y-71)], 1); lanterne(t, 1282, y-71, 4, 36, 1.)
    vo, vj, vc = MAT['vert']; go, gj, gc = MAT['gris']; Y = y-104                                              # Y : la hauteur du câble porteur
    for a, b_, k in (((1100, -262), (1344, Y), 22), ((1344, Y), (1422, Y), 3), ((1422, Y), (1900, -330), 74)):   # porteur, puis tracteur plus fin dessous
        t.cable(CREUX, a, b_, k); t.cable(CREUX, (a[0], a[1]+1), (b_[0], b_[1]+1), k)
    t.cable(CREUX, (1344, Y+7), (1422, Y+7), 3)
    for x in (1344, 1422):                                                                                  # deux pylônes : pied boulonné, fût, tête à galets
        t.boite(CREUX, x-4, Y+10, 9, y-Y-10); t.boite(vo, x-3, Y+10, 7, y-Y-10); t.boite(vj, x-3, Y+10, 4, y-Y-10); t.boite(vc, x-3, Y+16, 1, 50)
        for v in range(Y+22, y-12, 15):
            t.boite(CREUX, x-3, v, 7, 1); t.boite(vc, x-2, v+1, 1, 1); t.boite(vo, x+2, v+1, 1, 1)
        t.boite(ROUGE_O, x-3, y-48, 7, 6); t.boite(ROUGE, x-3, y-48, 4, 3)
        t.forme(CREUX, [(x-4, Y+24), (x-15, Y+11), (x-9, Y+11), (x, Y+19), (x+9, Y+11), (x+15, Y+11), (x+4, Y+24)]); t.boite(CREUX, x-16, Y+8, 33, 5); t.boite(vj, x-15, Y+9, 20, 2); t.boite(vc, x-15, Y+9, 12, 1)
        for q in (-12, -4, 4, 12):                                                                           # les galets portent le câble
            t.boite(CREUX, x+q-2, Y+2, 5, 6); t.boite(CREUX, x+q-1, Y+1, 3, 8); t.boite(gj, x+q-1, Y+3, 2, 3); t.boite(gc, x+q-1, Y+3, 1, 1)
        t.forme(CREUX, [(x-9, y-4), (x-7, y-9), (x+8, y-9), (x+10, y-4)]); t.boite(gj, x-6, y-8, 8, 1); t.boite(gc, x-5, y-6, 1, 1); t.boite(gc, x+5, y-6, 1, 1)
        t.boite(NEIGE, x-16, Y+7, 3, 1); t.boite(NEIGE, x-8, Y+7, 3, 1); t.boite(NEIGE, x+7, Y+7, 3, 1); t.boite(NEIGE, x+14, Y+7, 3, 1)
    t.boite(CREUX, 1330, y-4, 106, 4); t.boite(MAT['pierre'][1], 1331, y-3, 60, 2); t.boite(NEIGE, 1330, y-5, 106, 1)
    # Le chariot : quatre galets sur le câble, un axe, puis la suspension en fourche jusqu'aux deux oreilles du toit.
    x = 1383; C = Y+3
    for d in (-1, 1):
        t.trait(CREUX, [(x+d*2, C+9), (x+d*4, C+17), (x+d*15, y-57)], 4); t.trait(gj, [(x+d*2, C+10), (x+d*4, C+17), (x+d*15, y-57)], 1); t.boite(CREUX, x+d*15-4, y-59, 9, 6); t.boite(gj, x+d*15-3, y-58, 5, 2)
    t.trait(CREUX, [(x-8, C+26), (x+8, C+26)], 2)
    t.boite(CREUX, x-13, C-1, 27, 5); t.boite(gj, x-12, C, 16, 2); t.boite(gc, x-12, C, 7, 1); t.forme(CREUX, [(x-5, C+3), (x+6, C+3), (x+4, C+12), (x-3, C+12)]); t.boite(ROUGE, x-1, C+6, 3, 3); t.boite(FEU_C, x, C+7, 1, 1)
    for q in (-11, -5, 5, 11):
        t.boite(CREUX, x+q-2, C-6, 5, 6); t.boite(CREUX, x+q-1, C-7, 3, 8); t.boite(gj, x+q-1, C-5, 2, 3); t.boite(gc, x+q-1, C-5, 1, 1)
    cabine(t, 1356, y-9, 55, 45, 82, 'VVBV', None, True)
    for d in (-1, 1):                                                                                       # les oreilles sortent de la neige
        t.boite(CREUX, x+d*15-3, y-60, 7, 7); t.boite(gj, x+d*15-2, y-59, 4, 3); t.boite(gc, x+d*15-1, y-58, 1, 1)
    for a in (1362, 1396):                                                                                  # à quai : deux butées de bois sous les patins
        t.boite(CREUX, a, y-9, 10, 5); t.boite(MAT['bois'][1], a+1, y-8, 8, 3); t.boite(MAT['bois'][2], a+1, y-8, 4, 1)
    for a, k in ((1377, 3), (1391, 4), (1405, 2)):
        t.boite(NEIGE_O, a, y-13, 1, k)
    t.boite(CREUX, 1304, y-8, 24, 2); t.boite(NEIGE, 1304, y-9, 24, 1); t.boite(CREUX, 1307, y-6, 2, 6); t.boite(CREUX, 1323, y-6, 2, 6)


def arc(t):
    """La porte : un arc des anciens, brisé comme la Couronne."""
    y, x = -56, 1534; cy = y-72; gx, gy = t.grille(); o, j, c = MAT['pierre']
    voussoirs(t, x, cy, 42, 51, 'pierre', 94, 17, (11, 12), 0); voussoirs(t, x, cy, 33, 42, 'pierre', 95, 13, (), 0)      # deux rouleaux : celui du dessus a perdu deux pierres, l'autre tient
    d = np.hypot(gx+.5-x, gy+.5-cy); a = np.degrees(np.arctan2(gy+.5-cy, gx+.5-x)) % 360
    n = 2+1.6*bruit(a/6, 0*a, 96); t.a[(d >= 51) & (d < 51+n) & (a > 214) & (a < 295)] = NEIGE; t.a[(d >= 42) & (d < 44) & (a > 299) & (a < 318)] = NEIGE_O
    for s in (-1, 1):                                                          # piédroits : socle, fût appareillé, imposte
        p = x+s*42; t.boite(CREUX, p-9, cy, 18, 72); appareil(t, p-8, cy, 16, 72, 'pierre', 97+s, 9)
        for v in range(cy+8, y-8, 9):
            t.boite(CREUX, p-8, v, 16, 1); t.boite(CREUX, p-3+(v//9 % 2)*6, v-8, 1, 8)
        t.boite(c, p-8, cy+6, 1, 44); t.boite(CREUX, p+4, cy+4, 4, 62) if s > 0 else assombrir(t, p+3, cy+4, 5, 62)
        for e, v, h in ((3, cy-2, 4), (1, cy+2, 3), (2, y-11, 4), (4, y-7, 7)):
            t.boite(CREUX, p-9-e, v-1, 18+2*e, h+1); t.boite(o, p-8-e, v, 16+2*e, h-1); t.boite(j, p-8-e, v, 10+e, h-1); t.boite(c, p-8-e, v, 7, 1)
        t.boite(NEIGE, p-13, y-8, 26, 1); TISSUS.append([p-5, y-60, 10, 30, ROUGE])
    for u, w, k in ((x+68, 13, 8), (x+84, 9, 5)):                              # les deux pierres tombées, au pied
        t.forme(CREUX, [(u, y), (u+1, y-k), (u+w-3, y-k-2), (u+w, y-3), (u+w, y)]); t.boite(j, u+2, y-k+1, w-6, k-3); t.boite(NEIGE, u+1, y-k-1, w-4, 2)
    t.forme(CREUX, [(x-10, cy-56), (x+10, cy-56), (x+6, cy-30), (x-6, cy-30)]); t.forme(j, [(x-8, cy-54), (x+8, cy-54), (x+5, cy-32), (x-5, cy-32)]); t.forme(CREUX, [(x-5, cy-51), (x+5, cy-51), (x+3, cy-34), (x-3, cy-34)]); t.boite(NEIGE, x-10, cy-57, 20, 1)
    for q in range(-7, 8):
        w = round(2*(1-abs(q)/7)); t.boite(FEU, x-w, cy-43+q, 2*w+1, 1)
    t.boite(FEU_C, x, cy-47, 1, 8); FEUX.append([x+.5, cy-43, 24, .8])
    lanterne(t, x-21, cy-26, 22, 28, .8); lanterne(t, x+21, cy-26, 22, 28, .8)
    # Au-delà : le chemin, une borne, un premier mât.
    t.forme(CREUX, [(1750, y), (1752, y-30), (1758, y-36), (1764, y-30), (1766, y)]); t.boite(REFLET, 1753, y-28, 1, 18); t.boite(NEIGE, 1755, y-36, 7, 1)
    t.trait(CREUX, [(1664, y), (1667, y-52), (1671, y-66)], 3); t.trait(CREUX, [(1668, y-54), (1684, y-60)], 2); BALISES.append([1671, y-68, .4])


# ---- La grande place --------------------------------------------------------------------------
def tuilage(t, m, mat_, g, rang=4):
    """Un pan de toit vu de face : des rangs décalés, chaque tuile a son ton ; l'ombre passe sous chaque rang."""
    o, j, c = MAT[mat_]; r = alea(g); gx, gy = t.grille(); js, is_ = np.nonzero(m)
    if not len(js):
        return
    y0, x0, x1 = js.min()+t.t, is_.min()+t.l, is_.max()+t.l; rg = (gy-y0)//rang; col = (gx-x0+(rg % 2)*2)//5
    n = r.random((int(rg.max())+2, int(col.max())+2)); v = n[np.clip(rg, 0, None), np.clip(col, 0, None)]
    jour = gx < x0+(x1-x0)*.62+6*bruit(gy/6, 0*gx, g)
    a = np.where(v < np.where(jour, .74, .3), j, o); a = np.where((v > .9) & jour & ((gy-y0) % rang == 0), c, a)
    a = np.where((gy-y0) % rang == rang-1, o, a); a = np.where(((gx-x0+(rg % 2)*2) % 5 == 4) & ((gy-y0) % rang >= rang-2), CREUX, a); a = np.where(v < .025, CREUX, a)
    t.a[m] = a[m]


def pan(t, x0, x1, y, h, mat_, g, rentre=6, debord=5, neige=.45):
    """Un toit à égout : trapèze de tuiles, faîte blanc, neige qui glisse par plaques, larmier sombre."""
    haut = [(x0-debord, y), (x0+rentre, y-h), (x1-rentre, y-h), (x1+debord, y)]
    t.forme(CREUX, [(x0-debord-1, y+2), (x0-debord, y-1), (x0+rentre-1, y-h-1), (x1-rentre+1, y-h-1), (x1+debord, y-1), (x1+debord+1, y+2)]); m = t.masque(haut); tuilage(t, m, mat_, g)
    gx, gy = t.grille(); l = neige*h+3.4*bruit(gx/7, 0*gy, g+1)+2*bruit(gx/2.6, 0*gy, g+2); n = m & (gy-y+h < l); t.a[n] = NEIGE; t.a[m & ~n & (gy-y+h < l+1.4)] = NEIGE_O
    t.a[n & (gx > x0+(x1-x0)*.66) & (bruit(gx/4, gy/2, g+3) > -.2)] = NEIGE_O
    t.boite(CREUX, x0-debord, y, x1-x0+2*debord, 2); t.boite(MAT['bois'][1], x0-debord+1, y, (x1-x0)*.6, 1); r = alea(g+5)
    for x in range(x0-debord+2, x1+debord-1):
        if r.random() < .13:
            t.boite(NEIGE_O, x, y+1, 1, int(r.integers(2, 6)))
    toit(t, [(x0+rentre-1, y-h-2), (x1-rentre+1, y-h-2)], 2, g+6); t.a[(gy >= y-h+1) & (gy < y-h+4) & n & (t.a == CREUX)] = NEIGE
    for x in range(x0-debord, x1+debord-3, 9):                                   # de la neige retenue au bord
        if r.random() < .5:
            t.boite(NEIGE, x, y-1, int(r.integers(3, 8)), 1)


def croisee(t, x, y, w, h, feu=True, volets=None, feux=None):
    """Une fenêtre à croisillons, son appui enneigé, ses volets de couleur."""
    t.boite(CREUX, x-1, y-1, w+2, h+2)
    if feu:
        t.boite(FEU_O, x, y, w, h); t.boite(FEU, x, y+1, w-1, h-1); t.boite(FEU_C, x+1, y+h//2, max(1, w-3), h//2-1)
        if feux is not None:
            feux.append([x+w/2, y+h/2, 12+w, .55])
    else:
        t.boite(OMBRE, x, y, w, h); t.boite(MAT['azur'][0], x, y, w, h//2); t.boite(MAT['azur'][2], x+1, y+1, 1, h//2)
    t.boite(CREUX, x+w//2, y, 1, h); t.boite(CREUX, x, y+h//2-1, w, 1)
    if volets:
        o, j, c = MAT[volets]
        for q in (x-5, x+w+1):
            t.boite(CREUX, q, y-1, 4, h+2); t.boite(j if q < x else o, q, y, 4 if q > x else 3, h); t.boite(c if q < x else j, q, y, 1, h)
            for v in range(y+2, y+h-1, 3):
                t.boite(o if q < x else CREUX, q+1, v, 2, 1)
    t.boite(CREUX, x-2, y+h+1, w+4, 1); t.boite(NEIGE, x-2, y+h, w+4, 1)


def colombage(t, x, y, w, h, travees, g, bois_='bois', croix=()):
    """Un pan de bois : sablières, poteaux, et une écharpe dans les travées pleines."""
    o, j, c = MAT[bois_]; pas = w/travees
    for i in range(travees):
        if i in croix:
            a, b = x+i*pas+2, x+(i+1)*pas-1; q = [(a, y+h-2), (b, y+2)] if (i+g) % 2 else [(a, y+2), (b, y+h-2)]; t.trait(CREUX, q, 3); t.trait(j, q, 1)
    for i in range(travees+1):
        u = round(x+i*pas)-(i == travees)*3; t.boite(CREUX, u, y, 3, h); t.boite(j if i < travees*.6 else o, u, y, 2, h); t.boite(c, u, y+2, 1, max(2, h//3))
    for v in (y, y+h-3):
        t.boite(CREUX, x, v, w, 3); t.boite(o, x, v, w, 2); t.boite(j, x, v, round(w*.6), 1)


def enduit(t, x, y, w, h, m, g):
    """Un mur à la chaux : calme, un peu lavé, écaillé par endroits jusqu'à la pierre."""
    o, j, c = MAT[m]; gx, gy = t.grille(); k = (gx >= x) & (gx < x+w) & (gy >= y) & (gy < y+h); t.a[k] = j
    t.a[k & (gx > x+w*.66+3*bruit(gy/5, 0*gx, g))] = o; t.a[k & (gx < x+w*.3+4*bruit(gy/4, 0*gx, g+1)) & (bruit(gx/7, gy/3, g+2) > -.1)] = c
    t.a[k & (bruit(gx/6, gy/5, g+3) > .66)] = MAT['pierre'][1]; t.a[k & (bruit(gx/3, gy/9, g+4) > .7)] = o


def maison(t, x, b, w, h0, etages, mur_, toit_, g, ht=26, enc=2, travees=4, volets='sarcelle', soubassement='clair', feux=None, pignon=False, boutique=None, chem=None, noirs=()):
    """Une maison de la place : rez de pierre, étages à pans de bois qui débordent, toit qu'on reconnaît de loin. b : le pied."""
    r = alea(g); y = b-h0
    H = y-sum(etages); e = enc*len(etages)
    if chem is not None:
        n = len(FUMEES); cheminee(t, x+chem, H-ht-13, H-4, 8, g+60, 1, .7)
        if feux is not None:                                                     # sa fumée suit son plan : trop fine pour deux glissements, on s'en passe
            del FUMEES[n:]
    appareil(t, x, y, w, h0, soubassement, g+1, 5); t.boite(CREUX, x-1, y, 1, h0); t.boite(CREUX, x+w, y, 1, h0)
    for i, h in enumerate(etages):
        y -= h; a, l = x-enc*(i+1), w+2*enc*(i+1); t.boite(CREUX, a-1, y, l+2, h); enduit(t, a, y, l, h, mur_, g+10*i)
        pas = l/travees; pris = [q for q in range(travees) if (q+i) % 2 == (0 if travees % 2 else i % 2)]; colombage(t, a, y, l, h, travees, g+i, 'bois', [q for q in range(travees) if q not in pris])
        for q in pris:
            u = round(a+(q+.5)*pas)-3; croisee(t, u+1, y+6, 6, h-13, (i, q) not in noirs, volets if pas > 17 else None, feux)
        for u in range(a+2, a+l-3, 9):                                           # abouts de solives sous l'avancée
            t.boite(CREUX, u, y+h, 4, 3); t.boite(MAT['bois'][1], u+1, y+h, 2, 2)
        assombrir(t, x, y+h+1, w, 4)
    a, l = x-e, w+2*e
    if pignon:
        f = a+l//2; m = t.masque([(a, y), (f, y-ht), (a+l-1, y)]); s = Toile(a-2, y-ht-2, a+l+2, y+2); enduit(s, a, y-ht, l, ht+1, mur_, g+40); j_, i_ = s.t-t.t, s.l-t.l; z = t.a[j_:j_+s.h, i_:i_+s.w]; k = m[j_:j_+s.h, i_:i_+s.w]; z[k] = s.a[k]
        t.trait(CREUX, [(f, y-ht), (f, y)], 3); t.trait(MAT['bois'][1], [(f, y-ht), (f, y)], 1); t.trait(CREUX, [(a+l*.22, y-ht*.42), (a+l*.78, y-ht*.42)], 3); t.trait(MAT['bois'][1], [(a+l*.24, y-ht*.42), (a+l*.76, y-ht*.42)], 1)
        croisee(t, f-3, y-round(ht*.42)-9, 6, 7, True, None, feux); rive = [(a-6, y+5), (f, y-ht-3), (a+l+5, y+5)]
        o, j, c = MAT[toit_]
        for d, c_ in ((0, CREUX), (1, o), (2, j), (3, o), (5, CREUX)):
            t.trait(c_, [(u, v+d) for u, v in rive], 2)
        toit(t, rive, 2, g+41); assombrir(t, a+2, y, l-4, 3)
    else:
        assombrir(t, a, y, l, 4); pan(t, a, a+l, y, ht, toit_, g+42)
    if boutique:
        n, x0, l0 = boutique; t.boite(CREUX, x0-1, b-24, l0+2, 17); t.boite(FEU_O, x0, b-23, l0, 15); t.boite(FEU, x0+1, b-19, l0-2, 11); q = x0+2
        while q < x0+l0-4:
            k, z = int(r.integers(3, 6)), int(r.integers(4, 11)); t.boite([MAT['tuile'][1], CREUX, MAT['chaux'][1], MAT['ardoise'][1], MAT['sarcelle'][0]][int(r.integers(0, 5))], q, b-8-z, k, z); q += k+int(r.integers(1, 3))
        for q in range(x0+l0//3, x0+l0-2, l0//3):
            t.boite(CREUX, q, b-23, 1, 15)
        t.boite(CREUX, x0-2, b-8, l0+4, 3); t.boite(MAT['bois'][2], x0-2, b-8, l0//2, 1)
        (feux if feux is not None else FEUX).append([x0+l0/2, b-15, 26, .7]); bache(t, [(x0-3, b-28), (x0+l0+3, b-28)], 6, n, g+43, 'chaux', 1)


def enseigne(t, x, y, m, signe):
    """Une potence et sa plaque de tôle, un seul signe lisible."""
    t.boite(CREUX, x-1, y, 15, 2); t.boite(CREUX, x+3, y+2, 1, 2); t.boite(CREUX, x+10, y+2, 1, 2); t.boite(CREUX, x, y+4, 14, 12); t.boite(MAT[m][1], x+1, y+5, 12, 10); t.boite(MAT[m][2], x+1, y+5, 12, 1)
    for u, v in signe:
        t.boite(ECRU, x+3+u, y+6+v, 1, 1)


def bourg():
    """Les façades du fond de la place : claires, serrées, aucune ne ressemble à sa voisine. Le beffroi se reconnaît de loin."""
    t = Toile(380, -240, 1140, 40); b = -24; F = FEUX_BOURG
    maison(t, 440, b, 44, 22, (24,), 'azur', 'tuile', 601, 22, 2, 3, 'moutarde', 'clair', F)
    maison(t, 494, b, 40, 24, (24, 22), 'chaux', 'mousse', 602, 30, 1, 2, 'tuile', 'clair', F, True)
    maison(t, 548, b, 52, 22, (24, 22), 'rose', 'ardoise', 603, 24, 2, 3, 'chaux', 'pierre', F, False, ('moutarde', 554, 26), 38)
    # Le beffroi : pierre claire, horloge arrêtée des anciens, toit de cuivre verdi.
    x, w = 614, 36; appareil(t, x, -146, w, 122, 'clair', 604, 6); t.boite(CREUX, x-1, -146, 1, 122); t.boite(CREUX, x+w, -146, 1, 122); assombrir(t, x+24, -146, 12, 122)
    for v in (-62, -98, -146):
        t.boite(CREUX, x-3, v-1, w+6, 5); t.boite(MAT['clair'][1], x-2, v, w+4, 2); t.boite(MAT['clair'][2], x-2, v, 20, 1); t.boite(NEIGE, x-3, v-2, 12, 1); t.boite(NEIGE, x+w-6, v-2, 9, 1)
    gx, gy = t.grille(); d = np.hypot(gx+.5-x-18, gy+.5+122)
    t.a[d < 13] = CREUX; t.a[d < 12] = MAT['cuivre'][1]; t.a[d < 10] = CREUX; t.a[d < 9.3] = MAT['chaux'][2]; t.a[(d < 9.3) & (gx > x+22)] = MAT['chaux'][1]; a = np.degrees(np.arctan2(gy+.5+122, gx+.5-x-18)) % 30; t.a[(d < 9) & (d > 6.6) & ((a < 5) | (a > 25))] = CREUX
    t.trait(CREUX, [(x+18, -122), (x+18, -129)], 1); t.trait(CREUX, [(x+18, -122), (x+13, -119)], 1); t.boite(ROUGE, x+17, -123, 2, 2)
    for u in (x+7, x+22):
        niche(t, u, -68, 8, 18, FEU_O); t.boite(FEU, u+1, -80, 5, 11); t.boite(CREUX, u+3, -84, 1, 16); F.append([u+4, -76, 18, .6])
    niche(t, x+10, -24, 16, 26, OMBRE); planches(t, x+11, -42, 14, 18, 605, 'bois'); t.boite(CREUX, x+4, -172, 28, 26)
    for u in (x+4, x+15, x+28):
        t.boite(MAT['clair'][1], u, -172, 4, 26); t.boite(MAT['clair'][2], u, -172, 1, 20)
    t.forme(MAT['cuivre'][1], [(x+20, -164), (x+24, -164), (x+26, -153), (x+18, -153)]); t.boite(MAT['cuivre'][2], x+20, -163, 1, 9); t.boite(CREUX, x+21, -152, 2, 2)      # la cloche
    f = [(x-3, -171), (x+4, -182), (x+12, -190), (x+17, -208), (x+19, -208), (x+24, -190), (x+32, -182), (x+39, -171)]; t.forme(CREUX, [(u+(1 if u > x+18 else -1), v-1) for u, v in f]); tuilage(t, t.masque(f), 'mousse', 606, 3)
    t.trait(NEIGE, f[:4], 2); t.trait(NEIGE_O, f[4:], 1); mat(t, x+18, -206, 14, CREUX); t.boite(CREUX, x+18, -219, 7, 4); t.boite(MAT['tuile'][1], x+19, -218, 5, 2)
    maison(t, 664, b, 58, 24, (25,), 'miel', 'tuile', 607, 34, 3, 3, 'mousse', 'clair', F, True, ('sarcelle', 672, 24))
    maison(t, 736, b, 46, 22, (24, 23, 20), 'chaux', 'ardoise', 608, 20, 1, 3, 'tuile', 'clair', F, False, None, 8, ((1, 1),))
    # Une tour ronde de grenier, coiffée de chaume.
    x, w = 796, 34; enduit(t, x, -92, w, 68, 'rose', 609); t.boite(CREUX, x-1, -92, 1, 68); t.boite(CREUX, x+w, -92, 1, 68); appareil(t, x, -36, w, 12, 'clair', 610, 5); assombrir(t, x+25, -92, 9, 68)
    croisee(t, x+7, -82, 6, 9, True, None, F); croisee(t, x+19, -62, 6, 9, True, None, F); niche(t, x+11, -24, 12, 20, OMBRE); m = t.masque([(x-6, -90), (x+16, -132), (x+18, -132), (x+w+6, -90)]); t.forme(CREUX, [(x-8, -88), (x+16, -135), (x+18, -135), (x+w+8, -88)]); tuilage(t, m, 'chaume', 611, 5); toit(t, [(x-7, -91), (x+17, -136), (x+w*.8, -112)], 2, 612); assombrir(t, x, -88, w, 4)
    maison(t, 844, b, 56, 24, (24, 22), 'azur', 'tuile', 613, 26, 2, 4, 'moutarde', 'pierre', F, False, ('prune', 852, 26), 44)
    maison(t, 912, b, 42, 22, (25, 24), 'miel', 'mousse', 614, 32, 1, 2, 'sarcelle', 'clair', F, True)
    maison(t, 966, b, 50, 24, (24,), 'chaux', 'ardoise', 615, 24, 2, 3, 'tuile', 'clair', F, False, None, 34)
    maison(t, 1028, b, 42, 20, (22,), 'rose', 'chaume', 616, 20, 2, 2, 'sarcelle', 'clair', F)
    appareil(t, 440, -26, 632, 40, 'clair', 617, 6); t.boite(CREUX, 440, -26, 632, 1)                # le quartier est bâti sur une terrasse
    t.l -= 38                                                                  # d'aplomb quand l'héroïne est au milieu de la place : 730 × .08, à droite de l'origine du monde
    for q in F:
        q[0] -= 38
    return t


def boule(t, x, y, r, m):
    o, j, c = MAT[m] if isinstance(m, str) else m; gx, gy = t.grille(); d = np.hypot(gx+.5-x, gy+.5-y); t.a[d < r+.8] = CREUX; t.a[d < r] = o; t.a[(d < r) & (gx-x+gy-y < r*.4)] = j; t.boite(c, x-r*.5, y-r*.6, 1, 1)


def cageot(t, x, y, w, h, m, g, r_=2.):
    """Un cageot penché vers le client, plein à ras."""
    r = alea(g); o, j, c = MAT['bois']; t.boite(CREUX, x-1, y-h, w+2, h); t.boite(j, x, y-h+1, w, h-2); t.boite(c, x, y-h+1, w//2, 1)
    for v in range(y-h+3, y-1, 3):
        t.boite(o, x, v, w, 1)
    for k in range(2):
        u = x+r_-k
        while u < x+w-1:
            boule(t, round(u), y-h-k*round(r_), r_, m if r.random() < .85 else 'moutarde'); u += 2*r_
    

def panier(t, x, y, m, plein='moutarde'):
    o, j, c = MAT[m]; t.forme(CREUX, [(x-1, y-7), (x+11, y-7), (x+9, y), (x+1, y)]); t.boite(o, x+1, y-6, 8, 5); t.boite(j, x+1, y-6, 5, 5); t.boite(c, x, y-7, 6, 1)
    for u in (2, 5, 8):
        boule(t, x+u, y-8, 1.6, plein)


def tonneau(t, x, y, w=11, h=14):
    o, j, c = MAT['bois']; t.forme(CREUX, [(x+1, y-h), (x+w-1, y-h), (x+w, y-h//2), (x+w-1, y), (x+1, y), (x, y-h//2)]); t.boite(o, x+1, y-h+1, w-2, h-2); t.boite(j, x+2, y-h+1, w//2, h-2); t.boite(c, x+2, y-h+2, 1, h-5)
    for v in (y-h+3, y-4):
        t.boite(MAT['gris'][0], x+1, v, w-2, 1); t.boite(MAT['gris'][2], x+2, v, 3, 1)


def sac(t, x, y, w, h, m, creme='chaux'):
    """Un sac ouvert, bord roulé, et son cône de couleur."""
    o, j, c = MAT[creme]; t.forme(CREUX, [(x-1, y), (x, y-h), (x+w, y-h), (x+w+1, y)]); t.forme(o, [(x, y-1), (x+1, y-h+1), (x+w-1, y-h+1), (x+w, y-1)]); t.boite(j, x+1, y-h+2, w//2, h-2); t.boite(c, x, y-h, w, 2); t.boite(j, x+w//2, y-h+1, w//2, 1)
    p, q, z = MAT[m]; t.forme(CREUX, [(x, y-h), (x+w//2, y-h-6), (x+w, y-h)]); t.forme(p, [(x+1, y-h), (x+w//2, y-h-5), (x+w-1, y-h)]); t.forme(q, [(x+1, y-h), (x+w//2, y-h-5), (x+w//2, y-h)]); t.boite(z, x+w//2-1, y-h-4, 1, 2)


def voile(t, haut, bas, m, g, raies=None, pieces=2):
    """Une grande toile tendue entre des perches : elle pèse, ses plis tombent des attaches, son ourlet bat."""
    r = alea(g); x0, x1 = round(haut[0][0]), round(haut[-1][0]); xs = np.arange(x0, x1+1); L = x1-x0
    a = np.interp(xs, *zip(*haut))+1.*np.interp(xs, *zip(*haut))*0; b = np.interp(xs, *zip(*bas))
    k = (xs-x0)/L; a = np.rint(a).astype(int); b = np.rint(b+1.4*bruit(xs/3, 0*xs, g)+2*np.abs((xs-x0) % 9-4.5)/4.5).astype(int); s = Toile(x0-3, int(a.min())-4, x1+4, int(b.max())+9)
    o, j, c = MAT[m]; ro, rj, rc = MAT[raies] if raies else (o, j, c)
    for x, p, q in zip(xs, a, b):
        i = (x-x0)//9; O, J, C = (ro, rj, rc) if raies and i % 2 else (o, j, c); s.boite(CREUX, x, p-1, 1, q-p+2); s.boite(J, x, p, 1, q-p)
        for v in range(p, q):                                                   # plis obliques, partis des perches
            z = bruit((x-x0+(v-p)*(.5 if x < (x0+x1)/2 else -.5))/4.2, v/40, g+1)
            if z < -.22 or v > q-2:
                s.boite(O, x, v, 1, 1)
            elif z > .45 and v < p+(q-p)*.7:
                s.boite(C, x, v, 1, 1)
        if r.random() < .08:
            s.boite(O, x, q, 1, int(r.integers(2, 5)))
    for _ in range(pieces):
        i = int(r.integers(6, L-12)); y = int((a[i]+b[i])//2)-2; w, h = int(r.integers(6, 10)), int(r.integers(4, 7)); q = ['chaux', 'ardoise', 'miel', 'mousse'][int(r.integers(0, 4))]; s.boite(MAT[q][0], xs[i], y, w, h)
        for u in range(0, w, 2):
            s.boite(ECRU, xs[i]+u, y-1, 1, 1); s.boite(ECRU, xs[i]+u, y+h, 1, 1)
    for i in range(1, L):
        if a[i] <= a[i-1] and r.random() < .3:
            s.boite(NEIGE, xs[i], a[i]-1, 1, 1)
    t.coller(s)


def perche(t, x, y0, y1, penche=0):
    t.trait(CREUX, [(x+penche, y0), (x, y1)], 4); t.trait(MAT['bois'][1], [(x+penche-1, y0), (x-1, y1)], 1); t.boite(CREUX, x-3, y1-3, 7, 3)


def comptoir(t, x, y, w, g, m='bois', peinture=None, h=14):
    planches(t, x, y-h, w, h, g, m, peinture); t.boite(CREUX, x-3, y-h-3, w+6, 3); t.boite(MAT['bois'][2], x-3, y-h-3, round((w+6)*.55), 1); assombrir(t, x, y-h, w, 3)


def grande_place(t):
    """Le marché : une maison ouvre la place, puis cinq métiers se la partagent, serrés autour d'une halle et d'un feu."""
    y = -28; o, j, c = MAT['bois']; po, pj, pc = MAT['pierre']; gx, gy = t.grille()
    # La maison des cartes : chaux claire, pans de bois, ardoise. Elle tourne le dos au froid.
    maison(t, 532, y, 60, 30, (30, 27), 'chaux', 'ardoise', 620, 32, 2, 4, 'tuile', 'clair', None, False, ('tuile', 556, 32), 46)
    porte(t, 538, y, 13, 26); lanterne(t, 596, -62, 5, 26, .8); t.boite(CREUX, 592, -63, 6, 2)
    enseigne(t, 514, -72, 'ardoise', [(0, 5), (1, 4), (2, 5), (3, 3), (4, 2), (5, 3), (6, 1), (7, 2), (3, 6), (5, 6)])
    for u, k in ((-1, 5), (4, 7), (9, 4)):                                          # rouleaux de cartes, dans un tonneau
        t.boite(CREUX, 592+u, y-14-k, 4, k+4); t.boite(MAT['chaux'][2], 593+u, y-13-k, 2, k+2)
    tonneau(t, 591, y, 13, 13)
    # L'étal de la serre : toile sarcelle, légumes en gradins.
    for x, p in ((612, -2), (668, 2)):
        perche(t, x, y-62, y, p)
    t.boite(CREUX, 616, y-40, 49, 20); t.boite(o, 617, y-39, 47, 18); r = alea(622)
    for x in range(619, 662, 6):                                                    # bottes d'herbes et tresses d'oignons, pendues au fond
        k = int(r.integers(6, 13)); t.boite(CREUX, x, y-46, 1, 5)
        for v in range(0, k, 3):
            t.boite([MAT['mousse'][1], MAT['tuile'][1], MAT['moutarde'][1]][x//6 % 3], x-1, y-42+v, 3, 2)
    comptoir(t, 614, y, 53, 623, 'bois', 'sarcelle')
    for x, m, k in ((615, 'tuile', 2.2), (633, 'mousse', 2.8), (651, 'moutarde', 2.4)):
        cageot(t, x, y-17, 15, 6, m, 624+x, k)
    voile(t, [(604, y-52), (611, y-63), (640, y-58), (669, y-64), (677, y-52)], [(604, y-42), (640, y-43), (677, y-42)], 'sarcelle', 626)
    lanterne(t, 640, y-50, 5, 26, .8)
    for x, k in ((604, 3.6), (611, 4.4)):
        boule(t, x, y-k, k, 'moutarde'); t.boite(MAT['mousse'][0], x, y-2*k-1, 2, 2)
    panier(t, 670, y, 'chaume', 'tuile')
    # La halle aux vivres : la charpente est à nu, on y voit tout ce qui pend.
    x0, x1, f = 690, 776, 733; e, p = y-54, y-102
    t.forme(CREUX, [(x0, e+2), (f, p+4), (x1, e+2)]); t.boite(CREUX, x0+4, e, x1-x0-8, 32); planches(t, x0+5, e+2, x1-x0-10, 30, 630, 'bois', None, True); assombrir(t, x0+5, e+2, x1-x0-10, 30)
    k = t.masque([(x0+8, e), (f, p+10), (x1-8, e)]); t.a[k] = OMBRE; t.a[k & ((gx-x0) % 7 == 0)] = CREUX
    for v in (e+14, e+25):                                                          # étagères : miches, fromages, bocaux
        t.boite(CREUX, x0+8, v, x1-x0-16, 2); t.boite(j, x0+8, v, 34, 1); x = x0+10; r = alea(631+v)
        while x < x1-14:
            q = int(r.integers(0, 4))
            if q == 0:
                boule(t, x+3, v-3, 2.6, 'chaume'); x += 7
            elif q == 1:
                t.boite(MAT['moutarde'][0], x, v-4, 6, 4); t.boite(MAT['moutarde'][2], x, v-4, 6, 1); x += 8
            else:
                t.boite([MAT['tuile'][1], MAT['mousse'][1], MAT['prune'][1]][int(r.integers(0, 3))], x, v-6, 3, 6); t.boite(ECRU, x, v-7, 3, 1); x += 5
    for x, k, q in ((x0+18, 9, 0), (x0+27, 7, 1), (x0+36, 11, 0), (x0+52, 8, 1), (x0+60, 11, 0), (x0+69, 7, 1)):          # jambons, chaudrons, poissons sur l'entrait
        t.boite(CREUX, x, e, 1, k-4)
        if q:
            t.forme(CREUX, [(x-3, e+k-4), (x+4, e+k-4), (x+3, e+k+2), (x-2, e+k+2)]); t.boite(MAT['cuivre'][1], x-2, e+k-3, 3, 4)
        else:
            t.forme(CREUX, [(x-1, e+k-5), (x+2, e+k-5), (x+3, e+k), (x, e+k+4), (x-3, e+k)]); t.boite(MAT['tuile'][1], x-1, e+k-2, 2, 4)
    comptoir(t, x0+10, y, x1-x0-20, 632, 'bois', 'tuile'); r = alea(633)
    for x, m, k in ((x0+12, 'chaume', 2.8), (x0+30, 'tuile', 2.2)):
        cageot(t, x, y-17, 15, 5, m, 634+x, k)
    t.boite(CREUX, x0+50, y-22, 15, 5); t.boite(MAT['azur'][1], x0+51, y-21, 13, 3)
    for u in (x0+52, x0+57):
        t.forme(MAT['azur'][2], [(u, y-22), (u+5, y-23), (u+6, y-21), (u+1, y-20)])
    for x in (x0+4, x1-8):
        t.boite(CREUX, x-1, e-2, 6, y-e+2); t.boite(j, x, e, 3, y-e); t.boite(c, x, e+6, 1, 34); t.boite(CREUX, x-3, y-5, 10, 5); t.boite(pj, x-2, y-4, 7, 3); t.boite(pc, x-2, y-4, 4, 1)
    for a, b_ in (((x0+6, e+16), (x0+20, e)), ((x1-7, e+16), (x1-21, e))):
        t.trait(CREUX, [a, b_], 4); t.trait(j, [a, b_], 1)
    t.boite(CREUX, x0-2, e-2, x1-x0+4, 5); t.boite(j, x0-1, e-1, x1-x0+2, 2); t.boite(c, x0-1, e-1, 40, 1)
    t.boite(CREUX, f-2, p+6, 5, e-p-6); t.boite(j, f-1, p+8, 2, e-p-9)
    for d in (-1, 1):
        t.trait(CREUX, [(f, e-6), (f+d*21, e-24)], 4); t.trait(j, [(f, e-6), (f+d*21, e-24)], 1)
    rive = [(x0-10, e+8), (f, p-2), (x1+10, e+8)]                                      # le toit en épaisseur : deux rangs de tuiles sur chevrons
    for d, q in ((0, CREUX), (1, MAT['tuile'][1]), (3, MAT['tuile'][0]), (4, MAT['tuile'][1]), (6, MAT['tuile'][0]), (8, CREUX)):
        t.trait(q, [(u, v+d) for u, v in rive], 3 if q != CREUX else 2)
    for i in range(0, 52, 5):
        for d in (-1, 1):
            u = f+d*i; v = p-2+(e+10-p)*i/(f-x0+10); t.boite(CREUX, u, v+3, 1, 3); t.boite(MAT['tuile'][2], u+1, v+2, 2 if d < 0 else 1, 1)
    toit(t, [(x0-10, e+8), (f, p-2), (f+17, p+15)], 2, 635); toit(t, [(f+28, p+25), (x1+10, e+8)], 1, 636)
    t.boite(CREUX, f-6, p-4, 12, 5); t.boite(MAT['cuivre'][1], f-5, p-3, 9, 3); t.boite(CREUX, f, p-14, 1, 10); t.boite(MAT['moutarde'][1], f-3, p-14, 7, 2)      # la girouette
    FEUX.append([f, e+18, 62, 1.]); lanterne(t, f-14, e+2, 6, 24, .8); lanterne(t, f+14, e+2, 6, 24, .8); bache(t, [(x0+9, e+3), (x1-9, e+3)], 4, 'chaux', 637, 'tuile', 1)
    VAPEURS.append([x0+58, y-26, 24, .5, 1])
    # Le feu de la place : une vasque des anciens, deux bancs, la marmite commune.
    t.boite(CREUX, 791, y-5, 27, 5); t.boite(pj, 793, y-4, 14, 2); t.forme(CREUX, [(793, y-10), (816, y-10), (812, y-4), (797, y-4)]); t.boite(MAT['cuivre'][1], 796, y-9, 9, 3); t.boite(MAT['cuivre'][0], 805, y-9, 8, 3); t.boite(MAT['cuivre'][2], 794, y-10, 12, 1)
    for x in (798, 803, 808):
        t.trait(CREUX, [(x-3, y-9), (x+3, y-13)], 2)
    t.trait(CREUX, [(788, y), (804, y-34), (820, y)], 2); t.boite(CREUX, 804, y-33, 1, 10); t.forme(CREUX, [(799, y-24), (810, y-24), (808, y-16), (801, y-16)]); t.boite(MAT['gris'][1], 801, y-23, 3, 5); VAPEURS.append([804, y-26, 30, .7, 1]); FEUX.append([804, y-14, 66, 1.05])
    for x in (770, 826):
        t.boite(CREUX, x, y-7, 16, 3); t.boite(c, x, y-7, 9, 1); t.boite(CREUX, x+2, y-4, 2, 4); t.boite(CREUX, x+12, y-4, 2, 4)
    # L'étal des lampes : une voile rousse, de travers, sur deux perches qui n'ont pas la même taille.
    perche(t, 846, y-78, y, -3); perche(t, 902, y-60, y, 3); t.boite(CREUX, 852, y-34, 46, 17); planches(t, 853, y-33, 44, 16, 640, 'gris'); assombrir(t, 853, y-33, 44, 16)
    comptoir(t, 851, y, 48, 641, 'gris', 'moutarde')
    for x, k, m in ((854, 8, 'cuivre'), (864, 11, 'gris'), (874, 7, 'cuivre'), (883, 10, 'sarcelle')):                    # lampes réparées, rouages, un œil de verre
        t.boite(CREUX, x, y-17-k, 7, k); t.boite(MAT[m][1], x+1, y-17-k+1, 5, k-1); t.boite(FEU, x+2, y-17-k+3, 3, max(2, k-6)); t.boite(FEU_C, x+3, y-17-k+3, 1, max(1, k-6)); t.boite(CREUX, x+2, y-18-k, 3, 1); FEUX.append([x+3, y-14-k, 12, .5])
    d = np.hypot(gx+.5-894, gy+.5-y+23); a = np.degrees(np.arctan2(gy-y+23, gx-894)) % 45; t.a[(d < 6) | (d < 7.4) & (a < 22)] = CREUX; t.a[(d < 5) & (d > 2)] = MAT['cuivre'][1]; t.a[(d < 5) & (d > 4) & (gx < 893)] = MAT['cuivre'][2]
    voile(t, [(832, y-58), (843, y-79), (868, y-66), (905, y-61), (914, y-48)], [(832, y-52), (850, y-56), (872, y-45), (914, y-42)], 'tuile', 642, None, 3)
    for x, k in ((856, 9), (866, 14), (877, 8), (888, 12)):
        lanterne(t, x, y-50, k-4, 20, .8)
    t.trait(CREUX, [(832, y-57), (824, y-2)], 1); t.trait(CREUX, [(914, y-47), (920, y-2)], 1)
    # L'étal des épices et des toiles : rayé, des sacs ouverts devant, des rouleaux debout.
    for x in (928, 984):
        perche(t, x, y-60, y)
    t.boite(CREUX, 932, y-42, 50, 26); t.boite(MAT['prune'][0], 933, y-41, 48, 24); r = alea(645)
    for i, x in enumerate(range(934, 978, 6)):
        k = int(r.integers(13, 21)); m = MAT[('tuile', 'moutarde', 'sarcelle', 'chaux', 'ardoise', 'rose')[i % 6]]; t.boite(CREUX, x, y-17-k, 6, k); t.boite(m[0], x+1, y-16-k, 4, k-1); t.boite(m[1], x+1, y-16-k, 2, k-1); t.boite(m[2], x+1, y-16-k, 4, 1)
    comptoir(t, 930, y, 53, 646, 'bois', 'prune')
    for x, m in ((933, 'moutarde'), (944, 'tuile'), (955, 'mousse'), (966, 'prune')):
        t.boite(CREUX, x, y-21, 9, 4); t.boite(j, x+1, y-20, 7, 2); t.forme(CREUX, [(x, y-21), (x+4, y-26), (x+9, y-21)]); t.forme(MAT[m][1], [(x+1, y-21), (x+4, y-25), (x+8, y-21)]); t.boite(MAT[m][2], x+3, y-24, 1, 2)
    voile(t, [(919, y-50), (927, y-62), (956, y-57), (985, y-62), (994, y-50)], [(919, y-41), (956, y-42), (994, y-41)], 'chaux', 647, 'prune')
    lanterne(t, 956, y-49, 5, 26, .8)
    for x, w, h, m in ((914, 10, 11, 'moutarde'), (988, 11, 12, 'tuile'), (1001, 9, 9, 'mousse')):
        sac(t, x, y, w, h, m)
    # Le poteau des chemins et une charrette à bras, avant la pesée.
    t.boite(CREUX, 1019, y-52, 4, 52); t.boite(j, 1020, y-51, 1, 48); t.boite(NEIGE, 1018, y-53, 6, 1)
    for v, d, m in ((y-48, 1, 'miel'), (y-38, -1, 'azur')):
        a = [(1021, v), (1036, v), (1040, v+4), (1036, v+8), (1021, v+8)]; a = a if d > 0 else [(2042-u, w) for u, w in a]; t.forme(CREUX, a); t.forme(MAT[m][1], [(u+(-1 if u > 1021 else 1 if u < 1021 else 0), w+(1 if w < v+4 else -1 if w > v+4 else 0)) for u, w in a]); t.boite(CREUX, 1026 if d > 0 else 1008, v+4, 8, 1)
    # Les fils : fanions et lampes, d'un toit à l'autre.
    guirlande(t, (599, -114), (f-4, p-1), 12, 12); guirlande(t, (f+4, p-1), (843, y-80), 14, 12); guirlande(t, (905, y-62), (985, y-63), 12, 11); guirlande(t, (985, y-62), (1090, -99), 16, 14)
    for a, b_, fl in (((594, -98), (700, -97), 10),):
        t.cable(CREUX, a, b_, fl); n = 10
        for i in range(1, n):
            k = i/n; u, v = a[0]+(b_[0]-a[0])*k, a[1]+(b_[1]-a[1])*k+4*fl*k*(1-k); q = MAT[('tuile', 'moutarde', 'sarcelle', 'chaux')[i % 4]]; t.forme(q[1], [(u-3, v+1), (u+3, v+1), (u, v+7)]); t.boite(q[0], u+1, v+1, 2, 2)


def foule(t):
    """Beaucoup de monde, avec les silhouettes provisoires. Chacun est peint à l'écart, pour respirer sans déranger son voisin."""
    M = lambda n, k=0: MAT[n][k]; y = -28; i = 0
    #  x, sol, taille, sens, manteau, tête, accent, coupe (hauteur du comptoir qui le cache)
    G = ((628, y-7, 30, 1, M('miel'), 'chapeau', ECRU, y-23), (654, y-7, 29, -1, M('tuile'), 'chignon', ECRU, y-23), (712, y-7, 31, 1, M('chaux'), 'court', ROUGE, y-22), (752, y-7, 30, -1, M('sarcelle'), 'chignon', ECRU, y-22), (875, y-7, 31, 1, M('prune'), 'capuche', None, y-29),
         (947, y-7, 30, 1, M('ardoise'), 'chapeau', FEU_O, y-26), (972, y-7, 29, -1, M('moutarde'), 'chignon', ECRU, y-22),
         (606, y, 30, 1, M('ardoise'), 'capuche', ROUGE, 0), (623, y, 28, 1, M('prune'), 'chignon', ECRU, 0), (645, y, 31, -1, M('mousse'), 'chapeau', None, 0), (660, y, 19, -1, M('tuile'), 'court', ECRU, 0), (683, y, 30, 1, M('azur'), 'chignon', ROUGE, 0),
         (703, y, 29, 1, M('tuile'), 'court', ECRU, 0), (722, y, 31, -1, M('ardoise'), 'chapeau', ROUGE, 0), (741, y, 20, 1, M('moutarde'), 'capuche', None, 0), (751, y, 28, -1, M('mousse'), 'chignon', ECRU, 0), (766, y, 30, 1, M('bois', 1), 'court', FEU_O, 0),
         (779, y, 25, 1, M('sarcelle'), 'capuche', ROUGE, 0), (788, y, 19, 1, M('miel'), 'court', ROUGE, 0), (822, y, 30, -1, M('prune'), 'chapeau', ECRU, 0), (834, y, 25, -1, M('tuile'), 'chignon', ECRU, 0), (849, y, 31, 1, M('gris'), 'court', ROUGE, 0),
         (862, y, 29, 1, M('moutarde'), 'chignon', None, 0), (889, y, 30, -1, M('sarcelle'), 'chapeau', FEU_O, 0), (908, y, 20, 1, M('ardoise'), 'court', ECRU, 0), (936, y, 29, 1, M('rose'), 'capuche', None, 0), (958, y, 31, 1, M('mousse'), 'court', ECRU, 0),
         (980, y, 28, -1, M('ardoise'), 'chignon', ROUGE, 0), (1012, y, 31, 1, M('miel'), 'chapeau', ROUGE, 0), (556, y, 29, -1, M('tuile'), 'chignon', ECRU, 0), (578, y, 31, -1, M('mousse'), 'chapeau', FEU_O, 0), (1046, y, 28, -1, M('prune'), 'capuche', ECRU, 0))
    for x, sol_, h, s, m, tete, a, coupe in G:
        X, Y = -780+(i % 60)*34, -390+(i//60)*44; i += 1; gens(t, X, Y, h, s, m, tete, a, x % 3 == 0); q = GENS.pop(); H = h+3
        if coupe:
            H = max(6, coupe-(sol_-h-3)); t.a[Y-h-3+H-t.t:Y+2-t.t, X-15-t.l:X+16-t.l] = VIDE
        GENS.append([x-14, sol_-h-3, 28, H, q[4], X-14, Y-h-3])


# ---- Les gens ------------------------------------------------------------------------------
def gens(t, x, y, h, sens, manteau, tete='court', accent=None, large=0):
    """Des silhouettes, comme dans les références : une masse, un reflet, une touche de couleur."""
    q, w, s = y-h, 5+large, sens
    t.boite(CREUX, x-3, y-6, 2, 6); t.boite(CREUX, x+1, y-6, 2, 6); t.boite(CREUX, x-3-(s < 0), y-1, 3, 1); t.boite(CREUX, x+1-(s < 0), y-1, 3, 1)
    t.forme(CREUX, [(x-w+2, q+7), (x+w-2, q+7), (x+w-1, q+13), (x+w, y-5), (x-w, y-5), (x-w+1, q+13)])
    t.forme(manteau, [(x-w+3, q+8), (x+w-4, q+8), (x+w-3, y-7), (x-w+2, y-7)])
    t.trait(REFLET, [(x-w+2, q+9), (x-w+1, y-8)], 1)
    t.trait(CREUX, [(x+s*2, q+11), (x+s*(w-1), q+17), (x+s*(w+1), q+19)], 2); t.boite(PEAU, x+s*(w+1), q+18, 2, 2)
    t.boite(CREUX, x-3, q, 7, 7); t.boite(PEAU, x-1+(s > 0), q+3, 3, 4)
    if tete == 'capuche':
        t.forme(CREUX, [(x-4, q+9), (x-4, q+2), (x, q-2), (x+4, q+2), (x+4, q+9)]); t.boite(PEAU, x+(s > 0)*1-(s < 0)*2, q+3, 2, 3)
    if tete == 'chapeau':
        t.boite(CREUX, x-6, q+2, 13, 1); t.boite(CREUX, x-3, q-2, 7, 4)
    if tete == 'chignon':
        t.boite(CREUX, x-s*3-1, q-2, 4, 4)
    if accent is not None:
        t.boite(accent, x-3, q+7, 7, 2); t.boite(accent, x-s*3, q+9, 2, 7)
    GENS.append([x-14, q-3, 28, h+3, len(GENS)*1.3])


PASSANTS = []


def habitants():
    t = Toile(-800, -500, 2480, 260); o, b, v = MAT['ocre'][0], MAT['bleu'][0], MAT['vert'][0]
    gens(t, -514, 0, 31, -1, ECRU_O, 'court', ROUGE); t.boite(CREUX, -524, -9, 7, 7)                                        # le médecin
    gens(t, -180, 84, 31, -1, ROUGE_O, 'chignon', ECRU, 1); t.trait(CREUX, [(-187, 62), (-198, 80)], 2)                     # la tenancière et son tisonnier
    gens(t, -313, 84, 28, 1, v, 'capuche', FEU_O); gens(t, -297, 84, 20, 1, ROUGE_O, 'court', ECRU); gens(t, -150, 75, 27, 1, ECRU_O, 'chapeau', ROUGE)
    gens(t, 30, 0, 31, -1, o, 'court', ECRU, 2); gens(t, 148, 0, 29, 1, b, 'chapeau', ROUGE); gens(t, 160, 0, 27, -1, ROUGE_O, 'chignon', ECRU)
    gens(t, 304, 0, 27, -1, v, 'capuche', ROUGE); gens(t, 1132, -34, 30, -1, o, 'chignon', ECRU, 1); gens(t, 1158, -28, 28, -1, b, 'capuche', None); gens(t, 1306, -28, 32, -1, ROUGE_O, 'court', None, 2)
    gens(t, 1442, -28, 30, -1, ROUGE_O, 'chignon', ECRU); gens(t, 1576, -38, 29, -1, v, 'chapeau', FEU_O, 1); gens(t, 1700, -56, 21, 1, b, 'capuche', ROUGE); gens(t, 1792, -56, 28, 1, o, 'chapeau', ECRU)
    foule(t)
    # Ceux qui marchent : peints à l'écart, le jeu les promène et leur prête des jambes.
    n = len(GENS)
    for i, (h, m, tete, a, l, x0, x1, y, vit) in enumerate(((30, ROUGE_O, 'chignon', ECRU, 1, -20, 260, 0, 13), (29, b, 'chapeau', FEU_O, 0, 1010, 1490, -28, 15), (30, MAT['sarcelle'][0], 'chignon', ECRU, 1, 536, 1000, -28, 12), (31, MAT['tuile'][0], 'court', ECRU, 1, 600, 1060, -28, 17), (19, MAT['moutarde'][0], 'capuche', None, 0, 670, 860, -28, 27), (28, MAT['prune'][0], 'chapeau', ROUGE, 0, 540, 800, -28, 14), (19, o, 'capuche', ROUGE, 0, -330, -130, 84, 24), (31, v, 'court', ECRU, 1, 1670, 1960, -56, 12))):
        x = -780+i*40; gens(t, x, -440, h, 1, m, tete, a, l); PASSANTS.append([x-14, -440-h-3, 28, h+3, x0, x1, y, vit])
    del GENS[n:]
    for x, y in ((1132, -46), (1576, -46), (-150, 69)):                            # derrière un comptoir, on ne voit que le buste
        t.a[y-t.t:y-t.t+40, x-14-t.l:x+(8 if x == 1132 else 14)-t.l] = VIDE
    return t


# ---- Le sol --------------------------------------------------------------------------------
# Une vraie terre, coupée devant nous : pavés, racines, tuyaux de cuivre, et les caves où le village garde sa chaleur.
NIVEAUX = ((-700, -400, 0), (-400, -350, 28), (-350, -110, 84), (-110, -70, 56), (-70, -30, 28), (-30, 520, 0), (520, 1660, -28), (1660, 2360, -56), (2360, 2480, -84))
CHAUDS = ('Place du Grand Poêle',)                                          # ici la neige ne tient pas


PROF = {}


def distance(air, R=112):
    """Distance de chaque point de terre au jour le plus proche, à deux pixels près : la terre suit ainsi tous ses bords, sans couture."""
    H, W = air.shape; a = air[:H//2*2, :W//2*2].reshape(H//2, 2, W//2, 2).any((1, 3)); n = R//2; d = np.where(a, 0., 1e6)
    for j in range(1, d.shape[0]):
        d[j] = np.minimum(d[j], d[j-1]+1)
    for j in range(d.shape[0]-2, -1, -1):
        d[j] = np.minimum(d[j], d[j+1]+1)
    q = np.minimum(d, n)**2; s = np.pad(q, ((0, 0), (n, n)), 'edge'); e = q.copy()
    for k in range(-n, n+1):
        e = np.minimum(e, s[:, n+k:n+k+d.shape[1]]+k*k)
    e = np.repeat(np.repeat(np.sqrt(e)*2, 2, 0), 2, 1); return np.pad(e, ((0, H-e.shape[0]), (0, W-e.shape[1])), 'edge')


def culee(t, x, h, b, d, g, large=30, pied=13):
    """Un mur qui retient la terre. Face nette du côté du jour, queue des pierres engagée dans le sol, inégale, puis des moellons épars.
    x : la face ; d : +1 si la terre est à droite."""
    r = alea(g); o, j, c = MAT['pierre']; q = lambda u, l: x+u if d > 0 else x-u-l; v = h; i = 0; jour = t.a == VIDE; bas = b+pied
    while v < bas:
        k = min(int(r.integers(6, 9)), bas-v); L = int(large*r.uniform(.45, 1.15)*(1-.35*max(0, v-b)/13)); u = 0
        while u < L:
            l = int(r.integers(9, 17))-(5 if u == 0 and i % 2 else 0); f = r.random(); t.boite(CREUX, q(u, l+1), v-1, l+1, k+1); t.boite(o, q(u, l), v, l, k-1)
            if f < .75-u/60:
                t.boite(j, q(u, l), v, l-1, max(1, k-3)); t.boite(c, q(u, l) if d > 0 else q(u, l)+1, v, int(r.integers(3, max(4, l-3))), 1)
            u += l+1
        for _ in range(int(r.integers(0, 3))):
            u += int(r.integers(2, 7)); l = int(r.integers(3, 7)); t.boite(CREUX, q(u, l)-1, v+1, l+2, 5); t.boite(o, q(u, l), v+2, l, 3); t.boite(j, q(u, l), v+2, l-2, 1); u += l
        if v < b and r.random() < .7:
            t.boite(c if d > 0 else CREUX, x, v, 1, k-2)
        v += k; i += 1
    t.a[jour] = VIDE                                                           # rien ne déborde dans le vide ni sous une voûte


def cave(t, x, y, w, h, genre, g):
    """Une pièce sous la rue. x, y : coin bas gauche."""
    r = alea(g); gx, gy = t.grille(); m = niche(t, x, y, w, h, MAT['bois'][0]) if genre != 'cabine' else t.masque([(x, y), (x, y-h+5), (x+5, y-h), (x+w-5, y-h), (x+w, y-h+5), (x+w, y)])
    if genre == 'cabine':                                                       # une nacelle enterrée, encore habitée
        t.forme(CREUX, [(x-3, y+2), (x-3, y-h+4), (x+4, y-h-3), (x+w-4, y-h-3), (x+w+3, y-h+4), (x+w+3, y+2)]); t.a[m] = MAT['bois'][0]; t.boite(MAT['cuivre'][1], x+4, y-h-3, w-16, 1)
    c = x+w*.5; z = .16*bruit(gx/4, gy/3, g); t.a[m & (np.hypot((gx-c)/(w*.46), (gy-y+h*.55)/(h*.6))+z < 1)] = MAT['bois'][1]; t.a[m & (np.hypot((gx-c)/(w*.3), (gy-y+h*.6)/(h*.4))+z < 1)] = MAT['ocre'][0]; t.a[m & (np.hypot((gx-c)/(w*.14), (gy-y+h*.76)/(h*.2))+1.6*z < 1)] = FEU_O
    voussoirs(t, c, y-h+w/2, w/2, w/2+4, 'pierre', g+7, 11, (), 1)
    for u in (x-5, x+w):                                                         # pieds-droits
        t.boite(CREUX, u, y-h+w//2, 5, h-w//2+1); t.boite(MAT['pierre'][0], u+1, y-h+w//2+1, 3, h-w//2-1)
    t.boite(CREUX, x-5, y-1, w+10, 3); t.boite(MAT['bois'][2], x+1, y-1, w-2, 1)
    if genre == 'bocaux':
        for v in (y-8, y-15):
            t.boite(CREUX, x+3, v, w-6, 1); u = x+4
            while u < x+w-7:
                k = int(r.integers(3, 6)); t.boite([ROUGE, MAT['ocre'][2], FEUILLE, FEU, MAT['cuivre'][1]][int(r.integers(0, 5))], u, v-k, 3, k); t.boite(ECRU, u, v-k, 3, 1); u += 5
    if genre in ('lit', 'cabine'):
        t.boite(CREUX, x+4, y-7, 20, 6); t.boite(ROUGE, x+9, y-8, 14, 4); t.boite(ROUGE_O, x+9, y-5, 14, 2); t.boite(ECRU, x+4, y-9, 5, 3)
        t.boite(CREUX, x+w-11, y-9, 8, 1); t.boite(CREUX, x+w-8, y-9, 2, 8); t.boite(ECRU, x+w-9, y-12, 2, 3)
    if genre == 'tonneaux':
        for i in range(max(2, (w-8)//11)):
            u = x+4+i*11; q = np.hypot(gx+.5-u-5, gy+.5-y+6); t.a[q < 5.6] = CREUX; t.a[q < 4.4] = MAT['bois'][1]; t.a[q < 2.2] = MAT['bois'][2]
    if genre == 'mousse':                                                       # champignons sous lampe
        for i in range(w//5-1):
            u = x+3+i*5; k = int(r.integers(3, 9)); t.boite(ECRU, u+1, y-k, 1, k-1); t.boite([ECRU, MAT['ocre'][2], ROUGE][i % 3], u-1, y-k-1, 5, 2)
    if genre == 'charbon':
        for i in range(26):
            u = int(r.integers(4, w-9)); k = int(r.integers(0, max(1, 13-abs(u-w//2)//2))); t.boite([CREUX, CREUX, MAT['bleu'][0]][int(r.integers(0, 3))], x+u, y-3-k, 5, 4)
        t.trait(MAT['bois'][2], [(x+w-9, y-2), (x+w-13, y-15)], 1)
    if genre == 'bete':                                                         # une bête de bât, couchée dans la paille
        t.boite(MAT['ocre'][1], x+4, y-3, w-8, 2); t.forme(CREUX, [(x+8, y-3), (x+10, y-12), (x+24, y-13), (x+29, y-8), (x+29, y-3)]); t.forme(MAT['bois'][1], [(x+10, y-4), (x+12, y-11), (x+22, y-12), (x+22, y-4)]); t.boite(CREUX, x+26, y-15, 8, 6); t.boite(CREUX, x+27, y-18, 2, 4); t.boite(MAT['bois'][1], x+27, y-14, 4, 3)
    lanterne(t, round(c), y-h+1, 2, 26, .8)


def sol():
    t = Toile(-800, -500, 2480, 260); r = alea(9); gx, gy = t.grille(); n = t.w
    haut = np.array([next((h for a, b, h in NIVEAUX if a <= x < b), 0) for x in range(t.l, t.l+n)])
    m = gy >= haut[None]
    bain = (gx >= -600) & (gx < -400) & (gy >= 28) & (gy < 84) | (gx >= -400) & (gx < -350) & (gy >= 44) & (gy < 84)
    falaise = gx < -700+np.where(gy < -2, np.clip((-gy)*.03, 0, 16)*-1-2-3*bruit(0*gy, gy/9, 15)-1.5*bruit(0*gy, gy/2.6, 16), 0)
    m = (m | falaise) & ~bain
    prof = distance(~m); PROF['sol'] = prof                                     # sous une voûte comme sous la rue, la terre se lit depuis son bord
    # La terre : trois couches ondulées, du plus chaud au plus sombre.
    t.a[m] = OMBRE; onde = 5*bruit(gx/31, gy/60, 301)+2.5*bruit(gx/8, gy/9, 302)
    t.a[m & (prof > 34+onde)] = CREUX; t.a[m & (prof < 13+.6*onde)] = JOUR
    def lame(c, x, y, l, h):
        j, i = y-t.t, x-t.l
        if 0 <= j < t.h and i >= 0 and m[j, i]:
            z, k = t.a[j:j+h, i:i+l], m[j:j+h, i:i+l]; z[k] = c
    for _ in range(30500):                                                      # lits couchés, plus serrés près du jour
        x, y = int(r.integers(-790, 2470)), int(r.integers(-480, 252)); p_ = prof[y-t.t, x-t.l]
        if p_ > 6 and r.random() < .16+.8*math.exp(-p_/34):
            lame([OMBRE, JOUR, OMBRE, CREUX][int(r.integers(0, 4))] if p_ < 40 else (OMBRE if r.random() < .75 else MAT['pierre'][0]), x, y, int(r.choice((5, 8, 13, 20))), int(r.choice((1, 1, 2))))
    n_ = 0
    while n_ < 470:                                                             # pierres, le dos au jour
        x, y = int(r.integers(-780, 2460)), int(r.integers(-400, 245)); w = int(r.integers(4, 12)); h = max(3, int(w*r.uniform(.45, .7))); i, j = x-t.l, y-t.t; p_ = prof[j, i]
        if p_ > 11 and r.random() < .1+.9*math.exp(-p_/40) and j+h+1 < t.h and m[j-1:j+h+1, i-1:i+w+1].all():
            n_ += 1; f = MAT['pierre']; t.forme(CREUX, [(x-1, y+h), (x, y+1), (x+2, y-1), (x+w-2, y-1), (x+w+1, y+h*.5), (x+w, y+h+1)]); t.forme(f[0], [(x, y+h-1), (x+1, y+1), (x+2, y), (x+w-2, y), (x+w, y+h*.5), (x+w-1, y+h)]); t.boite(f[1], x+2, y, max(1, w-5), max(1, h//2)); t.boite(f[2], x+2, y, max(1, w//2-1), 1)
    # Pavés de la rue.
    for a, b, h in NIVEAUX[:-1]:
        x = a
        while x < b:
            w = min(int(r.integers(7, 14)), b-x); t.boite(CREUX, x, h, w, 7); t.boite(MAT['pierre'][0], x, h+1, w-1, 5); t.boite(MAT['pierre'][1], x, h+1, max(1, w-4), 3); x += w
    # Le cuivre chauffe la rue : la conduite principale, et une descente vers chaque cave.
    tuyau(t, [(-235, 88), (-235, 101), (-14, 101), (-14, 15), (548, 15), (548, -13), (1688, -13), (1688, -41), (2388, -41), (2388, -69), (2480, -69)], 4); tuyau(t, [(-235, 101), (-584, 101), (-584, 87)], 4)
    # Les anciens murs, enfouis : le village est bâti dessus.
    for x0, y0, w, h, g in ((-66, 104, 104, 60, 501), (-690, 104, 74, 60, 502), (398, 44, 92, 56, 503), (1040, 40, 62, 60, 504), (1342, 42, 60, 54, 505), (1770, 8, 120, 60, 506), (1980, 10, 90, 60, 507), (2210, 12, 110, 60, 508), (598, 66, 84, 50, 511), (850, 60, 90, 60, 512), (186, 56, 96, 50, 509), (-480, 132, 86, 40, 510)):
        z = alea(g); trou = x0+w*.5
        for v in range(0, h, 9):
            u = x0+int(z.integers(-8, 1))
            while u < x0+w:
                l = int(z.integers(11, 22)); y = y0+v; arc_ = np.hypot(u+l/2-trou, (y-y0-h*.75)*1.1) < 19
                if not arc_ and z.random() < .74-.4*(v == 0) and m[min(y-t.t+8, t.h-1), min(u-t.l, n-1)]:
                    t.boite(CREUX, u-1, y-1, l+1, 9); t.boite(MAT['pierre'][0], u, y, l-1, 7); t.boite(OMBRE, u, y+4, l-1, 3)
                    if z.random() < .4:
                        t.boite(MAT['pierre'][1], u, y, l//2, 1)
                u += l
    for x, y, w, h, q in ((36, 66, 46, 27, 'tonneaux'), (110, 66, 40, 27, 'bocaux'), (308, 62, 44, 25, 'mousse'), (1114, 40, 52, 28, 'tonneaux'), (1268, 40, 44, 26, 'charbon'), (1418, 40, 44, 26, 'lit'),
                          (562, 40, 40, 26, 'lit'), (700, 46, 58, 30, 'bocaux'), (880, 40, 46, 27, 'mousse'), (1550, 42, 54, 28, 'bocaux'), (1690, 10, 44, 26, 'lit'), (-560, 144, 44, 26, 'tonneaux'), (-338, 146, 46, 27, 'charbon'), (-166, 146, 42, 26, 'bocaux'), (-680, 64, 46, 27, 'bocaux')):
        s_ = haut[x-t.l] if not -600 <= x < -350 else 84
        t.boite(CREUX, x+4, s_+6, 11, y-h//2-s_-6)
        cave(t, x, y, w, h, q, x+900); t.boite(CREUX, x+4, y-h-6, 11, h//2+8)
        for u in (x+3, x+15):                                                    # le puits est boisé
            t.boite(MAT['bois'][0], u, s_+7, 1, y-h//2-s_-8)
        if x > -20:                                                              # la conduite traverse la voûte et finit sur sa vanne
            u = x+w-11; tuyau(t, [(u, s_+15), (u, y-h+7)], 2); t.boite(CREUX, u-3, y-h+7, 6, 4); t.boite(ROUGE, u-2, y-h+8, 4, 1)
        t.boite(CREUX, x+5, y-h+2, 9, h//2); echelle(t, x+6, s_+8, y-1)
        t.boite(CREUX, x+2, s_+2, 15, 5); t.boite(MAT['bois'][1], x+3, s_+3, 13, 2)      # la trappe
    # Restes des anciens, pris dans la terre : une roue, une poutre, une main courante.
    for x, y, R in ((2140, 50, 20), (-262, 150, 17)):
        d = np.hypot(gx+.5-x, gy+.5-y); a = np.degrees(np.arctan2(gy-y, gx-x)) % 360
        t.a[m & (d < R) & (d > R-4) & ~((a > 200) & (a < 250))] = MAT['bleu'][0]; t.a[m & (d < R) & (d > R-1.6) & (a > 250)] = MAT['bleu'][1]; t.a[m & (d < R-3) & ((a % 60) < 9)] = MAT['bleu'][0]; t.a[m & (d < 4)] = MAT['bleu'][1]
    for a, b, h in ((1480, 1530, 46),):
        treillis(t, a, h, b, h+9, 7, 10, MAT['bleu'][0], (2,))
    for x0 in (449, 446, 452, 444, 455):                                          # les racines de l'arbre
        x, y, a = x0, 6., 1.57+(x0-449)*.13; pts = [(x, y)]
        for _ in range(int(r.integers(7, 13))):
            a += r.uniform(-.45, .45); a = min(2.9, max(.25, a)); x, y = x+5*math.cos(a), y+5*math.sin(a); pts.append((x, y))
        t.trait(CREUX, pts, 2); t.trait(MAT['bois'][1], pts[:-3], 1)
    # Voûte des bains et palier : l'épaisseur de la terrasse, tenue par des poutres.
    t.boite(CREUX, -600, 21, 200, 7); t.boite(MAT['bois'][0], -600, 22, 200, 4); t.boite(MAT['bois'][1], -600, 22, 200, 2)
    for x in range(-592, -404, 31):                                               # une sablière continue, chevillée à chaque arc
        t.boite(CREUX, x+15, 22, 1, 4); t.boite(MAT['bois'][2], x+int(r.integers(-6, 6)), 22, int(r.integers(5, 14)), 1); t.boite(CREUX, x, 23, 2, 2)
    # Le palier : un tablier de madriers, posé sur la voûte d'un côté, sur un portique de l'autre.
    bo, bj, bc = MAT['bois']; t.boite(CREUX, -400, 28, 50, 11); t.boite(bo, -399, 31, 48, 6); t.boite(bj, -399, 31, 48, 2); t.boite(bc, -399, 31, 20, 1)
    for x in range(-392, -352, 9):
        t.boite(CREUX, x, 31, 1, 6); t.boite(bc, x+1, 32, 1, 1)
    t.boite(CREUX, -400, 39, 50, 5); t.boite(bo, -398, 40, 46, 3); t.boite(bj, -398, 40, 28, 1); t.boite(CREUX, -350, 38, 2, 7)
    for x in range(-396, -354, 13):                                               # abouts des solives
        t.boite(CREUX, x, 38, 5, 6); t.boite(bj, x+1, 39, 3, 3); t.boite(bc, x+1, 39, 1, 1)
    # Les murs de soutènement : partout où la terre est coupée, une maçonnerie la tient.
    for x, h, b, d, g in ((520, -20, 0, 1, 521), (1660, -48, -28, 1, 522), (2360, -76, -56, 1, 523), (-110, 64, 84, 1, 524), (-70, 36, 56, 1, 525), (-30, 8, 28, 1, 526), (-401, 8, 27, -1, 527), (-601, 28, 84, -1, 528)):
        culee(t, x, h, b, d, g, 22 if x in (-601, 1660) else 32, 0 if x == -401 else 13)
    # La neige, ou la pierre tiède.
    for nom, (l, d, h, b) in SOL.items():
        if nom in SOLS_NEIGE:
            neige_plate(t, max(l, -700), d, h, 400+l % 97)
    l, d, h, _ = SOL['Place du Grand Poêle']
    for x in range(l, d):
        t.boite(CHAUD, x, h, 1, 1); t.boite(CHAUD_O if bruit(x/4, 0, 411) > -.3 else MAT['pierre'][1], x, h+1, 1, 1)
    for x, h in ((519, 0), (1659, -28), (2359, -56)):                            # une congère recoud chaque marche
        for u in range(15):
            v = round(11*(1-u/15)**1.8); t.boite(NEIGE, x-u, h-v, 1, v); t.boite(NEIGE_O, x-u, h-round(v*.35), 1, round(v*.35))
    for u in range(30):
        v = round(24*(1-u/30)**1.9); t.boite(NEIGE, -702+u, -v, 1, v); t.boite(NEIGE_O, -702+u, -round(v*.35), 1, round(v*.35))
    # La falaise de l'ouest est habitée elle aussi.
    for x, y in ((-722, -34), (-733, -34), (-726, -66), (-738, -88)):
        t.boite(CREUX, x-1, y-1, 7, 10); t.boite(FEU_O, x, y, 5, 8); t.boite(FEU, x+1, y+2, 3, 5); t.boite(NEIGE, x-2, y+9, 9, 1); FEUX.append([x+2, y+4, 18, .5])
    return t


def devant():
    """Contre l'objectif : des branches de sapin, en haut du cadre. Rien devant la terre : un buisson n'y pousse pas."""
    v = Toile(-1100, -300, 2560, 0)

    def rameau(x, y, l, s, g):
        q = alea(g)
        for b in range(3):
            pts = [(x+s*k*l/14, y+b*19+(k/14)**1.7*l*.34+b*3) for k in range(15)]; L = pts[:15-b*3]
            v.trait(CREUX, L, 3)
            for i, (u, w) in enumerate(L):
                for z in range(3):
                    e = int(q.integers(7, 19)*(1-i/20)); v.trait(CREUX, [(u+z*3*s, w), (u+z*3*s+s*e*.45, w+e)], 1); v.trait(CREUX, [(u+z*3*s, w), (u+z*3*s+s*e*.7, w-e*.3)], 1)
            for i in range(2, len(L)-1, 3):
                v.trait(REFLET, [(L[i][0], L[i][1]-2), (L[i+1][0], L[i+1][1]-2)], 1)
        v.boite(CREUX, x-(8 if s > 0 else 0), y-160, 8, 240)

    rameau(-930, -238, 92, 1, 3); rameau(300, -244, 84, -1, 5); rameau(860, -246, 78, 1, 7); rameau(1710, -240, 96, -1, 9); rameau(2130, -236, 90, 1, 11)
    return v


# ---- Écriture ------------------------------------------------------------------------------
# Glissement horizontal, vertical ; hauteurs entre lesquelles le pied du plan se fond dans l'air.
PLANS = {'couronne': (.06, .02, None, 0), 'colosses': (.06, .02, (-10, 70), .0), 'cite': (.13, .05, (-30, 78), .0), 'ruines': (.27, .13, (-24, 96), .0), 'arriere': (.52, .4, (10, 120), .0),
         'muraille': (.88, 1, (-6, 84), .0), 'bourg': (.92, 1, (-90, -24), .0), 'tour': (1, 1, None, .0), 'village': (1, 1, None, 0), 'gens': (1, 1, None, 0), 'sol': (1, 1, None, 0), 'voute': (1.35, .1, None, 0)}


def eclairer(c, t, feu, nom):
    """La lumière des foyers, peinte dans la matière : quatre paliers francs, à la limite brisée."""
    L = np.zeros((t.h, t.w))
    for x, y, r, k in FEUX:
        R = r*1.9; a, b, u, v = [int(q) for q in (max(0, y-R-t.t), min(t.h, y+R-t.t+1), max(0, x-R-t.l), min(t.w, x+R-t.l+1))]
        if b > a and v > u:
            gy, gx = np.mgrid[a:b, u:v]; d = np.hypot(gx+t.l+.5-x, gy+t.t+.5-y)/R; L[a:b, u:v] += k*np.clip(1-d, 0, 1)**1.7
    gx, gy = t.grille(); L = np.floor(np.clip(L, 0, 1.15)*4+.45*bruit(gx/3, gy/2, 71)+.25)/4
    L = np.where(feu, 0, np.clip(L, 0, 1.15))[..., None]
    if nom == 'sol':                                                      # la terre s'assombrit vers le bas, sans devenir noire
        n = np.clip((PROF['sol']-34)/70, 0, 1)[..., None]*.55; c = c+(rvb('#1f1519')-c)*np.where(feu[..., None], 0, n)
    return np.clip(c*(1+L*np.array([.46, .27, .09]))+L*np.array([24, 11, 2]), 0, 255)


def voisins(m, rx, ry):
    """Somme sur une fenêtre de (2rx+1) × (2ry+1), par cumuls."""
    q = np.pad(m, ((ry+1, ry), (rx+1, rx))+((0, 0),)*(m.ndim-2)).cumsum(0).cumsum(1); u, v = 2*ry+1, 2*rx+1
    return q[u:, v:]-q[:-u, v:]-q[u:, :-v]+q[:-u, :-v]


def adoucir(c, a, nom):
    """Pas de trait noir : un contour est la matière qu'il borde, en plus sombre. Plus clair encore contre le ciel.
    Les vrais creux (fonds d'étal, dessous d'un toit) restent sombres, sans aller jusqu'au noir."""
    noir, plein = a == CREUX, a != VIDE
    fin = noir & ~(voisins((voisins(noir*1., 1, 1) > 8.5)*1., 1, 1) > .5)            # ce qu'un carré de trois ne remplit pas : un trait
    gros = noir & ~fin & ~(voisins((voisins(noir*1., 2, 2) > 24.5)*1., 2, 2) > .5)     # un poteau, une sablière : à mi-chemin
    m = plein & ~noir & ~((a >= FEU_O) & (a <= FEU_C)) & (a != NEIGE) & (a != NEIGE_O); n = voisins(m*1., 3, 2)[..., None]
    moy = np.where(n > 0, voisins(c*m[..., None], 3, 2)/np.maximum(n, 1), rvb('#8d7c75')); bord = fin & (voisins((~plein)*1., 1, 1) > .5)
    vise = np.where(bord[..., None], moy*.66, moy*.56); vise = np.round(vise/9)*9; base = rvb(TONS[nom if nom in TONS else 'village'][CREUX])
    c = np.where(fin[..., None], np.maximum(base+7, vise), c)
    c = np.where(gros[..., None], np.maximum(base+12, np.round(moy*.46/9)*9), c)
    return np.where((noir & ~fin & ~gros)[..., None], base+np.array([13, 11, 11]), c)


def ecrire(nom, t):
    tons = [rvb(c) for c in TONS.get(nom, TONS['village'])+ACCENTS]
    a = t.a; plein = a != VIDE
    c = np.array(tons)[np.maximum(a, 0)]
    if nom in ('village', 'bourg', 'gens', 'sol'):
        c = adoucir(c, a, nom)
    fondu = PLANS[nom][2]
    ys = np.arange(t.t, t.t+t.h)
    k = np.zeros(t.h)
    if fondu:
        k = np.clip((ys-fondu[0])/(fondu[1]-fondu[0]), 0, 1)**1.25*.96
    if nom == 'muraille':                                                 # la vapeur de la place l'éloigne, sans l'effacer
        k = .14+k*.5
    if nom == 'bourg':                                                    # un pas derrière les étals : un voile, plus épais au pied
        k = .2+k*.24
    if nom == 'tour':
        k = np.maximum(k, np.clip((-90-ys)/330, 0, .62))
    k = np.repeat(k[:, None], t.w, 1)
    feu = (a >= FEU_O) & (a <= FEU_C)
    k = np.where(feu, k*.3, k)
    c = c+(rvb(AIR)-c)*k[..., None]
    if nom in ('village', 'sol', 'gens'):
        c = eclairer(c, t, feu, nom)
    im = np.dstack([c, plein*255.]).round().astype(np.uint8); im[~plein] = 0
    js, is_ = np.nonzero(plein); j0, j1, i0, i1 = js.min(), js.max()+1, is_.min(), is_.max()+1
    Image.fromarray(im[j0:j1, i0:i1]).save(SORTIE/f'{nom}.webp', lossless=True, quality=60, method=4)
    return [int(t.l+i0), int(t.t+j0), *PLANS[nom][:2]]


def brume(nom, h, g, tailles):
    """Un voile qui boucle : 512 de large, lisse, à étirer en douceur par le jeu."""
    r = alea(g); W = 256; n = np.zeros((h, W)); x, y = np.meshgrid(np.arange(W), np.arange(h)); f = lambda q: q*q*(3-2*q)
    for lx, ly, p in tailles:
        q = W//lx; T = r.uniform(-1, 1, (h//ly+3, q)); i, j = x//lx, y//ly; a, b = f(x/lx-i), f(y/ly-j)
        n += p*((T[j, i % q]*(1-a)+T[j, (i+1) % q]*a)*(1-b)+(T[j+1, i % q]*(1-a)+T[j+1, (i+1) % q]*a)*b)
    v = np.linspace(0, 1, h)[:, None]; k = np.clip(v*2.6-.55+.9*n, 0, 1); k = f(k)*np.clip((1-v)*4, 0, 1)
    im = np.zeros((h, W, 4), np.uint8); im[..., :3] = rvb('#efe6da'); im[..., 3] = np.round(255*k)
    Image.fromarray(im).save(SORTIE/f'{nom}.webp', quality=90, alpha_quality=95, exact=True)


SOL = {s['nom']: [v//2 for v in (*s['x'], *s['y'])] for s in json.loads((ICI/'lieux'/'01-village.json').read_text())['sols']}
SOLS_NEIGE = ('Terrasse du médecin', 'Voûte des bains', 'Palier de la place', 'Marche basse', 'Marche haute', "Rue de l'auberge", 'Place du marché', 'Quai du village')


PLACE = 480                                                                  # la grande place a poussé l'est du village d'autant
DECAL = [0]


def appuis(nom):
    """Un appui, dans le repère de l'ouvrage qu'on est en train de peindre."""
    l, r_, h, b = SOL[nom]; return l-DECAL[0], r_-DECAL[0], h, b


def poser(v, f, matiere=None, dx=0):
    """Peint un ouvrage à part, lui donne sa matière, puis le pose, décalé s'il le faut."""
    n = [len(q) for q in (FEUX, FUMEES, BALISES, TISSUS, VAPEURS)]; s = Toile(v.l, v.t, v.l+v.w, v.t+v.h); DECAL[0] = dx if dx > 0 else 0; f(s); DECAL[0] = 0
    if matiere:
        a = s.a.copy()
        for q, c in zip((OMBRE, JOUR, REFLET), MAT[matiere]):
            s.a[a == q] = c
    if dx:
        s.l += dx
        for L, k, i in zip((FEUX, FUMEES, BALISES, TISSUS, VAPEURS), n, (0, 1, 0, 0, 0)):
            for q in L[k:]:
                q[i] += dx
    v.coller(s)


def decaler(f):
    """Un plan entier de l'est, poussé avec le reste."""
    a, b = len(FEUX), len(BALISES); t = f(); t.l += PLACE
    for q in FEUX[a:]+BALISES[b:]:
        q[0] += PLACE
    return t


def fils(t):
    """Les guirlandes, posées en dernier : elles cousent les maisons ensemble."""
    guirlande(t, (-541, -106), (-246, -108), 26, 15); guirlande(t, (-224, -108), (28, -133), 24, 14); guirlande(t, (349, -80), (527, -112), 22, 14); guirlande(t, (1748, -124), (1820, -136), 10, 12)


def main():
    SORTIE.mkdir(exist_ok=True)
    P = {'couronne': couronne(), 'colosses': colosses(), 'cite': cite(), 'ruines': ruines(), 'arriere': arriere(), 'tour': decaler(tour_relais), 'bourg': bourg()}
    v = Toile(-800, -500, 2480, 260)
    for f, m, dx in ((fond_place, None, 0), (bains, None, 0), (serre, None, 0), (hutte, 'bois', -700), (poele, None, 0), (passerelle, 'bois', 0), (auberge, 'bois', 0), (arbre, None, 0), (conduit, 'cuivre', 0), (grande_place, None, 0), (halle, 'bois', PLACE), (forge, 'brique', PLACE),
                     (etoffes, 'gris', PLACE), (etal, 'bois', PLACE), (maison_quai, 'gris', PLACE), (quai, 'vert', PLACE), (arc, None, PLACE), (fils, None, 0)):
        poser(v, f, m, dx)
    P['village'], P['gens'], P['sol'] = v, habitants(), sol()
    P['voute'], P['muraille'] = devant(), muraille()
    places = {n: ecrire(n, t) for n, t in P.items()}
    for n, h, g in (('brume1', 72, 3), ('brume2', 72, 8)):
        brume(n, h, g, ((64, 18, .5), (32, 9, .3), (16, 5, .18)))
    data = dict(plans=places, feux=FEUX, feuxBourg=FEUX_BOURG, fumees=FUMEES, vapeurs=VAPEURS, gens=GENS, passants=PASSANTS, niveaux=NIVEAUX, balises=BALISES, tissus=[[*q[:4], ACCENTS[q[4]-6]] for q in TISSUS], ciel=[CIEL_H, CIEL_B], brumes=['brume1', 'brume2'])
    (SORTIE/'peint.json').write_text(json.dumps(data, separators=(',', ':'), default=lambda o: o.item()))


if __name__ == '__main__':
    main()
