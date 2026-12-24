"""Étude du fond du menu : profondeur et immensité, d'après les références de Raph. Hors du jeu.

Ce que les références ont en commun, et que cette étude applique :
  1. le vide est la zone la plus claire ; chaque plan s'assombrit en s'approchant ;
  2. un repère minuscule (la voyageuse) devant des masses que le cadre ne contient pas ;
  3. les détails tiennent sur les contours, l'intérieur des masses reste calme ;
  4. la même tour revient à plusieurs tailles, la composition penche, le sol manque.

    python vallee/immensite.py dossier        (depuis work/)
"""
import copy
import functools
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import titre
import voyageuse
from trame import Toile, VIDE, bruit

L, H, E = 320, 180, 6
# Autour du cadre d'origine, ce que montre le plus grand écran (480 × 270) : gauche, haut, droite, bas.
MARGE = (80, 54, 80, 38)
# air : couleur du vide de haut en bas. proche : couleur du premier plan. astre : lumière.
AMBIANCES = {
    'nuit-claire': dict(air=[(0, '#4f7694'), (.32, '#86acc0'), (.62, '#b9d3db'), (1, '#8fb2c4')], proche='#070d1a', astre='#e9f5f4', halo='#d3e8ea', bord='#cfeaf0', brume='#c3dae0'),
    'aube': dict(air=[(0, '#6d7f9b'), (.30, '#a9a9b5'), (.60, '#ecc9a8'), (1, '#b9a6ab')], proche='#0d1020', astre='#fff3d8', halo='#ffd39b', bord='#ffb877', brume='#e6cdbb'),
}


def rvb(c):
    return np.array([int(c[i:i+2], 16) for i in (1, 3, 5)], float)


class Scene:
    def __init__(self, nom, marge=(0, 0, 0, 0)):
        self.a = AMBIANCES[nom]
        self.g, self.h = marge[:2]
        self.l, self.b = L+marge[0]+marge[2], H+marge[1]+marge[3]       # largeur et hauteur peintes
        ys = ((np.arange(self.b*E)+.5)/E-self.h)/H
        pts = self.a['air']
        self.air = np.stack([np.interp(ys, [p for p, _ in pts], [rvb(c)[i] for _, c in pts]) for i in range(3)], 1)[:, None]
        self.air += np.minimum(ys, 0)[:, None, None]*(rvb(pts[1][1])-rvb(pts[0][1]))/pts[1][0]*.7     # au-dessus, le ciel se ferme encore
        self.im = np.repeat(self.air, self.l*E, 1).copy()
        self.y, self.x = (np.mgrid[0:self.b*E, 0:self.l*E]+.5)/E-np.array([self.h, self.g])[:, None, None]
        self.feux = []

    def lumiere(self, x, y, r, force, couleur):
        d = np.hypot(self.x-x, self.y-y)/r
        k = (force*np.exp(-d*d*2.2))[..., None]
        self.im += (rvb(couleur)-self.im)*k

    def poser(self, t, k, delta=15, fondu=None, astre=None):
        """Un plan : k = part d'air entre lui et nous. L'air mange sa couleur et ses détails.
        fondu : hauteurs entre lesquelles son pied se dissout, pour ne jamais se poser sur le plan de devant."""
        vu = np.s_[-self.h-t.t:self.b-self.h-t.t, -self.g-t.l:self.l-self.g-t.l]
        a = np.kron(t.a[vu], np.ones((E, E), int))
        c = rvb(self.a['proche'])*(1-k)+self.air*k+((a-3)*delta*(1-k*.72))[..., None]
        m = a != VIDE
        if astre:                                                       # liseré : les bords tournés vers le soleil
            M = t.a != VIDE
            g, ha = np.roll(M, 1, 1), np.roll(M, 1, 0)
            yy, xx = np.mgrid[t.t:t.t+M.shape[0], t.l:t.l+M.shape[1]]
            gros = np.roll(M, 1, 1) & np.roll(M, 2, 1) | np.roll(M, -1, 1) & np.roll(M, -2, 1)       # les fils restent sombres
            bord = M & gros & (np.where(xx < astre[0], ~np.roll(M, -1, 1), ~g) | (~ha & (yy > astre[1])))
            f = bord*np.exp(-np.hypot(xx-astre[0], yy-astre[1])/95)*1.05
            f = np.kron(f[vu], np.ones((E, E)))
            c = c+(rvb(self.a['bord'])-c)*np.clip(f, 0, .75)[..., None]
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
    return Toile(-90, -70, L+90, H+50)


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
    t.forme(3, [(66, -70), (113, -70), (113, 30), (117, 34), (117, 84), (123, 90), (125, 180), (42, 180), (44, 118), (49, 102), (60, 92), (66, 76)])
    for a, b, w, h, c in ((70, -70, 13, 88, 4), (87, -50, 20, 28, 2), (88, 4, 18, 25, 4), (76, 40, 24, 30, 2), (104, 36, 10, 40, 4), (62, 96, 20, 30, 4), (92, 84, 22, 34, 2), (52, 122, 26, 26, 2), (84, 126, 30, 30, 4)):
        t.boite(c, a, b, w, h)
    # Arrachement sous l'épaulement : le dessous est rongé.
    for x in range(42, 67):
        n = int(3+3*abs(bruit(x/4, 0, 3))+2*abs(bruit(x/1.7, 0, 5)))
        t.boite(1, x, 118 if x < 50 else 120, 1, n)
    for pts in (((69, -70), (69, 60), (62, 67), (62, 94)), ((86, -70), (86, 70), (90, 74), (90, 124)), ((108, -70), (108, 24), (103, 29), (103, 82)), ((98, 88), (98, 140))):
        t.trait(1, pts)
        t.trait(4, [(x+1, y) for x, y in pts])
    for pts in (((61, -70), (61, 52), (66, 56)), ((117, -70), (117, 22), (113, 26)), ((121, 34), (121, 76), (117, 80)), ((57, 12), (57, 40), (61, 40))):
        t.trait(3, pts)
    for y in (-46, -31, -17, -2, 12, 26, 41):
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
    u, v = (x-267)*c+(y-180)*s, -(x-267)*s+(y-180)*c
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
    for v0, l, p in ((-154, 9, 2), (-132, 6, -1), (-110, 13, 3), (-77, 7, 0)):
        x0, y0 = 267-v0*s, 180+v0*c
        t.trait(3, [(x0+4, y0+2), (x0-l*c, y0-l*s+p)])
        if l > 8:
            t.boite(3, x0-l*c, y0-l*s+p, 1, l)


