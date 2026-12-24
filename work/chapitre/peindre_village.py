"""Le Village, peint d'après les références de Raph (docs/direction-decors.md).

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
ACCENTS = ['#a9623f', '#f0a457', '#ffe2a0', '#6d3b42', '#a9504a', '#b9beb9', '#828e93', '#c09a86', '#3d2d35']
CIEL_H, CIEL_B, AIR = '#b9ccd4', '#e2eae7', '#d6e2e2'
TONS = {
    'couronne': ['#8ea4ae', '#93a8b2', '#a0b4bb', '#f3f4ea', '#f7f6ec', '#c4d4d7'],
    'colosses': ['#a3b9c1', '#abc0c7', '#b6c9cf', '#c9d9da', '#cfdddd', '#c4d4d7'],
    'cite':     ['#889fa9', '#94aab3', '#a2b7bd', '#b7c9cc', '#c6d5d6', '#b0c3c8'],
    'ruines':   ['#5f7480', '#6b808b', '#7b919b', '#9ab0b6', '#b4c6c9', '#94aab2'],
    'arriere':  ['#424f5e', '#4d5b6a', '#5c6d7a', '#7f959e', '#a5b9bf', '#7b919b'],
    'tour':     ['#2c3b4b', '#394c5d', '#486072', '#6c8896', '#a9bcc2', '#748994'],
    'village':  ['#1b1c27', '#2a2e3b', '#393f4e', '#637783', '#d9e5e6', '#93a7b0'],
    'sol':      ['#12121a', '#20212d', '#2e323f', '#566874', '#e3edec', '#9db1b9'],
    'voute':    ['#0c0c13']*6,
    'devant':   ['#0c0c13', '#0c0c13', '#15151d', '#262934', '#5b6d78', '#2f3540'],
}
FEUX, FUMEES, GENS, BALISES, TISSUS = [], [], [], [], []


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
    t = Toile(-280, -190, 760, 170)
    for a in ((-96, 15, -58, 150, 31, .5), (-58, 7, -18, 150, 32, .4), (20, 6, -14, 150, 33, .6), (58, 10, 2, 150, 34, .5), (104, 6, -8, 150, 35, .5),
              (222, 9, -58, 150, 36, .6), (262, 16, -98, 150, 37, .5), (290, 6, -40, 150, 38, .5), (366, 14, -70, 150, 381, .5), (380, 8, -30, 150, 39, .4), (520, 12, -76, 150, 40, .5),
              (546, 6, -34, 150, 41, .5), (640, 18, -50, 150, 42, .5), (700, 9, -88, 150, 43, .5)):
        tour(t, *a, trous=.2)
    tour(t, 158, 19, -10, 130, 44, .55, penche=.62); tour(t, 446, 21, -46, 150, 45, .55, penche=-.5)
    tour(t, 210, 10, 14, 140, 46, .55, penche=-.75)
    r = alea(47)
    for x in range(-130, 750, 9):                                        # un fouillis de poutres au pied
        y = 36+int(9*bruit(x/40, 0, 5)); t.trait(OMBRE, [(x, y+r.integers(-7, 8)), (x+r.integers(8, 34), y+r.integers(-7, 8))], 1+int(r.random() < .3))
        if r.random() < .3:
            t.boite(OMBRE, x, y-int(r.integers(4, 18)), 1, 30)
    return t


def ruines():
    """La ligne morte : un viaduc rompu qui montait vers la Couronne, et ce qui s'est écroulé dessus."""
    t = Toile(-280, -190, 1000, 170); r = alea(5)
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
        x = int(r.integers(-130, 990)); y = 60+int(r.integers(-10, 30))
        t.trait(OMBRE, [(x, y), (x+r.integers(-22, 22), y-r.integers(6, 30))], 1+int(r.random() < .4))
    poudrer(t, 57, 6, .6)
    return t


