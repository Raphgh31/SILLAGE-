"""Essais de sous-menus, pris dans le décor : la tour, la roche, l'anneau. Rien n'est encore dans le jeu.

python vallee/menus.py dossier
"""
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import immensite
from titre import E, H, L, arc, d, flou, tracer

ACCUEIL = [('JOUER', ''), ('RÉGLAGES', ''), ('CRÉDITS', ''), ('QUITTER', '')]
REGLAGES = [('VOLUME', '80'), ('CADRAGE', 'E'), ('ANIMATION', 'OUI'), ('RETOUR', '')]
rvb = immensite.rvb


def alphabet(t):
    """Les capitales du titre, plus simples et plus grasses pour rester lisibles en petit. Hauteur 100."""
    m, b = t/2, 100-t/2
    r = (100-t)/4
    rond = lambda w, a0, a1: arc(w/2, 50, w/2-m, a0, a1, 50-m)
    bol = lambda w, y0, y1: d((m, y0), (w-m-(y1-y0)/2, y0))+arc(w-m-(y1-y0)/2, (y0+y1)/2, (y1-y0)/2, -90, 90)+d((w-m-(y1-y0)/2, y1), (m, y1))
    e = [d((m, 0), (m, 100)), d((0, m), (54, m)), d((0, 50), (47, 50)), d((0, b), (54, b))]
    g = {
        'A': (84, [d((m, 100), (42, 3)), d((42, 3), (84-m, 100)), d((36, 72), (48, 72))]),
        'C': (84, [arc(50, 50, 50-m, -48, -312, 50-m)]),
        'D': (80, [d((m, 0), (m, 100)), d((0, m), (34, m))+arc(34, 50, 46-m, -90, 90, 50-m)+d((34, b), (0, b))]),
        'E': (54, e), 'É': (54, e+[d((22, -14), (40, -32))]),
        'G': (92, [arc(50, 50, 50-m, -42, -360, 50-m)+d((100-m, 50), (60, 50))]),
        'I': (t, [d((m, 0), (m, 100))]),
        'J': (50, [d((50-m, 0), (50-m, 72))+arc(25, 72, 25-m, 0, 170, 28-m)]),
        'L': (50, [d((m, 0), (m, 100)), d((0, b), (50, b))]),
        'M': (92, [d((m, 100), (m, 4)), d((m, 4), (46, 70)), d((46, 70), (92-m, 4)), d((92-m, 4), (92-m, 100))]),
        'N': (76, [d((m, 100), (m, 2)), d((m, 2), (76-m, 98)), d((76-m, 98), (76-m, 0))]),
        'O': (96, [rond(96, 0, 360)]),
        'Q': (96, [rond(96, 0, 360), d((62, 66), (94, 102))]),
        'R': (66, [d((m, 0), (m, 100)), bol(64, m, 54), d((34, 54), (62, 100))]),
        'S': (62, [d((58, m), (m+r, m))+arc(m+r, m+r, r, 270, 90)+d((m+r, 50), (62-m-r, 50))+arc(62-m-r, 100-m-r, r, -90, 90)+d((62-m-r, b), (2, b))]),
        'T': (66, [d((0, m), (66, m)), d((33, 0), (33, 100))]),
        'U': (74, [d((m, 0), (m, 64))+arc(37, 64, 37-m, 180, 0, 36-m)+d((74-m, 64), (74-m, 0))]),
        'V': (82, [d((m, 0), (41, 97)), d((41, 97), (82-m, 0))]),
        'B': (62, [d((m, 0), (m, 100)), bol(58, m, 48), bol(62, 48, b)]),
        'F': (52, [d((m, 0), (m, 100)), d((0, m), (52, m)), d((0, 50), (45, 50))]),
        'H': (74, [d((m, 0), (m, 100)), d((74-m, 0), (74-m, 100)), d((0, 50), (74, 50))]),
        'K': (66, [d((m, 0), (m, 100)), d((62, 0), (m, 62)), d((26, 42), (62, 100))]),
        'P': (64, [d((m, 0), (m, 100)), bol(64, m, 56)]),
        'X': (72, [d((m, 0), (72-m, 100)), d((72-m, 0), (m, 100))]),
        'Y': (72, [d((m, 0), (36, 52)), d((72-m, 0), (36, 52)), d((36, 48), (36, 100))]),
        'Z': (66, [d((2, m), (64, m)), d((61, m), (5, b)), d((2, b), (64, b))]),
        '1': (30, [d((30-m, 0), (30-m, 100)), d((2, 20), (30-m, 4))]),
        '2': (62, [arc(31, 31, 31-m, 190, 400)+d((55, 48), (6, b)), d((2, b), (61, b))]),
        '3': (62, [arc(30, 27, 27-m, 200, 450), arc(30, 71, 29-m, 270, 520)]),
        '4': (70, [d((50, 0), (4, 72)), d((2, 72), (68, 72)), d((50, 0), (50, 100))]),
        '5': (62, [d((56, m), (12, m)), d((12, 2), (8, 48)), arc(30, 68, 32-m, 225, 505)]),
        '6': (66, [arc(33, 67, 33-m, 0, 360), d((44, 2), (8, 54))]),
        '7': (60, [d((2, m), (58, m)), d((55, m), (20, 100))]),
        '9': (66, [arc(33, 33, 33-m, 0, 360), d((22, 98), (58, 46))]),
        '8': (64, [arc(32, 26, 24-m, 0, 360, 26-m), arc(32, 73, 32-m, 0, 360, 27-m)]),
        '0': (70, [rond(70, 0, 360)]),
    }
    # Minuscules : ronds de 66, même trait. Les points sont de petits losanges.
    q = 33-m
    o, droite = arc(33, 67, q, 0, 360), lambda y0, y1: d((66-m, y0), (66-m, y1))
    point = lambda x: d((x-t*.42, 14-t*.42), (x+t*.42, 14+t*.42))
    f = [d((m, 67), (66-m, 67))+arc(33, 67, q, 0, -312)]
    u = (66-t)/4
    g |= {
        'o': (66, [o]), 'a': (66, [o, droite(34, 100)]), 'd': (66, [o, droite(0, 100)]), 'q': (66, [o, droite(34, 130)]),
        'c': (58, [arc(33, 67, q, -48, -312)]), 'e': (66, f), 'é': (66, f+[d((28, 20), (44, 2))]),
        'g': (66, [o, droite(34, 104)+arc(33, 104, q, 0, 145)]),
        'u': (62, [d((m, 34), (m, 69))+arc(31, 69, 31-m, 180, 0)+d((62-m, 69), (62-m, 34)), d((62-m, 34), (62-m, 100))]),
        'r': (36, [d((m, 34), (m, 100)), arc(m+27, 34+m+27, 27, 180, 285)]),
        's': (46, [d((43, 34+m), (m+u, 34+m))+arc(m+u, 34+m+u, u, 270, 90)+d((m+u, 67), (46-m-u, 67))+arc(46-m-u, 100-m-u, u, -90, 90)+d((46-m-u, b), (2, b))]),
        'b': (66, [o, d((m, 0), (m, 100))]), 'p': (66, [o, d((m, 34), (m, 130))]),
        'è': (66, f+[d((22, 2), (38, 20))]), 'ê': (66, f+[d((20, 20), (33, 5)), d((33, 5), (46, 20))]),
        'à': (66, [o, droite(34, 100), d((22, 2), (38, 20))]),
        'n': (62, [d((m, 34), (m, 100)), arc(31, 65, 31-m, 180, 360)+d((62-m, 65), (62-m, 100))]),
        'h': (62, [d((m, 0), (m, 100)), arc(31, 65, 31-m, 180, 360)+d((62-m, 65), (62-m, 100))]),
        'm': (96, [d((m, 34), (m, 100))]+[arc(x, 34+m+(43-m)/2, (43-m)/2, 180, 360)+d((x+(43-m)/2, 34+m+(43-m)/2), (x+(43-m)/2, 100)) for x in (m+(43-m)/2, 43+(43-m)/2)]),
        'v': (58, [d((m, 34), (29, 98)), d((29, 98), (58-m, 34))]), 'x': (56, [d((m, 34), (56-m, 100)), d((56-m, 34), (m, 100))]),
        'w': (88, [d((m, 34), (25, 98)), d((25, 98), (44, 36)), d((44, 36), (63, 98)), d((63, 98), (88-m, 34))]),
        'y': (58, [d((m, 34), (30, 98)), d((58-m, 34), (18, 130))]), 'z': (52, [d((2, 34+m), (50, 34+m)), d((47, 34+m), (5, b)), d((2, b), (50, b))]),
        'k': (54, [d((m, 0), (m, 100)), d((49, 34), (m, 74)), d((22, 62), (50, 100))]),
        'f': (40, [d((38, m), (32, m))+arc(32, 18+m, 18, 270, 180)+d((14, 18+m), (14, 100)), d((0, 34+m), (36, 34+m))]),
        '.': (t, [d((m, 100-t*1.2), (m, 100))]), ',': (t, [d((m, 100-t*1.2), (m-3, 116))]), '·': (t, [d((m, 60), (m, 60+t*1.2))]),
        '-': (34, [d((0, 62), (34, 62))]), '?': (56, [arc(28, 28, 28-m, 190, 420)+d((37, 48), (28, 70)), d((28, 100-t*1.2), (28, 100))]),
        '(': (24, [arc(50, 50, 50-m, 215, 145, 66)]), ')': (24, [arc(-26, 50, 50-m, -35, 35, 66)]), '’': (t, [d((m+2, 0), (m-2, 22))]),
        'l': (t, [d((m, 0), (m, 100))]), 'i': (t, [d((m, 34), (m, 100)), point(m)]),
        'j': (28, [d((28-m, 34), (28-m, 108))+arc(28-m-20, 108, 20, 0, 100), point(28-m)]),
        't': (42, [d((14, 10), (14, 80))+arc(14+20-m, 80, 20-m, 180, 75), d((0, 34+m), (40, 34+m))]),
    }
    return g


