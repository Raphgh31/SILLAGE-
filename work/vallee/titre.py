"""Le titre dans le décor : SILLAGE flotte dans la brume, et l'immeuble penché du premier plan cache le bout du E.

Lettres en pixels (dessinées sur la grille du jeu) ou nettes (polices libres, licence OFL, dans polices/titre).
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import courbes
import lettrage

L, H, E = 320, 180, 6
X0, X1, Y0, Y1 = 143, 289, 118, 142                                     # place du mot, en pixels du jeu
POLICES = Path(__file__).resolve().parent.parent/'polices'/'titre'
COULEURS = {                                                            # haut, bas
    'nuit': ('#232a52', '#3a3a63'), 'sarcelle': ('#0f5a6b', '#1c8390'), 'braise': ('#8f2f2a', '#d0623a'),
    'prune': ('#4a2748', '#8a4a5c'), 'ivoire': ('#fffaf0', '#fff0d6')}
REFLETS = {'nuit': '#7f86b0', 'sarcelle': '#6fc4c4', 'braise': '#f5a56c', 'prune': '#c98a8f', 'ivoire': '#ffffff'}
NETTES = {'marcellus': ('marcellus-400', 0), 'federo': ('federo-400', 0), 'syncopate': ('syncopate-700', 0), 'unica': ('unica-one-400', 0)}
FORMES = [('relique', 'nuit'), ('bloc', 'prune'), ('traine', 'sarcelle'), ('stele', 'braise'),
          ('marcellus', 'nuit'), ('federo', 'sarcelle'), ('syncopate', 'ivoire'), ('unica', 'braise')]
ESSAIS = [(p, c) for p in courbes.LISSES for c in ('sarcelle', 'nuit')]


def lettres(v, h, larg, H_):
    """Les six formes, en traits (x0, y0, x1, y1) épais : v pour les verticaux, h pour les horizontaux."""
    def boite(a, *r):
        for x, y, w, k in r:
            a[max(0, y):y+k, max(0, x):x+w] = 1
        return a
    out = []
    for c in 'SILLAGE':
        w = v if c == 'I' else larg[c]
        a = np.zeros((H_, w), int)
        m = (H_-h)//2
        if c == 'S':
            boite(a, (0, 0, w, h), (0, 0, v, m+h), (0, m, w, h), (w-v, m, v, H_-m), (0, H_-h, w, h))
            coins = [(0, 0, 1, 1), (w-1, H_-1, -1, -1), (0, m+h-1, 1, -1), (w-1, m, -1, 1)]
        elif c == 'I':
            boite(a, (0, 0, v, H_)); coins = []
        elif c == 'L':
            boite(a, (0, 0, v, H_), (0, H_-h, w, h)); coins = []
        elif c == 'A':
            for y in range(H_):
                q = (w/2-v*.62)*(1-(y+.5)/H_)
                boite(a, (round(q), y, v+(v > 3), 1), (w-round(q)-v-(v > 3), y, v+(v > 3), 1))
            boite(a, (round(w*.22), round(H_*.66), w-2*round(w*.22), h)); coins = []
        elif c == 'G':
            boite(a, (0, 0, w, h), (0, 0, v, H_), (0, H_-h, w, h), (w-v, m, v, H_-m), (w//2, m, w-w//2, h))
            coins = [(0, 0, 1, 1), (0, H_-1, 1, -1), (w-1, H_-1, -1, -1)]
        else:
            boite(a, (0, 0, v, H_), (0, 0, w, h), (0, m, w-3, h), (0, H_-h, w, h)); coins = []
        n = max(2, v-1)
        for x, y, dx, dy in coins:                                      # pans coupés
            for i in range(n):
                for j in range(n-i):
                    a[y+dy*j, x+dx*i] = 0
        out.append(a)
    return out


def aligner(ls, X0=X0, X1=X1, Y0=Y0, serre=(0, 0, 0, -2, -1, 0)):
    """Répartit les lettres sur la largeur, avec des blancs égaux à l'œil (L et A se rapprochent, I s'écarte)."""
    vide = (X1-X0-sum(a.shape[1] for a in ls)-sum(serre))/6
    m, x = np.zeros((H, L)), X0
    pos = []
    for i, a in enumerate(ls):
        u = round(x)
        m[Y0:Y0+a.shape[0], u:u+a.shape[1]] = np.maximum(m[Y0:Y0+a.shape[0], u:u+a.shape[1]], a)
        pos.append(u)
        x += a.shape[1]+(vide+serre[i] if i < 6 else 0)
    return m, pos


def pixels(style):
    r = np.random.default_rng(6)
    H_ = Y1-Y0
    if style == 'relique':                                              # filet fin, brisé comme l'anneau
        m, p = aligner(lettres(2, 2, dict(S=17, L=15, A=20, G=19, E=17), H_))
        for x, y, w, h in ((p[0]+11, Y0, 2, 2), (p[1], Y0+16, 2, 2), (p[2], Y0+7, 2, 1), (p[3]+8, Y1-2, 2, 2), (p[4]+4, Y0+15, 12, 4), (p[5], Y0+9, 2, 2), (p[6], Y0+18, 2, 1)):
            m[y:y+h, x:x+w] = 0
        m[Y0+17:Y0+19, p[4]+9:p[4]+11] = 1                              # la barre du A n'est plus qu'un point
        return m
    if style == 'bloc':                                                 # masse de béton, fissurée
        m, p = aligner(lettres(6, 5, dict(S=18, L=16, A=22, G=19, E=17), H_))
        for x, y, n in ((p[0]+13, Y1-1, 4), (p[2]+3, Y0, 6), (p[4]+18, Y1-1, 6)):
            d = -1 if y > 130 else 1
            for i in range(n):
                m[y+d*i, x] = 0
                x += int(r.integers(-1, 2))
        for x, y in ((p[0], Y1-1), (p[1]+5, Y0), (p[3]+15, Y1-5), (p[5]+18, Y0), (p[5]+18, Y0+1), (p[5]+17, Y0)):
            m[y, x] = 0
        return m
    if style == 'traine':                                               # le mot laisse un sillage derrière lui
        m, p = aligner(lettres(4, 4, dict(S=17, L=15, A=20, G=18, E=17), H_))
        n = m.copy()
        for y in range(Y0, Y1):
            if (y-Y0) % 5 == 4:                                         # coupes fines, ouvertes vers la gauche
                for q, w in zip(p, (17, 4, 15, 15, 20, 18, 17)):
                    n[y, q:q+max(2, w//4)] = 0
            for q in p:
                if (y-Y0) % 5 in (1, 2) and m[y, q:q+8].any():
                    a = q+int(np.argmax(m[y, q:q+8]))
                    l = [4, 2, 5, 3, 1][((y-Y0)//5+q) % 5]-((y-Y0) % 5 == 2)
                    for i in range(1, l+1):
                        if n[y, a-i-1:a-i].sum() == 0:
                            n[y, a-i] = max(n[y, a-i], .75-.14*i)
        return n
    # Stèle : capitale à empattements, posée sur la grille à partir de Marcellus puis durcie.
    g = net('marcellus-400', gras=5)
    return (g.reshape(H, E, L, E).mean((1, 3)) > .42).astype(float)


def net(police, gras=0):
    e = 3
    f = ImageFont.truetype(str(POLICES/(police+'.ttf')), 100*e)
    b = f.getbbox('L')
    f = ImageFont.truetype(str(POLICES/(police+'.ttf')), round(100*e*(Y1-Y0)*E*e/(b[3]-b[1])))
    ls = [f.getbbox(c) for c in 'SILLAGE']
    ws = [q[2]-q[0] for q in ls]
    total = (X1-X0)*E*e
    k = min(1, total*.84/sum(ws))
    serre = np.array([0, 0, 0, -.30, -.12, 0])*28*e
    vide = (total-sum(ws)*k-serre.sum())/6
    im = Image.new('L', (L*E*e, H*E*e))
    x = X0*E*e
    for i, c in enumerate('SILLAGE'):
        g = Image.new('L', (ws[i]+40, 200*e))
        ImageDraw.Draw(g).text((20-ls[i][0], 40*e-b[1]), c, 255, f, stroke_width=gras*e//4)
        g = g.resize((round(g.width*k), round(g.height*k)), Image.LANCZOS)
        im.paste(255, (round(x-20*k), round(Y0*E*e-40*e*k+(1-k)*(Y1-Y0)*E*e*.6)), g)
        x += ws[i]*k+(vide+serre[i] if i < 6 else 0)
    return np.asarray(im.resize((L*E, H*E), Image.LANCZOS))/255.


def flou(m, n):
    return np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(n)))/255.


def poser(s, style, couleur):
    rvb = lambda c: np.array([int(c[i:i+2], 16) for i in (1, 3, 5)], float)
    pix = style not in NETTES
    haut_, bas_ = Y0, Y1
    if style in lettrage.DESSINS:
        f, g, d, haut_ = lettrage.DESSINS[style]
        ls = f()
        bas_ = haut_+ls[0].shape[0]
    point = None
    if style in courbes.LISSES:
        pix = False
        m, point, haut_, bas_ = courbes.masques(style, L, H, E)
    else:
        m = np.kron(aligner(ls, g, d, haut_, (0, 2, 0, -2, -1, 1))[0] if style in lettrage.DESSINS else pixels(style), np.ones((E, E))) if pix else net(NETTES[style][0])
    y = np.floor(s.y) if pix else s.y
    q = np.clip((y-haut_)/(bas_-haut_), 0, 1)[..., None]
    a, b = map(rvb, COULEURS[couleur])
    c = a+(b-a)*q
    if couleur == 'ivoire':                                             # clair sur clair : il lui faut une ombre douce
        o = np.clip(flou(m, 2.2*E)*1.5, 0, 1)*.62
        s.im += (rvb('#8a4c43')-s.im)*o[..., None]
    else:                                                               # l'air s'allume un peu derrière le mot
        o = np.clip(flou(m, 4*E)*1.3, 0, 1)*.40
        s.im += (rvb('#fff3dc')-s.im)*o[..., None]
    if pix:                                                             # le soleil accroche le haut des lettres
        g = m > .9
        haut = g & ~np.roll(g, E, 0)
        c = np.where(haut[..., None], c+(rvb(REFLETS[couleur])-c)*.6, c)
        if style in lettrage.DESSINS:                                   # l'arête des fûts tournée vers le soleil
            dr = np.where(s.x < 208, 1, -1)
            vide = np.where(dr > 0, ~np.roll(g, -E, 1), ~np.roll(g, E, 1))
            plein = np.where(dr > 0, np.roll(g, E, 1) & np.roll(g, 2*E, 1), np.roll(g, -E, 1) & np.roll(g, -2*E, 1))
            haut2 = ~np.roll(g, E, 0) | ~np.roll(g, -E, 0)
            c = np.where((g & vide & plein & ~haut2)[..., None], c+(rvb(REFLETS[couleur])-c)*.38, c)
    pied = 1-.30*np.clip((s.y-(bas_-9))/9, 0, 1)                          # la brume mange le pied
    s.im += (c-s.im)*(m*pied)[..., None]
    if point is not None:                                               # le point du A : un petit soleil
        s.im += (rvb('#ffb161')-s.im)*np.clip(flou(point, 2.2*E)*1.5, 0, .75)[..., None]
        s.im += (rvb('#fff3d6' if style == 'eclipse' else '#f08a3c')-s.im)*point[..., None]