CABLES = (((40, 20), (101, -6), 13), ((28, 30), (74, 6), 15), ((70, 4), (150, -8), 9), ((252, -8), (326, 26), 8))


def cadre(t, cables=True):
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
        if x < 133:
            t.boite(3, x, int(142+(x < 22)*-5*(1-x/22)+1.6*bruit(x/9, 0, 9)*(x < 50)), 1, 60)
        if 133 <= x < 143:
            t.boite(3, x, 143+int(r.integers(0, 2)), 1, int(max(1, (143-x)*.4)))
        q = max(0, (x-196)/124)
        t.boite(3, x, int(181-34*q**1.8-6*abs(bruit(x/8, 0, 13))*min(1, q*4)), 1, 60)
    # Sous la corniche : le vide a mangé la roche.
    for x in range(58, 143):
        d = 146+int((143-x)*.52+5*bruit(x/6, 0, 15)+3*bruit(x/2.3, 0, 16))
        t.boite(VIDE, x, max(146, d), 1, 80)
        if r.random() < .16:
            t.boite(3, x, max(147, d), 1, int(r.integers(2, 11)))
    autour(t)
    for x, h, p in ((14, 13, 3), (23, 8, -2), (292, 17, -5), (306, 25, 4), (276, 8, 3)):
        y = 139 if x < 60 else 170
        t.trait(3, [(x, y+4), (x+p, y-h)])
    if cables:
        for c in CABLES:
            t.cable(3, *c)
    t.boite(3, 80, 141, 53, 1)
    for x in (84, 92, 100):
        t.boite(3, x, 137, 1, 5)
    t.boite(3, 84, 137, 11, 1)


