"""Le titre du menu, validé par Raph : S1LLAGE, un 1 à la place du I, en lettres lisses, qui flotte dans la brume.

Hauteur des lettres : 100. Un soleil tient lieu de barre au A, un éclat de l'anneau brisé suit la courbe du G,
et l'immeuble penché du premier plan cache le bout du E. Dessin original, sans police.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

L, H, E = 320, 180, 6
GAUCHE, HAUT, BAS, DROITE = 148.9, 132.3, 157, 279.95                  # place du mot, en pixels du jeu
TRAIT = 8                                                               # entre « moyen » (7) et « fort » (9)
SERRE = (0, 3, 0, -5, -5, 1)                                            # correction des blancs entre deux lettres
COULEUR = ('#0f5a6b', '#1c8390')                                        # en haut, en bas
SOLEIL, LUEUR, AIR = '#f08a3c', '#ffb161', '#fff3dc'


def d(*p):
    """Ligne brisée, en points serrés."""
    out = []
    for (a, b), (x, y) in zip(p, p[1:]):
        n = max(2, int(math.hypot(x-a, y-b)))
        out += [(a+(x-a)*i/n, b+(y-b)*i/n) for i in range(n)]
    return out+[p[-1]]


def arc(cx, cy, rx, a0, a1, ry=None):
    n = max(8, int(abs(a1-a0)/1.5))
    k = [math.radians(a0+(a1-a0)*i/n) for i in range(n+1)]
    return [(cx+rx*math.cos(q), cy+(ry or rx)*math.sin(q)) for q in k]


def lettres(t=TRAIT):
    """Les sept lettres : (largeur, [(points, épaisseur)...])."""
    m, r, w = t/2, (100-t)/4, 70
    S = [(d((w-2, m), (m+r, m))+arc(m+r, m+r, r, 270, 90)+d((m+r, 50), (w-m-r, 50))+arc(w-m-r, 100-m-r, r, -90, 90)+d((w-m-r, 100-m), (0, 100-m)), t)]
    UN = [(d((19+m, 0), (19+m, 100)), t), (d((1.5, 24.5), (20+m, 1.5)), t*.92)]
    L_ = [(d((m, 0), (m, 100)), t), (d((0, 100-m), (50, 100-m)), t)]
    A = [(d((m-1.6, 104), (45.6, -1)), t), (d((46.4, -1), (93.6-m, 104)), t)]
    e = m+t*1.75
    G = [(arc(52, 50, 52-m, -42, -360, 50-m)+d((104-m, 50), (62, 50)), t),
         (arc(52, 50, 52-e, 194, 258, 50-e), t*.5), (arc(52, 50, 52-e, 267, 292, 50-e), t*.5)]
    E_ = [(d((m, 0), (m, 100)), t), (d((0, m), (60, m)), t), (d((0, 50), (51, 50)), t), (d((0, 100-m), (60, 100-m)), t)]
    return [(w, S), (19+t, UN), (50, L_), (50, L_), (92, A), (104, G), (60, E_)]


SOLEIL_X = 222                                                          # sa place dans l'image, à l'horizontale
POINT = (46, 73, 8)                                                     # le soleil, dans le repère du A


def tracer(D, pts, ep, X, ech):
    """Un trait à bouts droits. `X` : du repère de la lettre à l'image ; `ech` : l'échelle."""
    q = [p for j, p in enumerate(pts) if not j or math.dist(p, pts[j-1]) > 1e-6]
    g, h = [], []
    for j, (a, b) in enumerate(q):
        (u0, v0), (u1, v1) = q[max(0, j-1)], q[min(len(q)-1, j+1)]
        n = math.hypot(u1-u0, v1-v0)/(ep/2)
        g.append((a-(v1-v0)/n, b+(u1-u0)/n)); h.append((a+(v1-v0)/n, b-(u1-u0)/n))
    for j in range(len(q)-1):
        D.polygon([X(p) for p in (g[j], g[j+1], h[j+1], h[j])], 255)
    for p in q:                                                 # joints, sauf aux bouts qui restent droits
        if min(math.dist(p, q[0]), math.dist(p, q[-1])) > ep/2:
            (c, f), e = X(p), ep/2*ech*.98
            D.ellipse([c-e, f-e, c+e, f+e], 255)


def masques():
    """Les lettres et le soleil du A, séparés et lissés, à la taille de l'image."""
    ls = lettres()
    k = (BAS-HAUT)/100
    vide = ((DROITE-GAUCHE)/k-sum(w for w, _ in ls)-sum(SERRE))/6
    z = 3*E
    mot, soleil = (Image.new('L', (L*z, H*z)) for _ in range(2))
    D = ImageDraw.Draw(mot)
    x = GAUCHE
    for i, (w, traits) in enumerate(ls):
        X = lambda p: ((x+p[0]*k)*z, (HAUT+p[1]*k)*z)
        for pts, ep in traits:
            tracer(D, pts, ep, X, k*z)
        if i == 4:
            (c, f), e = X(POINT[:2]), POINT[2]*k*z
            ImageDraw.Draw(soleil).ellipse([c-e, f-e, c+e, f+e], 255)
        x += (w+(vide+SERRE[i] if i < 6 else 0))*k
    D.rectangle([0, 0, L*z, HAUT*z-1], 0); D.rectangle([0, BAS*z, L*z, H*z], 0)
    return [np.asarray(i.resize((L*E, H*E), Image.LANCZOS))/255. for i in (mot, soleil)]