def largeur(mot, h, t=13, blanc=25):
    g = alphabet(t)
    return (sum(g[c][0]+blanc for c in mot)-blanc)*h/100


def ecrire(mots, t=13, blanc=25):
    """Un masque lisse. `mots` : (texte, x, y du haut, hauteur) ou (texte, (cx, cy, rayon), angle du milieu, hauteur)."""
    z = 3*E
    im = Image.new('L', (L*z, H*z)); D = ImageDraw.Draw(im)
    g = alphabet(t)
    for mot, a, b, h in mots:
        k, x, w = h/100, 0, largeur(mot, h, t, blanc)
        for c in mot:
            for pts in g[c][1]:
                if isinstance(a, tuple):                                # le long d'un cercle
                    def X(p, x=x):
                        q, R = math.radians(b-90)+((x+p[0])*k-w/2)/a[2], a[2]+(50-p[1])*k
                        return (a[0]+R*math.cos(q))*z, (a[1]+R*math.sin(q))*z
                else:
                    def X(p, x=x):
                        return (a+(x+p[0])*k)*z, (b+p[1]*k)*z
                tracer(D, pts, t, X, k*z)
            x += g[c][0]+blanc
    return np.asarray(im.resize((L*E, H*E), Image.LANCZOS))/255.


def teindre(s, c, k):
    s.im += (rvb(c)-s.im)*np.asarray(k)[..., None]