def autour(t):
    """Le premier plan au-delà du cadre d'origine : il continue ce qui en sortait, sans rien y changer."""
    r = np.random.default_rng(32)
    a = t.a[-t.t:H-t.t, -t.l:L-t.l].copy()
    for x in range(t.l, L+90):
        if x < 0:                                                       # la voûte descend, la corniche remonte : on est au fond d'un abri
            n = 58-x*.42+5*abs(bruit(x/9, 0, 7))+3*abs(bruit(x/3, 0, 8))
            t.boite(3, x, t.t, 1, int(n)-t.t)
            if r.random() < .13:
                t.boite(3, x, int(n), 1, int(r.integers(3, 14)))
            t.boite(3, x, int(137+x*.12+1.6*bruit(x/9, 0, 9)), 1, 100)
        elif (plein := np.nonzero(t.a[-10-t.t:-t.t, x-t.l] != VIDE)[0]).size and x < 118:
            t.boite(3, x, t.t, 1, -10-t.t+plein[0])
        if 108 <= x <= 170:                                             # elle remonte et sort de l'image, en biais
            n = int((108-x)*1.15-4*abs(bruit(x/8, 0, 7))-3*abs(bruit(x/2.5, 0, 8)))
            t.boite(VIDE, x, t.t, 1, -t.t)
            t.boite(3, x, t.t, 1, n-t.t)
            if r.random() < .16:
                t.boite(3, x, n, 1, int(r.integers(2, 9)))
        # Sous la corniche, le vide continue de manger la roche ; à droite, le sol part de plus bas encore.
        if x < 143:
            d = 146+int((143-x)*.52+5*bruit(x/6, 0, 15)+3*bruit(x/2.3, 0, 16))
            t.boite(VIDE, x, max(H, d), 1, 100)
        elif x < 200:
            t.boite(VIDE, x, H, 1, 100)
            t.boite(3, x, int(181+(200-x)*.62-6*abs(bruit(x/8, 0, 13))), 1, 100)
        elif x < L:
            t.boite(3, x, H-2 if t.a[H-1-t.t, x-t.l] != VIDE else H, 1, 100)
        else:
            t.boite(3, x, int(147-(x-L)*.34-6*abs(bruit(x/8, 0, 13))), 1, 160)
    t.a[-t.t:H-t.t, -t.l:L-t.l] = a


def ecoute(t, x, y, R, angle, casse=0):
    """Une station d'écoute : une parabole tournée vers le ciel. """
    k = math.radians(angle)
    ax, ay = math.cos(k), -math.sin(k)                                  # où elle regarde
    gx, gy = t.grille()
    u, v = (gx+.5-x)*ax+(gy+.5-y)*ay, -(gx+.5-x)*ay+(gy+.5-y)*ax
    P = R*.42                                                           # profondeur du plat
    P2 = lambda a, b: (x+a*ax-b*ay, y+a*ay+b*ax)
    for d in (-.5, .5):                                                 # pied en treillis
        t.trait(3, [(x, y), (x+d*R*.9, y+R*2.6)], 2 if R > 15 else 1)
    if R > 9:
        for q in np.arange(.35, 1.6, .33):
            w = R*.35*q
            t.trait(3, [(x-w, y+R*q), (x+w, y+R*q)]); t.trait(3, [(x-w, y+R*q), (x+w*1.3, y+R*(q+.33))])
    t.boite(3, x-R*.16, y-R*.05, max(2, R*.32), max(2, R*.3))
    bol = (u >= (v/R)**2*P) & (u <= P)
    bouche = ((u-P)/(R*.27))**2+(v/R)**2 <= 1
    ang = np.degrees(np.arctan2(v/R, (u-P)/(R*.27)))
    ray = np.sqrt(((u-P)/(R*.27))**2+(v/R)**2)
    trou = np.zeros_like(bol)
    if casse:                                                           # panneaux tombés : il reste les nervures
        trou = (v > R*(.40+.10*bruit(u/3, v/3, casse))) & (np.floor(ang/11) % 2 == 0) & (ray < .93)
    t.a[bol] = 3
    t.a[bouche & ~trou] = 5
    t.a[bouche & ~trou & (v < R*.25*bruit(u/9, v/9, 4)-R*.15)] = 4
    if casse:
        t.a[bouche & trou] = VIDE
    if R > 15:
        t.a[bouche & ~trou & ((np.abs(ray-.62) < .035) | (np.abs((ang+360) % 30-15) < 1.4) & (ray > .3))] = 4
    f = P+R*.72                                                         # le cornet, au foyer
    for b in (-.8, .1, .85):
        t.trait(2, [P2(P+(R*.05 if b == .1 else 0), b*R), P2(f, 0)])
    c, d = P2(f, 0)
    t.boite(2, c-R*.06, d-R*.06, max(1, R*.14), max(1, R*.14))


# Où se tient chaque soleil : la lumière des bords et les rayons en partent.
SOLEILS = dict(voile=(212, 84), couronne=(206, 66), aureole=(208, 68), fracture=(208, 72), couchant=(208, 92), double=(208, 66))