def fuseau(x0, x1, y, ep, sommet, n=240):
    """Un trait qui s'affine vers ses deux bouts ; `sommet` : où il est le plus épais."""
    q = np.linspace(0, 1, n)
    k = np.where(q < sommet, q/sommet, (1-q)/(1-sommet))
    e = ep/2*np.sin(k*math.pi/2)**1.25
    xs = x0+(x1-x0)*q
    return [*zip(xs+e*.5, y-e), *zip((xs-e*.5)[::-1], (y+e)[::-1])]


def flou(m, n):
    return np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(n)))/255.


def poser(s):
    """Peint le titre dans la scène `s` (voir immensite.py)."""
    rvb = lambda c: np.array([int(c[i:i+2], 16) for i in (1, 3, 5)], float)
    mot, soleil = masques()
    z = 3*E
    im = Image.new('L', (L*z, H*z))
    ImageDraw.Draw(im).polygon([(x*z, y*z) for x, y in fuseau(146.05, 281.85, 161.2, 1.9, .55)], 255)
    trait = np.asarray(im.resize((L*E, H*E), Image.LANCZOS))/255.

    def teindre(c, k):
        s.im += (c-s.im)*k[..., None]
    a, b = map(rvb, COULEUR)
    teindre(rvb(AIR), np.clip(flou(np.maximum(mot, trait), 4*E)*1.3, 0, 1)*.40)            # l'air s'allume un peu derrière le mot
    pied = 1-.30*np.clip((s.y-(BAS-9))/9, 0, 1)                         # la brume mange le pied
    teindre(a+(b-a)*np.clip((s.y-HAUT)/(BAS-HAUT), 0, 1)[..., None], mot*pied)
    teindre(rvb(LUEUR), np.clip(flou(soleil, 2.2*E)*1.5, 0, .75))
    teindre(rvb(SOLEIL), soleil)
    # Le trait : le soleil du A s'y reflète, comme sur l'eau.
    k = np.exp(-(np.abs(s.x-SOLEIL_X)/11)**1.5)
    teindre(rvb(LUEUR), np.clip(flou(trait, 1.6*E)*1.6, 0, .7)*k)
    c = np.broadcast_to(rvb('#176f7e'), s.im.shape)
    c = c+(rvb(SOLEIL)-c)*k[..., None]
    c = c+(rvb('#ffd9a0')-c)*(np.exp(-((s.x-SOLEIL_X)/4)**2)*.6)[..., None]
    teindre(c, trait*.95)