def arriere():
    """Derrière la rue : le quartier de derrière, sur pilotis, et le dessous du village."""
    t = Toile(-260, -230, 1500, 210); r = alea(6)
    # x, demi-largeur, toit, plancher : des cabanes empilées dans l'ossature d'un ancien quai.
    lots = ((-70, 26, -66, 12), (-20, 15, -34, 12), (30, 22, -58, 10), (66, 13, -84, 10), (158, 24, -40, 14), (196, 14, -70, 14), (258, 30, -52, 8), (300, 15, -88, 8),
            (352, 20, -34, 4), (446, 26, -64, 0), (482, 13, -36, 0), (560, 22, -48, -2), (596, 28, -86, -2), (640, 14, -54, -2), (724, 25, -44, -6), (766, 14, -72, -6),
            (846, 26, -80, -10), (884, 16, -52, -10), (962, 30, -62, -10), (1070, 24, -74, -12), (1110, 14, -48, -12), (1208, 28, -92, -14), (1262, 18, -56, -14), (1360, 26, -70, -14), (1440, 20, -100, -14))
    for i, (x, w, h, b) in enumerate(lots):
        tour(t, x, w, h, b, 60+i, .45, (6, 11), .7, 0, .12)
        k = (b-h)
        if i % 3 != 1:                                                   # un toit en appentis, qui déborde
            p = int(r.integers(5, 12))*(1 if i % 2 else -1)
            t.forme(CREUX, [(x-w-4, h-2+max(0, p)), (x-w-4, h-5+max(0, p)), (x+w+4, h-5-min(0, p)), (x+w+4, h-2-min(0, p))])
            t.trait(NEIGE, [(x-w-4, h-6+max(0, p)), (x+w+4, h-6-min(0, p))], 1)
        for v in range(h+12, b-6, 14):
            if r.random() < .6:
                a = x-w+4+int(r.integers(0, max(1, 2*w-14))); fenetre(t, a, v, int(r.integers(1, 4)), 4, 2, 3, .4, 9); FEUX.pop()
                t.a[t.a == FEU_C] = FEU
        if i % 4 == 0:
            t.boite(OMBRE, x+w-9, h-14, 3, 40); FUMEES.append(['arriere', x+w-7, h-15, .6])
        if i % 3 == 0:
            mat(t, x-w//2, h, int(r.integers(12, 26)), OMBRE, False, 2)
    # Plancher et pilotis : la rue de derrière tient sur du vide.
    for x in range(-160, 1500):
        y = 12-round((x+70)*.0185)
        t.boite(OMBRE, x, y, 1, 4)
        if (x//9) % 4:
            t.boite(NEIGE, x, y-1, 1, 1)
    for x in range(-150, 1500, 46):
        y = 14-round((x+70)*.0185); x += int(r.integers(-8, 9))
        t.boite(JOUR, x, y, 4, 210); t.boite(OMBRE, x+2, y, 2, 210)
        t.trait(OMBRE, [(x+2, y+22), (x+22, y+3)], 2); t.trait(OMBRE, [(x+2, y+22), (x-18, y+3)], 2)
        if r.random() < .5:
            t.trait(OMBRE, [(x+2, y+40), (x+48, y+66)], 1)
    for a, b, c in ((-20, 158, 22), (300, 446, 26), (482, 596, 20), (766, 884, 24), (884, 1070, 30), (1262, 1440, 26)):
        t.cable(CREUX, (a, -36), (b, -40), c)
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


def toit(t, pts, ep, g):
    """Versants couverts de neige : un seul trait clair, épais, et son ombre rongée."""
    r = alea(g); xs = np.arange(round(pts[0][0]), round(pts[-1][0])+1); ys = np.rint(np.interp(xs, *zip(*pts))).astype(int)
    e = np.rint(ep+1.3*bruit(xs/8, 0*xs, g)+.8*bruit(xs/3, 0*xs, g+1)).astype(int)
    e[:2], e[-2:] = 1, 1
    for x, y, k in zip(xs, ys, np.maximum(1, e)):
        t.boite(CREUX, x, y+k, 1, 3); t.boite(NEIGE_O, x, y+1, 1, k); t.boite(NEIGE, x, y, 1, max(1, k-1))
        if r.random() < .05:
            t.boite(NEIGE_O, x, y+k, 1, int(r.integers(2, 6)))


def appui(t, nom, g, ep=16):
    """Un toit où l'on marche : dalle sombre, arête blanche nette, dessous qui porte."""
    l, r_, h, _ = SOL[nom]
    t.boite(CREUX, l, h, r_-l, ep); t.boite(OMBRE, l+1, h+4, r_-l-2, ep-7); r = alea(g)
    for _ in range(6):
        t.boite(JOUR, l+2+int(r.integers(0, r_-l-24)), h+5+int(r.integers(0, ep-9)), int(r.integers(8, 22)), 1)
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


def hutte(t):
    """Le médecin : une cabine de la ligne, couchée sur ses cales, qu'un grand toit a fini par avaler."""
    mur(t, 74, -52, 118, 52, 11, .45, 12)
    cab = [(120, -8), (120, -36), (126, -43), (186, -43), (193, -36), (193, -8), (187, -3), (126, -3)]      # la cabine
    t.forme(CREUX, [(x+(2 if x > 156 else -2), y+(-2 if y < -20 else 2)) for x, y in cab]); t.forme(OMBRE, cab)
    t.forme(JOUR, [(120, -8), (120, -36), (126, -43), (152, -43), (148, -20), (150, -3), (126, -3)])
    t.boite(REFLET, 126, -43, 34, 1); t.boite(REFLET, 120, -34, 1, 12); t.boite(ROUGE_O, 120, -15, 73, 3); t.boite(ROUGE, 120, -15, 32, 1)
    for i, x in enumerate((127, 142, 157, 172)):
        t.boite(CREUX, x-1, -37, 13, 15)
        if i in (0, 1):
            t.boite(FEU_O, x, -36, 11, 13); t.boite(FEU, x+1, -34, 9, 10); t.boite(FEU_C, x+2, -29, 6, 4); FEUX.append([x+5, -29, 26, .7])
        else:
            t.boite(OMBRE, x, -36, 11, 13); t.trait(REFLET, [(x+2, -26), (x+7, -34)], 1)
    t.boite(CREUX, 145, -31, 2, 7); t.boite(CREUX, 149, -29, 2, 5)                                         # fioles au bord
    porte(t, 90, -2, 14, 28); t.boite(CREUX, 84, -2, 26, 2); t.boite(NEIGE, 84, -3, 26, 1)
    for x in (64, 70, 196, 201):
        t.boite(CREUX, x, -46, 2, 46)
    ligne = [(50, -40), (62, -49), (88, -78), (104, -93), (120, -96), (138, -90), (168, -64), (198, -47), (212, -41)]
    t.forme(CREUX, [*ligne, (208, -36), (196, -41), (66, -42), (54, -36)])
    t.forme(OMBRE, [(66, -47), (90, -74), (106, -89), (120, -92), (138, -86), (166, -61), (192, -47)])
    t.forme(JOUR, [(66, -47), (90, -74), (106, -89), (112, -84), (104, -66), (108, -47)])
    r = alea(12)
    for _ in range(26):                                                                                     # quelques tôles, pas un damier
        x, y = int(r.integers(76, 180)), int(r.integers(-84, -48))
        if t.a[y-t.t, x-t.l] in (OMBRE, JOUR) and t.a[y-t.t, x+9-t.l] in (OMBRE, JOUR):
            t.boite(CREUX if r.random() < .6 else REFLET, x, y, int(r.integers(4, 10)), 1)
    t.boite(CREUX, 109, -76, 13, 14); t.boite(FEU_O, 111, -74, 9, 10); t.boite(FEU, 112, -72, 7, 7); t.boite(CREUX, 115, -74, 1, 10); FEUX.append([115, -69, 20, .6])
    toit(t, [(105, -79), (115, -85), (126, -78)], 2, 13); toit(t, ligne, 4, 14)
    t.boite(CREUX, 160, -104, 6, 36); t.boite(REFLET, 160, -100, 1, 26); t.forme(CREUX, [(157, -104), (163, -109), (169, -104)]); FUMEES.append(['village', 163, -110, 1.])
    mat(t, 86, -76, 34, CREUX, True, 3); t.cable(CREUX, (86, -108), (163, -104), 8)
    t.boite(CREUX, 46, -34, 20, 2); t.boite(CREUX, 52, -32, 1, 4); t.boite(CREUX, 49, -28, 7, 9); t.boite(ROUGE, 50, -25, 5, 5); t.boite(ECRU, 51, -27, 3, 2)   # la fiole
    for i in range(4):
        for x in range(208+i*3, 236-i*3, 5):
            t.boite(CREUX, x, -4-i*4, 5, 4); t.boite(JOUR, x+1, -3-i*4, 3, 2); t.boite(REFLET, x+1, -3-i*4, 1, 1)
    t.boite(NEIGE, 217, -17, 11, 1)


def conduit(t):
    """La maison basse : un tronçon des grandes conduites, muré de planches."""
    x, y, R = 330, -30, 35; gx, gy = t.grille(); d = np.hypot(gx+.5-x, gy+.5-y); s = gy < 0
    t.a[(d < R) & s] = CREUX; t.a[(d < R-1) & (d > R-6) & s] = OMBRE; t.a[(d < R-1) & (d > R-6) & s & (gx < x-3+3*bruit(gx/3, gy/4, 2))] = JOUR
    t.a[(d < R-1) & (d > R-2.2) & s & (gx < x) & (gy < y+4)] = REFLET
    a = np.degrees(np.arctan2(gy-y, gx-x)) % 30
    t.a[(d < R-1) & (d > R-6) & s & (a < 2)] = CREUX
    m = (d < R-8) & s; t.a[m] = OMBRE; t.a[m & ((gx-x) % 7 == 0)] = CREUX
    porte(t, x-17, 0, 13, 25, False); fenetre(t, x+5, y+8, 2, 6, 4, 6, .7, 16); fenetre(t, x-6, y-17, 2, 5, 3, 4, .5, 12)
    mur(t, 360, -24, 20, 24, 15, .3); toit(t, [(354, -33), (386, -23)], 2, 16)
    toit(t, [(x+R*math.cos(math.radians(q)), y+R*math.sin(math.radians(q))) for q in range(222, 322, 5)], 2, 17)
    t.boite(CREUX, 345, -78, 4, 18); t.forme(CREUX, [(343, -78), (347, -82), (351, -78)]); FUMEES.append(['village', 347, -83, .7])
    t.cable(CREUX, (212, -36), (297, -44), 7)
    for u, w, h, c in ((228, 6, 9, ECRU), (237, 5, 12, ECRU_O), (252, 8, 8, ROUGE_O), (264, 5, 11, ECRU)):
        k = (u-212)/85; TISSUS.append([u, round(-35-8*k+28*k*(1-k)), w, h, c])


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


def halle(t):
    y = -28; l, r_, h, b = SOL['Auvent de la pesée']
    for x in (622, 694):
        t.boite(CREUX, x, h+10, 4, y-h-10); t.boite(REFLET, x, h+18, 1, 36); t.boite(CREUX, x-2, y-5, 8, 5)
        d = 1 if x < 650 else -1; t.trait(CREUX, [(x+2, y-40), (x+2+d*20, b)], 2)
    appui(t, 'Auvent de la pesée', 31)
    t.forme(CREUX, [(l-10, h+9), (l, h+3), (l, b), (l-10, b-1)]); t.forme(CREUX, [(r_, h+3), (r_+10, h+9), (r_+10, b-1), (r_, b)])
    for x in range(l-9, r_+8, 6):
        t.boite(ROUGE_O if (x//6) % 3 else CREUX, x, b-1, 5, 4+(x*7) % 4)
    # Le fléau : un rail de la ligne, deux plateaux, visible de loin.
    t.boite(CREUX, 659, b, 3, 14); t.trait(CREUX, [(634, b+15), (687, b+10)], 2); t.trait(REFLET, [(636, b+14), (660, b+12)], 1)
    for x, v in ((635, b+16), (686, b+11)):
        t.trait(CREUX, [(x, v), (x-6, v+15)], 1); t.trait(CREUX, [(x, v), (x+6, v+15)], 1); t.boite(CREUX, x-8, v+15, 17, 2); t.boite(REFLET, x-7, v+15, 8, 1)
    t.boite(CREUX, 632, b+27, 6, 4); t.boite(JOUR, 633, b+28, 2, 2); t.boite(FEU_O, 685, b+23, 3, 3)
    mur(t, 632, y-14, 56, 14, 32, .4, 7); t.boite(CREUX, 629, y-17, 62, 3); t.boite(REFLET, 629, y-17, 30, 1)
    for x, w, k in ((700, 11, 12), (709, 8, 8), (612, 9, 9)):
        t.forme(CREUX, [(x, y), (x+1, y-k+2), (x+w*.5, y-k), (x+w-1, y-k+3), (x+w, y)]); t.boite(JOUR, x+2, y-k+3, 3, k-5)
    lanterne(t, 646, b, 7, 34, .9)


def forge(t):
    y = -28; l, r_, h, b = SOL['Toit des armes']
    mur(t, 762, b-2, 96, y-b+2, 41, .35, 13)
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
    fenetre(t, 778, y-72, 2, 6, 4, 6, .5, 14); t.boite(CREUX, 826, y-74, 11, 9); t.trait(REFLET, [(828, y-67), (832, y-72)], 1)
    appui(t, 'Toit des armes', 42); t.forme(CREUX, [(l-9, h+7), (l, h+3), (l, b), (l-4, b)]); t.boite(CREUX, r_, h+4, 6, 10)
    for x in range(l+3, r_-3, 12):
        t.boite(CREUX, x, b, 3, 4)
    t.boite(ROUGE_O, l+34, h+6, 18, 5); t.boite(ECRU_O, l+37, h+8, 7, 1)
    t.trait(CREUX, [(858, y-46), (871, y-46), (871, h-10)], 4); t.trait(REFLET, [(870, y-46), (870, h-8)], 1); t.forme(CREUX, [(866, h-10), (871, h-16), (877, h-10)]); FUMEES.append(['village', 871, h-17, 1.3])
    t.boite(CREUX, 740, y-60, 20, 2); t.boite(CREUX, 744, y-58, 14, 11); t.trait(ECRU_O, [(747, y-50), (754, y-56)], 1); t.trait(ECRU_O, [(747, y-56), (754, y-50)], 1)


def etoffes(t):
    y = -28; l, r_, h, b = SOL['Toit du guetteur']
    mur(t, 919, b, 81, y-b, 51, .4, 15)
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
    appui(t, 'Toit du guetteur', 52); t.boite(CREUX, l-7, h+5, 7, 8); t.boite(CREUX, r_, h+5, 7, 8)
    for x in range(l-2, r_+2, 13):
        t.boite(CREUX, x, b, 3, 5)
    t.boite(CREUX, 943, h-8, 26, 2); t.boite(REFLET, 943, h-8, 14, 1); t.boite(CREUX, 946, h-6, 2, 6); t.boite(CREUX, 964, h-6, 2, 6); t.boite(CREUX, 943, h-15, 2, 8)
    lanterne(t, 914, b-2, 6, 26, .8); mat(t, 996, h, 30, CREUX, True, 3)
    t.cable(CREUX, (872, -96), (917, -112), 7)
    for u, w, k, c in ((880, 8, 24, ROUGE), (891, 6, 31, ECRU_O), (901, 7, 20, ROUGE_O)):
        q = (u-872)/45; TISSUS.append([u, round(-95-16*q+28*q*(1-q)), w, k, c])


def etal(t):
    y = -28
    for x in (1056, 1132):
        t.boite(CREUX, x, y-50, 3, 50); t.boite(REFLET, x, y-44, 1, 20)
    t.boite(CREUX, 1060, y-42, 72, 26); r = alea(6)
    for v in (y-32, y-20):
        x = 1063
        while x < 1127:
            w, k = int(r.integers(2, 6)), int(r.integers(3, 8)); t.boite([JOUR, OMBRE, ROUGE_O, JOUR, ECRU_O, FEU_O][int(r.integers(0, 6))], x, v-k, w, k); x += w+int(r.integers(1, 5))
        t.boite(REFLET, 1061, v, 70, 1)
    mur(t, 1058, y-14, 76, 14, 61, .45, 7); t.boite(CREUX, 1055, y-17, 82, 3); t.boite(REFLET, 1055, y-17, 36, 1)
    haut = [(1050, y-48), (1060, y-59), (1094, y-56), (1132, y-60), (1142, y-48)]; m = t.masque([*haut, (1142, y-43), (1050, y-43)]); gx, _ = t.grille()
    t.a[m] = ROUGE_O; t.a[m & ((gx-1050)//9 % 2 == 0)] = OMBRE; toit(t, haut, 2, 62)
    lanterne(t, 1076, y-43, 5, 26, .8); lanterne(t, 1114, y-43, 7, 24, .7)
    for x, v, w, k in ((1139, y, 14, 12), (1142, y-12, 9, 7), (1040, y, 9, 11)):
        t.boite(CREUX, x, v-k, w, k); t.boite(OMBRE, x+1, v-k+2, w-2, k-3); t.boite(REFLET, x, v-k, w//2, 1)


def quai(t):
    y = -56
    t.boite(CREUX, 1267, y-68, 2, 68); t.boite(CREUX, 1264, y-3, 8, 3); t.trait(CREUX, [(1268, y-68), (1274, y-72), (1282, y-71)], 1); lanterne(t, 1282, y-71, 4, 36, 1.)
    for x in (1346, 1420):                                                                                  # la potence de la ligne
        t.boite(CREUX, x-3, y-98, 6, 98); t.boite(REFLET, x-3, y-90, 1, 56); t.boite(CREUX, x-11, y-98, 22, 4); t.boite(NEIGE, x-11, y-99, 22, 1)
        t.trait(CREUX, [(x, y-80), (x-9, y-95)], 2); t.trait(CREUX, [(x, y-80), (x+9, y-95)], 2); t.boite(ROUGE_O, x-3, y-46, 6, 5)
    t.boite(CREUX, 1334, y-4, 98, 4); t.boite(NEIGE, 1334, y-5, 98, 1)
    for a, b, k in (((1110, -250), (1346, y-96), 24), ((1346, y-96), (1420, y-96), 4), ((1420, y-96), (1900, -330), 46)):
        t.cable(CREUX, a, b, k)
    c = [(1356, y-20), (1356, y-54), (1362, y-62), (1404, y-62), (1411, y-54), (1411, y-20), (1404, y-13), (1363, y-13)]
    t.boite(CREUX, 1382, y-93, 3, 32); t.forme(CREUX, c); t.forme(OMBRE, [(1358, y-20), (1358, y-53), (1363, y-60), (1403, y-60), (1409, y-53), (1409, y-20), (1403, y-15), (1364, y-15)])
    t.forme(JOUR, [(1358, y-20), (1358, y-53), (1363, y-60), (1378, y-60), (1374, y-36), (1377, y-15), (1364, y-15)])
    for i, x in enumerate((1362, 1374, 1386, 1398)):
        t.boite(CREUX, x, y-53, 9, 17)
        if i != 2:
            t.trait(REFLET, [(x+1, y-40), (x+6, y-50)], 1)
    t.boite(ROUGE_O, 1357, y-29, 54, 3); t.boite(ROUGE, 1357, y-29, 18, 1); toit(t, [(1357, y-56), (1362, y-63), (1404, y-63), (1410, y-56)], 3, 82)
    for x, k in ((1366, 5), (1379, 9), (1396, 4), (1402, 7)):
        t.boite(NEIGE_O, x, y-13, 1, k)
    t.boite(CREUX, 1304, y-8, 24, 2); t.boite(NEIGE, 1304, y-9, 24, 1); t.boite(CREUX, 1307, y-6, 2, 6); t.boite(CREUX, 1323, y-6, 2, 6)


def arc(t):
    """La porte : un arc des anciens, brisé comme la Couronne."""
    y, x, R = -56, 1534, 47; gx, gy = t.grille(); cy = y-72; d = np.hypot(gx+.5-x, gy+.5-cy); a = np.degrees(np.arctan2(gy-cy, gx-x)) % 360
    m = (d < R+1.5*bruit(a/7, 0*a, 4)) & (d > R-13+1.5*bruit(a/5, 0*a, 5)) & (gy <= cy) & ~((a > 297) & (a < 305)) & ~((a > 231) & (a < 234))
    t.a[m] = OMBRE; t.a[m & (a < 262)] = JOUR; t.a[m & (np.abs((a % 15)-7) < .8)] = CREUX; t.a[m & (d < R-10)] = CREUX; t.a[m & (d > R-1.6) & (a < 285)] = NEIGE
    for s in (-1, 1):
        c = x+s*(R-6); mur(t, c-7, cy, 14, 72, 90+s, .5 if s < 0 else .2, 12); t.boite(CREUX, c-10, y-7, 20, 7); t.boite(NEIGE, c-10, y-8, 20, 1); t.boite(CREUX, c-9, cy-1, 18, 3); t.boite(REFLET, c-9, cy-1, 9, 1)
        t.boite(CREUX, c-8, y-62, 16, 2); TISSUS.append([c-5, y-60, 10, 30, ROUGE])
    t.forme(CREUX, [(x-8, cy-R-3), (x+8, cy-R-3), (x+5, cy-R+19), (x-5, cy-R+19)])
    for j in range(-7, 8):
        w = round(2*(1-abs(j)/7)); t.boite(FEU, x-w, cy-R+8+j, 2*w+1, 1)
    t.boite(FEU_C, x, cy-R+4, 1, 8); FEUX.append([x+.5, cy-R+8, 24, .8])
    lanterne(t, x-22, cy-26, 24, 28, .8); lanterne(t, x+22, cy-26, 24, 28, .8)
    # Au-delà : le chemin, une borne, un premier mât.
    t.forme(CREUX, [(1750, y), (1752, y-30), (1758, y-36), (1764, y-30), (1766, y)]); t.boite(REFLET, 1753, y-28, 1, 18); t.boite(NEIGE, 1755, y-36, 7, 1)
    t.trait(CREUX, [(1664, y), (1667, y-52), (1671, y-66)], 3); t.trait(CREUX, [(1668, y-54), (1684, y-60)], 2); BALISES.append([1671, y-68, .4])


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


def habitants():
    t = Toile(-200, -500, 2000, 260)
    gens(t, 186, 0, 31, -1, ECRU_O, 'court', ROUGE); t.boite(CREUX, 176, -9, 7, 7)
    gens(t, 304, 0, 27, -1, OMBRE, 'capuche', ROUGE_O); gens(t, 652, -28, 30, -1, OMBRE, 'chignon', ECRU, 1); gens(t, 826, -28, 32, -1, ROUGE_O, 'court', None, 2)
    gens(t, 962, -28, 30, -1, ROUGE_O, 'chignon', ECRU); gens(t, 1096, -28, 29, -1, OMBRE, 'chapeau', FEU_O, 1); gens(t, 1220, -56, 21, 1, OMBRE, 'capuche', ROUGE)
    return t


# ---- Le sol --------------------------------------------------------------------------------
NIVEAUX = ((-14, 520, 0), (520, 1180, -28), (1180, 1880, -56), (1880, 2000, -84))


def sol():
    """Le village tient sur le reste d'un ancien quai. Dessous, il n'y a que de l'air : c'est lui qui donne la hauteur."""
    t = Toile(-200, -500, 2000, 260); r = alea(9); x_, y_ = t.grille()
    # Les épaisseurs : une croûte mince, des racines là où ça porte.
    racines = ((-90, 170, 300), (178, 34, 50), (384, 26, 38), (560, 60, 120), (742, 22, 30), (900, 34, 46), (1040, 74, 150), (1196, 46, 62), (1346, 20, 40), (1420, 20, 34), (1560, 66, 130), (1720, 30, 42), (1900, 60, 130))
    haut, bas = np.zeros(t.w, int), np.zeros(t.w, int)
    for i, x in enumerate(range(t.l, t.l+t.w)):
        h = next((n for a, b, n in NIVEAUX if a <= x < b), 0)
        e = 17+5*bruit(x/23, 0, 11)+3.5*bruit(x/7, 0, 12)+2*bruit(x/2.4, 0, 13)
        for c, w, k in racines:
            u = abs(x-c)/w
            if u < 1:
                e = max(e, 13+k*(1-u**1.7)*(.72+.28*bruit(x/9, 0, 14+c % 7))+7*bruit(x/4, 0, 15)*(1-u)+5*bruit(x/1.8, 0, 16)*(1-u))
        haut[i], bas[i] = h, h+round(max(9, e))
    for x, h in ((520, 0), (1180, -28), (1880, -56)):                       # la marche s'appuie sur la terrasse d'avant
        for u in range(46):
            i = x+u-t.l; bas[i] = max(bas[i], h+round(26-u*.55+4*bruit(u/4, 0, 17)))
    m = (y_ >= haut[None]) & (y_ < bas[None])
    falaise = x_ < 0+np.where(y_ < -2, -np.clip((-y_)*.02, 0, 9)-2-1.8*bruit(0*y_, y_/7, 15)-1.4*bruit(0*y_, y_/2.6, 16), 0)
    m |= falaise & (y_ < 150+.4*x_)
    t.a[m] = CREUX
    prof = np.where(falaise & (y_ < 0), -x_*1., y_-haut[None])
    # Strates : des lames couchées, serrées vers l'air, perdues dans le noir ensuite.
    for _ in range(5200):
        x, y = int(r.integers(-200, 2000)), int(r.integers(-480, 170)); j, i = y-t.t, x-t.l
        if not m[j, i]:
            continue
        p = prof[j, i]; fond = bas[i]-y if not falaise[j, i] else 99
        if r.random() > math.exp(-(p/20)**2)+(.25 if fond < 8 else 0):
            continue
        l, h, c = int(r.choice((5, 9, 14, 22, 34))), int(r.choice((1, 2, 2, 3, 4))), JOUR if p < 9 and r.random() < .55 else OMBRE
        z, k = t.a[j:j+h, i:i+l], m[j:j+h, i:i+l]; z[k] = c
        if r.random() < .16 and p < 16:
            z, k = t.a[j:j+1, i:i+l//2], m[j:j+1, i:i+l//2]; z[k] = REFLET
        elif r.random() < .06 and falaise[j, i]:
            z, k = t.a[j:j+1, i:i+l//2], m[j:j+1, i:i+l//2]; z[k] = NEIGE_O
    # Le liseré du dessous, et ce qui pend.
    for x in range(-10, 2000):
        i = x-t.l
        if r.random() < .11:
            t.boite(CREUX, x, bas[i], 1, int(abs(r.normal(0, 9)))+2)
        if r.random() < .018:
            l = int(r.integers(14, 46)); t.cable(CREUX, (x, bas[i]-1), (x+l, bas[min(i+l, t.w-1)]-1), int(r.integers(4, 14)))
    # Jambes de force : le quai d'origine, encore debout par endroits.
    for x, k, d in ((262, 120, -1), (300, 130, -1), (470, 120, 1), (652, 130, 1), (690, 140, 1), (820, 120, -1), (980, 120, -1), (1130, 140, 1), (1290, 140, 1), (1330, 140, 1), (1480, 120, -1), (1650, 150, -1), (1800, 150, 1)):
        h = haut[x-t.l]; t.trait(CREUX, [(x, h+10), (x+d*k*.62, h+10+k)], 5); t.boite(CREUX, x-6, h+10, 13, 8); t.trait(OMBRE, [(x-1, h+16), (x+d*k*.62-1, h+10+k)], 1)
    for a, b in ((226, 330), (616, 730), (800, 880), (1240, 1420), (1600, 1700)):                         # une poutre-treillis sous les pieds
        h = haut[a-t.l]+22; treillis(t, a, h, b, h, 8, 11, CREUX)
    for l, d, h, g in ((0, 520, 0, 1), (520, 1180, -28, 2), (1180, 1880, -56, 3), (1880, 2000, -84, 4)):
        neige_plate(t, l, d, h, g)
    for x, h in ((519, 0), (1179, -28), (1879, -56)):                                                     # une congère recoud chaque marche
        for u in range(15):
            v = round(11*(1-u/15)**1.8); t.boite(NEIGE_O, x-u, h-v, 1, v); t.boite(NEIGE, x-u, h-v, 1, 1)
    for x, h, b in ((520, -28, 0), (1180, -56, -28), (1880, -84, -56)):                                   # la tranche de la marche : des dalles, non un aplat
        for y in range(h+5, b, 5):
            l = int(r.integers(8, 26)); d = int(r.integers(0, 3)); t.boite(OMBRE, x+d, y, l, 3); t.boite(JOUR, x+d, y, l//2, 2); t.boite(REFLET, x+d, y, int(r.integers(3, 8)), 1)
    for u in range(24):
        v = round(20*(1-u/24)**1.9); t.boite(NEIGE_O, -8+u, -v, 1, v); t.boite(NEIGE, -8+u, -v, 1, 1)
    for x in (560, 588, 1200, 1226, 1450, 1476, 1500):                                                    # garde-corps, en bord de vide
        h = haut[x-t.l]; t.boite(CREUX, x, h-9, 1, 9); t.boite(CREUX, x, h-9, 26, 1)
    return t


def devant():
    """Contre l'objectif : du noir, aux bords seulement. Chaque pièce est placée pour un cadrage."""
    t, v = Toile(-260, -170, 2560, 170), Toile(-260, -260, 2560, 0); r = alea(10)

    def voute(x0, x1, h, g):
        for x in range(x0, x1):
            k = (x-x0)/(x1-x0); e = h*max(0, math.sin(math.pi*min(1, k)))**.7+5*bruit(x/9, 0, g)+3*bruit(x/3, 0, g+1); y = -260
            if e > 1:
                v.boite(CREUX, x, y, 1, 130+int(e))
                if r.random() < .10:
                    v.boite(CREUX, x, y+130+int(e), 1, int(r.integers(4, 26)))

    def epave(x, y, ang, w, h, g):
        s = Toile(-w-6, -h-14, w+6, 4); s.boite(CREUX, -w, -h, 2*w, h+4); q = alea(g)
        for v in range(-h, 4, 11):
            s.boite(JOUR, -w, v, 2*w, 6); s.boite(REFLET, -w, v, int(q.integers(4, w)), 1); s.boite(CREUX, -w-int(q.integers(0, 5)), v+6, 2*w+4, 3)
            for u in range(-w+5, w-6, 11):
                if q.random() < .55:
                    s.boite(CREUX, u, v+1, 6, 5)
                if q.random() < .10:
                    s.boite(VIDE, u, v+1, 4, 3)
        for _ in range(5):
            s.boite(CREUX, int(q.integers(-w, w)), -h-int(q.integers(3, 13)), 1, 14)
        coucher(t, s, x, y, ang)

    def talus(x0, x1, h, g):
        for x in range(x0, x1):
            k = (x-x0)/(x1-x0); e = h*math.sin(math.pi*k)**.8+5*bruit(x/11, 0, g)+2.5*bruit(x/3, 0, g+1); y = 92-round(e)
            if e > 0:
                t.boite(CREUX, x, y, 1, 200)
                if bruit(x/8, 0, g+2) > .1:
                    t.boite(REFLET, x, y, 1, 1)
                if r.random() < .08:
                    t.boite(CREUX, x, y-int(r.integers(3, 11)), 1, 14)
        for _ in range((x1-x0)//40):
            x = int(r.integers(x0+20, x1-20)); a = r.uniform(-.7, .7); t.trait(CREUX, [(x, 92), (x+34*math.sin(a), 92-h-24*math.cos(a))], 3)
    voute(-240, 130, 44, 3); talus(-120, 70, 30, 5)
    talus(300, 520, 24, 7); voute(400, 700, 34, 9); v.cable(CREUX, (640, -112), (930, -150), 26)
    epave(1196, 120, .42, 26, 72, 11); talus(1090, 1300, 20, 12); voute(1500, 1850, 36, 14); v.cable(CREUX, (1780, -112), (2050, -160), 30)
    talus(1660, 1900, 26, 16); epave(1980, 130, -.36, 24, 84, 18); voute(2290, 2540, 42, 20); talus(2140, 2460, 30, 22)
    return t, v


# ---- Écriture ------------------------------------------------------------------------------
# Glissement horizontal, vertical ; hauteurs entre lesquelles le pied du plan se fond dans l'air.
PLANS = {'couronne': (.06, .02, None, 0), 'colosses': (.06, .02, (-10, 70), .0), 'cite': (.13, .05, (-30, 78), .0), 'ruines': (.27, .13, (-24, 96), .0), 'arriere': (.52, .4, (14, 150), .0),
         'tour': (1, 1, (20, 190), .0), 'village': (1, 1, None, 0), 'gens': (1, 1, None, 0), 'sol': (1, 1, (40, 190), 0), 'devant': (1.35, 1.2, None, 0), 'voute': (1.35, .1, None, 0)}


def ecrire(nom, t):
    tons = [rvb(c) for c in TONS.get(nom, TONS['village'])+ACCENTS]
    a = t.a; plein = a != VIDE
    c = np.array(tons)[np.maximum(a, 0)]
    fondu = PLANS[nom][2]
    ys = np.arange(t.t, t.t+t.h)
    k = np.zeros(t.h)
    if fondu:
        k = np.clip((ys-fondu[0])/(fondu[1]-fondu[0]), 0, 1)**1.25*.96
    if nom == 'tour':
        k = np.maximum(k, np.clip((-90-ys)/330, 0, .62))
    k = np.repeat(k[:, None], t.w, 1)
    if nom == 'sol':                                                      # seul le dessous du quai s'enfonce dans la brume
        h = np.array([next((n for p, q, n in NIVEAUX if p <= x < q), 0) for x in range(t.l, t.l+t.w)]); k = np.clip((ys[:, None]-h[None]-30)/170, 0, 1)**1.1*.9
    feu = (a >= FEU_O) & (a <= FEU_C)
    k = np.where(feu, k*.3, k)
    c = c+(rvb(AIR)-c)*k[..., None]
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
    im = np.zeros((h, W, 4), np.uint8); im[..., :3] = rvb('#e3ebe9'); im[..., 3] = np.round(255*k)
    Image.fromarray(im).save(SORTIE/f'{nom}.webp', quality=90, alpha_quality=95, exact=True)


SOL = {s['nom']: [v//2 for v in (*s['x'], *s['y'])] for s in json.loads((ICI/'lieux'/'01-village.json').read_text())['sols']}


def main():
    SORTIE.mkdir(exist_ok=True)
    P = {'couronne': couronne(), 'colosses': colosses(), 'cite': cite(), 'ruines': ruines(), 'arriere': arriere(), 'tour': tour_relais()}
    v = Toile(-200, -500, 2000, 260)
    for d in (arbre, conduit, hutte, halle, forge, etoffes, etal, quai, arc):
        d(v)
    P['village'], P['gens'], P['sol'] = v, habitants(), sol()
    P['devant'], P['voute'] = devant()
    places = {n: ecrire(n, t) for n, t in P.items()}
    for n, h, g in (('brume1', 72, 3), ('brume2', 72, 8)):
        brume(n, h, g, ((64, 18, .5), (32, 9, .3), (16, 5, .18)))
    data = dict(plans=places, feux=FEUX, fumees=FUMEES, gens=GENS, balises=BALISES, tissus=[[*q[:4], ACCENTS[q[4]-6]] for q in TISSUS], ciel=[CIEL_H, CIEL_B], brumes=['brume1', 'brume2'])
    (SORTIE/'peint.json').write_text(json.dumps(data, separators=(',', ':'), default=lambda o: o.item()))


if __name__ == '__main__':
    main()
