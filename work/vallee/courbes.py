"""Lettrages lisses de Sillage, dessinés en courbes. Hauteur des lettres : 100. Le A garde un point à la place de sa barre.

Une lettre = (largeur, traits, gommes, point). Un trait = (points, épaisseur) ; l'épaisseur peut suivre la direction (plume).
"""
import math

import numpy as np
from PIL import Image, ImageDraw


def d(*p):
    """Ligne brisée."""
    out = []
    for (a, b), (x, y) in zip(p, p[1:]):
        n = max(2, int(math.hypot(x-a, y-b)))
        out += [(a+(x-a)*i/n, b+(y-b)*i/n) for i in range(n)]
    return out+[p[-1]]


def arc(cx, cy, rx, a0, a1, ry=None):
    n = max(8, int(abs(a1-a0)/1.5))
    return [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+(ry or rx)*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


def bez(p0, p1, p2, p3, n=60):
    return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*e for a, b, c, e in zip(p0, p1, p2, p3)) for t in np.linspace(0, 1, n)]


def plume(fin, gras, force=1.6):
    """Trait fin à l'horizontale, plein à la verticale."""
    return lambda tx, ty: fin+(gras-fin)*abs(ty)**force


def voute(w, m, pied=100, haut=None):
    h = m if haut is None else haut
    return bez((m, pied), (w*.15, pied-42), (w*.30, h), (w/2, h))+bez((w/2, h), (w*.70, h), (w*.85, pied-42), (w-m, pied))


def halo(t=9):
    """L'anneau brisé, en trait régulier."""
    m, r = t/2, (100-t)/4
    S = (62, [(d((60, m), (m+r, m))+arc(m+r, m+r, r, 270, 90)+d((m+r, 50), (62-m-r, 50))+arc(62-m-r, 100-m-r, r, -90, 90)+d((62-m-r, 100-m), (2, 100-m)), t)],
         [(d((43, -5), (43, 15)), 4), (d((19, 85), (19, 105)), 4)], None)
    I = (t, [(d((m, 0), (m, 100)), t)], [], None)

    def l(x):
        return (44, [(d((m, 0), (m, 84-m))+arc(m+16, 84-m, 16, 180, 90)+d((m+16, 100-m), (44, 100-m)), t)], [(d((x, 85), (x, 105)), 4)] if x else [], None)
    A = (80, [(voute(80, m, 104), t)], [(d((0, 47), (31, 38)), 4), (d((49, 38), (80, 47)), 4)], (40, 74, 8))
    R = 50-m
    G = (100, [(arc(50, 50, R, -38, -360)+d((100-m, 50), (60, 50)), t)], [(d((50+30*math.cos(k), 50+30*math.sin(k)), (50+60*math.cos(k), 50+60*math.sin(k))), 4) for k in (math.radians(-80), math.radians(196))], None)
    E = (54, [(d((54, m), (m+16, m))+arc(m+16, m+16, 16, 270, 180)+d((m, m+16), (m, 84-m))+arc(m+16, 84-m, 16, 180, 90)+d((m+16, 100-m), (54, 100-m)), t), (d((t+4, 50), (45, 50)), t)], [], None)
    return [S, I, l(32), l(0), A, G, E]


def fil(t=5):
    """Très fin, très grand : des signes d'antenne. Le A est un simple faîte."""
    m, r = t/2, (100-t)/4
    S = (64, [(d((62, m), (m+r, m))+arc(m+r, m+r, r, 270, 90)+d((m+r, 50), (64-m-r, 50))+arc(64-m-r, 100-m-r, r, -90, 90)+d((64-m-r, 100-m), (0, 100-m)), t)], [], None)
    I = (t, [(d((m, 0), (m, 100)), t)], [], None)
    L_ = (42, [(d((m, 0), (m, 100)), t), (d((t+6, 100-m), (42, 100-m)), t)], [], None)
    A = (80, [(d((m-1.5, 104), (39.8, 0)), t), (d((40.2, 0), (81.5-m, 104)), t)], [], (40, 73, 7.5))
    R = 50-m
    G = (100, [(arc(50, 50, R, -40, -334), t), (d((62, 54), (100-m, 54), (100-m, 72)), t)], [], None)
    E = (52, [(d((m, 0), (m, 100)), t), (d((t+6, m), (52, m)), t), (d((t+6, 50), (43, 50)), t), (d((t+6, 100-m), (52, 100-m)), t)], [], None)
    return [S, I, L_, L_, A, G, E]


