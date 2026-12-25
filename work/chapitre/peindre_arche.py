"""L'Arche, premières ruines (docs/direction-decors.md, « L'Arche »).

    python chapitre/peindre_arche.py [plan …]        (depuis work/, écrit dans chapitre/peint/)

Une chaussée des anciens, posée sur une mer de brume. Une enfilade d'arches la traverse, chacune plus grande que la précédente,
toutes tournées vers la Couronne : on passe sous la première, et à cet endroit exact elles s'emboîtent.
Repère du lieu : x, y comptés en pixels de l'image depuis son origine ; `lieu()` les remet dans le monde.
Un plan lointain qui glisse de f se peint tel qu'on le voit depuis l'axe des arches, puis `vue()` le met à sa place.
"""
import json
import math
import sys

import numpy as np
from PIL import Image

import peindre_village as V
from peindre_village import (CREUX, JOUR, NEIGE, NEIGE_O, OMBRE, REFLET, alea, bruit, enneiger, etage, ronger, rvb, signe)
from peindre_village import maconner as pan
from trame import Toile, VIDE

AMBRE_O, AMBRE, AMBRE_C, HERBE_O, HERBE, ROUILLE = range(6, 12)
EXTRAS = ['#7a5a3c', '#e8a552', '#ffe3a6', '#1c2a2b', '#46585a', '#4d4744']
AIR = '#d9e2e0'
OX, OY = 3260, -56                                                       # l'origine du lieu, en pixels
AXE = 705                                                                # où les arches s'alignent : devant la terrasse, encore sous l'Arche
MILIEU = 792                                                             # le milieu de l'Arche elle-même
#          creux, ombre, jour, reflet, neige, neige à l'ombre
TONS = {
    'a_couronne': ['#aebfc3', '#b3c3c6', '#bccacb', '#f4f4ea', '#fbf9ee', '#cfd9d7'],
    'a_loin':   ['#a9bac0', '#afbfc4', '#b8c7ca', '#c7d3d3', '#dbe4e1', '#cbd6d5'],
    'a_cite':   ['#94a8b0', '#9eb1b8', '#a9bbc0', '#bdcccd', '#d9e3e0', '#c2cfcf'],
    'a_trois':  ['#8ca2ab', '#97abb3', '#a3b6bb', '#b9c9cb', '#dae4e1', '#bfcdce'],
    'a_deux':   ['#6b838e', '#788f99', '#879ca4', '#a5b8bc', '#d6e1df', '#afc0c3'],
    'a_une':    ['#445a66', '#526874', '#617782', '#879ca3', '#cfdbda', '#97abb0'],
    'a_proche': ['#263842', '#314550', '#3d525d', '#617782', '#c4d2d2', '#80959c'],
    'a_ruine':  ['#1c2a32', '#2e414b', '#40555f', '#768e95', '#dde7e5', '#8fa4aa'],
    'a_sol':    ['#111a21', '#1b2830', '#283841', '#536a73', '#e6eeeb', '#9db1b6'],
    'a_bete':   ['#1b272f', '#2f414c', '#435863', '#8aa2a9', '#e2eae8', '#9db1b6'],
    'a_voute':  ['#0b1217', '#101920', '#17232a', '#263740', '#6f858c', '#33454d'],
}
V.PLANS['a_perdues'], V.TONS['a_perdues'] = V.PLANS['arriere'], V.TONS['arriere']
# Glissement, et hauteurs d'écran entre lesquelles le pied du plan se fond dans la brume.
PLANS = {'a_perdues': V.PLANS['arriere'][:3], 'a_couronne': (.06, .02, (118, 176)), 'a_loin': (.1, .04, (70, 150)), 'a_cite': (.2, .08, (96, 168)), 'a_trois': (.17, .07, (92, 176)), 'a_deux': (.3, .13, (104, 198)),
         'a_une': (.5, .28, (120, 226)), 'a_proche': (.75, .6, (138, 236)), 'a_ruine': (1, 1, (190, 290)), 'a_sol': (1, 1, (190, 290)), 'a_voute': (1.35, .12, None), 'a_bete': (1, 1, None)}
FEUX, HERBES, FILS = [], [], []


# ---- Repères --------------------------------------------------------------------------------
def vue(nom, l, r, h=-90, b=300):
    """Une toile où l'on peint à l'écran : x = 0 au milieu de l'image quand on est dans l'axe, y = hauteur d'écran depuis la rive."""
    return Toile(l, h, r, b)


def placer(nom, t):
    fx, fy, _ = PLANS[nom]
    if nom == 'a_bete':
        return
    if nom in ('a_ruine', 'a_sol'):
        t.l += OX; t.t += OY
    else:
        t.l += round(fx*(OX+AXE)); t.t += -119-round(90*fy)


# ---- Facture --------------------------------------------------------------------------------
def lisere(t, dx, ton=REFLET, part=.7, g=1, dans=None, dy=0):
    """Le jour vient de la Couronne : il accroche les bords tournés vers elle, par morceaux."""
    p = t.a != VIDE; v = np.roll(p, (-dy, -dx), (0, 1)); gx, gy = t.grille()
    k = p & ~v & (bruit(gx/7., gy/11., g) > 1-2*part) & (t.a != NEIGE) & (t.a != NEIGE_O)
    t.a[k if dans is None else k & dans] = ton


def ellipse(gx, gy, cx, cy, a, b):
    return ((gx+.5-cx)/a)**2+((gy+.5-cy)/b)**2


def corde(t, ton, a, b, creux=0, ep=1):
    t.cable(ton, a, b, creux, ep)


def pendre(t, x, y, l, g, ton=OMBRE):
    """Une racine ou un fer qui pend : il ondule un peu, il s'amincit."""
    r = alea(g); u = x; f = r.uniform(-.12, .12)
    for q in range(l):
        if q % 5 == 4 and r.random() < .55:
            f = r.uniform(-.5, .5)
        u += f*.6; t.boite(ton, u, y+q, 2 if q < l*.3 and l > 16 else 1, 1)


