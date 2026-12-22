"""Étude du fond du menu : profondeur et immensité, d'après les références de Raph. Hors du jeu.

Ce que les références ont en commun, et que cette étude applique :
  1. le vide est la zone la plus claire ; chaque plan s'assombrit en s'approchant ;
  2. un repère minuscule (la voyageuse) devant des masses que le cadre ne contient pas ;
  3. les détails tiennent sur les contours, l'intérieur des masses reste calme ;
  4. la même tour revient à plusieurs tailles, la composition penche, le sol manque.

    python vallee/immensite.py dossier        (depuis work/)
"""
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import heroine_petite
from trame import Toile, VIDE, bruit

L, H, E = 320, 180, 4
SOLEILS = ('disque', 'eclipse', 'couronne', 'voile', 'signal')
# air : couleur du vide de haut en bas. proche : couleur du premier plan. astre : lumière.
AMBIANCES = {
    'nuit-claire': dict(air=[(0, '#4f7694'), (.32, '#86acc0'), (.62, '#b9d3db'), (1, '#8fb2c4')], proche='#070d1a', astre='#e9f5f4', halo='#d3e8ea', brume='#c3dae0'),
    'aube': dict(air=[(0, '#6d7f9b'), (.30, '#a9a9b5'), (.60, '#ecc9a8'), (1, '#b9a6ab')], proche='#0d1020', astre='#fff3d8', halo='#ffdcae', brume='#e6cdbb'),
}


def rvb(c):
    return np.array([int(c[i:i+2], 16) for i in (1, 3, 5)], float)


class Scene:
    def __init__(self, nom):
        self.a = AMBIANCES[nom]
        ys = (np.arange(H*E)+.5)/(H*E)
        pts = self.a['air']
        self.air = np.stack([np.interp(ys, [p for p, _ in pts], [rvb(c)[i] for _, c in pts]) for i in range(3)], 1)[:, None]
        self.im = np.repeat(self.air, L*E, 1).copy()
        self.y, self.x = (np.mgrid[0:H*E, 0:L*E]+.5)/E
        self.feux = []

    def lumiere(self, x, y, r, force, couleur):
        d = np.hypot(self.x-x, self.y-y)/r
        k = (force*np.exp(-d*d*2.2))[..., None]
        self.im += (rvb(couleur)-self.im)*k

    def poser(self, t, k, delta=15, fondu=None):
        """Un plan : k = part d'air entre lui et nous. L'air mange sa couleur et ses détails.
        fondu : hauteurs entre lesquelles son pied se dissout, pour ne jamais se poser sur le plan de devant."""
        a = np.kron(t.a[-t.t:H-t.t, -t.l:L-t.l], np.ones((E, E), int))
        c = rvb(self.a['proche'])*(1-k)+self.air*k+((a-3)*delta*(1-k*.72))[..., None]
        m = a != VIDE
        o = m*1.
        if fondu:
            q = np.clip((fondu[1]-self.y+5*bruit(self.x/19, self.y/6, 71))/(fondu[1]-fondu[0]), 0, 1)
            o = o*q*q*(3-2*q)
        self.im += (c-self.im)*o[..., None]

    def brume(self, haut, bas, force, g, creux=.6):
        """Un voile doux : il monte de `haut` à `bas`, avec de grandes volutes horizontales."""
        n = .5+.32*bruit(self.x/70, self.y/17, g)+.22*bruit(self.x/31, self.y/8, g+1)+.12*bruit(self.x/14, self.y/4, g+2)
        q = np.clip((self.y-haut)/(bas-haut)-creux*(.7-n), 0, 1)
        q = q*q*(3-2*q)*force
        self.im += (rvb(self.a['brume'])-self.im)*q[..., None]

    def rayon(self, x, l, penche, force):
        d = np.abs(self.x+self.y*penche-x)/l
        k = force*np.clip(1-d, 0, 1)*np.clip(1-self.y/150, 0, 1)
        self.im += (rvb(self.a['astre'])-self.im)*k[..., None]

    def image(self):
        for x, y, r, f in self.feux:
            d = np.hypot(self.x-x-.5, self.y-y-.5)
            self.im += (rvb('#ffb161')-self.im)*(f*.75*np.exp(-(d/r)**2*2.6))[..., None]
            m = (np.floor(self.x) == x) & (np.abs(np.floor(self.y)-y) <= (r > 9))
            self.im[m] = rvb('#fff0c4')*f+self.im[m]*(1-f)
        return Image.fromarray(np.clip(self.im+.5, 0, 255).astype(np.uint8))