def lame():
    """Pleins et déliés : la gravure de Stèle, passée au futur."""
    f, g = 4, 16
    p = plume(f, g)
    S = (60, [(arc(31, 26, 27, -28, -180, 24)+bez((4, 26), (4, 50), (56, 48), (56, 74))+arc(29, 74, 27, 0, 152, 24), plume(f, g, 1.1))], [], None)
    I = (g, [(d((g/2, 0), (g/2, 100)), g)], [], None)
    L_ = (46, [(d((g/2, 0), (g/2, 100)), g), (d((g+3, 100-f/2), (46, 100-f/2)), f)], [], None)
    A = (84, [(d((.5, 104), (38.6, -2)), f), (d((40, -3), (77.4, 104)), g)], [], (38, 74, 8))
    G = (96, [(arc(50, 50, 42, -36, -270, 48), p), (arc(50, 50, 42, 90, 48, 48), f), (d((84, 54), (84, 100)), g), (d((58, 56), (73, 56)), f)], [], None)
    E = (56, [(d((g/2, 0), (g/2, 100)), g), (d((g+3, f/2), (56, f/2)), f), (d((g+3, 50), (47, 50)), f), (d((g+3, 100-f/2), (56, 100-f/2)), f)], [], None)
    return [S, I, L_, L_, A, G, E]


def eclipse(t=18):
    """Massif. Le A est un monument plein, percé d'un soleil ; une entaille d'horizon traverse tout le mot."""
    m, r = t/2, (100-t)/4
    S = (66, [(d((64, m), (m+r, m))+arc(m+r, m+r, r, 270, 90)+d((m+r, 50), (66-m-r, 50))+arc(66-m-r, 100-m-r, r, -90, 90)+d((66-m-r, 100-m), (2, 100-m)), t)], [], None)
    I = (t, [(d((m, 0), (m, 100)), t)], [], None)
    L_ = (48, [(d((m, 0), (m, 100)), t), (d((m, 100-m), (48, 100-m)), t)], [], None)
    v = voute(88, 0, 100, 0)
    A = (88, [(v, None)], [], (44, 60, 12))
    R = 50-m
    G = (100, [(arc(50, 50, R, -42, -360)+d((100-m, 50), (56, 50)), t)], [], None)
    E = (60, [(d((m, 0), (m, 100)), t), (d((m, m), (60, m)), t), (d((m, 50), (52, 50)), t), (d((m, 100-m), (60, 100-m)), t)], [], None)
    return [S, I, L_, L_, A, G, E]


