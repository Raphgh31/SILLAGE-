"""Trois lettrages dessinés pour Sillage, au pixel : la finesse d'un filet, la tenue d'une gravure, la coupe des monuments.

Chaque fonction rend les sept lettres, en tableaux de 0 et de 1.
"""
import math

import numpy as np


def feuille(w, h):
    return np.zeros((h, w), int)


def b(a, x, y, w, h, v=1):
    a[max(0, y):max(0, y+h), max(0, x):max(0, x+w)] = v


def biais(a, x0, y0, x1, y1, ep, v=1):
    """Trait oblique, épaisseur mesurée à l'horizontale."""
    for y in range(min(y0, y1), max(y0, y1)+1):
        x = x0+(x1-x0)*(y-y0)/(y1-y0)
        b(a, int(math.floor(x+.5)), y, ep, 1, v)


def obelisque(h=26):
    """Fûts pleins, filets fins, disjoints d'un pixel : des blocs posés, jamais soudés. Le A est une flèche ouverte."""
    def entaille(a, y):                                                 # un éclat dans le fût, sans le couper
        b(a, 0, y, 2, 1, 0); b(a, 0, y+1, 1, 1, 0)
    s = feuille(17, h)
    b(s, 5, 0, 12, 2); b(s, 15, 0, 2, 5)
    b(s, 1, 3, 4, 6); b(s, 2, 2, 3, 1); b(s, 3, 1, 2, 1); b(s, 0, 4, 1, 4)
    for i in range(12):
        b(s, 1+i, 9+(i*8)//11, 5, 2)
    b(s, 12, h-9, 4, 6); b(s, 16, h-8, 1, 4); b(s, 12, h-3, 3, 1); b(s, 12, h-2, 2, 1)
    b(s, 0, h-2, 12, 2); b(s, 0, h-5, 2, 5)
    i_ = feuille(4, h)
    b(i_, 0, 0, 4, h); b(i_, 0, 0, 2, 1, 0); b(i_, 0, 1, 1, 1, 0)

    def l(coupe):
        a = feuille(15, h)
        b(a, 0, 0, 4, h); b(a, 0, 0, 2, 1, 0); b(a, 0, 1, 1, 1, 0)
        if coupe:
            entaille(a, coupe)
        b(a, 5, h-2, 10, 2); b(a, 13, h-6, 2, 6)
        return a
    A = feuille(24, h)
    biais(A, 10, 2, 0, h-1, 2)                                          # versant fin
    biais(A, 11, 0, 20, h-1, 4)                                         # versant plein
    b(A, 9, 18, 6, 2); b(A, 11, 17, 2, 4)                               # le relais, suspendu
    g = feuille(20, h)
    b(g, 5, 0, 13, 2); b(g, 16, 0, 2, 6)
    b(g, 0, 5, 4, h-10); b(g, 1, 3, 3, h-6); b(g, 3, 1, 2, 2); b(g, 3, h-3, 2, 2)
    b(g, 5, h-2, 10, 2)
    b(g, 16, 14, 4, h-14); b(g, 10, 14, 5, 2)
    e = feuille(17, h)
    b(e, 0, 0, 4, h); b(e, 0, 0, 2, 1, 0); b(e, 0, 1, 1, 1, 0)
    b(e, 5, 0, 12, 2); b(e, 15, 0, 2, 5); b(e, 5, 12, 8, 2); b(e, 5, h-2, 12, 2); b(e, 15, h-5, 2, 5)
    return [s, i_, l(0), l(17), A, g, e]


def anneau(h=26):
    """Les courbes viennent de l'anneau brisé : des arcs, un liseré, des cassures. Le A est une voûte."""
    def arc(a, cx, cy, r, ep, de, a_, v=1):
        yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
        q = np.hypot(xx+.5-cx, yy+.5-cy)
        n = np.degrees(np.arctan2(yy+.5-cy, xx+.5-cx)) % 360
        a[(q < r) & (q >= r-ep) & (((n-de) % 360) < (a_-de))] = v
    k = h/2
    s = feuille(17, h)
    R = (h+3)/4
    arc(s, R, R, R, 3, 88, 292); b(s, round(R), 0, 9, 3); b(s, round(R)+7, 0, 2, 3, 1)
    arc(s, 17-R, h-R, R, 3, 268, 472); b(s, 0, h-3, 17-round(R), 3)
    b(s, round(R)-1, h//2-1, 17-2*round(R)+3, 3)
    b(s, 11, 0, 1, 3, 0); b(s, 5, h-3, 1, 3, 0)
    i_ = feuille(3, h); b(i_, 0, 0, 3, h)

    def l(c):
        a = feuille(14, h)
        b(a, 0, 0, 3, h-4); arc(a, 5, h-5, 5, 3, 90, 180); b(a, 5, h-3, 9, 3); b(a, c, h-3, 1, 3, 0)
        return a
    A = feuille(23, h)
    for y in range(h):                                                  # deux jambes courbes qui se rejoignent presque
        q = 10*(y/(h-1))**.62
        b(A, round(10-q), y, 3, 1); b(A, round(10+q), y, 3, 1)
    b(A, 0, 9, 23, 1, 0)
    arc(A, 11.5, 18, 2.2, 3, 0, 360)
    g = feuille(24, h)
    arc(g, k, k, k, 3, 28, 318)
    arc(g, k, k, k, 4, 196, 202, 0); arc(g, k, k, k, 4, 272, 279, 0)
    b(g, 14, 12, 9, 3); b(g, 20, 12, 3, 8)
    e = feuille(16, h)
    b(e, 0, 4, 3, h-8); arc(e, 5, 5, 5, 3, 180, 270); arc(e, 5, h-5, 5, 3, 90, 180)
    b(e, 5, 0, 11, 3); b(e, 5, h-3, 11, 3); b(e, 4, 12, 9, 3)
    return [s, i_, l(9), l(7), A, g, e]


def monolithe(h=22):
    """Chaque fût est une tour : une masse, une fente de lumière, une conduite fine à côté. Le A n'a qu'une pente."""
    def tour(a, x, y, h_, fente):
        b(a, x, y, 5, h_); b(a, x, y, 1, 2, 0); b(a, x+2, y+fente, 1, 5, 0)
    s = feuille(17, h)
    b(s, 1, 0, 16, 2); b(s, 0, 1, 5, 11); b(s, 6, 10, 10, 2)
    b(s, 12, 10, 5, 11); b(s, 0, h-2, 16, 2); b(s, 11, 12, 1, h-14, 0)
    i_ = feuille(5, h); tour(i_, 0, 0, h, 11)

    def l(f):
        a = feuille(15, h); tour(a, 0, 0, h, f); b(a, 6, h-2, 9, 2); b(a, 6, h-5, 7, 1); return a
    A = feuille(23, h)
    b(A, 16, 0, 5, h); b(A, 18, 11, 1, 5, 0); biais(A, 13, 0, 0, h-1, 2)
    b(A, 8, 15, 7, 2)
    g = feuille(19, h)
    b(g, 1, 0, 17, 2); b(g, 0, 1, 5, h-2); b(g, 2, 11, 1, 5, 0); b(g, 1, h-2, 13, 2)
    b(g, 14, 10, 5, h-10); b(g, 16, 13, 1, 5, 0); b(g, 8, 10, 5, 2)
    e = feuille(17, h)
    tour(e, 0, 0, h, 11); b(e, 6, 0, 11, 2); b(e, 6, 10, 8, 2); b(e, 6, h-2, 11, 2)
    return [s, i_, l(11), l(11), A, g, e]


# lettrage, gauche, droite, haut
DESSINS = {'obelisque': (obelisque, 153, 290, 117), 'anneau': (anneau, 150, 283, 140), 'monolithe': (monolithe, 156, 291, 113)}
