"""Vallée des Dormeurs · les huit plans de la vue E (320 × 180), pixel par pixel.

Un pixel vaut deux unités du moteur : le monde et ses collisions ne changent pas,
seule l'image est dessinée deux fois plus gros. Toutes les coordonnées sont ici en
pixels (unités de lieu.py divisées par deux). Palette et outils : trame.py.

    python vallee/peindre320.py        (depuis work/)
"""
import json
import math
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random

import numpy as np

import batir
import heroine_petite
import lieu
from trame import (AUBE, AUBE_C, AUBE_O, EMAIL, EMAIL_M, EMAIL_O, FEU, FEU_C, FEU_O, TEINTES, Toile, VIDE, bruit)

DOSSIER = Path(__file__).resolve().parent/'plans320'
PLANS = {'ciel': (.03, 0), 'loin': (.12, .04), 'chaine': (.28, .09), 'vestiges': (.56, .15),
         'coteau': (.8, .5), 'jeu': (1, 1), 'avant': (1, 1), 'lisiere': (1.19, 1)}
META, REPERES = {}, {}
EAU = lieu.EAU//2


def sauver(nom, t, **plus):
    DOSSIER.mkdir(exist_ok=True)
    fx, fy = PLANS[nom]
    META[nom] = dict(fx=fx, fy=fy, u=t.l, v=t.t, w=t.w, h=t.h, **plus)
    t.enregistrer(DOSSIER/f'{nom}.png')


def p2(v):
    return math.floor(v/2)


# ---- Matière --------------------------------------------------------------------
def distance(m, n=60):
    """Nombre de pixels jusqu'au bord de la masse, par érosions successives."""
    d, a = np.zeros(m.shape, int), m.copy()
    for i in range(n):
        if not a.any():
            break
        d[a] += 1
        q = np.pad(a, 1, constant_values=True)
        a = a & q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:]
    return d


def roche(t, m, graine, tons=(0, 1, 2, 3, 4, 5), prof=26, neige=True, densite=1., pente=-.30):
    """Roche taillée en éclats. Les éclats sont serrés près de l'air et se perdent dans
    le noir de la masse : la matière suit le contour et passe d'un niveau à l'autre."""
    r = np.random.default_rng(graine)
    x, y = t.grille()
    d = distance(m)
    n0, n1, n2, n3, n4, n5 = tons
    fond = d+7*bruit(x/13, y/9, graine)+3*bruit(x/4, y/4, graine+1)
    t.a[m] = np.where(fond < prof, n1, n0)[m]
    ys, xs = np.nonzero(m)
    k = r.choice(len(ys), int(len(ys)/27*densite))
    sens = pente+.34*bruit(x/31, y/23, graine+3)
    amas = bruit(x/15, y/10, graine+4)
    k = k[np.argsort(-d[ys[k], xs[k]]+r.uniform(-4, 4, len(k)))]
    for i in k:
        px, py = xs[i], ys[i]
        q = d[py, px]
        if r.random() > math.exp(-(q/prof)**2):
            continue
        if amas[py, px] < -.12 and r.random() < .72:        # des plages calmes entre les amas
            continue
        l = int(r.choice((4, 6, 8, 11, 14, 18), p=(.20, .22, .22, .18, .12, .06)))
        h = max(3, int(l*r.uniform(.5, .85)))
        pen = sens[py, px]
        corps = n4 if q < 6 else n3 if q < 14 else n2
        if r.random() < .38:
            corps = {n4: n3, n3: n2, n2: n1}[corps]
        jour, ombre = {n4: n5, n3: n4, n2: n3, n1: n2}[corps], n0 if q > 5 else n1
        # Un éclat : dessus incliné, face, tranche dans l'ombre à droite et dessous.
        for u in range(l):
            haut = round(pen*u+(1 if u == 0 else 0))
            bas = h-abs(round((u-l*.35)*h/l*.9))
            for v in range(haut, haut+max(1, bas)):
                a, b = py+v, px+u
                if not (0 <= a < t.h and 0 <= b < t.w and m[a, b]):
                    continue
                c = corps
                if v == haut and u < l*.72:
                    c = jour
                elif u >= l-(1 if l < 9 else 2) or v == haut+bas-1:
                    c = ombre
                t.a[a, b] = c
        if neige and q < 30 and l > 4 and r.random() < .16:
            for u in range(1, l-1):
                a, b = py+round(pen*u)-1, px+u
                if 0 <= a < t.h and b < t.w and m[a, b]:
                    t.a[a, b] = 11 if q < 15 else 9
    # Quelques failles franches, du bord vers le cœur.
    for _ in range(int(m.any(0).sum()/34)):
        cx = r.choice(np.nonzero(m.any(0))[0])
        cy = int(m[:, cx].argmax())+r.integers(2, 9)
        for _ in range(r.integers(9, 26)):
            if not (0 <= cy < t.h and 0 <= cx < t.w and m[cy, cx]):
                break
            t.a[cy, cx] = n0
            if cx+1 < t.w and m[cy, cx+1] and r.random() < .6:
                t.a[cy, cx+1] = n3 if d[cy, cx] < 18 else n2
            cy += 1
            cx += int(r.choice((-1, 0, 0, 1)))