def soleil(s, sorte, anime=False):
    """La lumière vient en couches : un cœur presque blanc, une chair dorée, une grande nappe, puis des rayons.
    Le ciel se referme un peu loin d'elle : c'est cet écart qui la fait briller.
    `anime` : sans les nuages ni les rayons, que le jeu fait bouger."""
    A, D = rvb(s.a['astre']), rvb(s.a['halo'])
    B = np.array([255., 253, 246])
    cx, cy = SOLEILS[sorte]
    gx, gy = np.floor(s.x), np.floor(s.y)
    q = np.hypot(gx-cx, gy-cy)
    n = np.degrees(np.arctan2(gy-cy, gx-cx)) % 360
    fin = np.hypot(s.x-cx, s.y-cy)
    pierre = s.air*.50+rvb('#40304f')*.50

    def teindre(m, k=1., c=A):
        k = np.broadcast_to(k, m.shape)[m][:, None]
        s.im[m] += (np.broadcast_to(c, s.im.shape)[m]-s.im[m])*k
    loin = np.clip((np.hypot((s.x-cx)*.8, s.y-cy)-70)/150, 0, 1)
    s.im *= (1-.26*loin)[..., None]
    s.lumiere(cx, cy+6, 165, .8, s.a['halo'])
    s.lumiere(cx, cy, 88, .55, s.a['astre'])
    if sorte == 'voile':
        bande = bruit(gx/42, gy/2.0, 21) > .16+.5*np.clip((cy+12-gy)/70, 0, 1)
        teindre((q < 42) & ~bande, .92, B)
        teindre((q < 42) & bande, .55)
        return
    if sorte == 'couronne':
        arcs, R0, R1, coeur = [(146, 212), (219, 296), (309, 398)], 46, 51, 15
    elif sorte == 'aureole':                                             # le soleil remplit presque l'anneau, l'anneau se resserre
        arcs, R0, R1, coeur = [(146, 229), (233, 301), (307, 398)], 41, 46, 33
    elif sorte == 'fracture':                                            # soleil plein derrière l'anneau : la lumière sort par les cassures
        arcs, R0, R1, coeur = [(100, 171), (176, 243), (247, 262), (270, 338), (342, 440)], 34, 41, 34
    elif sorte == 'couchant':                                            # même anneau, bas, à demi noyé
        arcs, R0, R1, coeur = [(140, 214), (219, 288), (296, 402)], 50, 56, 42
    else:                                                                # deux anneaux qui ne tournent plus ensemble
        arcs, R0, R1, coeur = [(120, 252), (258, 330), (338, 410)], 32, 35.5, 23
    arc = np.zeros(q.shape, bool)
    for a, b in arcs:
        arc |= ((n-a) % 360) < (b-a)
    # Rayons : ils passent par les cassures, larges et doux.
    vu = np.zeros(720)
    for i in range(720):
        vu[i] = not any(((i/2-a) % 360) < b-a for a, b in arcs)
    g = np.exp(-(np.arange(-30, 31)/(2*3.2))**2)
    vu = np.convolve(np.r_[vu[-30:], vu, vu[:30]], g/g.sum(), 'valid')
    lame = np.interp((np.degrees(np.arctan2(s.y-cy, s.x-cx)) % 360)*2, np.arange(721), np.r_[vu, vu[0]])
    k = lame*np.clip((fin-R0+3)/8, 0, 1)*np.exp(-np.maximum(0, fin-R1)/62)*.62
    if anime != 'rayons' and anime:
        k = k*0
    s.im += (A-s.im)*k[..., None]
    if anime == 'rayons':
        return
    # Le soleil : cœur blanc, bord doré, quelques nuages fins en bas.
    m = q < coeur
    nuage = (bruit(gx/34, gy/1.9, 21) > .25) & (gy > cy) & (not anime)
    teindre(m, .97, B); teindre(m & (q > coeur-1.5), .5, A); teindre(m & nuage & (coeur > 12), .55, D)
    s.lumiere(cx, cy, coeur+16, .5, '#fffaf0')
    if sorte == 'couronne':
        s.lumiere(cx, cy, 40, .8, '#fffaf0')
        teindre(m, 1., np.array([255., 255, 255]))
    # L'anneau, en contre-jour : sombre dehors, brûlé de lumière dedans.
    bord = R1+1.2*(np.floor(n/2.5) % 7 < 3)
    m = (q >= R0) & (q < bord) & arc
    s.im[m] = pierre[m] if pierre.shape == s.im.shape else np.broadcast_to(pierre, s.im.shape)[m]
    teindre(m & (np.floor(n) % 23 < 1), .35, rvb(s.a['proche']))
    teindre(m & (q < R0+1.2), 1., B)
    teindre(m & (q >= R0+1.2) & (q < R0+2.4), .55, A)
    for a, b in arcs:                                                    # la tranche des cassures prend le jour
        for e in (a, b):
            teindre(m & (np.abs((n-e+180) % 360-180) < 1.6), .8, A)
    if sorte == 'double':
        m2 = (q >= 45) & (q < 48+(np.floor(n/3) % 9 < 4)) & ~((n > 196) & (n < 214) | (n > 312) & (n < 322))
        teindre(m2, .75, pierre); teindre(m2 & (q < 46.1), .9, B)
    r = np.random.default_rng(8)
    for a, b in zip(arcs, arcs[1:]):                                     # éclats restés dans la cassure
        for _ in range(2 if b[0]-a[1] < 12 else 4):
            w, z, l = math.radians(r.uniform(a[1], b[0])), r.uniform(R1+1, R1+8), r.uniform(1, 2.6)
            teindre(np.abs(gx-cx-z*math.cos(w))+np.abs(gy-cy-z*math.sin(w))*1.5 < l, .8, pierre)