def plan():
    return Toile(-70, -60, L+70, H+40)


def tour(t, x, w, haut, bas, g, penche=0., grain=1.):
    """Tour d'habitation en ruine : deux pans, et toute l'histoire sur les bords."""
    r = np.random.default_rng(g)
    y, manque = haut, 0
    while y < bas:
        h = max(1, int(r.integers(2, 6)*grain))
        k = (y-haut)/max(1, bas-haut)
        manque = max(0, w*.55*(1-k*7)) if k < .14 else 0
        c = x+(bas-y)*penche
        a, b = c-w+r.integers(0, 2)*grain, c+w-r.integers(0, 2)*grain-manque*r.uniform(.5, 1)
        if b > a:
            t.boite(3, a, y, b-a, h)
            t.boite(2, c+w*.15, y, max(0, b-c-w*.15), h)
            if r.random() < .55*min(1, w/9):                                         # dalle qui dépasse
                d = r.integers(1, 2+max(1, int(w*.28)))
                t.boite(4, a-d*(r.random() < .6), y, b-a+d, 1)
            if r.random() < .22 and w > 6:                                            # on voit le ciel au travers
                u = int(r.integers(int(a)+1, max(int(a)+2, int(c))))
                for q in range(int(r.integers(1, 4))):
                    t.boite(VIDE, u+q*3, y+1, 2, max(1, h-2))
        y += h
    for _ in range(3):
        u = x+(bas-haut)*penche-w+r.integers(0, max(1, int(w)))
        t.boite(3, u, haut-r.integers(2, 5+int(w*.7)), 1, w)


def colosse(t):
    """La tour que le cadre ne contient pas. Calme au milieu ; conduites et passerelles sur les bords."""
    r = np.random.default_rng(5)
    t.forme(3, [(66, -20), (113, -20), (113, 30), (117, 34), (117, 84), (123, 90), (125, 180), (42, 180), (44, 118), (49, 102), (60, 92), (66, 76)])
    for a, b, w, h, c in ((70, -20, 13, 38, 4), (88, 4, 18, 25, 4), (76, 40, 24, 30, 2), (104, 36, 10, 40, 4), (62, 96, 20, 30, 4), (92, 84, 22, 34, 2), (52, 122, 26, 26, 2), (84, 126, 30, 30, 4)):
        t.boite(c, a, b, w, h)
    # Arrachement sous l'épaulement : le dessous est rongé.
    for x in range(42, 67):
        n = int(3+3*abs(bruit(x/4, 0, 3))+2*abs(bruit(x/1.7, 0, 5)))
        t.boite(1, x, 118 if x < 50 else 120, 1, n)
    for pts in (((69, -20), (69, 60), (62, 67), (62, 94)), ((86, -20), (86, 70), (90, 74), (90, 124)), ((108, -20), (108, 24), (103, 29), (103, 82)), ((98, 88), (98, 140))):
        t.trait(1, pts)
        t.trait(4, [(x+1, y) for x, y in pts])
    for pts in (((61, -20), (61, 52), (66, 56)), ((117, -20), (117, 22), (113, 26)), ((121, 34), (121, 76), (117, 80)), ((57, 12), (57, 40), (61, 40))):
        t.trait(3, pts)
    for y in (-2, 12, 26, 41):
        t.boite(3, 61, y, 6, 1)
    for x, y, l in ((40, 58, 30), (100, 50, 30), (112, 104, 26), (31, 100, 26), (54, 84, 40), (72, 34, 30)):
        t.boite(1, x, y, l, 1)
        if l > 24:
            t.boite(2, x+3, y+1, l-8, 1)
    for x, y, h in ((40, 58, 9), (129, 50, 7), (137, 104, 11), (31, 100, 12), (46, 100, 5)):
        t.boite(2, x, y-h, 1, h)
    for x, y in ((74, 60), (77, 60), (80, 60), (74, 64), (80, 64), (108, 96), (111, 96)):
        t.boite(0, x, y, 1, 2)
    for _ in range(26):
        x, y = int(r.integers(64, 116)), int(r.integers(0, 150))
        if t.a[y-t.t, x-t.l] >= 2:
            t.boite(int(t.a[y-t.t, x-t.l])-1, x, y, int(r.integers(2, 6)), 1)