def glacons(t, x0, x1, y, g, part=.35, maxi=9):
    r = alea(g)
    for x in range(round(x0), round(x1), 2):
        if r.random() < part:
            h = int(r.integers(2, maxi)); t.boite(NEIGE_O, x, y, 1, h); t.boite(NEIGE, x, y, 1, h//2)


# ---- L'enfilade --------------------------------------------------------------------------------
def grande(t, cx, yc, ri, ep, g, casse, tours, fin=0, detail=1, bas=300):
    """Une arche entière : deux piles qui montent en tours plus larges en tête, un cintre brisé, une clef percée du signe.
    yc : naissance du cintre ; ri : demi-ouverture ; tours : hauteur de chacune au-dessus de la naissance."""
    gx, gy = t.grille(); r = alea(g); re = ri+ep; b = ri*.98; be = b+ep*.86
    # Les piles et leurs tours, étage par étage.
    s = Toile(t.l, t.t, t.l+t.w, t.t+t.h)
    for d, H in zip((-1, 1), tours):
        c = cx+d*(ri+ep*.5); w = ep*.5; y = yc
        etage(s, c-w, c+w, yc, bas, g+d, 'nu', .5+.18*d); y0 = yc
        hauteurs = []
        while y0 > yc-H:
            h = int(r.integers(max(5, int(ep*.35)), max(7, int(ep*.95)))); hauteurs.append(h); y0 -= h
        y0 = yc
        for i, h in enumerate(hauteurs):                                     # corniche, fût, corniche : la même langue que toutes les ruines
            e = w*(1.12 if i % 3 == 0 else .82 if i % 3 == 1 else 1.0)+(i*ep*.035); etage(s, c-e, c+e, y0-h, y0, g+31*i+d, ('nu', 'fut', 'arcs', 'trous')[(i+(d > 0)) % 4] if ep > 13 else 'nu', .5+.18*d); y0 -= h
        for v in range(yc+int(ep*1.1), bas, max(12, int(ep*1.7))):             # des ceintures, de plus en plus rares
            s.boite(OMBRE, c-w-1, v, 2*w+2, 2); s.boite(REFLET, c-w-1, v-1, w*(1.1 if d < 0 else .6), 1)
    ronger(s, g+3, ep/24.)
    # Le cintre, d'un seul élan, brisé en un endroit.
    o, q = ellipse(gx, gy, cx, yc, ri, b), ellipse(gx, gy, cx, yc, re, be); a = np.degrees(np.arctan2(gy+.5-yc, gx+.5-cx)) % 360
    an = (o >= 1) & (q < 1+.05*bruit(a/7, 0*a, g)) & (gy < yc+2); u, w = casse; z = 1.8*bruit(gx/4., gy/4., g+8)*(9/ri**.5)
    an &= ~((a+z > u) & (a+z < w)); s.a[an] = JOUR; s.a[an & (a > 262+4*z)] = OMBRE
    pas = 180/(9+2*round(ri/16)); s.a[an & (((a-180) % pas) < 60/ri) & (np.floor((a-180)/pas) % 3 != 1)] = CREUX
    k = an & (np.abs(q-.80) < .03) if ep > 14 else an & False; s.a[k] = OMBRE
    s.a[an & (o < 1+3.4/ri)] = REFLET
    # La clef.
    if not u < 270 < w:
        h = ep*.95; s.forme(JOUR, [(cx-h*.62, yc-be-h*.42), (cx+h*.62, yc-be-h*.42), (cx+h*.42, yc-b+h*.32), (cx-h*.42, yc-b+h*.32)]); s.forme(OMBRE, [(cx+1, yc-be-h*.42), (cx+h*.62, yc-be-h*.42), (cx+h*.42, yc-b+h*.32), (cx+1, yc-b+h*.32)])
        s.boite(REFLET, cx-h*.62, yc-be-h*.42, h*.9, 1); v = signe(gx, gy, cx+.5, yc-(b+be)/2, h*.34, h*.66); s.a[v] = VIDE
    # Des claveaux pendent encore à leurs fers, au bord de la cassure.
    for i in range(3 if ep > 20 else 2):
        f = (.1, .82, .4)[i]; an_ = math.radians(u+(w-u)*f); x, y = cx+(ri+ep*(.3, .6, .75)[i])*math.cos(an_), yc+(ri+ep*(.3, .6, .75)[i])*.98*math.sin(an_)+ep*(.75, .5, 1.25)[i]; e = ep*(.27, .2, .15)[i]
        c = math.radians(u-3 if f < .5 else w+3); s.cable(OMBRE, (cx+(ri+ep*.5)*math.cos(c), yc+(ri+ep*.5)*.98*math.sin(c)), (x, y-e*.6), ep*.12)
        q = [(x+e*k*math.cos(v), y+e*k*math.sin(v)) for v, k in ((-2.5+i*.4, 1.2), (-1.5+i*.4, .95), (-.6+i*.4, 1.25), (.5+i*.4, 1.), (1.4+i*.4, 1.15), (2.5+i*.4, .9))]
        s.forme(OMBRE, q); s.forme(JOUR, [q[0], q[1], (x, y), q[5]])
    enneiger(s, g+5, 3 if ep > 26 else 2 if ep > 12 else 1); lisere(s, 1, REFLET, .55, g+6, gx < cx-ri+2); lisere(s, -1, REFLET, .3, g+7, (gx > cx+ri-2) & (gy > yc))
    t.coller(s)


def a_perdues():
    """Les dernières maisons du Village, chacune seule sur la pente, de plus en plus loin l'une de l'autre."""
    t = Toile(1500, -260, 2040, 210); r = alea(240); xs = np.arange(t.l, t.l+t.w); H = V.colline; sol_ = np.rint(H(xs)+1.2*bruit(xs/6, 0*xs, 8)).astype(int)
    for x in (1508, 1532, 1546, 1622, 1640, 1712, 1790, 1806, 1880, 1960):
        V.sapin(t, x, int(H(x))+2, int(r.integers(20, 44)), OMBRE if r.random() < .5 else JOUR, x+900)
    for i, (x, w, h, genre, m, q) in enumerate(((1578, 24, 28, 'versant', 'mur_a', 'tui_l'), (1674, 19, 24, 'pignon', 'mur_d', 'ard_l'), (1752, 22, 22, 'coque', 'mur_b', 'cha_l'))):
        V.logis(t, x, int(H(x))+5, w, h, genre, m, q, 1300+11*i, .8)
    V.pente(t, xs, sol_)
    for x in (1500, 1531, 1562, 1624, 1655, 1717):
        z = int(H(x))+34
        for u in (0, 10, 20):
            t.boite(OMBRE, x+u, z-6, 1, 8)
        t.trait(OMBRE, [(x-3, z-4), (x+23, z-4)], 1); t.boite(NEIGE, x-1, z-7, 3, 1)
    return t


def a_couronne():
    """La même Couronne qu'au village, et son mont : c'est elle que toutes les arches regardent."""
    t = vue('a_couronne', -240, 240); gx, gy = t.grille(); cx, cy = 0, 66
    n = 2.4*bruit(gx/8, 0*gx, 3)+1.2*bruit(gx/2.6, 0*gx, 4); ligne = np.interp(gx[0], (-240, -120, -58, -30, -13, -5, 6, 14, 34, 66, 130, 240), (190, 176, 146, 130, 108, 101, 100, 110, 128, 148, 174, 190))
    m = gy >= np.rint(ligne+n[0])[None]; t.a[m] = JOUR; t.a[m & (gx > 2+.35*(gy-100)+6*bruit(gx/9, gy/7, 6))] = OMBRE
    d = np.hypot(gx+.5-cx, gy+.5-cy); a = np.degrees(np.arctan2(gy-cy, gx-cx)) % 360; t.a[d < 22] = REFLET
    k = (d > 28) & (d < 33.5+1.4*bruit(a/9, 0*a, 3)) & ~((a > 40) & (a < 141)) & ~((a > 222) & (a < 227)) & ~((a > 296) & (a < 307)); t.a[k] = JOUR; t.a[k & (d < 29.4)] = NEIGE; t.a[k & (a > 300)] = OMBRE; t.a[k & (np.abs(a % 19-9) < 1)] = OMBRE
    return t


def fut(t, x, w, bas, g, penche=0):
    """Un fût suspendu : le cadre lui coupe la tête, rien n'explique ce qui le tient. Un fil de lumière en tombe parfois."""
    r = alea(g); gx, gy = t.grille(); X = gx-x-penche*(gy-bas); m = (gy < bas) & (np.abs(X) < w); m &= ~((gy > bas-w*.5) & (np.abs(X) > w-(gy-(bas-w*.5))*.8)); t.a[m] = JOUR
    t.a[m & (X > w*.25+1.5*np.round(1.4*bruit(gy/9., 0*gx, g)))] = OMBRE; t.a[m & (X > w*.72)] = CREUX; t.a[m & (X < -w+1)] = REFLET
    for _ in range(max(2, w//5)):
        y = bas-int(r.integers(w, 130)); t.a[m & (gy == y) & (np.abs(X+r.integers(-w, w)*.4) < w*r.uniform(.25, .6))] = OMBRE
    for _ in range(3):
        u = int(r.integers(-w*.6, w*.6)); t.boite(OMBRE, x+u, bas, 1, int(r.integers(3, 12)))


def a_loin():
    t = vue('a_loin', -420, 420)
    for a in ((-172, 21, 62, 31), (-262, 13, 96, 32), (-112, 8, 34, 33), (168, 15, 48, 34), (232, 24, 88, 35), (316, 11, 40, 36), (-340, 17, 44, 37)):
        fut(t, *a)
    return t


def a_cite():
    """La ville d'avant, très bas dans la brume : des tours couchées les unes sur les autres. Rien au milieu, pour laisser l'axe libre."""
    t = vue('a_cite', -640, 640); gx, _ = t.grille()
    for x, w, h, bas, g, j, p in ((-560, 9, 60, 200, 61, .5, .1), (-470, 13, 34, 200, 62, .5, 0), (-412, 7, 70, 200, 63, .5, -.3), (-330, 10, 46, 200, 64, .5, .06), (-268, 14, 74, 200, 65, .5, .42), (-196, 8, 56, 200, 66, .5, 0),
                                  (214, 10, 70, 200, 67, .5, -.34), (268, 14, 40, 200, 68, .5, .04), (330, 8, 76, 200, 69, .5, .5), (396, 12, 52, 200, 70, .5, 0), (470, 8, 66, 200, 71, .5, .2), (548, 13, 36, 200, 72, .5, -.05)):
        V.tour(t, x, w, h, bas, g, j, trous=.25, penche=p)
    return t


def a_trois():
    t = vue('a_trois', -420, 420); grande(t, 0, 92, 44, 15, 703, (322, 338), (52, 40)); return t


def a_deux():
    t = vue('a_deux', -560, 560); grande(t, 0, 100, 74, 25, 704, (214, 236), (58, 84))
    # Plus loin sur les côtés, ce qui reste d'une autre rangée : une pile seule, une pile couchée.
    s = Toile(t.l, t.t, t.l+t.w, t.t+t.h)
    for x, y0, w, g in ((-262, 74, 12, 1), (244, 104, 13, 2), (-430, 96, 14, 3), (420, 66, 11, 4)):
        etage(s, x-w, x+w, y0+22, 300, 720+g, 'nu', .5); etage(s, x-w*.8, x+w*.8, y0+8, y0+22, 730+g, 'arcs'); etage(s, x-w*1.2, x+w*1.2, y0, y0+9, 740+g, 'nu')
    ronger(s, 750, .9); enneiger(s, 751, 2); t.coller(s)
    return t


def a_une():
    t = vue('a_une', -760, 760); grande(t, 0, 116, 112, 42, 705, (292, 322), (104, 66)); s = Toile(t.l, t.t, t.l+t.w, t.t+t.h); gx, gy = t.grille()
    # Un tablier rompu file derrière les piles ; à droite, une pile s'est couchée sur l'autre.
    for x0, x1, y, h in ((-760, -470, 146, 9), (-452, -390, 150, 9), (430, 540, 146, 9), (600, 760, 142, 9)):
        s.boite(JOUR, x0, y, x1-x0, h); s.boite(OMBRE, x0, y+h-3, x1-x0, 3); s.boite(REFLET, x0, y, (x1-x0)*.6, 1)
        for u in range(x0+14, x1-4, 46):
            s.boite(JOUR, u, y+h, 9, 160); s.boite(OMBRE, u+5, y+h, 4, 160); s.forme(OMBRE, [(u-7, y+h), (u+16, y+h), (u+9, y+h+9), (u, y+h+9)])
    ronger(s, 761, .6); enneiger(s, 762, 2); t.coller(s)
    V.tour(t, 300, 19, 40, 300, 763, .5, (9, 17), trous=.3, penche=.36); V.tour(t, -330, 15, 74, 300, 764, .5, (9, 15), trous=.35, penche=-.12)
    # Des câbles, d'une tour à l'autre et vers la brume : ils disent la taille.
    for a, b, c in (((-128, 22), (-350, 82), 16), ((-124, 40), (120, 62), 24), ((130, 58), (372, 52), 14), ((-362, 80), (-760, 40), 26)):
        corde(t, OMBRE, a, b, c)
    # Une fenêtre éclairée, une seule, sur la pile de gauche. Personne ne sait qui.
    t.boite(AMBRE, -134, 134, 2, 3); FEUX.append(['a_une', -133, 135, 13, .5])
    return t


def a_proche():
    """Juste derrière la chaussée : des éboulis noyés dans la brume, des fers, des mâts de la ligne muette."""
    t = vue('a_proche', -1020, 1020); r = alea(80); gx, gy = t.grille()
    s = Toile(t.l, t.t, t.l+t.w, t.t+t.h); n = 15*bruit(gx/64., 0*gx, 81)+7*bruit(gx/19., 0*gx, 82)+2.5*bruit(gx/5., 0*gx, 83); axe = 30*np.exp(-(gx/150.)**2)
    m = gy > 176+n+axe; s.a[m] = OMBRE; s.a[m & (gy < 181+n+axe) & (bruit(gx/5., gy/5., 84) > -.1)] = JOUR
    for _ in range(46):                                                     # dalles plantées de travers
        x = int(r.integers(-1010, 1010)); k = r.uniform(.5, 1.5)*(.55 if abs(x) < 170 else 1); y = 188+n[0, x-t.l]+axe[0, x-t.l]; p = r.uniform(-.7, .7); w, h = r.integers(7, 17)*k, r.integers(12, 34)*k; ux, uy = math.sin(p), -math.cos(p)
        q = [(x-w/2, y+20), (x-w/2+ux*h, y+uy*h), (x+w/2+ux*h, y+uy*h+w*.25), (x+w/2, y+20)]; s.forme(OMBRE, q); s.forme(JOUR, [q[0], q[1], ((q[1][0]*.55+q[2][0]*.45), (q[1][1]*.55+q[2][1]*.45)), (x, y+20)])
    enneiger(s, 85, 2); t.coller(s)
    for x, y, h, p in ((-560, 176, 96, .05), (-300, 180, 104, -.1), (262, 180, 112, .07), (520, 178, 90, .22), (830, 176, 104, -.04)):       # les mâts de la ligne : un poteau, deux bras, des fils rompus
        X = x+p*h; t.trait(OMBRE, [(x, y+30), (X, y-h)], 3); t.trait(REFLET, [(x-1, y+10), (X-1, y-h)], 1)
        for v, l in ((6, 13), (17, 9)):
            t.trait(OMBRE, [(X-l-p*v, y-h+v+l*p), (X+l-p*v, y-h+v-l*p)], 2)
            for e in (-l, l):
                t.boite(CREUX, X+e-p*v, y-h+v-e*p-4, 2, 4)
    corde(t, OMBRE, (-565, 86), (-323, 84), 15); corde(t, OMBRE, (-298, 82), (-190, 176), 10); corde(t, OMBRE, (282, 74), (532, 94), 17); corde(t, OMBRE, (558, 94), (812, 80), 16); corde(t, OMBRE, (258, 76), (206, 150), 8)
    return t


# ---- La chaussée ---------------------------------------------------------------------------------
DEBUT = -1140                                                             # le pont commence où finit le Village (peindre_village.FIN)
HAUTS = ((DEBUT, 280, 0), (280, 380, -28), (452, 580, 44), (580, 820, -28), (820, 1000, -108), (1000, 1460, -56))
BORDS = HAUTS+((460, 580, -28),)
# Les travées ne sont pas toutes pareilles : piles larges ou minces, tablier épais ou presque rompu.
PILES = ((-1118, 44), (-1000, 26), (-882, 30), (-750, 26), (-640, 48), (-508, 26), (-392, 58), (-262, 28), (-150, 26), (-34, 34), (60, 26), (166, 30),
         (342, 70), (488, 66), (616, 52), (742, 26), (850, 30), (968, 52), (1096, 26), (1222, 28), (1346, 26), (1470, 28))
TABLIER = (26, 24, 26, 28, 26, 15, 30, 26, 24, 26, 26, 24, 26, 72, 62, 4, 4, -23, -24, -22, -24, -24)   # dessous du tablier, après chaque pile


def haut_en(x):
    return next((h for a, b, h in HAUTS if a <= x < b), 400)


def a_sol():
    """Ce qui porte. Une chaussée épaisse sur de courtes arcades : dessous, la brume, et des piles qui n'en finissent pas."""
    t = Toile(DEBUT-44, -140, 1464, 300); gx, gy = t.grille(); r = alea(90); m = np.zeros(gx.shape, bool)
    for a, b, h in HAUTS:
        m |= (gx >= a) & (gx < b) & (gy >= h)
    sous = np.full(t.w, 300.)
    for (p, w), (q, v), y in zip(PILES, PILES[1:], TABLIER):               # le ciel sous chaque travée, en anse de panier
        a, b = p+w/2, q-v/2; c, R = (a+b)/2, (b-a)/2; k = np.clip(1-((gx+.5-c)/R)**2, 0, 1)**.5
        m &= ~((gx >= a) & (gx < b) & (gy > y+R*.55*(1-k)+1.6*bruit(gx/5., 0*gx, 3000+p)))
    m &= ~((gx >= 452) & (gx < 580) & (gy >= -12) & (gy < 44))
    m |= (gx >= DEBUT) & (gx < DEBUT+6) & (gy >= 0)
    for i, y in enumerate(range(9, 300, 13)):                               # la culée mord dans la terre du Village, bloc par bloc
        m |= (gx >= DEBUT-(9, 0, 14, 4, 0, 11, 6)[i % 7]) & (gx < DEBUT+6) & (gy >= y) & (gy < y+13)
    m |= (gx >= 460) & (gx < 580) & (gy >= -28) & (gy < -12)
    t.a[m] = OMBRE; pan(t, m, 92, 34, 15, .3, (OMBRE, OMBRE)); r2 = alea(94)
    # Le jour ne touche la pierre que par les bords : quelques blocs, puis plus rien.
    prof = V.distance(~m, 40); n = 5*bruit(gx/15., gy/8., 93); haut = gy-np.array([haut_en(int(x)) for x in gx[0]])[None]
    pan(t, m & (prof < 13+n) & (haut < 26+n), 95, 24, 12, .7, (OMBRE, JOUR))
    for i, (p, w) in enumerate(PILES):                                      # les piles : le côté de la Couronne prend un peu de jour
        d = 1 if p < AXE else -1; u = (gx-p)*d/(w/2); c = m & (np.abs(u) < 1) & (gy > max(TABLIER[max(0, i-1)], TABLIER[min(i, len(TABLIER)-1)])+10*bruit(gx/6., 0*gx, 3002+p)+8); pan(t, c & (u > .1+.35*bruit(gy/11., 0*gx, 3000+p)), 3000+int(p), 13, 10, .75, (JOUR, OMBRE)); pan(t, c & (w < 40) & (u < -.35+.3*bruit(gy/9., 0*gx, 3001+p)), 3001+int(p), 14, 12, .5, (OMBRE, CREUX))
        for y in (haut_en(int(p))+int(w*1.6), haut_en(int(p))+int(w*1.6)+58):          # une bague, là où la pile reprend
            if m[min(y-t.t, t.h-1), int(p-w/2)-2-t.l] == False or w > 40:
                t.boite(CREUX, p-w/2-2, y+3, w+4, 2); t.boite(OMBRE, p-w/2-3, y-2, w+6, 5); t.boite(JOUR, p-w/2-3 if d < 0 else p-w*.1, y-1, w*.6+3, 3); t.boite(REFLET, p-w/2-3 if d < 0 else p+w*.1, y-2, w*.4+3, 1)
    # La terrasse garde une longue frise : une arcade aveugle, ses veilleurs usés, et le signe au milieu.
    y0, y1 = -88, -26; t.boite(CREUX, 846, y0-3, 126, 2); t.boite(JOUR, 846, y0-1, 126, 1); t.boite(CREUX, 846, y1+4, 126, 1); t.boite(JOUR, 846, y1+5, 126, 1)
    for i, x in enumerate((857, 876, 942, 961)):
        k = (np.abs(gx+.5-x) < 7) & (gy < y1+2) & ((gy > y0+12) | (((gx+.5-x)/7)**2+((gy-y0-12)/9)**2 < 1)); k &= bruit(gx/6., gy/6., 97+i) < .62; t.a[k] = CREUX; t.a[k & (gx+.5-x > 5)] = OMBRE; t.a[np.roll(k, 1, 1) & ~k] = JOUR
        if i != 2:
            t.forme(OMBRE, [(x-4, y1+2), (x-4, y0+30), (x-2, y0+24), (x-2, y0+18), (x+2, y0+18), (x+2, y0+24), (x+4, y0+30), (x+4, y1+2)]); t.trait(JOUR, [(x-4, y0+31), (x-4, y1-6)], 1); t.trait(JOUR, [(x-2, y0+18), (x-2, y0+23)], 1)
    X, Y = 909, -57; d = np.hypot(gx+.5-X, gy+.5-Y); a = np.degrees(np.arctan2(gy-Y, gx-X)) % 360; k = (d < 27) & (d > 23.5) & ~((a > 250) & (a < 281)) & (bruit(gx/5., gy/5., 104) < .7); t.a[d < 23.5] = CREUX; t.a[k] = JOUR; t.a[k & (d > 26) & (a > 150) & (a < 300)] = REFLET
    q = signe(gx, gy, X, Y, 12, 21); t.a[q] = OMBRE; t.a[q & ~signe(gx, gy, X+1.5, Y+1, 12, 21)] = REFLET; t.boite(AMBRE_O, X, Y-9, 1, 18); t.boite(AMBRE, X, Y-6, 1, 12); t.boite(AMBRE_C, X, Y-2, 1, 4); FEUX.append(['a_sol', X+.5, Y, 24, .8])
    for x in range(598, 806, 13):                                            # sous la rive, un bandeau de petits losanges, à demi perdus
        if r2.random() < .72:
            for j in (-3, -2, -1, 0, 1, 2, 3):
                t.boite(CREUX, x-(3-abs(j)), -6+j, 2*(3-abs(j))+1, 1)
            t.boite(JOUR, x-3, -6, 1, 1); t.boite(JOUR, x-2, -7, 1, 1); t.boite(JOUR, x-1, -8, 1, 1)
    # Sous la rive, une vieille vanne : un anneau de claveaux, une roue prise dans le gel, l'eau arrêtée en route.
    X, Y = 696, 29; d = np.hypot(gx+.5-X, gy+.5-Y); a = np.degrees(np.arctan2(gy-Y, gx-X)) % 360; k = (d < 29) & (d > 22); t.a[k] = OMBRE; t.a[k & (a > 170) & (a < 300)] = JOUR; t.a[k & ((a % 24) < 2.4)] = CREUX; t.a[(d >= 28) & (d < 29.2) & (a > 185) & (a < 290) & (bruit(a/9., 0*a, 105) < .4)] = REFLET
    t.a[d < 22] = CREUX; k = (d < 19) & ((d > 16) | ((a % 45) < 5) & (d > 5) | (d < 5) & (d > 2)); t.a[k] = OMBRE; t.a[k & (gx+gy < X+Y-6)] = JOUR; t.boite(REFLET, X-1, Y-1, 2, 2)
    for x in range(X-15, X+16, 2):
        y = Y+20-abs(x-X)*.35; h = int(r2.integers(3, 17)); t.boite(NEIGE_O, x, y, 1, h); t.boite(NEIGE, x, y, 1, h//2)
    # Le bord du tablier : une dalle, une gorge d'ombre, des corbeaux.
    for a, b, h in BORDS:
        x = a
        while x < b:
            w = min(int(r.integers(15, 34)), b-x); t.boite(CREUX, x, h, w, 9); t.boite(JOUR, x, h+1, w-1, 6); t.boite(OMBRE, x+int(w*.55), h+3, w-1-int(w*.55), 4); t.boite(REFLET, x, h+2, max(2, int(w*r.uniform(.2, .6))), 1); x += w
        for x in range(a+6, b-6, 13):
            if r.random() < .8 and m[h+14-t.t, x-t.l] and (a, h) != (460, -28):
                t.boite(CREUX, x, h+10, 6, 4); t.boite(JOUR, x, h+10, 5, 2)
    # Les faces qu'on longe : le fossé, la terrasse, les marches.
    for x, y0, y1, d in ((280, -28, 0, 1), (379, -28, 150, -1), (452, 44, 170, 1), (580, -12, 44, 1), (820, -108, -28, 1), (999, -108, -56, -1)):
        L = 26; f = m & (gy >= y0+8) & (gy < y1) & ((gx >= x) & (gx < x+L) if d > 0 else (gx <= x) & (gx > x-L)); pan(t, f, 95+x, 15, 9, .8, (OMBRE, JOUR), x+L*.4 if d > 0 else x-L*.6)
        for v in range(y0+4, y1-3, 1):
            if bruit(v/5., x, 96) > -.35 and m[v-t.t, x-t.l]:
                t.boite(REFLET, x, v, 1, 1)
    # Dessous : racines, fers, glaçons.
    P = t.a != VIDE; dessous = P & ~np.roll(P, -1, 0); js, is_ = np.nonzero(dessous[:-2]); pts = [(i+t.l, j+t.t+1) for j, i in zip(js, is_) if not 452 <= i+t.l < 580 or j+t.t > 48]
    for i in range(210):
        x, y = pts[int(r.integers(0, len(pts)))]
        if r.random() < .6:
            pendre(t, x, y, int(r.integers(4, 34)), 400+i, OMBRE if r.random() < .6 else CREUX)
        else:
            t.boite(NEIGE_O, x, y, 1, int(r.integers(2, 8)))
    # La neige, exactement sur l'appui, un peu plus épaisse aux angles.
    for a, b, h in BORDS:
        V.neige_plate(t, a, b, h, 3800+a)
    V.neige_plate(t, DEBUT-42, DEBUT, 0, 799)                                         # la neige recoud le Village et la chaussée
    for x, h, k in ((279, 0, 13), (819, -28, 22), (1000, -56, 17)):                 # une congère recoud chaque marche
        d = 1 if x == 1000 else -1
        for u in range(k+6):
            v = round(k*(1-u/(k+6))**1.9); t.boite(NEIGE, x+d*u, h-v, 1, v); t.boite(NEIGE_O, x+d*u, h-round(v*.35), 1, round(v*.35))
    # Herbes gelées, par touffes, là où personne ne marche plus : le jeu les couche sous le vent.
    for _ in range(118):
        x = int(r.integers(DEBUT+20, 1440)); h = haut_en(x)
        if all(haut_en(x+e) == h for e in (-6, 6)) and not 450 < x < 590:
            for q in range(int(r.integers(2, 6))):
                HERBES.append([x+q*2-4+int(r.integers(0, 2)), h, int(r.integers(3, 9)), int(r.integers(0, 2))])
    return t


def signes(t, x, y, a, b, vif=False):
    gx, gy = t.grille(); q = signe(gx, gy, x+.5, y, a, b); t.a[q] = CREUX; t.a[q & ~signe(gx, gy, x-.5, y, a, b)] = REFLET
    if vif:
        t.boite(AMBRE_O, x, y-b*.4, 1, b*.8); t.boite(AMBRE, x, y-b*.24, 1, b*.48); t.boite(AMBRE_C, x, y-2, 1, 3); FEUX.append(['a_ruine', x+.5, y, max(9, a*2.2), .7])


def pile(t, x, w, bas, haut, d, g):
    """Une pile de l'Arche, vue de tout près. d : côté du jour."""
    gx, gy = t.grille(); n = 1.6*bruit(gy/6., 0*gx, g)+1.1*bruit(gy/2.3, 0*gx, g+1); m = (np.abs(gx+.5-x) < w/2+np.minimum(0, n)) & (gy < bas) & (gy >= haut); pan(t, m, g+2, 24, 13, .62, (OMBRE, JOUR), x+d*w*.28 if d < 0 else None)
    u = (gx-x)*d/(w/2); t.a[m & (u < -.62+.12*bruit(gy/9., 0*gx, g+3))] = OMBRE; t.a[m & (u < -.86)] = CREUX
    # Le retrait central, haut et étroit, où le signe est gravé.
    h0, h1 = haut+30, bas-40; k = m & (np.abs(gx+.5-x) < w*.2) & (gy < h1) & (gy > h0)
    if h1-h0 > 40:
        t.a[k] = OMBRE; t.a[k & ((gx+.5-x)*d < -w*.2+2)] = CREUX; t.boite(CREUX, x-w*.2, h0-1, w*.4, 2); t.boite(REFLET, x-w*.2, h1, w*.4, 1); signes(t, x, (h0+h1)//2+4, 9, min(31, (h1-h0)*.38), True)
    # Socle à trois ressauts, imposte.
    for e, y, h in ((6, bas-10, 10), (4, bas-20, 10), (1, bas-27, 7), (5, haut+4, 9), (2, haut+13, 6)):
        t.boite(OMBRE, x-w/2-e, y, w+2*e, h); a = x-w/2-e if d < 0 else x-e*.2; t.boite(JOUR, a, y, w*.5+e*1.2, h-2); t.boite(REFLET, x-w/2-e, y, w+2*e, 1); t.boite(CREUX, x-w/2-e, y+h-1, w+2*e, 1)
        for q in range(int((w+2*e)//17)):
            t.boite(CREUX, x-w/2-e+8+q*17+(h % 3), y+1, 1, h-2)
    r = alea(g+9)
    for _ in range(5):                                                       # fissures : elles descendent en biais, jamais droites
        a, b = x+r.uniform(-.4, .4)*w, bas-r.uniform(40, 200); pts = [(a, b)]
        for _ in range(int(r.integers(3, 7))):
            a += r.uniform(-5, 5); b += r.uniform(4, 9); pts.append((a, b))
        v = t.a == VIDE; t.trait(CREUX, pts, 1); t.a[v] = VIDE


def borne(t, x, h=27, p=0):
    """Une borne de la ligne, au signe. p : de combien elle penche."""
    q = lambda u, v: (x+u-p*v, v); t.forme(CREUX, [q(-9, 1), q(-8, 6-h), q(0, -h), q(8, 6-h), q(9, 1)]); t.forme(JOUR, [q(-8, 0), q(-7, 7-h), q(0, 1-h), q(1, 0)]); t.forme(OMBRE, [q(1, 0), q(0, 1-h), q(7, 7-h), q(8, 0)])
    if not p:
        signes(t, x, -h*.45, 4, 8)


def mat(t, x, h, p, bras=((10, 12), (21, 8)), casse=False):
    """Un poteau de la ligne muette ; rend ses attaches, à gauche et à droite."""
    X = x+p*h; t.trait(CREUX, [(x, 2), (X, -h)], 3); t.trait(JOUR, [(x-1, 0), (x-1+p*h*.6, -h*.6)], 1); bouts = []
    for v, l in bras if not casse else ():
        c = X-p*v; t.trait(CREUX, [(c-l, v-h+l*p), (c+l, v-h-l*p)], 2); bouts += [(round(c-l), round(v-h+l*p-4)), (round(c+l), round(v-h-l*p-4))]
        for bx, by in bouts[-2:]:
            t.boite(CREUX, bx, by, 2, 4)
    if casse:
        t.trait(CREUX, [(X, -h), (X+2, -h-4)], 1); t.trait(CREUX, [(X-1, -h), (X-2, -h-3)], 1)
    return bouts


def pont(t):
    """Neuf secondes de course. D'abord la ligne et la dernière lanterne du Village ; au milieu, deux stèles et rien d'autre ; puis la ligne, rompue."""
    r = alea(230)
    a = mat(t, -1086, 68, .1); b = mat(t, -940, 74, -.03); c = mat(t, -778, 70, .06); d = mat(t, -618, 62, -.09); mat(t, -196, 38, .16, casse=True); e = mat(t, -70, 72, .07); f = mat(t, 97, 66, .1)
    for (u, v), k in (((a, b), 17), ((b, c), 20), ((c, d), 19), ((e, f), 18)):
        corde(t, CREUX, u[1], v[0], k); corde(t, OMBRE, u[3], v[2], k+4)
    corde(t, CREUX, d[1], (-548, 0), 6); corde(t, OMBRE, d[3], (-566, 0), 3); corde(t, CREUX, (-134, 0), e[0], 9); corde(t, CREUX, f[1], (212, -70), 16)      # au milieu, les fils sont tombés
    # La dernière lanterne : après elle, plus personne n'allume.
    x, y = c[2][0]+1, c[2][1]+6; t.boite(CREUX, x, y-3, 1, 5); t.boite(CREUX, x-2, y+2, 5, 7); t.boite(AMBRE, x-1, y+3, 3, 5); t.boite(AMBRE_C, x, y+4, 1, 3); FEUX.append(['a_ruine', x+.5, y+5, 30, 1.])
    borne(t, -1010); borne(t, -700, 24, .16); borne(t, -262, 25, -.2); borne(t, 28)
    # Une rambarde de fer, par morceaux, couchée par endroits.
    for x0, x1 in ((-990, -902), (-868, -806), (-586, -520), (-330, -286), (-40, 8), (120, 178)):
        n = 0; der = None
        for x in range(x0, x1, 11):
            h = 13-int(3*max(0, bruit(x/19., 0, 231))); p = int(np.rint(2.4*bruit(x/31., 5, 232)))
            if r.random() < .88:
                t.trait(CREUX, [(x, 1), (x+p, -h)], 1)
                if der:
                    t.trait(CREUX, [der, (x+p, -h)], 1); t.trait(OMBRE, [(der[0], der[1]+5), (x+p, 5-h)], 1)
                der = (x+p, -h)
            else:
                der = None
    # Le seuil : deux stèles hautes, percées du signe. L'une a perdu sa tête.
    gx, gy = t.grille()
    for x, h, g in ((-428, 104, 1), (-372, 61, 2)):
        w = 10+np.clip(gy+h, 0, 200)*.045; n = 1.3*bruit(gy/5., 0*gx, 233+g); haut = -h+(np.abs(gx-x)*.9 if g == 1 else 5*bruit(gx/3., 0*gx, 236)+(gx-x)*.5); m = (np.abs(gx+.5-x) < w+np.minimum(0, n)) & (gy < 1) & (gy > haut)
        t.a[m] = OMBRE; pan(t, m, 237+g, 15, 14, .55, (OMBRE, JOUR), x+3); t.a[m & (gx+.5-x > w*.55+n)] = CREUX; t.a[m & (gx+.5-x < 1.2-w)] = REFLET
        for e, y, k in ((5, -7, 7), (2, -13, 6)):
            t.boite(CREUX, x-15-e, y, 30+2*e, k); t.boite(JOUR, x-15-e, y+1, 17+e, k-2); t.boite(REFLET, x-15-e, y, 24+e, 1)
        if g == 1:
            q = signe(gx, gy, x+.5, -78, 6, 14); t.a[q] = VIDE; t.a[np.roll(q, -1, 1) & ~q & m] = REFLET
            for y in (-50, -44, -38, -32):
                t.boite(CREUX, x-6, y, int(r.integers(6, 13)), 1)
        else:
            t.a[signe(gx, gy, x+.5, -36, 5, 11) & m] = CREUX
    t.forme(CREUX, [(-346, 1), (-343, -13), (-331, -20), (-322, -9), (-318, 1)]); t.forme(JOUR, [(-344, 0), (-341, -12), (-331, -18), (-333, 0)])     # sa tête, à côté


def arbre(t):
    """L'arbre penché : mort debout, tout tiré par le vent. Un bout de fil de la ligne y est resté pris."""
    r = alea(210)

    def branche(x, y, a, l, e):
        pts = [(x, y)]
        for q in range(max(2, int(l//5))):
            a += r.uniform(-.22, .22)-.03; x += 5*math.cos(a); y += 5*math.sin(a); pts.append((x, y))
        t.trait(CREUX, pts, e)
        if e > 2:
            t.trait(JOUR, [(u-e//2+1, v) for u, v in pts], 1)
        if l > 13:
            for k in range(2 if e > 3 else int(r.integers(1, 3))):
                u, v = pts[int(len(pts)*r.uniform(.5, .95))]; branche(u, v, a+r.choice((-1, 1))*r.uniform(.4, .85), l*r.uniform(.5, .72), max(1, e-2))
            branche(x, y, a+r.uniform(-.2, .2), l*.62, max(1, e-2))
    branche(252, 2, -1.95, 46, 7)
    for d in (-9, -4, 5, 10):
        t.trait(CREUX, [(252+d*.3, -6), (252+d, 0), (252+d*1.6, 3)], 2)


def chaine(t, x, haut, bas):
    """Des maillons, un de face, un de profil. Le dernier est pris dans l'étrier."""
    y, k = bas, 0
    while y > haut:
        if k % 2 == 0:
            t.boite(CREUX, x-3, y-9, 7, 10); t.boite(JOUR, x-2, y-8, 5, 8); t.boite(REFLET, x-2, y-8, 1, 7); t.boite(OMBRE, x+2, y-7, 1, 7); t.boite(VIDE, x, y-6, 1, 4); t.boite(CREUX, x-1, y-6, 1, 4)
        else:
            t.boite(CREUX, x-1, y-9, 3, 11); t.boite(JOUR, x, y-8, 1, 8)
        y -= 7; k += 1


def linteau(t):
    """La clef tombée de l'Arche. Elle pend encore à sa chaîne : un bloc épais, son étrier de fer, le signe creusé dans la face."""
    gx, gy = t.grille(); V.corniche(t, 896, 924, -214, 5, 143, 8, 0.); chaine(t, 909, -208, -186)
    face = [(891, -179), (923, -179), (919, -135), (898, -134), (896, -139), (892, -141)]; cote = [(923, -179), (930, -177), (926, -137), (919, -135)]
    t.forme(CREUX, [(890, -180), (931, -180), (931, -170), (927, -135), (919, -132), (897, -132), (894, -138), (891, -140)]); m = t.masque(face); t.a[m] = JOUR; n = bruit(gx/6., gy/5., 141)
    t.a[m & (gx+.35*(gy+156)+5*n > 912)] = OMBRE; t.forme(CREUX, cote); t.trait(OMBRE, [(925, -176), (922, -139)], 2)
    for y, c in ((-174, CREUX), (-173, REFLET), (-170, CREUX), (-145, CREUX), (-144, REFLET)):                       # moulures : elles tournent sur le côté
        t.a[m & (gy == y) & (n < .55)] = c; t.boite(OMBRE if c == REFLET else CREUX, 922, y+1, 6, 1)
    t.trait(REFLET, [(891, -178), (893, -143)], 1); t.boite(REFLET, 892, -179, 28, 1)
    q = signe(gx, gy, 907, -157, 10, 13); t.a[V.voisins(q*1., 1, 1) > .5] = OMBRE; t.a[q] = CREUX; t.a[q & ~signe(gx, gy, 905.6, -158, 10, 13)] = REFLET
    t.trait(CREUX, [(893, -165), (898, -163), (901, -166)], 1); t.trait(CREUX, [(919, -152), (915, -149), (916, -144), (912, -139)], 1); t.forme(CREUX, [(912, -134), (914, -139), (919, -141), (919, -134)])   # un éclat a sauté
    for x in (895, 917):                                                       # l'étrier : deux sangles rivetées, réunies sous la chaîne
        t.boite(CREUX, x-1, -181, 5, 20); t.boite(OMBRE, x, -180, 3, 18); t.boite(REFLET, x, -180, 1, 18)
        for y in (-176, -166):
            t.boite(NEIGE_O, x+1, y, 1, 1)
        t.trait(CREUX, [(x+1, -181), (909, -188)], 3); t.trait(JOUR, [(x+1, -182), (909, -189)], 1)
    V.neige_plate(t, 890, 931, -180, 142); glacons(t, 895, 926, -132, 143, .4, 7)


def conduit(t):
    """Le Conduit : un puits de métal et de pierre qui descend du ciel. Rond : ses nervures se resserrent vers les bords, ses cercles sont vus d'en dessous.
    Quatre haubans le tiennent ; sa bouche évasée est fermée d'une grille. Un signe veille encore dans sa paroi."""
    gx, gy = t.grille(); X, R = 1180, 80; r = alea(161); u = np.clip((gx+.5-X)/R, -1, 1); arc = np.sqrt(1-u*u); th = np.degrees(np.arcsin(u)); m = (np.abs(gx+.5-X) < R) & (gy < -124)
    for s, y, h in ((-1, -204, 3), (1, -204, 3), (-1, -290, 2), (1, -290, 2)):    # les haubans
        a = X+s*(R+6); t.trait(CREUX, [(a, y), (a+s*(-y-150)*.62, -420)], h); t.trait(JOUR, [(a-1, y), (a-1+s*(-y-150)*.62, -420)], 1)
    n = 7*bruit(gx/9., gy/13., 162); q = th+n; t.a[m] = OMBRE; t.a[m & (q < -8) & (q > -66)] = JOUR; t.a[m & (q > 44)] = CREUX; t.a[m & (th > 76)] = OMBRE
    # Des plaques courbes entre les nervures ; quelques-unes d'un autre ton.
    P = [-90, -66, -48, -31, -15, 0, 15, 31, 48, 66, 90]; yy = gy+5*arc
    for i, (a, b) in enumerate(zip(P, P[1:])):
        k = m & (th >= a) & (th < b)
        for y in range(-430, -120, 21):
            z = k & (yy >= y+(i*8) % 21) & (yy < y+(i*8) % 21+21); f = r.random()
            if f < .22:
                t.a[z & (t.a == JOUR)] = OMBRE
            elif f > .86 and a < 45:
                t.a[z & (t.a == OMBRE)] = JOUR
            t.a[z & (yy >= y+(i*8) % 21+20) & (bruit(gx/6., gy/6., 163) > -.4)] = CREUX
    for a in P[1:-1]:                                                          # les nervures
        x = X+R*math.sin(math.radians(a)); e = 3 if abs(a) < 40 else 2; t.boite(CREUX, x+e-1, -420, 1, 296); t.boite(REFLET if a < -10 else JOUR if a < 40 else OMBRE, x-1, -420, 1, 296); t.boite(JOUR if a < 20 else OMBRE, x, -420, e-1, 296)
    # Une galerie d'arcades tourne autour : les veilleurs, encore eux.
    k = m & (yy >= -196) & (yy < -150); t.a[k] = OMBRE; t.a[k & (th < -20)] = JOUR; t.a[k & (yy < -194)] = CREUX
    for a in range(-75, 80, 15):
        c, w = X+R*math.sin(math.radians(a)), 7.2*math.cos(math.radians(a)); y0 = -5*math.cos(math.radians(a)); v = np.abs(gx+.5-c)/max(w, 1.2); z = k & (v < 1) & (gy < y0-153) & (gy > y0-187+7*v*v); t.a[z] = CREUX; t.a[z & (gx+.5-c > w*.55)] = OMBRE
        if w > 3 and a not in (-15, 45):
            h = w*.5; t.forme(OMBRE if a < 20 else JOUR, [(c-h, y0-154), (c-h, y0-169), (c-1, y0-173), (c-1, y0-178), (c+1, y0-178), (c+1, y0-173), (c+h, y0-169), (c+h, y0-154)]); t.boite(REFLET if a < 0 else JOUR, c-h, y0-169, 1, 13)
    # Le médaillon : un œil de fer, le signe, une braise.
    c, y = X-24, -243; d = np.hypot((gx+.5-c)/.93, gy+.5-y); a = np.degrees(np.arctan2(gy-y, gx-c)) % 360; t.a[d < 28] = CREUX; t.a[(d < 27) & (d > 21)] = JOUR; t.a[(d < 27) & (d > 21) & (a > 300) | (d < 27) & (d > 21) & (a < 110)] = OMBRE; t.a[(d < 27) & (d > 25.6) & (a > 150) & (a < 290)] = REFLET
    t.a[(d < 27) & (d > 21) & ((a % 30) < 3)] = CREUX; t.a[d < 19] = OMBRE; t.a[(d < 19) & (gy > y+4+3*bruit(gx/5., 0*gx, 164))] = CREUX; q = signe(gx, gy, c, y, 11, 17); t.a[q] = REFLET; t.a[q & (gx > c)] = JOUR; t.a[signe(gx, gy, c+.5, y, 7, 12)] = CREUX
    t.boite(AMBRE_O, c, y-7, 1, 14); t.boite(AMBRE, c, y-5, 1, 10); t.boite(AMBRE_C, c, y-2, 1, 4); FEUX.append(['a_ruine', c+.5, y, 26, .8])
    # Une plaque arrachée : dedans, une roue dentée et une échelle.
    c, y = X+34, -246; f = ((gx-c)/19.)**2+((gy-y)/27.)**2+.5*bruit(gx/5., gy/5., 165) < 1; f &= m; t.a[f] = CREUX; t.a[f & ~np.roll(f, 1, 0)] = OMBRE; t.a[np.roll(f, -1, 0) & ~f & m] = OMBRE; t.a[np.roll(f, 1, 0) & ~f & m] = REFLET
    d = np.hypot(gx+.5-c-9, gy+.5-y-9); a = np.degrees(np.arctan2(gy-y-9, gx-c-9)) % 360; z = f & ((d < 15) & (d > 10) | (d < 18) & (d > 10) & ((a % 30) < 15) | (d < 4) | (d < 11) & ((a % 60) < 9)); t.a[z] = OMBRE; t.a[z & ((gx+gy) < c+y+8)] = JOUR
    for q in range(-30, 30, 5):
        z = f & (gy == y+q) & (np.abs(gx-c+9) < 4); t.a[z] = JOUR
    for q in (-13, -5):
        t.a[f & (gx == c+q)] = OMBRE
    for a, l in ((-12, 13), (6, 21), (14, 9)):
        pendre(t, c+a, y+18, l, 166+l, CREUX)
    # Les cercles : ils bombent vers le haut, on les voit de dessous.
    for y, h, e in ((-138, 13, 7), (-206, 9, 5), (-284, 9, 5), (-366, 9, 5)):
        v = np.clip((gx+.5-X)/(R+e), -1, 1); b = 6*np.sqrt(1-v*v); k = np.abs(gx+.5-X) < R+e; z = lambda p, q: k & (gy+b >= y+p) & (gy+b < y+q)
        t.a[z(-1, h+3)] = CREUX; t.a[z(0, h)] = OMBRE; t.a[z(1, h-2) & (v < .12)] = JOUR; t.a[z(0, 1) & (v < .5)] = REFLET; t.a[z(0, h) & (v > .8)] = CREUX; t.a[z(h-3, h-2)] = CREUX
        for a in range(-78, 80, 12):                                             # boulons
            x = X+(R+e)*math.sin(math.radians(a)); q = y+3-6*math.cos(math.radians(a)); t.boite(CREUX, x, q, 3 if abs(a) < 50 else 2, 3); t.boite(REFLET if a < 30 else JOUR, x, q, 1, 1)
        x = X-R-e
        while x < X+R+e-4 and y > -300:                                             # la neige tient sur le dessus, par plaques
            l = int(r.integers(5, 17))
            if r.random() < .5:
                for p in range(int(x), int(min(x+l, X+R+e))):
                    c = max(-1, min(1, (p+.5-X)/(R+e))); t.boite(NEIGE, p, round(y-6*math.sqrt(1-c*c))-1, 1, 1)
            x += l+3
    # La bouche, évasée, et l'ombre du dedans derrière sa grille.
    v = (gx+.5-X)/92; f = np.sqrt(np.clip(1-v*v, 0, 1)); k = np.abs(v) < 1; b = k & (gy >= -125-7*f+3) & (gy < -122+13*f); t.a[b] = OMBRE; t.a[b & (v < -.1)] = JOUR; t.a[b & (gy >= -124+13*f)] = CREUX; t.a[b & (gy >= -126+13*f) & (gy < -124+13*f) & (v < .5)] = REFLET
    w = (gx+.5-X)/80; f2 = np.sqrt(np.clip(1-w*w, 0, 1)); d = (np.abs(w) < 1) & (gy >= -121-5*f2) & (gy < -121+8*f2); t.a[d] = CREUX; t.a[d & (gy < -121-3*f2) & (w > .1)] = OMBRE
    for x in range(X-72, X+76, 9):                                               # les barreaux filent vers le fond
        q = (x-X)*.12; l = 1 if x not in (X+18, X+27) else .5
        for p in range(13):
            y = -126+p; c = round(x-q*(1-p/12)); 
            if p/12 <= l and 0 <= y-t.t and d[y-t.t, c-t.l]:
                t.boite(JOUR if x < X+20 else OMBRE, c, y, 2, 1)
    t.a[d & (np.abs(gy+121-1.2*f2) < 1)] = REFLET; t.a[d & (np.abs(gy+121-1.2*f2) < 1) & (w > .1)] = JOUR
    t.trait(CREUX, [(X+19, -114), (X+22, -104), (X+20, -99)], 2); t.trait(CREUX, [(X+29, -114), (X+28, -106)], 2)                                # deux barreaux rompus pendent
    for x, l, g in ((1106, 26, 1), (1119, 15, 2), (1155, 11, 3), (1243, 22, 4), (1250, 12, 5)):
        pendre(t, x, -118+round(12*math.sqrt(max(0, 1-((x-X)/92)**2))), l, 160+g, CREUX)
    for x in range(1100, 1262, 3):
        if r.random() < .3:
            h = int(r.integers(2, 8)); y = -122+round(13*math.sqrt(max(0, 1-((x-X)/92)**2))); t.boite(NEIGE_O, x, y, 1, h); t.boite(NEIGE, x, y, 1, h//2)



def a_ruine():
    """Le plan où l'on marche, derrière elle : l'arbre, les piles de l'Arche, le linteau pendu, le Conduit fermé."""
    t = Toile(DEBUT-20, -420, 1500, 120); gx, gy = t.grille(); r = alea(100)
    # La chambre creusée, sous la rive.
    f = (gx >= 463+3*bruit(gy/5., 0*gx, 102)) & (gx < 584) & (gy >= -14) & (gy < 46); t.a[f] = CREUX; pan(t, f & (gx > 480), 101, 20, 9, .7, (CREUX, OMBRE), 556)
    for x in (512, 531, 550, 569):                                             # des niches vides, une par veilleur
        t.boite(CREUX, x-5, 7, 10, 37); t.boite(CREUX, x-3, 4, 6, 3); t.boite(JOUR, x-6, 6, 1, 38); t.boite(OMBRE, x-4, 38, 8, 6)
        if x != 550:
            t.forme(OMBRE, [(x-3, 38), (x-3, 22), (x-1, 19), (x-1, 15), (x+1, 15), (x+1, 19), (x+3, 22), (x+3, 38)]); t.boite(JOUR, x-3, 22, 1, 15); t.boite(JOUR, x-1, 15, 1, 3)
    t.boite(OMBRE, 484, -3, 96, 3); t.boite(JOUR, 484, -4, 96, 1); FEUX.append(['a_ruine', 550, 38, 40, .6])
    arbre(t)
    pont(t)
    # Les piles de l'Arche, et la naissance du cintre très haut.
    cx, ri, ep = MILIEU, 150, 52; yc = -176
    for x, bas, d, g in ((cx-ri-ep/2, -28, 1, 110), (cx+ri+ep/2, -108, -1, 120)):
        pile(t, x, ep, bas, yc-4, d, g)
    o, q = ellipse(gx, gy, cx, yc, ri, 50), ellipse(gx, gy, cx, yc, ri+ep, 50+44); a = np.degrees(np.arctan2((gy+.5-yc)*2.4, gx+.5-cx)) % 360; m = (o >= 1) & (q < 1) & (gy < yc+1)
    z = 5*bruit(gx/9., gy/9., 130); m &= ~((a+z > 257) & (a+z < 281)); pan(t, m, 131, 26, 14, .6, (OMBRE, JOUR)); t.a[m & (((a-180) % 12) < .7)] = CREUX; t.a[m & (o < 1.035)] = REFLET; t.a[m & (q > .93) & (q < .955)] = CREUX
    linteau(t)
    conduit(t)
    # Restes au sol, bas et sombres : ils ne portent pas, donc pas de trait clair.
    for x, y, k, g in ((484, 44, .7, 2), (700, -28, .8, 3), (792, -28, 1.1, 4), (862, -108, .7, 5), (1056, -56, .7, 6), (1300, -56, 1., 7), (110, 0, .7, 8), (DEBUT+12, 0, 1.1, 9), (-812, 0, .7, 10), (-600, 0, .8, 11), (-462, 0, .7, 12), (-352, 0, 1.3, 13), (-120, 0, .8, 14)):
        q = alea(170+g)
        for _ in range(3):
            u, w, h = x+q.integers(-12, 12)*k, q.integers(8, 17)*k, q.integers(5, 12)*k; t.forme(CREUX, [(u-w/2, y), (u-w*.4, y-h*.7), (u, y-h), (u+w*.45, y-h*.5), (u+w/2, y)]); t.forme(OMBRE, [(u-w*.35, y-1), (u-w*.3, y-h*.62), (u, y-h+1.5), (u+w*.1, y-1)])
    # Le relais de l'Arche : une borne basse, une cage, et une lueur qui attend.
    x, y = 1040, -56; t.boite(CREUX, x-6, y-5, 13, 5); t.boite(JOUR, x-5, y-4, 7, 3); t.boite(CREUX, x-2, y-26, 5, 22); t.boite(JOUR, x-1, y-25, 1, 20); t.boite(CREUX, x-6, y-28, 13, 3); t.boite(JOUR, x-5, y-28, 8, 1)
    t.forme(CREUX, [(x-6, y-28), (x-5, y-39), (x, y-45), (x+1, y-45), (x+6, y-39), (x+7, y-28)]); t.boite(AMBRE_O, x-2, y-37, 5, 8); t.boite(AMBRE, x-1, y-36, 3, 6); t.boite(AMBRE_C, x, y-35, 1, 4); t.boite(CREUX, x-3, y-33, 7, 1); FEUX.append(['a_ruine', x+.5, y-33, 34, 1.])
    # Des câbles de près : de l'arbre à la première pile, de la pile au linteau, du Conduit au sol.
    corde(t, CREUX, (228, -96), (586, -170), 34); corde(t, OMBRE, (644, -196), (930, -210), 22); corde(t, CREUX, (1000, -176), (1100, -232), 12)
    return t


def a_voute():
    """Contre l'objectif : le dessous d'une masse, des racines, des câbles. Toujours en haut ou sur un bord, jamais sur le chemin."""
    t = Toile(-1180, -160, 1180, 150); gx, gy = t.grille(); r = alea(180)
    for x, w, h, g, d in ((-590, 128, 40, 1, 1), (815, 130, 50, 4, -1)):
        u = (gx-x)*d/w; k = np.where(u < 0, np.clip((1+u)*1.25, 0, 1)**1.2, np.clip(1-u*1.5, 0, 1)**.4); k = np.minimum(k, .8+.1*bruit(gx/30., 0*gx, 185+g))            # pente longue d'un côté, cassure de l'autre
        n = 4*bruit(gx/15., 0*gx, 180+g)+2.4*bruit(gx/5., 0*gx, 190+g)+1.2*bruit(gx/2., 0*gx, 195+g); P = (k > 0) & (gy < -34+(h+34)*k+n); t.a[P] = CREUX; z = V.distance(~P, 30)
        f = bruit((gx+gy*.8)/15., (gy-gx*.35)/6., 200+g); pan(t, P & (z > 2) & (f > -.2), 210+g, 22, 11, .8); t.a[P & (z > 1) & (z < 3) & (f > .3)] = REFLET                # une voûte rompue : son appareil se devine
        for i in range(12):
            v = x+int(r.integers(-w*.75, w*.5)); c = np.nonzero(P[:, v-t.l])[0]
            if len(c):
                pendre(t, v, c.max()+t.t, int(r.integers(5, 40)), 500+40*g+i, CREUX)
        for a, b, c, e in ((-.7, .35, 26, 2), (-.3, .5, 13, 1)):
            corde(t, CREUX, (x+d*a*w, -6+h*.4), (x+d*b*w, -6+h*.6), c, e)
    return t


def a_bete():
    """La machine de la rive, tournée vers la droite, posée en (0, 0) : une carapace à plaques, un cou, une lanterne en losange."""
    t = Toile(-26, -34, 34, 4)
    t.forme(CREUX, [(-19, -8), (-20, -14), (-15, -21), (-5, -25), (6, -24), (14, -18), (16, -11), (13, -7)]); t.forme(OMBRE, [(-18, -9), (-19, -14), (-14, -20), (-5, -24), (5, -23), (13, -17), (14, -11), (12, -8)])
    t.forme(JOUR, [(-10, -12), (-9, -21), (-5, -23), (5, -22), (12, -16), (13, -13), (4, -14)]); t.trait(REFLET, [(-4, -23), (5, -22), (12, -16)], 1)
    for a, b in (((-10, -22), (-12, -8)), ((-2, -23), (-2, -8)), ((6, -21), (8, -8))):
        t.trait(CREUX, [a, b], 1)
    for x in (-15, -7, 2, 10):
        t.boite(REFLET, x, -11, 1, 1)
    t.boite(CREUX, -18, -8, 31, 2); t.trait(CREUX, [(12, -16), (17, -21), (21, -21)], 3); t.trait(JOUR, [(13, -17), (17, -21)], 1)
    t.forme(CREUX, [(21, -24), (26, -18), (21, -11), (16, -18)]); t.forme(AMBRE_O, [(21, -21), (24, -18), (21, -14), (18, -18)]); t.boite(AMBRE, 20, -19, 3, 3); t.boite(AMBRE_C, 21, -19, 1, 2)
    for x, y, w in ((-15, -21, 4), (-12, -23, 7), (-6, -26, 10), (4, -24, 4)):
        t.boite(NEIGE, x, y, w, 2)
    t.boite(JOUR, -5, -24, 10, 1); t.boite(NEIGE_O, -13, -21, 9, 1); t.trait(CREUX, [(-19, -13), (-23, -17), (-25, -24)], 1); t.boite(REFLET, -25, -25, 1, 2)
    return t


# ---- Écriture -------------------------------------------------------------------------------------
def ecrire(nom, t):
    tons = np.array([rvb(c) for c in TONS[nom]+EXTRAS]); a = t.a; plein = a != VIDE; c = tons[np.maximum(a, 0)]; fondu = PLANS[nom][2]
    if fondu:                                                                 # le pied se perd dans la brume
        ys = np.arange(t.t, t.t+t.h)+(0 if nom not in ('a_ruine', 'a_sol') else 119); k = np.clip((ys-fondu[0])/(fondu[1]-fondu[0]), 0, 1)**1.2*.97; c = c+(rvb(AIR)-c)*k[:, None, None]
    im = np.dstack([c, plein*255.]).round().astype(np.uint8); im[~plein] = 0; placer(nom, t)
    js, is_ = np.nonzero(plein); j0, j1, i0, i1 = js.min(), js.max()+1, is_.min(), is_.max()+1
    Image.fromarray(im[j0:j1, i0:i1]).save(V.SORTIE/f'{nom}.webp', lossless=True, quality=60, method=4)
    return [int(t.l+i0), int(t.t+j0), *PLANS[nom][:2]]


def main(noms):
    f = V.SORTIE/'arche.json'; vieux = json.loads(f.read_text()) if f.exists() else {}
    plans, feux = dict(vieux.get('plans', {})), [q for q in vieux.get('feux', []) if noms and q[0] not in noms]
    for nom in noms or PLANS:
        n = len(FEUX); t = globals()[nom](); l, h = t.l, t.t; plans[nom] = V.ecrire(nom, t) if nom == 'a_perdues' else ecrire(nom, t)
        for q in FEUX[n:]:                                                   # une lueur suit son plan
            q[1] += t.l-l; q[2] += t.t-h
    feux += FEUX
    for n, g in (('brume3', 3), ('brume4', 8)):
        V.brume(n, 72, g, ((64, 18, .5), (32, 9, .3), (16, 5, .18)), '#e3ebe8')
    herbes = [[x+OX, y+OY, h, c] for x, y, h, c in HERBES] or vieux.get('herbes', [])
    f.write_text(json.dumps(dict(plans=plans, feux=feux, herbes=herbes, niveaux=[[a+OX, b+OX, h+OY] for a, b, h in ((DEBUT, 280, 0), (280, 380, -28), (380, 452, 400), (452, 820, -28), (820, 1000, -108), (1000, 1500, -56))], air=AIR, brumes=['brume3', 'brume4']), separators=(',', ':'), default=lambda o: o.item()))


if __name__ == '__main__':
    main(sys.argv[1:])
