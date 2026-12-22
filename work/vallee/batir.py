"""Atelier des bâtiments de la Ligne muette, en palette fixe.

Chaque ouvrage suit le même ordre : ce qui porte, ce qui est porté, ce qui
circule (conduites, câbles), puis la ruine et la neige. L'échelle est donnée par
des garde-corps de 5 px, des portes de 9 px et des étages de 14 px.
"""
import math
from random import Random

from trame import EMAIL, EMAIL_M, EMAIL_O, FEU, FEU_C, FEU_O

NOIR, NUIT, OMBRE, FER, ACIER, CLAIR = 1, 2, 3, 4, 5, 7


def coursive(t, x, y, l, cote=1, etais=True, garde=True):
    """Passerelle sur consoles. Elle part de x et avance de l pixels vers `cote`."""
    a = x if cote > 0 else x-l
    if etais:
        t.trait(OMBRE, [(x, y+13), (x+cote*min(12, l-3), y+3)], 2)
    t.boite(NUIT, a, y, l, 4)
    t.boite(ACIER, a, y, l, 1)
    if garde:
        for i in range(0, l, 6):
            t.boite(FER, a+i, y-5, 1, 5)
        t.boite(FER, a, y-6, l, 1)


def conduite(t, pts, ep=3, ton=ACIER):
    """Tuyau à coudes : arête claire, ventre sombre, brides aux raccords."""
    t.trait(NUIT, pts, ep+1)
    t.trait(FER, pts, max(1, ep-1))
    t.trait(ton, [(x-1, y) for x, y in pts], 1)
    for x, y in pts[1:-1]:
        t.boite(NUIT, x-ep//2-1, y-1, ep+3, 3)
        t.boite(ton, x-ep//2-1, y-1, ep+1, 1)


def clef(t, x, y, h, allumee=False):
    """Le signe de la Ligne : un losange étroit dans une fente verticale."""
    w = max(2, h//7)
    t.boite(NOIR, x-w-1, y-h//2-2, 2*w+3, h+4)
    c, d = (FEU, FEU_C) if allumee else (6, CLAIR)
    t.forme(c, [(x, y-h//2), (x+w, y), (x, y+h//2), (x-w, y)])
    t.boite(d, x, y-h//4, 1, h//2)


def fanal(t, x, y, h=12):
    t.boite(NUIT, x, y-h, 1, h)
    t.boite(EMAIL, x-1, y-h-2, 2, 2)


def baies(t, x, y, n, pas=6, w=2, h=8, ton=NOIR, feu=()):
    for i in range(n):
        t.boite(ton, x+i*pas, y, w, h)
        if i in feu:
            t.boite(FEU_O, x+i*pas, y+2, w, h-3)
            t.boite(FEU, x+i*pas, y+2, w, 2)


def etages(t, x, y, w, n, tons=(6, ACIER, FER), pas=14, g=0):
    """Empilement lisible : un nu de façade et une corniche par étage."""
    for i in range(n):
        v = y-(i+1)*pas
        t.volume([(x-w, v), (x+w-1, v), (x+w-1, v+pas), (x-w, v+pas)], tons, graine=g+i)
        t.boite(OMBRE, x-w, v+2, 2*w, 1)
        t.boite(6, x-w-1, v, 2*w+2, 1)


def relais(t, x, y, h=150, w=22, allume=False, g=1):
    """Tour-relais. Un fût porte la chambre du signal, quatre contreforts le calent."""
    r = Random(g)
    s = y-h
    # Contreforts et souche.
    t.volume([(x-w*1.5, y), (x-w*1.25, y-h*.2), (x-w*.62, y-h*.34), (x+w*.62, y-h*.34),
              (x+w*1.25, y-h*.2), (x+w*1.5, y)], (ACIER, FER, OMBRE), graine=g)
    for d in (-1, 1):
        t.volume([(x+d*w*1.12-3, y), (x+d*w*.74-3, y-h*.52), (x+d*w*.74+3, y-h*.52), (x+d*w*1.12+5, y)],
                 (6, FER, NUIT), graine=g+d)
    # Fût cannelé, une travée creuse au centre.
    t.volume([(x-w*.55, y-h*.3), (x-w*.5, s+h*.24), (x+w*.5, s+h*.24), (x+w*.55, y-h*.3)],
             (6, ACIER, OMBRE), graine=g+3)
    t.boite(NUIT, x-3, s+h*.27, 6, h*.40)
    t.boite(FER, x-1, s+h*.27, 2, h*.40)
    for k in range(4):
        t.boite(OMBRE, x-w*.5, s+h*(.33+k*.1), w, 2)
    # Chambre du signal en encorbellement.
    t.forme(OMBRE, [(x-w*.5, s+h*.27), (x-w*.9, s+h*.2), (x+w*.9, s+h*.2), (x+w*.5, s+h*.27)])
    t.volume([(x-w*.8, s+h*.2), (x-w*.8, s+h*.04), (x-w*.45, s-h*.03), (x+w*.45, s-h*.03),
              (x+w*.8, s+h*.04), (x+w*.8, s+h*.2)], (CLAIR, ACIER, OMBRE), graine=g+5)
    t.boite(NUIT, x-w*.95, s+h*.2, w*1.9, 3)
    t.boite(6, x-w*.95, s+h*.2, w*1.9, 1)
    clef(t, x, round(s+h*.09), round(h*.15), allume)
    for d in (-1, 1):
        t.boite(EMAIL_M, x+d*round(w*.58)-1, s+h*.06, 3, h*.1)
    # Circulation : une descente d'énergie et deux coursives d'entretien.
    c = x+w*.5+4
    conduite(t, [(x+w*.8, s+h*.12), (c+7, s+h*.12), (c+7, s+h*.44), (c, s+h*.5), (c, y)], 3)
    coursive(t, x-w*.5, round(s+h*.5), round(w*.95), -1)
    coursive(t, x+w*.5, round(s+h*.66), round(w*.9), 1)
    t.boite(NOIR, x-w*.42, s+h*.5-9, 5, 9)
    fanal(t, round(x-w*.55), round(s-h*.01), r.randint(12, 18))
    t.boite(NUIT, x+2, s-h*.03-22, 2, 22)
    t.boite(NUIT, x-2, s-h*.03-14, 10, 2)


def usine(t, x, y, h=210, g=2, coupe=True):
    """Le grand puits. Une masse presque aveugle, un épaulement qui abrite les machines."""
    r = Random(g)
    s = y-h
    t.volume([(x-86, y), (x-80, y-54), (x-62, y-88), (x-30, y-92), (x-30, y)], (6, ACIER, FER), (.12, .7), g)
    t.volume([(x-46, y), (x-46, s+30), (x-32, s+18), (x-32, s), (x+34, s), (x+34, s+38), (x+48, s+46), (x+48, y)],
             (6, ACIER, FER), (.16, .66), g+1)
    # Grands panneaux de cuirasse, un ton d'écart seulement.
    for a, b, w, k, c in [(-40, 34, 22, 46, 6), (6, 14, 20, 50, FER), (-12, 78, 30, 28, 6), (18, 96, 26, 40, OMBRE),
                          (-44, 118, 24, 32, FER), (-76, h-74, 26, 22, FER), (4, 136, 18, 24, ACIER)]:
        if b < h-k:
            t.boite(c, x+a, s+b, w, k)
    # Contreforts jusqu'au sol.
    for d in (-34, -2, 30):
        t.volume([(x+d-5, y), (x+d-3, s+h*.45), (x+d+4, s+h*.45), (x+d+8, y)], (6, FER, NUIT), graine=g+d)
    # Bouche de chargement : linteau, ombre, seuil.
    t.boite(NUIT, x-73, y-40, 34, 26)
    t.boite(NOIR, x-70, y-36, 28, 22)
    t.boite(6, x-75, y-43, 38, 3)
    for i in range(3):
        t.boite(OMBRE, x-68+i*9, y-36, 2, 22)
    t.boite(EMAIL_M, x-73, y-47, 34, 4)
    # Réseau : tout part de la masse et rejoint une coursive ou l'épaulement.
    conduite(t, [(x-22, s), (x-22, s+62), (x-52, s+74), (x-52, y-88)], 4)
    conduite(t, [(x+22, s), (x+22, s+88), (x+42, s+96), (x+42, y)], 4)
    conduite(t, [(x+40, s+44), (x+60, s+44), (x+60, y-40), (x+48, y-34)], 3)
    for v, l, d in [(s+58, 34, -1), (s+112, 30, -1), (s+80, 26, 1), (y-50, 22, 1)]:
        coursive(t, x+(48 if d > 0 else -46), round(v), l, d)
    baies(t, x-10, s+h*.5, 4, 7, 3, 9, NOIR, (2,))
    baies(t, x-10, s+h*.5+16, 4, 7, 3, 9)
    fanal(t, x-54, y-90, 16)
    fanal(t, x+66, s+44, 22)
    if not coupe:
        t.boite(NUIT, x-28, s-6, 24, 6)
        fanal(t, x+20, s, 26)


def ruine(t, x, y, h=150, w=26, penche=0., g=3, tons=(FER, ACIER, OMBRE, NUIT)):
    """Tour de logements morte, bâtie droite puis couchée d'un bloc.
    Les dalles tiennent encore, les murs entre elles sont partis par paquets : on voit le ciel."""
    r = Random(g)
    dalle, jour, ombre, creux = tons
    b = type(t)(-w-24, -h-34, w+24, 30)
    b.boite(ombre, -w+3, 0, 2*w-6, 30)
    n = h//9
    arete = round(w*.15)
    pertes = 0
    for i in range(n):
        v = -(i+1)*9
        k = i/n
        # La rupture ronge le sommet d'un seul côté.
        if k > .74:
            pertes += r.randint(0, w//3)
        a, d = -w+r.randint(0, 2), w-r.randint(0, 2)-pertes
        if d-a < 9:
            break
        m = min(arete+r.randint(-1, 1), d-3)
        b.boite(jour, a+1, v+2, m-a-1, 8)
        b.boite(ombre, m, v+2, d-m-1, 8)
        if r.random() < .42:                 # un appartement ouvert sur le vide
            u, l = r.randint(a+2, max(a+3, m-9)), r.randint(7, 15)
            b.boite(-1 if k > .3 else creux, u, v+3, min(l, m-u-1), 5)
            b.boite(creux, u+min(l, m-u-1)//2, v+2, 1, 7)
        elif r.random() < .7:
            u = r.randint(a+2, max(a+3, m-12))
            for q in range(r.randint(1, 3)):
                b.boite(creux, u+q*5, v+4, 3, 4)
        if r.random() < .3:
            b.boite(creux, m+3, v+4, max(1, (d-m)//2), 3)
        c, e = a-r.choice((0, 0, 1, 2, 5)), d+r.choice((0, 0, 0, 2, 6))
        b.boite(dalle, c, v, e-c, 2)
        b.boite(min(jour+1, 11), c, v, m-c, 1)
        if r.random() < .3:
            b.boite(creux, r.choice((c, e-1)), v+2, 1, r.randint(4, 12))
    s = v
    for q in range(3):
        u = r.randint(-w+2, 0)
        b.boite(creux, u, s-r.randint(4, 16), 1, 18)
    b.boite(creux, -w+6, s-5, 9, 7)
    # Rotation au plus proche voisin autour du pied : la tour penche entière.
    ang = math.atan(penche)
    co, si = math.cos(ang), math.sin(ang)
    for yy in range(max(t.t, int(y-h*1.1-50)), min(t.t+t.h, int(y+40))):
        for xx in range(max(t.l, int(x-h-60)), min(t.l+t.w, int(x+h+60))):
            p, q = xx-x, yy-y
            u, v = math.floor(p*co+q*si+.5), math.floor(-p*si+q*co+.5)
            if -b.w//2 < u < b.w//2 and b.t <= v < b.t+b.h:
                c = b.a[v-b.t, u-b.l]
                if c != -1:
                    t.a[yy-t.t, xx-t.l] = c


def viaduc(t, x, y, n=4, pas=76, rupture=2, g=4):
    """La Ligne. Pylônes en A, tablier sous-tendu, une nacelle arrêtée."""
    z = y-104
    for i in range(n):
        u = x+i*pas
        for d in (-1, 1):
            t.volume([(u+d*17-3, y), (u+d*4-3, z), (u+d*4+3, z), (u+d*17+4, y)],
                     (6, ACIER, OMBRE) if d < 0 else (ACIER, FER, NUIT), graine=g+i)
        for v, l in ((y-26, 13), (y-60, 8)):
            t.boite(OMBRE, u-l, v, 2*l, 4)
            t.boite(6, u-l, v, 2*l, 1)
        t.trait(FER, [(u-13, y-26), (u+8, y-58)], 2)
        t.volume([(u-9, z+3), (u-6, z-32), (u+5, z-32), (u+9, z+3)], (6, FER, NUIT), graine=g)
        clef(t, u, z-18, 14)
        fanal(t, u-1, z-32, 9)
        if i < n-1:
            casse = i == rupture
            for q in range(0, pas, 2):
                if casse and 26 < q < 58:
                    continue
                f = 0 if not casse else (max(0, q-10)**2/22 if q < 30 else max(0, pas-10-q)**2/40)
                t.boite(FER, u+q, z+f, 2, 7)
                t.boite(OMBRE, u+q, z+5+f, 2, 3)
                t.boite(CLAIR, u+q, z-1+f, 2, 1)
            if not casse:
                t.cable(NUIT, (u, z-30), (u+pas, z-30), 6)
                t.cable(OMBRE, (u, z+8), (u+pas, z+8), 4, 2)
                for q in range(12, pas-6, 13):
                    k = q/pas
                    haut = z-30+24*k*(1-k)
                    t.boite(FER, u+q, haut, 1, z-haut)
    nacelle(t, round(x+pas*.52), z+8)


def nacelle(t, x, y):
    t.boite(NUIT, x-1, y, 3, 8)
    t.volume([(x-15, y+10), (x-11, y+7), (x+11, y+7), (x+15, y+10), (x+15, y+24), (x+11, y+28), (x-11, y+28), (x-15, y+24)],
             (6, ACIER, OMBRE))
    t.boite(EMAIL_M, x-15, y+20, 31, 3)
    for i in range(4):
        t.boite(NOIR, x-12+i*7, y+11, 5, 7)
    t.boite(FEU_O, x-5, y+11, 5, 7)
    t.boite(FEU, x-5, y+11, 5, 3)


def voussoirs(t, x, y, ri, re, n=13, tons=(CLAIR, 6), a0=180, a1=360):
    """Anneau de pierre à joints rayonnants."""
    def p(r, a):
        a = math.radians(a)
        return x+r*math.cos(a), y+r*math.sin(a)

    def part(a, b, r0, r1, c):
        ts = [a+(b-a)*i/8 for i in range(9)]
        t.forme(c, [p(r0, k) for k in ts]+[p(r1, k) for k in ts[::-1]])
    part(a0, a1, ri-2, re+1, OMBRE)
    for i in range(n):
        a, b = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n
        jour = i < n*.62
        part(a+50/re, b, ri, re-1, tons[i % 2] if jour else (ACIER, 6)[i % 2])
        part(a+50/re, b, ri, ri+(re-ri)*.34, ACIER if jour else FER)
    return p


def arche(t, x, y, r=122, allumee=False):
    """La porte de la vallée. Deux culées massives reçoivent toute la poussée."""
    for d in (-1, 1):
        c = x+d*(r-14)
        t.volume([(c-27, y+92), (c-23, y+30), (c-19, y+4), (c+19, y+4), (c+23, y+30), (c+27, y+92)],
                 (CLAIR, 6, FER), graine=d+7)
        t.volume([(c-22, y+6), (c-22, y-10), (c+22, y-10), (c+22, y+6)], (8, 6, FER), graine=d)
        t.boite(OMBRE, c-24, y+4, 48, 3)
        t.boite(NUIT, c-5, y+26, 10, 34)
        t.boite(FER, c-3, y+28, 6, 32)
        t.boite(EMAIL_M, c-13, y+18, 6, 30)
        t.boite(EMAIL, c-13, y+18, 2, 26)
        coursive(t, c+d*21, y+40, 20, d)
        fanal(t, c+d*16, y-10, 20)
    voussoirs(t, x, y, r-28, r, 15)
    # La clef descend dans l'intrados et tient les deux demi-voûtes.
    t.volume([(x-15, y-r-9), (x+15, y-r-9), (x+9, y-r+38), (x-9, y-r+38)], (8, 6, FER), (.3, .66))
    t.boite(OMBRE, x-18, y-r-12, 36, 4)
    t.boite(8, x-18, y-r-13, 36, 1)
    clef(t, x, y-r+13, 30, allumee)
    for a, h in ((214, 26), (236, 40), (301, 34), (322, 18)):
        u, v = x+(r-29)*math.cos(math.radians(a)), y+(r-29)*math.sin(math.radians(a))
        t.boite(OMBRE, u, v, 1, h)
        t.boite(FER, u-1, v+h, 3, 6)


def gare(t, x, y, g=5):
    """Halle de voyageurs adossée à la roche. Trois travées sous une même voûte."""
    t.volume([(x-104, y), (x-104, y-22), (x+104, y-22), (x+104, y)], (6, ACIER, FER), (.05, .6), g)
    for i in range(9):
        t.boite(OMBRE, x-100+i*24, y-16, 14, 16)
        t.boite(NUIT, x-98+i*24, y-13, 10, 13)
    t.boite(NUIT, x-110, y-26, 220, 5)
    t.boite(CLAIR, x-110, y-26, 220, 1)
    v = y-26
    # Halle : piliers, arcs, verrière sombre.
    for i in (-1, 0, 1):
        c = x+i*58
        t.boite(NUIT, c-22, v-40, 44, 40)
        for a in range(-22, 23):
            h = int((22*22-a*a)**.5)
            t.boite(NUIT if abs(a) % 11 else FER, c+a, v-40-h, 1, h)
        if i == 0:
            t.boite(FEU_O, c-14, v-34, 28, 34)
            t.boite(FEU, c-10, v-28, 20, 28)
            t.boite(FEU_C, c-5, v-20, 10, 20)
        for a in (-11, 0, 11):
            t.boite(OMBRE, c+a-1, v-48, 2, 48)
        voussoirs(t, c, v-40, 22, 30, 9)
        t.boite(OMBRE, c-22, v-40, 44, 2)
    for i in (-87, -29, 29, 87):
        t.volume([(x+i-8, v), (x+i-6, v-44), (x+i+6, v-44), (x+i+8, v)], (CLAIR, ACIER, OMBRE), graine=i)
        t.boite(OMBRE, x+i-9, v-46, 18, 3)
        t.boite(EMAIL_M, x+i-2, v-36, 4, 20)
    # Attique et campanile, à l'aplomb des piliers.
    t.volume([(x-96, v-72), (x-90, v-82), (x+90, v-82), (x+96, v-72)], (CLAIR, 6, FER), (.1, .6), g)
    t.boite(OMBRE, x-98, v-72, 196, 3)
    t.volume([(x+22, v-82), (x+24, v-138), (x+42, v-138), (x+44, v-82)], (CLAIR, ACIER, OMBRE), graine=g)
    t.forme(FER, [(x+20, v-138), (x+33, v-158), (x+46, v-138)])
    t.forme(6, [(x+20, v-138), (x+33, v-158), (x+31, v-138)])
    t.boite(OMBRE, x+19, v-139, 28, 3)
    clef(t, x+33, v-116, 24, True)
    fanal(t, x+32, v-156, 12)
    for i in (-70, -30):
        t.boite(OMBRE, x+i-5, v-92, 10, 10)
        t.boite(6, x+i-6, v-94, 12, 2)


def sanctuaire(t, x, y):
    """Le premier relais. Des marches, une stèle fendue, l'anneau qui la répondait."""
    for i in range(9):
        w = 104-i*8
        t.volume([(x-w, y-i*5-5), (x+w, y-i*5-5), (x+w, y-i*5), (x-w, y-i*5)], (CLAIR, 6, FER), (.3, .7), i)
        t.boite(OMBRE, x-w, y-i*5-1, 2*w, 1)
    v = y-45
    t.volume([(x-28, v), (x-24, v-12), (x+24, v-12), (x+28, v)], (6, ACIER, OMBRE))
    t.volume([(x-20, v-12), (x-24, v-62), (x-15, v-104), (x, v-120), (x+15, v-104), (x+24, v-62), (x+20, v-12)],
             (CLAIR, ACIER, OMBRE), (.3, .55), 2)
    t.forme(NOIR, [(x, v-108), (x+6, v-66), (x, v-22), (x-6, v-66)])
    t.forme(FEU_O, [(x, v-98), (x+4, v-66), (x, v-34), (x-4, v-66)])
    t.forme(FEU, [(x, v-90), (x+2, v-66), (x, v-42), (x-2, v-66)])
    t.boite(FEU_C, x, v-78, 1, 24)
    for q in (-46, -82):
        t.boite(OMBRE, x-23, v+q, 12, 2)
        t.boite(NUIT, x+10, v+q, 12, 2)
    # Quatre bornes, câbles d'ancrage au sommet.
    for d in (-1, 1):
        for q, h in ((62, 34), (88, 24)):
            u, b = x+d*q, y-5*round((104-q)/8)
            t.volume([(u-4, b), (u-3, b-h), (u+3, b-h), (u+4, b)], (CLAIR, ACIER, NUIT))
            t.boite(NUIT, u-5, b-h, 10, 3)
            t.boite(FEU, u-1, b-h+5, 2, 5)
        t.cable(NUIT, (x+d*22, v-70), (x+d*62, y-59), 9, 2)
        t.cable(OMBRE, (x+d*14, v-104), (x+d*250, v-150), 30, 2)


def veilleuse(t, x, y, h=128, allumee=True):
    """Statue assise sous un manteau de pierre. Une seule grande masse, trois familles de plis."""
    k = h/128

    def P(*pts):
        return [(x+a*k, y+b*k) for a, b in pts]
    # Manteau : silhouette, pan éclairé, pan dans l'ombre.
    t.forme(OMBRE, P((-46, 0), (-40, -26), (-36, -52), (-31, -74), (-20, -88), (-14, -96), (-13, -112), (-7, -124), (0, -129),
                     (8, -124), (14, -112), (15, -96), (23, -87), (33, -72), (37, -50), (41, -26), (48, 0)))
    t.forme(ACIER, P((-44, 0), (-38, -26), (-34, -52), (-29, -73), (-18, -86), (-12, -95), (-11, -112), (-6, -122), (0, -127),
                     (-2, -110), (-4, -92), (-10, -76), (-8, -52), (-14, -28), (-12, 0)))
    t.forme(6, P((-42, 0), (-36, -26), (-32, -52), (-27, -71), (-20, -80), (-24, -56), (-27, -28), (-30, 0)))
    t.forme(6, P((-11, -98), (-10, -112), (-5, -121), (-1, -125), (-7, -110), (-7, -98)))
    # Plis qui tombent des épaules vers le creux des genoux.
    for a in (((-20, -80), (-15, -58), (-4, -40)), ((-13, -84), (-8, -66), (0, -52)), ((22, -78), (17, -58), (7, -42)),
              ((14, -84), (10, -66), (4, -54))):
        t.trait(NUIT, P(*a), 2)
        t.trait(6 if a[0][0] < 0 else FER, [(p-2, q) for p, q in P(*a)], 1)
    # Genoux et chute du tissu.
    t.forme(ACIER, P((-27, -34), (-14, -41), (-3, -34), (-6, -14), (-10, 0), (-32, 0)))
    t.forme(FER, P((5, -34), (16, -41), (29, -33), (34, 0), (11, 0), (8, -16)))
    t.trait(CLAIR, P((-27, -34), (-14, -41), (-4, -35)), 2)
    t.trait(6, P((6, -35), (16, -41), (22, -38)), 1)
    t.forme(NUIT, P((-4, -34), (5, -34), (9, 0), (-9, 0)))
    for a, b in ((-26, -34), (-19, -24), (20, 24), (27, 32)):
        t.trait(OMBRE if a < 0 else NUIT, P((a, -28), (b, -2)), 1)
    # Capuche vide. La lumière tient dans la fente, jamais dans un visage.
    t.forme(NOIR, P((0, -119), (7, -111), (8, -97), (2, -88), (-5, -96), (-6, -110)))
    t.trait(CLAIR, P((-6, -110), (0, -119), (7, -111)), 1)
    clef(t, x, round(y-60*k), round(20*k), allumee)
    if allumee:
        for d in (-3, 3):
            t.boite(FEU, x+d-(d > 0), y-105*k, 2, 2)


def marches(t, x, y, l=130, n=8, pas=9, h=4):
    """Un perron large, chaque nez de marche éclairé."""
    for i in range(n):
        w = l-i*pas
        t.volume([(x-w, y-(i+1)*h), (x+w, y-(i+1)*h), (x+w, y-i*h), (x-w, y-i*h)], (ACIER, FER, OMBRE), (.42, .66), i)
        t.boite(CLAIR if i % 2 else 6, x-w, y-(i+1)*h, round(w*1.3), 1)
        t.boite(NUIT, x-w, y-i*h-1, 2*w, 1)
    return y-n*h