def arche(t=10):
    """Large et tendu, coins ronds : des façades. Le A est une porte qui s'évase, le point y tient lieu de soleil."""
    m, q = t/2, 24
    S = (68, [(d((66, m), (m+22.5, m))+arc(m+22.5, m+22.5, 22.5, 270, 90)+d((m+22.5, 50), (68-m-22.5, 50))+arc(68-m-22.5, 100-m-22.5, 22.5, -90, 90)+d((68-m-22.5, 100-m), (2, 100-m)), t)], [], None)
    I = (t, [(d((m, 0), (m, 100)), t)], [], None)
    L_ = (50, [(d((m, 0), (m, 100-m-q))+arc(m+q, 100-m-q, q, 180, 90)+d((m+q, 100-m), (50, 100-m)), t)], [], None)
    A = (84, [(d((m-1, 104), (24.4, 19.5))+arc(42, m+18, 18, 194, 346)+d((59.6, 19.5), (85-m, 104)), t)], [], (42, 70, 9))
    G = (86, [(d((82, m), (m+q, m))+arc(m+q, m+q, q, 270, 180)+d((m, m+q), (m, 100-m-q))+arc(m+q, 100-m-q, q, 180, 90)+d((m+q, 100-m), (86-m-q, 100-m))+arc(86-m-q, 100-m-q, q, 90, 0)+d((86-m, 100-m-q), (86-m, 50), (50, 50)), t)], [], None)
    E = (58, [(d((58, m), (m+q, m))+arc(m+q, m+q, q, 270, 180)+d((m, m+q), (m, 100-m-q))+arc(m+q, 100-m-q, q, 180, 90)+d((m+q, 100-m), (58, 100-m)), t), (d((t+5, 50), (48, 50)), t)], [], None)
    return [S, I, L_, L_, A, G, E]


def onde(t=7, trait_=None):
    """Le Fil choisi par Raph, plus large et plus épais, sans aucun trou. `trait_` : la deuxième lettre qui sort du rang."""
    m = t/2
    r, w = (100-t)/4, 70
    S = [(d((w-2, m), (m+r, m))+arc(m+r, m+r, r, 270, 90)+d((m+r, 50), (w-m-r, 50))+arc(w-m-r, 100-m-r, r, -90, 90)+d((w-m-r, 100-m), (0, 100-m)), t)]
    I = [(d((m, 0), (m, 100)), t)]
    L_ = [(d((m, 0), (m, 100)), t), (d((0, 100-m), (50, 100-m)), t)]
    A = [(d((m-1.6, 104), (45.6, -1)), t), (d((46.4, -1), (93.6-m, 104)), t)]
    G = [(arc(52, 50, 52-m, -42, -360, 50-m)+d((104-m, 50), (62, 50)), t)]
    E_ = [(d((m, 0), (m, 100)), t), (d((0, m), (60, m)), t), (d((0, 50), (51, 50)), t), (d((0, 100-m), (60, 100-m)), t)]
    ls = [(w, S, [], None), (t, I, [], None), (50, L_, [], None), (50, L_, [], None), (92, A, [], (46, 73, 8)), (104, G, [], None), (60, E_, [], None)]
    if trait_ == 'S':                                                   # le pied du S file derrière lui : un sillage
        ls[0] = (w, [(S[0][0][:-2]+d((w-m-r-2, 100-m), (8, 100-m)), t), (bez((9, 100-t), (-12, 100-t), (-30, 98.6), (-48, 98.4))+[(-48, 100), (9, 100)], None),
                     (bez((2, 82), (-10, 82), (-20, 84.6), (-32, 84.8))+[(-32, 86), (2, 86)], None)], [], None)
    elif trait_ == 'I':                                                 # le I est un mât, sa lampe est allumée
        ls[1] = (t, [(d((m, 25), (m, 100)), t)], [], (m, 8, 6.5))
    elif trait_ == 'L':                                                 # les deux L s'emboîtent, comme des gradins
        ls[2] = (50, [(d((m, 0), (m, 100)), t), (d((0, 100-m), (92, 100-m)), t)], [], None)
        ls[3] = (50, [(d((m, 0), (m, 82)), t), (d((0, 82-m), (46, 82-m)), t)], [], None)
    elif trait_ == 'G':                                                 # un éclat d'anneau tourne autour du G
        ls[5] = (104, G+[(arc(52, 50, 52-m-t*1.75, 194, 258, 50-m-t*1.75), t*.5), (arc(52, 50, 52-m-t*1.75, 267, 292, 50-m-t*1.75), t*.5)], [], None)
    return ls