def pave(s, x, y, w, h, c, k=1.):
    """Un rectangle calé sur les pixels du jeu."""
    v = s.im[y*E:(y+h)*E, x*E:(x+w)*E]
    v += (rvb(c)-v)*k


def tour(lignes, sel):
    """Chaque choix est un étage de la grande tour ; sa fenêtre s'allume."""
    h = 3.7 if any(v for _, v in lignes) else 5
    ys = [43, 55, 67, 79]

    def fond(s):
        m = [(n, 74, y+(5-h)/2, h) for (n, _), y in zip(lignes, ys)]
        v = [(v, 115.5-largeur(v, h), y+(5-h)/2, h) if v else None for (_, v), y in zip(lignes, ys)]
        s.feux = [q for q in s.feux if q[:2] != (78, 64)]                # l'ancienne lampe passerait dans les mots
        repos = [q for i in range(4) if i != sel for q in (m[i], v[i]) if q]
        actif = [q for q in (m[sel], v[sel]) if q]
        a = ecrire(actif, 15)
        teindre(s, '#c9cbd2', ecrire(repos)*.86)
        teindre(s, '#ff9d45', np.clip(flou(a, 1.6*E)*1.5, 0, .55))
        teindre(s, '#fff0cc', a)
        for i, y in enumerate(ys):
            on = i == sel
            for x in (68, 70):
                pave(s, x, y, 1, 5, '#ffd58c' if on else '#2f3240', 1 if on else .75)
            if on:
                f = np.exp(-(((s.x-70)/6)**2+((s.y-y-2.5)/5)**2)*1.6)
                teindre(s, '#ffb161', f*.55)
                for x in (68, 70):
                    pave(s, x, y, 1, 5, '#ffe7b0')
    return dict(fond=fond)