# Les brumes : (haut, bas, force, graine). Le jeu les refait et les pousse au vent.
BRUMES = dict(antennes=(114, 160, .5, 3), souffle=(98, 156, .5, 7), tours=(94, 160, .55, 11), colosse=(84, 142, .9, 15), sol=(122, 180, .62, 21), epave=(136, 196, .5, 25))


def antennes(s, astre):
    """Presque rien : les stations d'écoute, à peine un souffle plus sombres que l'air."""
    t = plan(); ecoute(t, 246, 108, 7, 118); ecoute(t, 187, 107, 9, 62)
    s.poser(t, .76, 14, (108, 126))
    t = plan(); ecoute(t, 222, 103, 19, 122, 3)
    s.poser(t, .62, 15, (106, 130), astre)


def souffle(s, astre):
    """Une cité, au loin."""
    t = plan()
    for a in ((134, 4, 70, 170, 41, .0, 1), (143, 2, 92, 170, 42, .03, 1), (262, 4, 66, 170, 43, -.02, 1), (271, 3, 84, 170, 44, 0, 1), (253, 2, 104, 170, 45, .16, 1)):
        tour(t, *a)
    s.poser(t, .80, fondu=(100, 140))


def tours(s, astre):
    """La même tour, deux fois plus grande."""
    t = plan()
    tour(t, 24, 10, 44, 180, 51); tour(t, 282, 9, 34, 180, 52, -.02); tour(t, 296, 5, 70, 180, 53, -.24)
    s.poser(t, .66, fondu=(96, 138), astre=astre)


def grande(s, astre):
    """Celle que le cadre ne contient pas. La lumière déborde sur les masses."""
    t = plan(); colosse(t)
    s.poser(t, .52, 12, (92, 131), astre)
    s.lumiere(*astre, 120, .20, s.a['halo'])


@functools.lru_cache(2)
def lointain(nom, sorte):
    """Tout ce qui est derrière le titre."""
    s = Scene(nom)
    soleil(s, sorte)
    for etage, brume in ((antennes, 'antennes'), (souffle, 'souffle'), (tours, 'tours'), (grande, 'colosse')):
        etage(s, SOLEILS[sorte])
        s.brume(*BRUMES[brume])
    s.feux.append((78, 64, 2.2, .8))
    s.brume(*BRUMES['sol'])
    return s


def composer(nom, sorte='aureole', pose='H', avec_titre=True, fond=None, devant=None, lanterne=72):
    """`fond` et `devant` : ce qu'un sous-menu peint dans le lointain, puis sur le premier plan."""
    s = copy.deepcopy(lointain(nom, sorte))
    astre = SOLEILS[sorte]
    if fond:
        fond(s)
    if avec_titre:                                                        # il flotte dans l'air, derrière l'immeuble penché
        titre.poser(s)
    t = plan(); epave(t)
    s.poser(t, .17, 12, astre=astre)
    s.brume(*BRUMES['epave'])
    t = plan(); cadre(t)
    s.poser(t, .0, 0, astre=astre)
    # Neige : fine et pâle au loin, plus grosse devant.
    r = np.random.default_rng(3)
    im = s.im
    for i in range(150):
        x, y, f = int(r.integers(0, L)), int(r.integers(0, H)), [.35, .6, .9][i % 3]
        im[y*E:y*E+E, x*E:x*E+E] += (255-im[y*E:y*E+E, x*E:x*E+E])*f
    s.feux.append((lanterne, 127, 8, 1))
    im[128*E:143*E, lanterne*E:(lanterne+1)*E] = rvb('#0b1322')
    if devant:
        devant(s)
    out = s.image()
    voyageuse.poser(out, pose, 126, 141, E)
    return out


if __name__ == '__main__':
    d = Path(sys.argv[1]); d.mkdir(exist_ok=True, parents=True)
    composer('aube').save(d/'menu.png')
    composer('aube', avec_titre=False).save(d/'fond.png')