# dessin, gauche, haut, bas, droite, correction des blancs, entaille d'horizon
B = (0, 3, 0, -5, -5, 1)
LISSES = {
    'sillage': (lambda: onde(7, 'S'), 154, 131, 157, 283, B, 0),
    'balise': (lambda: onde(7, 'I'), 150, 131, 157, 283, (2, 4, 0, -5, -5, 1), 0),
    'gradins': (lambda: onde(7, 'L'), 150, 131, 157, 283, (0, 3, 0, 0, -5, 1), 0),
    'orbite': (lambda: onde(7, 'G'), 150, 131, 157, 283, B, 0),
    'fin': (lambda: onde(5.5), 150, 131, 157, 283, B, 0),
    'moyen': (lambda: onde(7), 150, 131, 157, 283, B, 0),
    'fort': (lambda: onde(9), 150, 131, 157, 283, B, 0),
}


def masques(nom, L, H, E):
    """Les lettres et le point du A, séparés, lissés. Taille : L*E × H*E."""
    dessin, x0, y0, y1, x1, serre, horizon = LISSES[nom]
    ls = dessin()
    k = (y1-y0)/100
    vide = ((x1-x0)/k-sum(l[0] for l in ls)-sum(serre))/6
    z = 3*E
    im, pt = (Image.new('L', (L*z, H*z)) for _ in range(2))
    D, P = ImageDraw.Draw(im), ImageDraw.Draw(pt)
    x = x0

    def trait(pts, ep, v):
        q = [p for i, p in enumerate(pts) if not i or math.hypot(p[0]-pts[i-1][0], p[1]-pts[i-1][1]) > 1e-6]
        X = lambda p: ((x+p[0]*k)*z, (y0+p[1]*k)*z)
        if ep is None:
            D.polygon([X(p) for p in q], v)
            return
        g, h = [], []
        for i, (a, b) in enumerate(q):
            (u0, v0), (u1, v1) = q[max(0, i-1)], q[min(len(q)-1, i+1)]
            n = math.hypot(u1-u0, v1-v0)
            tx, ty = (u1-u0)/n, (v1-v0)/n
            e = (ep(tx, ty) if callable(ep) else ep[0]+(ep[1]-ep[0])*i/(len(q)-1) if isinstance(ep, tuple) else ep)/2
            g.append((a-ty*e, b+tx*e)); h.append((a+ty*e, b-tx*e))
        for i in range(len(q)-1):
            D.polygon([X(p) for p in (g[i], g[i+1], h[i+1], h[i])], v)
        if not callable(ep) and not isinstance(ep, tuple):                                            # joints des lignes brisées
            for a, b in q:
                if min(math.hypot(a-q[0][0], b-q[0][1]), math.hypot(a-q[-1][0], b-q[-1][1])) <= ep/2:
                    continue
                c, f = X((a, b)); e = ep/2*k*z*.98
                D.ellipse([c-e, f-e, c+e, f+e], v)
    for i, (w, traits, gommes, point) in enumerate(ls):
        for t in traits:
            trait(*t, 255)
        for t in gommes:
            trait(*t, 0)
        if point:
            a, b, r = point
            c, f, e = (x+a*k)*z, (y0+b*k)*z, r*k*z
            P.ellipse([c-e, f-e, c+e, f+e], 255)
            if nom == 'eclipse':
                e *= 1.28
                D.ellipse([c-e, f-e, c+e, f+e], 0)
        x += (w+(vide+serre[i] if i < 6 else 0))*k
    D.rectangle([0, 0, L*z, y0*z-1], 0); D.rectangle([0, y1*z, L*z, H*z], 0)          # tout s'arrête sur la même ligne
    if horizon:
        a = (y0+(y1-y0)*.79)*z
        D.polygon([(0, a), (L*z, a-1.2*z), (L*z, a-.45*z), (0, a+.75*z)], 0)
    r = lambda i: np.asarray(i.resize((L*E, H*E), Image.LANCZOS))/255.
    return r(im), r(pt), y0, y1