def epave(t):
    """À droite, tout près : un immeuble couché dont on ne voit qu'un angle."""
    r = np.random.default_rng(12)
    ang = .40
    c, s = math.cos(ang), math.sin(ang)
    y, x = np.mgrid[t.t:t.t+t.h, t.l:t.l+t.w]
    u, v = (x-262)*c+(y-180)*s, -(x-262)*s+(y-180)*c
    bord = np.repeat(r.integers(-2, 3, 90), 4)[np.clip(v.astype(int)+260, 0, 359)]
    dalle = v.astype(int) % 11 == 0
    m = (u > bord-3*dalle) & (v > -168+5*np.abs(bruit(u/6, 0*u, 4)))
    t.a[m] = 3
    t.a[m & (u < bord+2-3*dalle)] = 5
    t.a[m & dalle] = 4
    t.a[m & (v.astype(int) % 11 == 1)] = 2
    trous = (np.floor(u/9)*7+np.floor(v/11)*13) % 5 == 1
    t.a[m & trous & (u > 6) & (u % 9 > 3) & (v % 11 > 4) & (v % 11 < 9)] = 1
    # Fers à béton : chacun part vraiment d'un plancher.
    for v0, l, p in ((-154, 9, 2), (-132, 6, -1), (-110, 13, 3), (-77, 7, 0), (-55, 10, 2), (-33, 6, -2)):
        x0, y0 = 262-v0*s, 180+v0*c
        t.trait(3, [(x0+4, y0+2), (x0-l*c, y0-l*s+p)])
        if l > 8:
            t.boite(3, x0-l*c, y0-l*s+p, 1, l)


def cadre(t):
    """Le tout premier plan : noir, irrégulier, sans matière. Il fait entrer le regard."""
    r = np.random.default_rng(31)
    for x in range(-2, L+2):
        # Voûte rongée, à gauche ; elle s'amincit vers le ciel.
        k = max(0, 1-x/118)
        n = 58*k**1.7+5*abs(bruit(x/9, 0, 7))*min(1, k*5)+3*abs(bruit(x/3, 0, 8))*min(1, k*5)
        if n > 1:
            t.boite(3, x, -10, 1, 10+int(n))
            if r.random() < .13:
                t.boite(3, x, int(n), 1, int(r.integers(3, 16)))
        # Corniche où se tient la voyageuse, puis plus rien.
        if x < 124:
            t.boite(3, x, int(142+(x < 22)*-5*(1-x/22)+1.6*bruit(x/9, 0, 9)*(x < 50)), 1, 60)
        if 124 <= x < 138:
            t.boite(3, x, 143+int(r.integers(0, 2)), 1, int(max(2, (138-x)*.5)))
        q = max(0, (x-196)/124)
        t.boite(3, x, int(181-34*q**1.8-6*abs(bruit(x/8, 0, 13))*min(1, q*4)), 1, 60)
    # Sous la corniche : le vide a mangé la roche.
    for x in range(58, 134):
        d = 146+int((134-x)*.55+5*bruit(x/6, 0, 15)+3*bruit(x/2.3, 0, 16))
        t.boite(VIDE, x, max(146, d), 1, 80)
        if r.random() < .16:
            t.boite(3, x, max(147, d), 1, int(r.integers(2, 11)))
    for x, h, p in ((14, 13, 3), (23, 8, -2), (292, 17, -5), (306, 25, 4), (276, 8, 3)):
        y = 139 if x < 60 else 170
        t.trait(3, [(x, y+4), (x+p, y-h)])
    t.cable(3, (40, 20), (101, -6), 13); t.cable(3, (28, 30), (74, 6), 15); t.cable(3, (70, 4), (150, -8), 9); t.cable(3, (252, -8), (326, 26), 8)
    t.boite(3, 80, 141, 52, 1)
    for x in (84, 92, 100):
        t.boite(3, x, 137, 1, 5)
    t.boite(3, 84, 137, 11, 1)


