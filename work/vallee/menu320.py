"""Le Lagon du menu, repeint au format du jeu (320 × 180) avec les bâtiments de la Ligne.

Principe des grandes tours : des dalles aveugles, presque nues. Toute la machinerie tient dans
les failles entre les dalles, dans des conduites d'un pixel et des passerelles minuscules.
La brume, les lueurs et la neige sont animées par lagon.js, entre les couches exportées ici.

    python vallee/menu320.py        (depuis work/, écrit dans vallee/menu320/)
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

import batir
from trame import CHAUDS, EMAIL, EMAIL_M, FEU, FEU_C, FEU_O, Toile, VIDE, bruit

# La rampe du jeu, de nuit. Les numéros gardent leur sens : 0 le plus proche, 12 la neige au jour.
NUIT = ['#050a17', '#091223', '#0e1a30', '#15253e', '#1e334f', '#2a4462', '#3b5877', '#527190',
        '#7290aa', '#98b3c7', '#bdd2df', '#dcebf2', '#f8fdff']
# Brume prise dans la lumière d'une lanterne, du bord vers le feu.
LUEURS = ['#4d5f78', '#8a7672', '#c39468']
TEINTES = np.array([[int(c[i:i+2], 16) for i in (1, 3, 5)] for c in NUIT+CHAUDS+LUEURS], np.uint8)
L, HT = 320, 180
DOSSIER = Path(__file__).resolve().parent/'menu320'
# Lanternes, des plus lointaines aux plus proches : écart au centre, pied, hauteur.
RANGS = [[(34, 153, 12), (53, 155, 17)], [(83, 160, 27)], [(131, 170, 45)]]


def machines(t, x, y, w, h, g, clair=5, feux=.02):
    """Une faille remplie de machines : découpe récursive, un ton d'écart, quelques voyants."""
    r = np.random.default_rng(g)
    t.boite(1, x, y, w, h)

    def couper(a, b, l, k, n):
        if n and (l > 5 or k > 5) and l > 2 and k > 2:
            if k > l*.8 or l < 6:
                q = int(r.integers(2, max(3, k-1)))
                couper(a, b, l, q, n-1); couper(a, b+q, l, k-q, n-1)
            else:
                q = int(r.integers(2, max(3, l-1)))
                couper(a, b, q, k, n-1); couper(a+q, b, l-q, k, n-1)
            return
        c = int(r.choice([1, 2, 2, 2, 3]))
        t.boite(c, a, b, l, k)
        t.boite(min(clair, c+2) if r.random() < .25 else c+1, a, b, l, 1)
        t.boite(1, a+l-1, b, 1, k)
        if l >= 4 and k >= 4 and r.random() < .6:                  # grille, persiennes
            for q in range(b+2, b+k-1, 2):
                t.boite(max(0, c-1), a+1, q, l-3, 1)
        if r.random() < feux*l:
            t.boite(FEU if r.random() < .7 else FEU_O, a+l//2, b+k//2, 1, 1)
    for v in range(y, y+h, 24):
        couper(x, v, w, min(24, y+h-v), 6)


def masse(t, pts, c, g, jour=2):
    """Un grand volume nu. Un seul ton, un filet de jour sur l'arête : la silhouette fait tout."""
    m = t.masque(pts)
    x, y = t.grille()
    bord = np.where(m.any(1), m.argmax(1), 0)[:, None]+t.l
    t.a[m] = c
    t.a[m & (x == bord)] = c+jour
    return m


def plaque(t, x, y, w, h, c, g):
    """Une dalle de cuirasse : un ton d'écart, un joint en bas, aucun cadre."""
    r = np.random.default_rng(g)
    t.boite(c, x, y, w, h)
    t.boite(c-1 if c > 3 else c, x, y+h-1, w, 1)
    t.boite(c-2, x, y+h, w, 1)
    t.boite(c+1, x, y, w, 1)
    for _ in range(w*h//260):
        a, b = x+int(r.integers(1, max(2, w-6))), y+int(r.integers(2, max(3, h-9)))
        q = r.random()
        if q < .45:
            t.boite(c-1, a, b, int(r.integers(2, 6)), 1)
        elif q < .8:
            t.boite(c-1, a, b, 1, int(r.integers(3, 9)))
        else:
            t.boite(c-2, a, b, 2, 1); t.boite(c+1, a, b+1, 2, 1)


def tuyau(t, pts, c=5, ombre=1):
    t.trait(ombre, [(x+1, y) for x, y in pts], 1)
    t.trait(c, pts, 1)


def bride(t, x, y, c=6):
    """Un tuyau ne s'arrête jamais net : une bride l'attache au mur ou le ferme."""
    t.boite(c, x-1, y, 3, 1); t.boite(1, x-1, y+1, 3, 1)


def passerelle(t, x, y, l, c=5, garde=True):
    """Un pixel de tablier, un garde-corps de trois : un homme y serait un point."""
    t.boite(c, x, y, l, 1)
    t.boite(1, x, y+1, l, 1)
    if garde:
        t.boite(c-1, x, y-3, l, 1)
        for i in range(x, x+l, 3):
            t.boite(c-1, i, y-2, 1, 2)
        # Potelet de bout, et une console qui rend le poids au mur.
        t.boite(c, x, y-3, 1, 5)
        t.trait(3, [(x+l//2, y+2), (x+l-1, y+2+l//3)], 1)


def corniche(t, x, y, l):
    t.boite(5, x, y, l, 1); t.boite(3, x, y+1, l, 1); t.boite(2, x+2, y+2, l, 1)
    t.boite(5, x, y, 2, 3); t.boite(3, x+1, y+3, 2, 1)          # retour d'angle


def faille(t, x, y, w, h, g, clair=5, feux=.013):
    """Une coupure verticale entre deux joues : c'est là que vit la machine."""
    machines(t, x, y, w, h, g, clair, feux)
    t.boite(4, x-1, y, 1, h)
    t.boite(4, x+w, y, 1, h)


def tour_ouest():
    """Le grand puits. Il sort du cadre ; son côté éclairé regarde la passe (à gauche ici, retourné ensuite)."""
    t = Toile(-34, -12, 130, HT+10)
    # Fût, chambre en encorbellement, fût, souche évasée.
    masse(t, [(23, -12), (110, -12), (110, 30), (23, 30)], 3, 1)
    masse(t, [(18, 66), (110, 66), (110, 124), (18, 124)], 3, 2)
    masse(t, [(13, 112), (110, 112), (110, 190), (-6, 190), (0, 152), (7, 128)], 3, 3)
    masse(t, [(9, 22), (12, 18), (110, 18), (110, 70), (22, 70), (9, 58)], 3, 4)
    t.forme(2, [(10, 59), (22, 70), (110, 70), (110, 67), (24, 67), (13, 59)])
    for a, b, w, h, c in ((26, -12, 12, 26, 4), (54, -12, 30, 24, 4), (14, 24, 20, 25, 4), (51, 21, 16, 41, 4), (21, 74, 11, 27, 4),
                          (52, 71, 18, 26, 4), (14, 134, 15, 24, 4), (52, 128, 22, 30, 4)):
        plaque(t, a, b, w, h, c, a*7+b)
    faille(t, 40, -12, 10, 30, 5)
    faille(t, 38, 20, 10, 48, 15)
    faille(t, 34, 70, 15, 46, 6)
    faille(t, 31, 118, 18, 70, 7)
    machines(t, 12, 51, 58, 6, 8, 5, .008)
    corniche(t, 7, 18, 90)
    corniche(t, 11, 116, 90)
    # Conduites extérieures : fines, longues, coudées, tenues par des pattes.
    tuyau(t, [(17, -12), (17, 14)], 5)
    tuyau(t, [(4, -12), (4, 78), (9, 83), (9, 126)], 6)
    tuyau(t, [(0, 28), (0, 70), (4, 74)], 5)
    tuyau(t, [(9, 28), (0, 28)], 5)
    for y, l in ((-4, 19), (6, 19), (34, 5), (46, 5), (88, 9), (100, 9), (110, 9)):
        t.boite(4, 4 if y < 80 else 9, y, l, 1)
    tuyau(t, [(29, 26), (29, 38), (25, 42), (25, 50)], 5, 2)
    tuyau(t, [(61, 74), (61, 92), (56, 97), (56, 116)], 5, 2)
    tuyau(t, [(24, 78), (24, 108)], 5, 2)
    tuyau(t, [(-4, 122), (-4, 190)], 5)
    for y in range(128, 170, 11):
        t.boite(4, -4, y, 7, 1)
    # Passerelles et poutres qui dépassent dans le vide.
    passerelle(t, -9, 58, 19, 6)
    passerelle(t, -3, 94, 22, 6)
    t.boite(5, -14, 97, 33, 1)
    t.trait(3, [(4, 100), (17, 110)], 1)
    passerelle(t, -14, 133, 20, 6)
    for x, y, h in ((-9, 58, 12), (-14, 97, 11), (-14, 133, 8)):
        t.boite(4, x, y-h, 1, h)
        t.boite(EMAIL, x, y-h-1, 1, 1)
    for x, y in ((17, 13), (9, 83), (9, 115), (4, 40), (61, 74), (56, 115), (24, 78), (24, 107), (29, 26), (25, 49)):
        bride(t, x, y)
    # Un étage encore habité.
    for i in range(4):
        t.boite(0, 53+i*4, 82, 2, 4)
        t.boite(0, 53+i*4, 89, 2, 4)
    t.boite(FEU_O, 57, 89, 2, 4); t.boite(FEU, 57, 90, 2, 2)
    signe(t, 59, 40, 24, True)
    t.neige(3, 1, 10, 8)
    return t


def signe(t, x, y, h, actif):
    w = max(2, h//6)
    t.boite(1, x-w-2, y-h//2-3, 2*w+5, h+7)
    t.boite(5, x-w-2, y+h//2+4, 2*w+5, 1)
    t.forme(7 if actif else 4, [(x, y-h//2), (x+w, y), (x, y+h//2), (x-w, y)])
    t.forme(2, [(x, y-h//2+4), (x+w-2, y), (x, y+h//2-4), (x-w+2, y)])
    if actif:
        t.boite(11, x, y-h//4, 1, h//2)


def tour_est():
    """La jumelle rompue. Le haut tient encore en surplomb ; dessous, l'arrachement montre les étages."""
    t = Toile(-34, -12, 130, HT+10)
    r = np.random.default_rng(23)
    masse(t, [(30, 40), (110, 40), (110, 190), (30, 190)], 3, 11)
    masse(t, [(14, 124), (110, 124), (110, 190), (4, 190), (8, 150)], 3, 13)
    masse(t, [(6, -12), (110, -12), (110, 46), (6, 46)], 3, 12)
    for a, b, w, h, c in ((9, -12, 18, 28, 4), (12, 22, 15, 20, 4), (45, -12, 14, 48, 4), (33, 82, 11, 32, 4), (58, 78, 18, 30, 4),
                          (18, 134, 16, 26, 4), (56, 130, 22, 30, 4)):
        plaque(t, a, b, w, h, c, a*5+b)
    faille(t, 31, -12, 11, 58, 31)
    faille(t, 46, 60, 10, 62, 32)
    faille(t, 38, 126, 15, 64, 34)
    # L'arrachement : planchers, armatures, vide entre les étages.
    machines(t, 30, 46, 60, 22, 33, 5, .006)
    for x in range(6, 92):
        if x < 32:
            b = 47+int(3+5*abs(bruit(x/5, 0, 3))+4*abs(bruit(x/2, 0, 4))+(x-6)*.3)
        else:
            b = 54+int(3*abs(bruit(x/4, 0, 5)))
        t.boite(2 if x % 5 else 3, x, 44, 1, b-44)
        if x < 34 and r.random() < .45:
            t.boite(2, x, b, 1, int(r.integers(2, 15)))
    t.boite(4, 6, 44, 60, 1)
    for y, l in ((58, 6), (64, 13), (71, 8), (77, 3)):
        t.boite(5, 30-l, y, l+40, 1); t.boite(1, 30-l, y+1, l+40, 1)
        t.boite(3, 30-l, y+2, 1, int(r.integers(2, 6)))
    corniche(t, 12, 122, 90)
    # Conduites coupées, câbles rendus au vide.
    tuyau(t, [(1, -12), (1, 36)], 6)
    tuyau(t, [(-3, -12), (-3, 18), (-7, 22), (-7, 30)], 5)
    for y in range(-6, 36, 10):
        t.boite(4, -3, y, 9, 1)
    tuyau(t, [(25, 80), (25, 108), (18, 115), (18, 122)], 6)
    for y in (86, 96, 106):
        t.boite(4, 25, y, 5, 1)
    tuyau(t, [(1, 134), (1, 190)], 5)
    tuyau(t, [(66, 84), (66, 100), (72, 106), (72, 122)], 5, 2)
    for x, y in ((1, 35), (-7, 29), (25, 80), (18, 121), (66, 84), (72, 121)):
        bride(t, x, y)
    for x, y, h in ((9, 50, 24), (13, 52, 10), (21, 56, 17), (-7, 30, 15), (25, 58, 12)):
        t.boite(3, x, y, 1, h)
    passerelle(t, -9, 10, 15, 6)
    passerelle(t, 10, 99, 20, 6)
    t.boite(5, 2, 102, 28, 1)
    passerelle(t, -6, 138, 16, 6)
    for x, y, h in ((-9, 10, 10), (2, 102, 13), (-6, 138, 8)):
        t.boite(4, x, y-h, 1, h)
        t.boite(EMAIL if x > -9 else EMAIL_M, x, y-h-1, 1, 1)
    signe(t, 59, 18, 24, False)
    t.neige(3, 1, 10, 8)
    return t


def geante(t, x, w, haut, g, sens):
    """Une masse pâle au loin : rien qu'une silhouette, trois plaques et des conduites d'un pixel."""
    r = np.random.default_rng(g)
    s = Toile(-60, -20, L+60, HT)
    s.volume([(x-w, 160), (x-w, 98), (x-w+3, 94), (x-w+3, haut), (x+w-4, haut), (x+w-4, 60), (x+w, 64), (x+w, 160)],
             (6, 5, 5) if sens > 0 else (5, 5, 6), (.2, .75), g)
    if haut > 0:                                                  # couronnement en gradins, parapet, mât
        s.boite(5, x-w+7, haut-3, 2*w-15, 3); s.boite(5, x-3, haut-7, 9, 4)
        s.boite(7, x-w+7, haut-4, 2*w-15, 1); s.boite(7, x-3, haut-8, 9, 1)
        s.boite(4, x+3, haut-20, 1, 12); s.boite(4, x+1, haut-15, 5, 1); s.boite(EMAIL_M, x+3, haut-21, 1, 1)
    for _ in range(6):
        a, b = x-w+3+int(r.integers(0, 2*w-12)), haut+int(r.integers(0, 120))
        s.boite(int(r.choice([5, 6, 6])), a, b, int(r.integers(5, 14)), int(r.integers(9, 30)))
    for q in (-w-3, w+2):
        s.boite(4, x+q, haut, 1, 60); s.boite(4, x+q, 78, 1, 90)
        for y in range(max(0, haut)+8, 150, 23):
            s.boite(4, min(x+q, x+q+(3 if q < 0 else -3)), y, 4, 1)
    s.boite(4, x-2, haut, 1, 170); s.boite(6, x-1, haut, 1, 170)
    for y, a, l in ((46, -w-9, 14), (84, w-6, 17), (112, -w-7, 2*w+16)):
        s.boite(4, x+a, y, l, 1)
    for a, y in ((-w-9, 46), (w+10, 84)):
        s.boite(4, x+a, y-7, 1, 7); s.boite(EMAIL_M, x+a, y-8, 1, 1)
    s.a[s.a >= 0] = np.where((s.a[s.a >= 0] < 13) & (s.grille()[0][s.a >= 0] < -60), 0, s.a[s.a >= 0])
    s.brume(7, .10, 150, 90, g, 6)
    t.coller(s)


def retourner(t, x):
    """Miroir : le bord éclairé (0) vient en x, le corps part vers la gauche."""
    s = Toile(x-(t.l+t.w)+1, t.t, x-t.l+1, t.t+t.h)
    s.a = t.a[:, ::-1].copy()
    return s


def placer(t, x):
    t.l += x
    return t


def fond():
    t = Toile(0, 0, L, HT)
    x, y = t.grille()
    r = np.random.default_rng(8)
    # Ciel de nuit, plus clair vers la passe. Frontières en tirets, comme en jeu.
    n = 2.1+(y/118)**1.15*4.6+.5*np.exp(-((x-160)/90)**2)*(y/125)+.2*bruit(x/40, y/3, 3)
    c = np.floor(n)
    c += (n-c > .8) & (bruit(x/5, y/1.0, 9) > .15)
    t.a[:] = np.clip(c, 2, 7)
    for _ in range(120):
        a, b = int(r.integers(0, L)), int(r.integers(0, 60))
        t.boite(int(r.choice([5, 6, 7, 7, 9])), a, b, 1, 1)
    # L'anneau de l'éclipse, derrière le nom.
    cx, cy = 160, 48
    d, a = np.hypot(x-cx+.5, y-cy+.5), np.degrees(np.arctan2(y-cy, x-cx))
    t.a[d < 43] = np.maximum(t.a[d < 43], 4)
    t.a[d < 36] = np.maximum(t.a[d < 36], 5)
    t.a[d < 30.5] = 2
    t.a[(d < 30.5) & (y > cy+9+2*bruit(x/9, 0*y, 6))] = 3
    t.a[(d < 30.5) & (y > cy+20+2*bruit(x/7, 0*y, 7))] = 4
    haut = a < 12
    t.a[(np.abs(d-30.5) < .8)] = 5
    t.a[(np.abs(d-30.5) < .9) & ((a < -34) & (a > -146))] = 11
    t.a[(np.abs(d-36) < .5) & haut & ((a+400) % 24 > 3)] = 6
    # Le signe ambré, suspendu dans la couronne.
    t.boite(FEU_O, 160, 9, 1, 19)
    t.forme(FEU, [(160, 11), (162, 18), (160, 25), (158, 18)])
    t.boite(FEU_C, 160, 14, 1, 9)
    return t


def montagnes(t):
    x, y = t.grille()
    xs = np.arange(L)
    for pts, c, g in ((((0, 92), (60, 84), (104, 106), (132, 124), (160, 131), (190, 122), (214, 104), (262, 82), (320, 92)), 6, 3),
                      (((0, 120), (80, 112), (118, 130), (146, 139), (176, 139), (204, 129), (250, 112), (320, 118)), 7, 6)):
        h = np.interp(xs, *zip(*pts))+4*bruit(xs/9, 0*xs, g)+2*bruit(xs/3, 0*xs, g+1)
        pente = np.gradient(np.interp(xs, *zip(*pts))+6*bruit(xs/9, 0*xs, g))
        m = y >= h[None]
        dev = np.clip(xs[None]-.5*(y-h[None]), 0, L-1).astype(int)
        t.a[m] = np.where(pente[dev] < 0, c+1, c)[m]
        t.a[m & (y < h[None]+2)] = c+2


def cite(t):
    # Cité couchée au fond de la passe, presque mangée par l'air.
    for a in ((117, 150, 58, 7, .14, 21), (208, 150, 66, 8, -.24, 24), (131, 150, 30, 6, 0, 25), (187, 150, 34, 6, .12, 27)):
        s = Toile(0, 0, L, HT)
        batir.ruine(s, *a, (6, 6, 5, 4))
        s.brume(6, .25, 146, 50, a[5], 4)
        t.coller(s)


def composer():
    t = fond()
    montagnes(t)
    # Le nom et les choix se posent ici : l'air y reste sombre et calme.
    x, y = t.grille()
    k = np.hypot((x-160)/74, (y-88)/50)+.10*bruit(x/9, y/2.0, 77)
    libre = (y > 60) & (t.a < 13)
    for lim, plafond in ((1.12, 5), (.9, 4)):
        z = libre & (k < lim)
        t.a[z] = np.minimum(t.a[z], plafond+(y[z] > 132))
    cite(t)
    geante(t, 91, 15, -20, 3, -1)
    geante(t, 236, 13, 22, 5, 1)
    # Deuxième rang : les tours-relais du jeu, telles quelles, dans la brume.
    for x, y, h, w, loin, g in ((97, 150, 58, 8, .10, 3), (226, 150, 66, 9, .06, 4)):
        s = Toile(0, -20, L, HT)
        batir.relais(s, x, y, h, w, False, g)
        s.a[(s.a >= 0) & (s.a < 13)] = np.clip(s.a[(s.a >= 0) & (s.a < 13)]-1, 0, 12)
        s.neige(3, 1, 10, 8)
        s.brume(7, loin, 150, 54, g, 4)
        t.coller(s)
    # Câbles de la Ligne entre les masses.
    for a, b, c in (((72, 58), (96, 96), 8), ((227, 88), (246, 30), 9), ((72, 62), (96, 100), 9)):
        t.cable(3, a, b, c)
    sol(t)
    couches = {'fond': t}
    g = retourner(tour_ouest(), 80)
    d = placer(tour_est(), 238)
    c = Toile(0, 0, L, HT)
    for s in (g, d):
        c.coller(s)
    couches['tours'] = c
    for i, rang in enumerate(RANGS):
        c = Toile(0, 0, L, HT)
        for dx, y, h in rang:
            for q in (-1, 1):
                borne(c, 160+q*dx, y, h)
        couches[f'rang{i}'] = c
    return couches


def sol(t):
    """La neige du Lagon. La brume la couvre presque : elle reste simple et sombre."""
    x, y = t.grille()
    xs = np.arange(L)
    for i, (y0, p, haut, crete) in enumerate(((147, 13, 5, 7), (152, 12, 6, 8), (160, 10, 5, 7), (169, 12, 4, 5), (176, 9, 3, 4))):
        h = np.rint(y0-p*((xs-160)/160)**2+1.6*(np.sin(xs*.05+i*2)+.4*np.sin(xs*.14-i)))[None]
        t.a[y >= h] = haut
        t.a[(y > h+5+2*bruit(x/16, y/2.0, 40+i))] = haut-1
        t.a[y == h] = crete


def borne(t, x, y, h):
    w = max(1, h//8)
    t.volume([(x-w-(h > 9), y+2), (x-w, y-h), (x+w, y-h), (x+w+(h > 9), y+2)], (5, 3, 1), graine=h)
    t.boite(2, x-w-1, y-h, 2*w+3, 1)
    t.boite(11, x-w-1, y-h-1, 2*w+3, 1)
    k = max(1, h//4)
    t.boite(FEU_O, x-(w > 1), y-h+2, 1+2*(w > 1), k+(h > 9))
    t.boite(FEU_C if h > 9 else FEU, x, y-h+2, 1, k)
    if h > 12:
        t.boite(1, x-w, y-h//2, 2*w+1, 1)
        t.boite(5, x-w, y-h//2+1, 2*w+1, 1)


def exporter():
    """Une image par couche : le rouge porte le numéro de couleur (× 8), le vide est transparent."""
    DOSSIER.mkdir(exist_ok=True)
    for nom, t in composer().items():
        plein = t.a != VIDE
        im = np.zeros((t.h, t.w, 4), np.uint8)
        im[plein, 0] = t.a[plein]*8
        im[plein, 3] = 255
        Image.fromarray(im).save(DOSSIER/f'{nom}.png', optimize=True)
    (DOSSIER/'menu.json').write_text(json.dumps(dict(teintes=TEINTES.tolist(), couches=list(composer()), rangs=RANGS)))


if __name__ == '__main__':
    exporter()