def roche(lignes, sel, lampe=None):
    """Les choix sont gravés dans la corniche, sous ses pieds ; la lanterne se plante au-dessus du choix.
    `lampe` : sa position pendant qu'elle glisse d'un choix à l'autre."""
    h = 3.7
    ws = [largeur(n, h) for n, _ in lignes]
    blanc = (110-sum(ws))/3
    xs = [10+sum(ws[:i])+blanc*i for i in range(4)]
    centres = [x+w/2 for x, w in zip(xs, ws)]
    cx = centres[sel]
    lx = cx if lampe is None else np.interp(lampe, range(4), centres)

    def devant(s):
        noir = s.im.sum(2) < 95
        f = np.exp(-(((s.x-lx-.5)/20)**2+((s.y-143)/13)**2)*1.5)
        teindre(s, '#a8582c', f*noir*.55)                               # la lanterne éclaire la pierre
        teindre(s, '#7f8aa3', ecrire([(n, x, 149, h) for i, ((n, _), x) in enumerate(zip(lignes, xs)) if i != sel]))
        n, v = lignes[sel]
        a = ecrire([(n, xs[sel], 149, h)]+([(v, cx-largeur(v, 3.2)/2, 155.6, 3.2)] if v else []), 15)
        teindre(s, '#ff9d45', np.clip(flou(a, 1.4*E)*1.2, 0, .4))
        teindre(s, '#ffe9bd', a)
    return dict(devant=devant, lanterne=int(lx))


def anneau(lignes, sel):
    """Un cadran : les choix tournent autour du soleil, celui du haut est choisi. `sel` peut être entre deux choix."""
    astre, R, pas = (208, 68), 37.2, 58

    def fond(s):
        q = np.degrees(np.arctan2(s.x-astre[0], astre[1]-s.y))
        ray = np.hypot(s.x-astre[0], s.y-astre[1])
        f = np.exp(-((ray-43)/3.2)**2)*np.exp(-(q/24)**4)
        teindre(s, '#ff9a3c', f*.62*(1-abs(sel-round(sel))))             # le morceau d'anneau du haut s'embrase
        for i, (n, v) in enumerate(lignes):
            o = (i-sel+1.5) % 4-1.5                                     # 0 en haut ; il s'efface avant de passer de l'autre côté
            haut = max(0, 1-abs(o))
            m = ecrire([(n, (*astre, R), o*pas, 3.7+.9*haut)], 13+4*haut)*min(1, (o+1.5)*2, (2.5-o)*2)
            teindre(s, '#3d717b', m*(1-haut)*.9)
            teindre(s, '#0c4553', m*haut)
            if v and haut > .5:                                         # la valeur s'écrit dans le soleil
                teindre(s, '#176f7e', ecrire([(v, astre[0]-largeur(v, 12, 9)/2, 48, 12)], 9)*(2*haut-1))
    return dict(fond=fond)


ESSAIS = dict(tour=tour, roche=roche, anneau=anneau)


def peindre(a):
    nom, page, sel, chemin = a
    immensite.composer('aube', **ESSAIS[nom](page, sel)).save(chemin)


if __name__ == '__main__':
    D = Path(sys.argv[1]); D.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(peindre, [(n, p, i, D/f'menu-{n}-{q}.png') for n in ESSAIS for q, p, i in (('accueil', ACCUEIL, 0), ('reglages', REGLAGES, 0))]))