def contour(t, blocs, graine, rogne=5):
    """Masse réunie des appuis : les flancs à l'air libre sont ébréchés, jamais les joints."""
    x = np.arange(t.l, t.l+t.w)[None]
    y = np.arange(t.t, t.t+t.h)[:, None]
    m = np.zeros((t.h, t.w), bool)
    for i, (l, r, h, gauche, droite) in enumerate(blocs):
        z = y-h
        a = np.rint(np.clip(z*.10, 0, rogne)+1.5*bruit(0*y+i*7, y/6, graine)+1.3*bruit(0*y+i*5, y/2.3, graine+1)).clip(0)
        b = np.rint(np.clip(z*.08, 0, rogne)+1.5*bruit(0*y+i*3, y/7, graine+2)+1.3*bruit(0*y+i*9, y/2.3, graine+3)).clip(0)
        a[z < 3], b[z < 3] = 0, 0
        m |= (z >= 0) & (x >= l+(a if gauche else 0)) & (x < r-(b if droite else 0))
    return m


def manteau(t, l, r, h, graine):
    """Neige posée : plate dessus, festonnée dessous, avec ses paquets qui débordent."""
    rng = np.random.default_rng(graine)
    xs = np.arange(l, r)
    ep = np.rint(2.6+1.2*bruit(xs/9, 0*xs, graine)+.9*bruit(xs/3, 0*xs, graine+1)).astype(int).clip(2, 5)
    for _ in range((r-l)//22):
        i, n = rng.integers(0, max(1, len(xs)-4)), rng.integers(2, 5)
        ep[i:i+n] += rng.integers(1, 4)
    for x, e in zip(xs, ep):
        t.boite(9, x, h, 1, e+1)
        t.boite(11, x, h, 1, e)
        t.boite(12, x, h, 1, max(1, e-2))
        if rng.random() < .10:
            t.boite(10, x, h+1, 1, 1)
    for _ in range((r-l)//40):
        x, n = rng.integers(l+3, max(l+4, r-3)), rng.integers(2, 6)
        t.boite(10, x, h+4, 1, n)
        t.boite(12, x, h+4, 1, max(1, n-2))


def talus(t, x, h, sens, haut, l, graine):
    """Éboulis de neige et de pierres au pied d'une marche : il recoud les deux niveaux."""
    r = np.random.default_rng(graine)
    for u in range(l):
        v = round(haut*(1-u/l)**1.7+r.uniform(-.6, .6))
        if v < 1:
            continue
        c = x+sens*u
        t.boite(10, c, h-v, 1, v)
        t.boite(12, c, h-v, 1, 1)
        if r.random() < .28 and v > 2:
            t.boite(3, c, h-v+1, 1, 1)


def appareil(t, x, y, w, h, graine, tons=(2, 3, 4, 5), cours=5, lacune=.05):
    """Maçonnerie : assises inégales, un ton par bloc, dessus éclairé, joint sombre, blocs manquants."""
    r = np.random.default_rng(graine)
    v = y
    while v < y+h:
        e = min(int(r.choice((cours-1, cours, cours+1))), y+h-v)
        u = x-int(r.integers(0, 6))
        while u < x+w:
            l = int(r.integers(6, 13))
            a, b = max(x, u), min(x+w, u+l)
            if b-a > 0:
                k = (a+b)/2-x
                i = 2 if k < w*.42 else 1 if k < w*.74 else 0
                i = int(np.clip(i+r.choice((-1, 0, 0, 0, 1)), 0, 2))
                t.boite(tons[0]-1, a, v, b-a, e)
                if r.random() > lacune:
                    t.boite(tons[i+1] if i else tons[1], a, v, b-a-1, e-1)
                    t.boite(min(12, tons[i+1]+1), a, v, max(1, b-a-2), 1)
                    if e > 3 and r.random() < .5:
                        q = int(r.integers(0, max(1, b-a-3)))
                        t.boite(tons[i], a+q, v+2, int(r.integers(1, 4)), 1)
            u += l
        v += e


def parement(t, graine, k=1.):
    """Vieillit un ouvrage : joints brisés, coulures, éclats clairs. Toujours un ton d'écart."""
    r = np.random.default_rng(graine)
    ys, xs = np.nonzero((t.a >= 2) & (t.a <= 8))
    if not len(ys):
        return
    for i in r.choice(len(ys), int(len(ys)/34*k)):
        y, x = ys[i], xs[i]
        c = t.a[y, x]
        q = r.random()
        l, h, s = (int(r.integers(2, 6)), 1, -1) if q < .5 else (1, int(r.integers(2, 7)), -1) if q < .75 else (2, 1, 1)
        z = t.a[y:y+h, x:x+l]
        z[z == c] = c+s


# ---- Lointains -------------------------------------------------------------------
def ciel():
    t = Toile(-170, -120, 230, 100)
    x, y = t.grille()
    r = np.random.default_rng(4)
    n = 7.3+(y+120)/135*3.4+.22*bruit(x/60, y/4, 3)
    c = np.clip(np.floor(n), 7, 10)
    # Frontières déchirées en tirets horizontaux.
    c += (n-c > .78) & (bruit(x/5, y/1.0, 9) > .12)
    t.a[:] = np.clip(c, 7, 11)
    sx, sy, ray = 44, -52, 25
    d = np.hypot(x-sx+.5, y-sy+.5)
    for lim, ton in ((ray+17, 10), (ray+6, 11)):
        z = d+2.2*bruit(x/4, y/1.0, 5) < lim
        t.a[z] = np.maximum(t.a[z], ton)
    t.a[d < ray] = AUBE_O
    t.a[np.hypot(x-sx+3, y-sy+3) < ray-2] = AUBE
    t.a[np.hypot(x-sx+7, y-sy+7) < ray-10] = AUBE_C
    # Nuées : des paquets de tirets, épais au milieu.
    for _ in range(46):
        a, b, l = r.integers(-170, 215), r.integers(-116, 10), r.integers(9, 40)
        f = np.clip(t.a[np.clip(b+120, 0, 219), np.clip(a+170, 0, 399)], 7, 10)
        ton = 11 if b > -70 else min(11, f+1)
        for q in range(r.integers(1, 4)):
            u = a+r.integers(-6, 7)+q*3
            t.boite(ton, u, b+q, max(3, l-q*r.integers(5, 11)), 1)
    sauver('ciel', t, haut='#8ca3ba', bas='#eaf2f5')


def crete(nom, l, r, sommets, tons, graine, pied):
    """Chaîne enneigée : arêtes brisées, pan au jour, pan à l'ombre, névés en virgules."""
    t = Toile(l, -125, r, 70)
    x, y = t.grille()
    xs = np.arange(l, r)
    base = np.interp(xs, *zip(*sommets))
    h = np.rint(base+5*bruit(xs/11, 0*xs, graine)+2.4*bruit(xs/4, 0*xs, graine+1))
    m = y >= h[None]
    fonce, clair, neige = tons
    dev = x-.5*(y-h[None])+4*bruit(x/8, y/9, graine+2)
    g = np.interp(dev, xs, np.gradient(base+7*bruit(xs/14, 0*xs, graine)))
    t.a[m] = np.where(g < -.03, clair, fonce)[m]
    rng = np.random.default_rng(graine)
    # Névés sous les crêtes, plus rares vers le bas.
    for _ in range((r-l)//2):
        a = rng.integers(l, r-6)
        b = h[a-l]+abs(rng.normal(0, 15))
        n = rng.integers(3, 9)
        for q in range(n):
            u, v = a+q//2 if rng.random() < .9 else a, b+q
            if l <= u < r-3 and v > h[int(u)-l]:
                t.boite(neige if g[int(np.clip(v+125, 0, t.h-1)), int(u)-l] < 0 else clair, u, v, max(1, (n-q)//2), 1)
    t.a[m & (y < h[None]+2) & (np.gradient(base)[None] < .35)] = neige
    onde = 6*bruit(x/28, 0*y, graine+5)+3*bruit(x/7, y/1.0, graine+6)
    for q, c in ((0, 10), (13, 11)):
        z = m & (y > pied+onde+q)
        t.a[z] = np.maximum(t.a[z], c)
    sauver(nom, t)


def visage(t, x, y):
    """Le Dormeur, couché face au ciel : front, nez, lèvres et menton font la ligne d'horizon."""
    def f(c, *pts):
        t.forme(c, [(x+a, y+b) for a, b in pts])
    f(6, (-94, 96), (-94, 12), (-88, -12), (-73, -31), (-50, -42), (-22, -46), (-4, -44), (7, -43), (13, -38), (17, -35), (22, -38), (31, -49),
      (37, -54), (42, -52), (44, -46), (43, -40), (48, -37), (53, -41), (58, -40), (60, -35), (64, -39), (69, -37), (71, -31), (77, -36),
      (85, -36), (92, -29), (96, -15), (98, 8), (110, 28), (116, 96))
    # Tout ce qui regarde le ciel prend le jour.
    f(8, (-86, -8), (-72, -28), (-50, -40), (-22, -44), (-4, -42), (6, -41), (4, -30), (-14, -31), (-42, -27), (-66, -12), (-80, 8))
    f(9, (-66, -33), (-49, -41), (-22, -45), (-4, -43), (5, -42), (-6, -38), (-32, -38), (-54, -30))
    f(7, (14, -34), (22, -37), (31, -47), (37, -52), (41, -50), (43, -40), (38, -33), (26, -28))
    f(9, (19, -35), (23, -37), (31, -47), (37, -52), (41, -51), (39, -48), (34, -44), (26, -35))
    f(8, (52, -39), (57, -39), (57, -34), (51, -33))
    f(8, (63, -37), (68, -36), (67, -31), (62, -31))
    f(9, (76, -34), (84, -35), (90, -29), (86, -26), (78, -28))
    f(7, (22, -24), (40, -30), (54, -26), (60, -12), (50, 6), (30, 10), (16, -2))
    # Creux : orbite, dessous du nez, commissure, fossette.
    f(5, (6, -39), (16, -34), (21, -34), (22, -27), (20, -12), (13, -10), (8, -20))
    f(5, (40, -43), (43, -44), (43, -38), (47, -34), (39, -33))
    f(5, (69, -34), (72, -29), (77, -26), (76, -20), (69, -24))
    for q in range(16):                              # paupière close, cils
        a = x+15+round(3.4*math.sin(q/15*math.pi))
        t.boite(11 if q > 1 else 9, a, y-28+q, 1, 1)
        t.boite(3, a-1, y-28+q, 1, 1)
    for q in (4, 8, 12):
        t.boite(3, x+13+round(3.4*math.sin(q/15*math.pi))-1, y-28+q, 2, 1)
    t.trait(4, [(x+60, y-35), (x+58, y-29), (x+59, y-22)])
    # Mâchoire et cou dans l'ombre.
    f(5, (6, 40), (34, 30), (62, 18), (84, -2), (95, -16), (98, 8), (110, 28), (116, 96), (0, 96))
    f(4, (18, 54), (56, 38), (88, 20), (98, 12), (110, 30), (116, 96), (12, 96))
    t.trait(7, [(x+34, y+29), (x+62, y+17), (x+84, y-3)])
    # Relais greffé à l'oreille.
    xx, yy = t.grille()
    d = np.hypot(xx-(x-12), yy-(y+14))
    for ray, c in ((22, 4), (20, 7), (17, 5), (11, 8), (9, 4), (4, 9)):
        t.a[d < ray] = c
    for a in range(0, 360, 45):
        q = math.radians(a+20)
        t.boite(8, x-12+14*math.cos(q), y+14+14*math.sin(q), 2, 2)
    for pts in (((-56, -38), (-52, -28), (-56, -20), (-49, -10), (-51, -2)), ((-20, -44), (-17, -36), (-21, -29)), ((44, -12), (40, -4), (45, 3), (42, 10))):
        t.trait(5, [(x+a, y+b) for a, b in pts])


def vestiges():
    t = Toile(-110, -190, 1240, 80)

    def poser(dessin, loin, bas=26, haut=70, graine=1, neige=4, k=1.):
        s = Toile(-110, -190, 1240, 80)
        dessin(s)
        parement(s, graine, k)
        s.neige(neige, 2, 12, 10)
        s.brume(10, loin, bas, haut, graine, 5)
        t.coller(s)

    t.anneau(11, 300, -66, 46, 2, ((8, 96), (104, 238), (246, 352)))
    t.anneau(11, 450, -40, 88, 2, ((186, 262), (268, 330), (337, 352)))
    poser(lambda s: [batir.ruine(s, *a) for a in ((36, 26, 92, 17, .10, 21), (222, 26, 84, 16, -.3, 22), (556, 26, 118, 19, .34, 24),
          (800, 26, 112, 18, 0, 25), (868, 26, 84, 16, .36, 26), (1080, 26, 120, 19, -.16, 27))], .56, 22, 60, 3)
    poser(lambda s: batir.viaduc(s, 700, 22, 6, 66, 3, 9), .50, 24, 60, 4)
    poser(lambda s: batir.arche(s, 128, -22, 84), .22, 22, 50, 5)
    REPERES['arche'] = [128, -22-84+13, 13]
    poser(lambda s: visage(s, 462, -10), .10, 44, 70, 7, 9)
    poser(lambda s: batir.relais(s, 300, 26, 116, 17, False, 6), .24, 24, 66, 6)
    poser(lambda s: batir.relais(s, 372, 26, 124, 17, False, 7), .16, 26, 66, 7)
    REPERES['tempe'] = [372, round(26-124+124*.09), 11]
    poser(lambda s: batir.usine(s, 660, 26, 250, 8), .22, 26, 80, 8)
    poser(lambda s: (batir.relais(s, 772, 26, 116, 17, False, 9), batir.relais(s, 990, 26, 124, 17, False, 10)), .30, 24, 66, 9)
    for a, b, c in (((196, -56), (286, -76), 16), ((314, -76), (358, -82), 8), ((706, -86), (758, -76), 10),
                    ((786, -76), (976, -82), 30), ((1004, -82), (1236, -120), 34)):
        t.cable(5, a, b, c)
        t.cable(7, (a[0], a[1]+4), (b[0], b[1]+4), c)
    sauver('vestiges', t)


def coteau():
    t = Toile(-60, -220, 1620, 70)
    for i, (l, r, h) in enumerate([(-50, 22, -130), (104, 168, -44), (214, 262, -34), (452, 532, -54), (520, 570, -36),
            (668, 716, -62), (724, 800, -100), (826, 892, -60), (956, 1034, -86), (1048, 1100, -64), (1170, 1262, -104),
            (1284, 1350, -70), (1430, 1524, -132)]):
        s = Toile(l-2, t.t, r+2, t.t+t.h)
        x, y = s.grille()
        k = (x-l)/(r-l)
        cime = h+26*np.abs(k-.42)**1.5*2.2+(80-h)*np.clip((np.abs(k-.5)-.30)/.2, 0, 1)**2.2+7*bruit(x/9, 0*y, 60+i)+3*bruit(x/3, 0*y, 80+i)
        m = (k > 0) & (k < 1) & (y > cime)
        roche(s, m, 60+i, (6, 6, 7, 7, 8, 9), 22, True, .8)
        s.neige(3, 2, 12, 10)
        s.brume(10, 0, h+96, 62, i, 5)
        t.coller(s)
    sauver('coteau', t)


# ---- Plan de jeu -----------------------------------------------------------------
def profil(nom):
    return lambda x: min(b['t'] for b in BANDES[nom] if b['l'] <= x < b['r'])/2


BANDES = {}
for b_ in lieu.plateformes():
    BANDES.setdefault(b_['style'], []).append(b_)


def roue(t, x, y, r, allumee=False):
    xx, yy = t.grille()
    d = np.hypot(xx-x+.0, yy-y+.0)
    for q, c in ((r, 0), (r-1, 4), (r-3, 1), (r-5, EMAIL_M), (r-7, 1), (r-9, 3), (r-11, 1), (max(3, r-13), EMAIL)):
        if q > 1:
            t.a[d < q+.4] = c
    # Quart éclairé et boulons.
    a = np.degrees(np.arctan2(yy-y, xx-x))
    t.a[(d < r-.6) & (d > r-2.6) & (a < -80) & (a > -190)] = 7
    for q in range(8):
        k = math.radians(q*45+22)
        t.boite(6, x+(r-6)*math.cos(k), y+(r-6)*math.sin(k), 1, 1)
    t.boite(FEU, x-1, y-2, 2, 1)


def pont(t):
    h = profil('tablier')
    r = np.random.default_rng(12)
    # Jambe de force et câbles, derrière le tablier.
    t.trait(1, [(988, -132), (1042, -98)], 7)
    t.trait(4, [(988, -135), (1042, -101)], 1)
    for a, b, c in (((838, -92), (934, -112), 26), ((842, -94), (900, -116), 20), ((934, -112), (1000, -120), 22), ((1000, -120), (1042, -104), 18)):
        t.cable(1, a, b, c, 1)
    # Contrepoids.
    t.forme(1, [(922, -137), (944, -142), (936, -112), (928, -108), (917, -114)])
    t.forme(EMAIL_M, [(925, -130), (940, -133), (934, -115), (928, -111), (920, -115)])
    t.trait(EMAIL, [(925, -130), (920, -116)], 1)
    for x in range(830, 1040):
        y = math.floor(h(x*2))
        ep = 17 if x < 1036 else 15
        t.boite(1, x, y, 1, ep)
        t.boite(3, x, y+4, 1, ep-6)
        t.boite(5, x, y+4, 1, 1)
        t.boite(2, x, y+ep-4, 1, 2)
        n = (x-830)//21
        if 6 <= (x-830) % 21 <= 17 and n not in (4, 8):       # bande d'émail, écaillée
            for q in range(4):
                if r.random() > (.10 if q in (1, 2) else .30):
                    t.boite(EMAIL if q < 2 else EMAIL_M, x, y+6+q, 1, 1)
        if (x-830) % 21 < 3:                                   # membrures
            t.boite((6, 3, 1)[(x-830) % 21], x, y+3, 1, ep-3)
        if (x-830) % 21 in (5, 19):
            t.boite(6, x, y+6, 1, 1)
            t.boite(6, x, y+11, 1, 1)
        if n == 4 and (x-830) % 21 in (6, 7, 10, 11, 14, 15):
            t.boite(AUBE, x-1, y+9, 2, 2)
            t.boite(AUBE, x, y+7, 2, 2)
    roue(t, 891, -124, 7)
    roue(t, 987, -128, 21)
    roue(t, 838, -98, 9)
    for x in range(830, 1040):
        y = math.floor(h(x*2))
        e = int(np.clip(round(2.4+1.3*bruit(x/7, 0, 51)), 1, 4))
        t.boite(9, x, y, 1, e+1)
        t.boite(11, x, y, 1, e)
        t.boite(12, x, y, 1, 1)
        if r.random() < .10:
            n = int(r.integers(2, 7))
            t.boite(10, x, y+17, 1, n)
            t.boite(12, x, y+17, 1, n//2)


def culee(t):
    """Pile du pont : elle sort du brouillard et reçoit le pivot."""
    appareil(t, 806, -100, 28, 120, 31, (2, 3, 4, 5), 6, .03)
    for y in (-100, -72, -44):
        t.boite(1, 802, y, 36, 5)
        t.boite(5, 802, y, 32, 1)
        t.boite(3, 803, y+1, 33, 2)
    t.boite(1, 804, -110, 30, 11)
    t.boite(4, 805, -107, 27, 2)
    manteau(t, 804, 831, -110, 5)


def cabine(t):
    """Cabine d'ascenseur coincée sur ses rails. Le toit porte, l'intérieur éclaire encore."""
    h = profil('cabine')
    for x in (1341, 1368):
        t.boite(1, x, -118, 4, 130)
        t.boite(4, x, -118, 1, 130)
        for y in range(-108, 12, 9):
            t.boite(2, x-1, y, 6, 2)
    t.cable(1, (1308, -152), (1334, -124), 22, 2)
    for x in range(1332, 1380):
        y = math.floor(h(x*2))
        t.boite(1, x, y, 1, -113-y)
        t.boite(3, x, y+3, 1, 6)
        t.boite(5, x, y+4, 1, 1)
    t.boite(2, 1334, -154, 44, 24)
    for i in range(4):
        x = 1336+i*10
        t.boite(0, x, -153, 9, 22)
        for a, b, c in ((0, 9, FEU_O), (0, 6, FEU_O), (0, 15, FEU)):
            t.boite(c, x+1, -152, 7, 20-a)
        t.boite(FEU_O, x+1, -152, 7, 6)
        t.boite(FEU_C, x+2, -139, 5, 5)
        t.boite(EMAIL_O, x+1, -136 if i != 2 else -139, 3, 5 if i != 2 else 8)
        t.boite(1, x+4, -152, 1, 20)
    t.boite(EMAIL_M, 1334, -130, 44, 6)
    t.boite(EMAIL, 1334, -130, 40, 2)
    t.boite(3, 1333, -124, 46, 5)
    t.boite(5, 1333, -124, 40, 1)
    for x in range(1337, 1377, 4):
        t.boite(0, x, -121, 2, 5)
    for x in (1332, 1377):
        t.boite(3, x, -156, 3, 42)
        t.boite(6, x, -156, 1, 40)
    roue(t, 1356, -125, 7)
    r = np.random.default_rng(6)
    for x in range(1332, 1380):
        y = math.floor(h(x*2))
        t.boite(9, x, y, 1, 4)
        t.boite(11, x, y, 1, 3)
        t.boite(12, x, y, 1, 2)
        if r.random() < .14:
            t.boite(11, x, y+4, 1, int(r.integers(2, 6)))
    roue(t, 1301, -156, 7)
    roue(t, 1410, -128, 6)


def seuil(t):
    """La dernière station : même arc et même clef que la première porte, mais éveillée."""
    x, y, r = 1828, -167, 43
    xx, yy = t.grille()
    c = y-42
    d = np.hypot(xx-x+.5, yy-c)
    dedans = ((d < r-9) & (yy < c)) | ((np.abs(xx-x+.5) < r-9) & (yy >= c) & (yy < y))
    k = (yy-(c-34))/76+.05*bruit(xx/5, yy/1.0, 3)
    for lim, ton in ((-9, EMAIL_M), (.20, EMAIL), (.36, FEU_O), (.56, FEU), (.80, FEU_C)):
        t.a[dedans & (k > lim)] = ton
    for q in range(-28, 29, 8):
        t.boite(EMAIL_M, x+q, c-math.sqrt(max(0, (r-9)**2-q*q)), 1, 12+abs(q)//3)
    batir.voussoirs(t, x, c, r-9, r+1, 13, (5, 4))
    for s in (-1, 1):
        a = x-r-1 if s < 0 else x+r-10
        appareil(t, a, c, 11, 42, 40+s, (2, 3, 4, 5), 6, 0)
        t.boite(1, a-2, c-1, 15, 4)
        t.boite(6, a-2, c-1, 12, 1)
        t.boite(1, a-2, y-5, 15, 5)
        t.boite(5, a-2, y-5, 12, 1)
        t.boite(EMAIL_O, a+4, c+8, 3, 18)
        t.boite(FEU, a+5, c+9, 1, 15)
    t.volume([(x-8, c-r-6), (x+8, c-r-6), (x+5, c-r+14), (x-5, c-r+14)], (6, 4, 2), (.3, .66))
    t.boite(1, x-10, c-r-8, 20, 3)
    batir.clef(t, x, c-r+3, 14, True)


def arbre(t, x, y, h, sens, graine):
    r = Random(graine)

    def branche(x, y, a, n, w, k):
        for j in range(4):
            a += r.uniform(-.34, .34)+sens*.07
            u, v = x+math.sin(a)*n/4, y-math.cos(a)*n/4
            ep = max(1, round(w*(1-j/5)))
            t.trait(1, [(x, y), (u, v)], ep)
            if ep > 2:
                t.trait(4, [(x-1, y), (u-1, v)])
            elif abs(u-x) > 2:
                t.trait(11, [(x, y-1), (u, v-1)])
            if k and j:
                branche(u, v, a+(1 if j % 2 else -1)*r.uniform(.7, 1.2), n*r.uniform(.4, .55), w*.5, k-1)
            x, y = u, v
    t.trait(1, [(x-3, y), (x+4, y)], 2)
    branche(x, y-1, sens*.2, h, 4, 2)


def borne(t, x, y, h, grand):
    t.forme(1, [(x-3, y-1), (x-1, y-4), (x-1, y-h), (x+1, y-h), (x+1, y-4), (x+3, y-1)])
    t.boite(4, x-1, y-h, 1, h-4)
    t.boite(1, x-2, y-h+2, 5, 2)
    t.boite(11, x-2, y-h+2, 5, 1)
    if grand:
        t.boite(1, x, y-h-10, 1, 10)
        t.boite(EMAIL, x, y-h-11, 1, 1)


BORNES = [(151, -212, 44, 0), (444, -166, 48, 1), (704, -166, 35, 0), (1378, -216, 34, 0), (1542, -216, 54, 1),
          (2266, -334, 42, 0), (2424, -302, 46, 1), (3135, -346, 36, 0), (3526, -334, 48, 1)]
CADRE = (-30, -300, 1900, 90)


def jeu():
    t = Toile(*CADRE)
    ps = [b for b in lieu.plateformes() if b['style'] in ('roc', 'gris') and b['l'] != 1608]
    blocs, haut = [], []
    for b in ps:
        l, r = p2(b['l']) if b['l'] > -20 else -30, p2(b['r']) if b['r'] < 3780 else 1900
        joint = lambda q: any(q in (c['l'], c['r']) for c in ps if c is not b)
        blocs.append((l, r, p2(b['t']), l > -30 and not joint(b['l']), r < 1900 and not joint(b['r'])))
        haut.append((l, r, p2(b['t'])))
    m = contour(t, blocs, 311)
    roche(t, m, 7)
    # Brouillard au fond des gouffres, compté depuis le bord de chaque masse.
    x, y = t.grille()
    prof = np.full(t.a.shape, -999.)
    dessus = np.full(t.w, np.nan)
    for l, r, h in haut:
        if l > 660:
            dessus[l-t.l:r-t.l] = h
    # Le niveau de la brume glisse d'une marche à l'autre : pas de couture verticale.
    plein = ~np.isnan(dessus)
    fen = np.hanning(63)
    lisse = np.convolve(np.where(plein, dessus, 0), fen, 'same')/np.maximum(1e-6, np.convolve(plein, fen, 'same'))
    prof[:, plein] = (y-lisse[None])[:, plein]
    n = np.clip((prof-46+6*bruit(x/16, y/5, 8)+3*bruit(x/5, y/1.0, 9))/44, 0, 1)
    n = np.floor(n*4)/4
    t.a = np.where(m, np.rint(t.a+(9-t.a)*n), t.a).astype(np.int16)
    for i, (l, r, h) in enumerate(haut):
        manteau(t, l, r, h, 90+i)
    # Les marches sont recousues par un talus.
    for a, b in zip(haut, haut[1:]):
        if a[1] == b[0]:
            if a[2] < b[2]:
                talus(t, b[0], b[2], 1, min(5, b[2]-a[2]), 17, a[1])
            else:
                talus(t, a[1]-1, a[2], -1, min(5, a[2]-b[2]), 17, a[1])
    s = Toile(*CADRE)
    culee(s)
    pont(s)
    cabine(s)
    x, y = s.grille()
    f = np.floor(np.clip((y+66+6*bruit(x/16, y/5, 3)+3*bruit(x/5, y/1.0, 4))/62, 0, 1)*4)/4
    froid = (s.a >= 0) & (s.a <= 12)
    s.a = np.where(froid, np.rint(s.a+(9-s.a)*f), s.a).astype(np.int16)
    t.coller(s)
    seuil(t)
    for i, (x, y, h, d) in enumerate([(22, -106, 50, -1), (170, -71, 30, 1), (706, -108, 48, 1), (1444, -151, 30, -1)]):
        arbre(t, x, y, h, d, 5+i)
    for x, y, h, g in BORNES:
        borne(t, p2(x), p2(y), h//2, g)
    sauver('jeu', t, miroir='#3f5069', ombre='#566a85', bornes=[[p2(x), p2(y)-h//2, g] for x, y, h, g in BORNES])


def piles(t):
    """Trois restes d'une même chaussée. Le socle s'élargit, plonge, et se devine sous l'eau."""
    for i, (l, r, y) in enumerate(lieu.PILES):
        l, r, y = p2(l), p2(r), p2(y)
        w = r-l
        rng = np.random.default_rng(70+i)
        # Fût en retrait, puis libage qui s'élargit vers l'eau.
        s = Toile(l-14, y-1, r+14, EAU+26)
        appareil(s, l+4, y+7, w-8, EAU-y+16, 50+i, (2, 3, 4, 5), 5, .05)
        appareil(s, l+1, EAU-7, w-2, 24, 60+i, (2, 3, 4, 5), 6, .02)
        # Assise arrachée d'un côté : aucune pile n'a le même profil.
        cote = -1 if i % 2 else 1
        for q in range(5+2*i):
            a = l+4 if cote < 0 else r-5
            n = max(1, 5-q)
            s.boite(VIDE, a if cote < 0 else a-n+1, y+12+q, n, 1)
        # Couronnement débordant.
        s.boite(1, l, y, w, 9)
        for u in range(l, r, 13):
            e = min(12, r-u)
            ton = int(rng.choice((4, 4, 5)))
            s.boite(ton, u, y+3, e, 4)
            s.boite(ton+1, u, y+3, e-1, 1)
            s.boite(ton-1, u+int(rng.integers(1, 7)), y+5, int(rng.integers(2, 5)), 1)
        s.boite(2, l+1, y+7, w-2, 1)
        # Plaque du relais, un trait par pile.
        c = (l+r)//2
        s.boite(1, c-6, y+9, 13, 9)
        s.boite(4, c-6, y+9, 13, 1)
        for q in range(i+1):
            s.boite(AUBE_O, c-i+q*2, y+12, 1, 3)
        # Givre sur les saillies, coulures.
        for _ in range(w//5):
            a, b = int(rng.integers(l+4, r-7)), int(rng.integers(y+10, EAU-3))
            if s.a[b-s.t, a-s.l] != VIDE:
                s.boite(10, a, b, int(rng.integers(2, 6)), 1)
        # Sous la surface : la même maçonnerie, noyée, dont les rangs se décalent et s'effacent.
        for j in range(EAU, EAU+26):
            q = j-EAU
            ligne = s.a[j-s.t].copy()
            pl = ligne != VIDE
            ligne[pl] = np.rint(ligne[pl]+(5-ligne[pl])*min(1, .45+q*.04))
            if q > 7 and (q % 3 == 0 or q > 16 and q % 2):
                ligne[:] = VIDE
            s.a[j-s.t] = np.roll(ligne, int(rng.integers(-1, 2))) if q else ligne
        # Glace prise contre la pierre et ligne d'eau.
        for a in range(l-6, r+6):
            z = 2.2*bruit(a/5, 0, 90+i)+1.4*bruit(a/2, 0, 91+i)
            bord = a < l+3 or a > r-4
            if z > (-.6 if bord else .9):
                s.boite(9, a, EAU-1, 1, 3)
                s.boite(11, a, EAU-1, 1, 1 if z < 1.2 else 2)
            elif l+1 <= a < r-1:
                s.boite(8, a, EAU, 1, 1)
        t.coller(s)
        for a in range(l, r):
            e = int(np.clip(round(2.3+1.2*bruit(a/6, 0, 40+i)), 1, 4))
            t.boite(9, a, y, 1, e+1)
            t.boite(11, a, y, 1, e)
            t.boite(12, a, y, 1, max(1, e-1))
        for _ in range(4):
            a = int(rng.integers(l+1, r-1))
            t.boite(11, a, y+9, 1, int(rng.integers(2, 6)))


def avant():
    t = Toile(*CADRE)
    piles(t)
    REPERES['piles'] = [[(p2(l)+p2(r))//2, p2(y)+12, i] for i, (l, r, y) in enumerate(lieu.PILES)]
    sauver('avant', t)


def rail(x):
    k = np.exp(-((XS-x)/150.)**2/2)
    return float((SOLS*k).sum()/k.sum())-38


XS = np.arange(-20, 3760, 10)
SOLS = np.array([next((b['t'] for b in lieu.blocs() if b['l'] >= -20 and b['r'] <= 3800 and b['l'] <= q < b['r']), np.nan)
                 for q in XS], float)
_ok = ~np.isnan(SOLS)
SOLS = np.interp(XS, XS[_ok], SOLS[_ok])


def lisiere():
    """Le cadre sombre. Un liseré d'un ton suffit à dire de quoi il est fait."""
    t = Toile(-40, -320, 2240, 30)
    for i, (cam, dx, w) in enumerate([(300, -150, 70), (560, 116, 44), (1330, -88, 60), (1800, 40, 62), (2280, 96, 54), (2900, -44, 66), (3420, -130, 60)]):
        r = Random(500+i)
        bas = round(rail(cam)/2)+79
        x = round(cam/2*1.19+dx)
        for q in range(-w, w):
            hh = (1-(q/w)**2)*12+4*bruit(q/7, 0, 40+i)+2*bruit(q/2, 0, 41+i)
            if hh > 0:
                hh -= (q/w)**6*34
                t.boite(0, x+q, bas-hh, 1, 60)
                if r.random() < .5:
                    t.boite(2, x+q, bas-hh, 1, 1)
        for _ in range(w//3):
            u = x+r.triangular(-w*.7, w*.7, 0)
            h, q = r.randint(7, 19), r.uniform(-7, 9)
            t.trait(0, [(u, bas), (u+q*.35, bas-h*.6), (u+q, bas-h)], 1 if h < 12 else 2)
        for q in (-.35, .2):
            u, h = x+q*w, r.randint(20, 28)
            t.trait(0, [(u, bas), (u+2, bas-h*.7), (u+6, bas-h), (u+9, bas-h+1)], 1)
            t.boite(0, u+8, bas-h+1, 4, 5)
            t.boite(EMAIL, u+9, bas-h+4, 2, 2)
    for i, (cam, dx, w, h) in enumerate([(300, -165, 105, 25), (2040, 130, 84, 18), (3420, 130, 60, 13)]):
        haut = round(rail(cam)/2)-101
        x = round(cam/2*1.19+dx)
        r = Random(i)
        for a in range(-w, w):
            e = h*(1-abs(a/w)**1.7)+5*bruit(a/8, 0, 70+i)+3*bruit(a/2.5, 0, 71+i)
            if e > 0:
                t.boite(0, x+a, haut-40, 1, 40+e)
                if r.random() < .45:
                    t.boite(2, x+a, haut+e-1, 1, 1)
                if r.random() < .07:
                    t.boite(0, x+a, haut+e, 1, r.randint(4, 15))
    for cam in (930, 2660):
        haut, x = round(rail(cam)/2)-101, round(cam/2*1.19)
        for d, s, e in ((-2, 21, 2), (4, 24, 1)):
            t.cable(0, (x-230, haut-50+d), (x+230, haut-56+d), s+42, e)
        for q in (-96, -28, 44, 104):
            k = (q+230)/460
            y = round(haut-52-6*k+4*63*k*(1-k))
            t.boite(0, x+q, y, 1, 5)
            t.boite(0, x+q-2, y+5, 5, 7)
            t.boite(EMAIL_M, x+q-1, y+7, 3, 3)
            t.boite(FEU_O, x+q, y+8, 1, 1)
    sauver('lisiere', t)


def montagnes(nom):
    if nom == 'loin':
        crete('loin', -170, 400, [(-170, -38), (-115, -62), (-75, -40), (-30, -72), (10, -36), (55, -84), (95, -48), (150, -34),
              (195, -80), (235, -42), (280, -92), (325, -46), (400, -66)], (9, 10, 11), 71, 10)
    else:
        crete('chaine', -130, 680, [(-130, -30), (-75, -56), (-30, -18), (30, -44), (75, -16), (130, -54), (190, -20), (235, -66),
              (295, -24), (350, -52), (400, -20), (460, -78), (520, -30), (575, -60), (680, -22)], (8, 9, 11), 26, 12)


def peindre(nom):
    """Un plan par processus : ils ne partagent rien, les graines sont fixes."""
    dict(ciel=ciel, vestiges=vestiges, coteau=coteau, jeu=jeu, avant=avant, lisiere=lisiere).get(nom, lambda: montagnes(nom))()
    return META[nom], REPERES


def construire():
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as equipe:
        for nom, (meta, reperes) in zip(PLANS, equipe.map(peindre, PLANS)):
            META[nom] = meta
            REPERES.update(reperes)
    trajet = [round(rail(x), 2) for x in range(-20, 3761, 10)]
    (DOSSIER/'plans.json').write_text(json.dumps(dict(plans=META, rail=trajet, reperes=REPERES, repos=heroine_petite.respiration(),
                                                      couleurs=heroine_petite.COULEURS), separators=(',', ':')))


if __name__ == '__main__':
    construire()
    print({k: (v['w'], v['h']) for k, v in META.items()}, REPERES)