# Vingt pixels : la même héroïne qu'en jeu (mêmes onze couleurs), debout, face au vide.
VOYAGEUSE = """
....AA..........
...A...AAA......
...AA.AAAAAA....
...AAAAAAAAAA...
..HAAAAAAAAAAA..
..HAAAHAAAAIAA..
..HHAAAAAAIIFA..
...HHAAHAAFFF...
D...HHHHEIFF....
DD.....EEEEAA...
.DDEEEEEEDDDA...
..DDEEEEFFDDD...
...DDEEEFFEDDC..
.....DDEEFFDCC..
.......GGGFJ....
.......JJCCC....
.......BBFCC....
.......BB.CC....
......BBB.CC....
......BB..BC....
......BB..BB....
......BBB.BBB...
"""


def voyageuse(im, x, y):
    t = VOYAGEUSE.split()
    d = ImageDraw.Draw(im)
    for j, ligne_ in enumerate(t):
        for i, q in enumerate(ligne_):
            if q != '.':
                d.rectangle([(x+i)*E, (y-len(t)+j)*E, (x+i+1)*E-1, (y-len(t)+1+j)*E-1], heroine_petite.COULEURS[q])


def ligne(s):
    """La Ligne : le même pylône et le même feu, de plus en plus petits. C'est elle qui mesure la distance.
    Les fils pendent, les pieds se perdent dans l'air, le tablier a des manques."""
    r = np.random.default_rng(4)
    pts = [(176, 142, 27, .32, 1), (202, 136.5, 18.5, .47, -1), (219, 134, 12.8, .58, .5), (231, 131.2, 9, .66, -.5), (239.5, 130.2, 6.4, .73, 0), (245.5, 128.9, 4.5, .78, 0), (249.5, 128.3, 3.2, .82, 0)]
    tete = lambda p: (p[0]+p[4]*p[2]*.05, p[1]-p[2]*.62)
    for i in range(len(pts)-1, -1, -1):
        x, y, h, k, p = pts[i]
        t = plan()
        u, v = tete(pts[i])
        for d in (-1, 1):
            t.trait(3, [(x+d*h*.24, y+h*2.2), (x+d*h*.13, y+h*.4), (u+d*h*.04, v+h*.1)], 2 if h > 18 else 1)
        if h > 8:
            t.trait(3, [(x-h*.15, y+h*.55), (x+h*.12, y+h*.12)]); t.trait(3, [(x+h*.13, y+h*.55), (x-h*.12, y+h*.12)])
            t.boite(3, u-h*.2, v+h*.12, h*.4+1, 1)                       # traverse : les fils partent de ses bouts
            t.boite(3, u-h*.2, v+h*.12, 1, max(1, h*.1)); t.boite(3, u+h*.2, v+h*.12, 1, max(1, h*.1))
        t.boite(3, u, v-h*.12, 1, h*.3)
        if i:
            q0 = pts[i-1]; a, b = tete(q0)
            for d in (-1, 1) if h > 8 else (0,):
                t.cable(3, (u+d*h*.2, v+h*.2), (a+d*q0[2]*.2, b+q0[2]*.2), h*.16+(d > 0)*h*.07)
            for q in np.linspace(0, 1, 120):                            # tablier : il fléchit et il lui manque des bouts
                e = max(1, round((h+(q0[2]-h)*q)*.08))
                if h > 7 and bruit(q*9+i*5, 0, 6) > .42:
                    continue
                t.boite(3, x+(q0[0]-x)*q, y+(q0[1]-y)*q+h*.34*q*(1-q)*1.6, 1, e)
        else:
            for q in range(27):                                          # la travée rompue s'affaisse vers le vide
                if q < 12 or bruit(q/2.2, 0, 8) > -.25+.0*q:
                    t.boite(3, x-q, y+(q/9)**2*.9, 1, max(1, 3-q//9))
            for d, l, c in ((-1, 30, 9), (1, 19, 6)):                    # fils coupés : ils retombent
                w = [(u+d*h*.2-c*(1-math.exp(-n/7)), v+h*.2+n) for n in range(l)]
                t.trait(3, w)
        s.poser(t, k, fondu=(y+h*.35, y+h*1.75))
        s.feux.append((round(u), round(v-h*.14), max(1.8, h*.24), 1-.5*(k-.3)))


# Hauteur de la silhouette, colonne par colonne : crâne, front, paupière, nez, lèvres, menton, cou, poitrine.
GISANTE = [3, 7, 10, 12, 14, 15, 16, 17, 18, 18, 19, 19, 20, 20, 20, 20, 20, 19, 18, 18, 18, 19, 20, 21, 22, 23, 24, 24, 23, 21, 19, 19, 20, 21, 21, 19, 20, 21,
           20, 18, 18, 19, 20, 20, 19, 17, 15, 13, 12, 11, 11, 11, 11, 11, 12, 12, 13, 14, 15, 16, 16, 17, 17, 17, 17, 16, 16, 15, 15, 14, 13, 12, 11, 10, 8, 6, 4, 2]


def dormeuse(t, x, y):
    """Son profil validé, redessiné pour cette taille : une personne couchée, au loin, presque de la couleur de l'air."""
    for i, h in enumerate(GISANTE):
        t.boite(3, x+i, y-h, 1, h+40)
        if i < 46:                                                      # chevelure et dessous de la mâchoire, dans l'ombre
            b = 20-i*.95 if i < 14 else 6.5-(i-14)*.12
            t.boite(2, x+i, y-min(h, b) if i > 5 else y-h, 1, 60)
    t.boite(1, x+17, y-15, 5, 1); t.boite(1, x+22, y-16, 1, 1)           # paupière close
    t.boite(1, x+34, y-18, 1, 1); t.boite(2, x+33, y-17, 1, 1)           # commissure des lèvres
    t.boite(2, x+28, y-20, 1, 2)                                         # aile du nez


def soleil(s, sorte):
    """Cinq lumières possibles. Toutes gardent le vide clair."""
    A = rvb(s.a['astre'])
    gx, gy = np.floor(s.x), np.floor(s.y)

    def d(x, y):
        return np.hypot(gx-x, gy-y)

    def teindre(m, k=1., c=A):
        s.im[m] += (c-s.im[m])*k
    if sorte == 'disque':
        s.lumiere(206, 74, 150, .75, s.a['halo'])
        teindre(np.abs(d(206, 58)-47) < .5)
        teindre(d(206, 58) < 26, .85)
        s.lumiere(206, 58, 60, .35, s.a['astre'])
    elif sorte == 'eclipse':
        s.lumiere(210, 70, 150, .75, s.a['halo'])
        s.lumiere(210, 58, 52, .8, s.a['astre'])
        teindre(d(210, 58) < 25, 1.)
        teindre(d(211, 59.5) < 23.6, .42, rvb(s.a['air'][0][1]))
        n = np.arctan2(gy-58, gx-210)
        teindre((d(210, 58) > 26) & (d(210, 58) < 30+9*np.abs(bruit(n*7, 0*n, 5))) & (np.floor(n*40) % 3 == 0), .35)
    elif sorte == 'couronne':
        s.lumiere(206, 70, 150, .8, s.a['halo'])
        c = s.air*.70+rvb(s.a['proche'])*.30
        n = np.degrees(np.arctan2(gy-66, gx-206)) % 360
        q = d(206, 66)
        ouvert = (n > 292) & (n < 318) | (n > 196) & (n < 205) | (n > 30) & (n < 150)
        m = (q > 52) & (q < 57) & ~ouvert
        s.im[m] += (np.broadcast_to(c, s.im.shape)[m]-s.im[m])*.55
        teindre((np.abs(q-52) < .6) & ~ouvert, .9)
        m = (q > 57) & (q < 58.5) & (np.floor(n) % 24 < 11) & ~ouvert
        s.im[m] += (np.broadcast_to(c, s.im.shape)[m]-s.im[m])*.5
        for a, b, l in ((305, 63, 7), (300, 70, 4), (313, 68, 3)):       # morceaux détachés, encore suspendus
            u, v = 206+b*math.cos(math.radians(a)), 66+b*math.sin(math.radians(a))
            m = (np.abs(gx-u)+np.abs(gy-v)*1.6 < l*.7)
            s.im[m] += (np.broadcast_to(c, s.im.shape)[m]-s.im[m])*.5
        teindre(d(206, 66) < 9.5, .95)
        s.lumiere(206, 66, 34, .6, s.a['astre'])
    elif sorte == 'voile':
        s.lumiere(212, 92, 160, .85, s.a['halo'])
        bande = bruit(gx/42, gy/2.0, 21) > .16+.5*np.clip((96-gy)/70, 0, 1)
        teindre((d(212, 84) < 42) & ~bande, .8)
        teindre((d(212, 84) < 42) & bande, .35)
        s.lumiere(212, 84, 80, .3, s.a['astre'])
    elif sorte == 'signal':
        s.lumiere(206, 80, 150, .7, s.a['halo'])
        teindre(np.abs(d(206, 54)-30) < .5, .9)
        teindre((np.abs(d(206, 54)-35) < .5) & (np.floor(np.degrees(np.arctan2(gy-54, gx-206))) % 30 < 20), .5)
        teindre((gx == 206) & (gy < 128), .8)
        teindre((np.abs(gx-206) == 1) & (gy < 118) & (gy > 20), .25)
        teindre(np.abs(gx-206)*3+np.abs(gy-54) < 15, 1.)
        teindre(np.abs(gx-206)*3+np.abs(gy-54) < 7, .9, rvb('#ffb161'))
        s.lumiere(206, 54, 44, .5, s.a['astre'])


def composer(nom, sorte='disque'):
    s = Scene(nom)
    soleil(s, sorte)
    # 1. Presque rien : son profil et une cité, à peine un souffle plus sombres que l'air.
    t = plan(); dormeuse(t, 180, 124)
    s.poser(t, .70, 15, (110, 134))
    s.brume(114, 160, .5, 3)
    t = plan()
    for a in ((134, 4, 70, 170, 41, .0, 1), (143, 2, 92, 170, 42, .03, 1), (262, 4, 66, 170, 43, -.02, 1), (271, 3, 84, 170, 44, 0, 1), (253, 2, 104, 170, 45, .16, 1)):
        tour(t, *a)
    s.poser(t, .80, fondu=(100, 140))
    s.brume(98, 156, .5, 7)
    # 2. La même tour, deux fois plus grande.
    t = plan()
    tour(t, 24, 10, 44, 180, 51); tour(t, 282, 9, 34, 180, 52, -.02); tour(t, 296, 5, 70, 180, 53, -.24)
    s.poser(t, .66, fondu=(96, 138))
    s.brume(94, 160, .55, 11)
    # 3. Celle que le cadre ne contient pas.
    t = plan(); colosse(t)
    s.poser(t, .52, 12, (92, 131))
    s.rayon(262, 16, .55, .13); s.rayon(214, 7, .55, .10); s.rayon(178, 11, .55, .08)
    s.brume(84, 142, .9, 15)
    s.feux.append((78, 64, 2.2, .8))
    ligne(s)
    s.brume(122, 180, .62, 21)
    t = plan(); epave(t)
    s.poser(t, .17, 12)
    s.brume(136, 196, .5, 25)
    t = plan(); cadre(t)
    s.poser(t, .0, 0)
    # Neige : fine et pâle au loin, plus grosse devant.
    r = np.random.default_rng(3)
    im = s.im
    for i in range(150):
        x, y, f = int(r.integers(0, L)), int(r.integers(0, H)), [.35, .6, .9][i % 3]
        im[y*E:y*E+E, x*E:x*E+E] += (255-im[y*E:y*E+E, x*E:x*E+E])*f
    s.feux.append((101, 127, 8, 1))
    im[128*E:143*E, 101*E:102*E] = rvb('#0b1322')
    out = s.image()
    voyageuse(out, 122, 143)
    return out


if __name__ == '__main__':
    d = Path(sys.argv[1]); d.mkdir(exist_ok=True, parents=True)
    essais = [('nuit-claire', q) for q in SOLEILS]+[('aube', 'voile'), ('aube', 'couronne')]
    with ProcessPoolExecutor(4) as f:
        for (nom, q), im in zip(essais, f.map(composer, *zip(*essais))):
            im.save(d/f'{nom}-{q}.png')
