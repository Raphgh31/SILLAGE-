"""Vallée des Dormeurs · les huit plans de la vue D (640 × 360), en palette fixe.

Le relief et les appuis viennent de lieu.py, inchangés. Les fonds défilent peu en
hauteur : la caméra de cette vue suit le relief (vallee.js, valleeRail).

    python vallee/peindre640.py        (depuis work/)
"""
import json
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image

import batir
import ligne
import lieu
import peindre as v15
from trame import AUBE, AUBE_C, AUBE_O, EMAIL, EMAIL_M, Toile, VIDE, bruit

DOSSIER = Path(__file__).resolve().parent/'plans640'
# Défilement horizontal et vertical de chaque plan.
PLANS = {'ciel': (.03, 0), 'loin': (.12, .04), 'chaine': (.28, .09), 'vestiges': (.56, .15),
         'coteau': (.8, .5), 'jeu': (1, 1), 'avant': (1, 1), 'lisiere': (1.19, 1)}
META = {}


def sauver(nom, t, **plus):
    DOSSIER.mkdir(exist_ok=True)
    fx, fy = PLANS[nom]
    META[nom] = dict(fx=fx, fy=fy, grain=1, u=t.l, v=t.t, w=t.w, h=t.h, **plus)
    t.enregistrer(DOSSIER/f'{nom}.png')


def ciel():
    t = Toile(-330, -210, 440, 170)
    x, y = t.grille()
    n = 7.3+(y+210)/250*3.6+.36*bruit(x/170, y/7, 3)+.2*bruit(x/60, y/4, 4)
    t.a[:] = np.clip(np.rint(n), 7, 11)
    # Le couchant : un disque voilé et deux cercles d'air plus clair.
    sx, sy = 86, -96
    d = np.hypot(x-sx, y-sy)
    t.a[d < 92] = np.maximum(t.a[d < 92], 10)
    t.a[d < 68] = 11
    t.a[d < 52] = AUBE_O
    t.a[d < 43] = AUBE
    # Nuées étirées devant l'astre.
    f = bruit(x/70, y/5, 12)+.5*bruit(x/22, y/3, 13)
    t.a[(f > .62) & (d < 88) & (y > sy-22)] = 11
    t.a[(f > .74) & (d >= 88)] = 10
    sauver('ciel', t, haut='#8ca3ba', bas='#eaf2f5')


def crete(nom, l, r, sommets, ton, jour, graine, pied):
    """Une chaîne en deux valeurs : pan au soleil, pan à l'ombre, pied dans la nappe."""
    t = Toile(l, -230, r, 120)
    x, y = t.grille()
    xs = np.arange(l, r)
    h = np.interp(xs, *zip(*sommets))+7*bruit(xs/19, 0*xs, graine)+3*bruit(xs/6, 0*xs, graine+1)
    haut = np.rint(h)[None]
    m = y >= haut
    # Arêtes descendantes : l'ombre part de chaque sommet et file vers la droite.
    dev = x-.45*(y-haut)+9*bruit(x/16, y/22, graine+2)
    p = np.interp(dev, xs, np.gradient(np.interp(xs, *zip(*sommets))+9*bruit(xs/25, 0*xs, graine)))
    t.a[m] = np.where(p < -.05, jour, ton)[m]
    t.a[m & (y < haut+2) & (p < 0)] = min(12, jour+1)
    onde = 9*bruit(x/60, 0*y, graine+5)+4*bruit(x/17, 0*y, graine+6)
    for q, c in ((0, max(jour, 9)), (16, 10), (34, 11)):
        t.a[m & (y > pied+onde+q)] = max(c, jour)
    t.nettoyer(2)
    sauver(nom, t)


def dormeur(t, x, y, k=.8):
    """Le visage couché de la V15, repris point par point puis ramené à la palette."""
    p = v15.Plan('vestiges', 700, -420, 1240, 80)
    vrais = v15.tour, v15.couronne
    v15.tour = v15.couronne = lambda *a, **b: None
    v15.dormeur(p)
    v15.tour, v15.couronne = vrais
    im = p.im.resize((round(p.im.width*k), round(p.im.height*k)), Image.NEAREST)
    s = Toile(0, 0, im.width, im.height)
    s.reprendre(im, 0, 0)
    s.nettoyer(2)
    s.l, s.t = round(x-(950-700)*k), round(y-(-204+420)*k)
    t.coller(s)


def vestiges():
    t = Toile(-170, -260, 2260, 130)

    def poser(dessin, loin, bas=26, haut=96, graine=1, neige=5):
        s = Toile(-170, -260, 2260, 130)
        dessin(s)
        s.patine(.8, graine)
        s.neige(neige, 2, 12, 11)
        s.brume(10, loin, bas, haut, graine)
        s.nettoyer()
        t.coller(s)

    # Les anneaux passent derrière : c'est leur seule place dans la profondeur.
    t.anneau(12, 584, -140, 62, 2, ((8, 96), (104, 238), (246, 352)))
    t.anneau(12, 846, -112, 96, 2, ((150, 262), (268, 330), (337, 368)))
    # L'arrière-pays : des ruines pâles entre les ouvrages.
    poser(lambda s: [batir.ruine(s, *a) for a in ((58, 26, 118, 20, 0, 21), (438, 26, 104, 18, .22, 22),
          (690, 26, 132, 19, 0, 23), (1118, 26, 150, 22, -.26, 24), (1610, 26, 146, 21, 0, 25), (1700, 26, 96, 18, .3, 26))],
          .62, 20, 90, 3)
    poser(lambda s: batir.viaduc(s, 1330, 26, 9, 76, 5, 9), .55, 26, 80, 4)
    poser(lambda s: batir.arche(s, 258, -62, 122), .30, 20, 44, 5)
    poser(lambda s: batir.relais(s, 584, 24, 196, 25, False, 6), .32, 24, 96, 6)
    # Le Dormeur garde ses ombres : c'est le repère de la vallée, pas une montagne de plus.
    poser(lambda s: dormeur(s, 852, -84), .12, 44, 96, 7, 9)
    poser(lambda s: batir.relais(s, 712, 24, 206, 24, False, 7), .22, 24, 96, 7)
    poser(lambda s: batir.usine(s, 1290, 26, 290, 8), .30, 26, 100, 8)
    poser(lambda s: (batir.relais(s, 1470, 26, 170, 23, False, 9), batir.relais(s, 1838, 26, 186, 24, False, 10)), .38, 26, 96, 9)
    for a, b, c in (((362, -104), (562, -138), 26), ((606, -138), (690, -148), 14), ((1336, -196), (1470, -112), 34),
                    ((1492, -108), (1838, -128), 58), ((1860, -126), (2250, -190), 70)):
        t.cable(6, a, b, c)
        t.cable(7, (a[0], a[1]+7), (b[0], b[1]+7), c)
    sauver('vestiges', t)


def paroi(t, l, r, haut, h, graine, neige=True, tons=(5, 4, 3, 2, 1), gauche=True, droite=True, fond=None):
    """Roche en grands drapés. Les plis descendent, dévient avec le vent et portent la neige."""
    rng = np.random.default_rng(graine)
    w = r-l
    y, x = np.mgrid[:h, :w].astype(float)
    bords = 5*bruit(x*0+3, y/21, graine)+2.2*bruit(x*0+9, y/7, graine+1)
    rent = np.minimum(y*.42, 9+3*np.sin(y/37+graine))
    zone = np.ones((h, w), bool)
    if gauche:
        zone &= (x >= rent+bords) | (y < 4)
    if droite:
        zone &= (x < w-rent+bords) | (y < 4)
    if not neige:
        creux = 15*bruit(x/34, 0*y, graine+8)+6*bruit(x/9, 0*y, graine+9)+34*np.abs(x/w-.5)**1.6*2
        zone &= y > 15+creux
    xx = x+11*np.sin(y/58+graine)+9*bruit(x/40, y/46, graine+2)+2.4*bruit(x/9, y/15, graine+3)+y*.10
    # Plis inégaux : un large, un étroit, jamais une série régulière.
    b = [-60.]
    while b[-1] < w+80:
        b.append(b[-1]+float(rng.choice((15, 22, 31, 44, 58))*rng.uniform(.85, 1.15)))
    b = np.array(b)
    k = np.clip(np.searchsorted(b, xx)-1, 0, len(b)-2)
    u = (xx-b[k])/(b[k+1]-b[k])
    force = rng.integers(0, 3, len(b))[k]
    lum = u*4.1+.55*force+.8*bruit(x/12, y/30, graine+4)
    c = np.clip(np.rint(lum), 0, 4).astype(int)
    a = np.array(tons)[c]
    # Ombre portée sous la corniche, en feston.
    if neige:
        a[y < 9+4*bruit(x/14, 0*y, graine+5)] = tons[-1]
    s = np.full((h, w), VIDE, np.int16)
    s[zone] = a[zone]
    # Neige tenue par les arêtes des plis, en virgules qui s'effilent.
    for i, bb in enumerate(b):
        for _ in range(rng.integers(0, 3)):
            y0, n = rng.uniform(12, h*.7), rng.uniform(16, 46)
            v = (y-y0)/n
            ep = 2.7*np.sin(np.pi*np.clip(v, 0, 1))**.7
            m = zone & (v > 0) & (v < 1) & (np.abs(xx-bb-5*v*v) < ep*.5+.2)
            s[m] = 9 if neige else 7
            s[m & (xx-bb-5*v*v < .3) & (ep > 1.6)] = 11 if neige else 8
    if fond is not None:
        n = np.clip((y-fond+7*bruit(x/30, 0*y, graine+7))/56, 0, 1)
        n = np.round(n*4)/4
        s = np.where(s >= 0, np.rint(s+(9-s)*n), s).astype(np.int16)
    if neige:
        ep = np.rint(4.2+1.9*bruit(x/23, 0*y, graine+6)+1.4*bruit(x/6, 0*y, graine+7))
        for lim, ton in ((ep+1, 8), (ep, 10), (ep-1.6, 12)):
            s[zone & (y < lim)] = ton
        s[0:2] = 12
    q = Toile(l, haut, r, haut+h)
    q.a = s
    q.nettoyer(2)
    if neige:
        q.a[:2] = 12
    t.coller(q)


def eboulis(t, l, r, y, graine):
    """Blocs et congères posés sur l'appui : bas, larges, jamais plus hauts qu'un pied."""
    rng = Random(graine)
    for _ in range(max(1, (r-l)//90)):
        x, w = rng.randint(l+8, max(l+9, r-34)), rng.randint(14, 30)
        h = rng.randint(3, 6)
        t.forme(10, [(x-6, y), (x+w*.35, y-h), (x+w*.6, y-h), (x+w, y)])
        t.trait(12, [(x-4, y-1), (x+w*.35, y-h), (x+w*.55, y-h)], 2)
        if rng.random() < .55:
            t.forme(3, [(x+w*.5, y), (x+w*.6, y-h-3), (x+w*.75, y-h-2), (x+w*.95, y)])
            t.trait(11, [(x+w*.58, y-h-3), (x+w*.74, y-h-2)])


def coteau():
    t = Toile(-90, -430, 3080, 120)
    for i, (l, r, h) in enumerate([(-80, 52, -262), (196, 330, -92), (420, 520, -70), (900, 1050, -112),
            (1010, 1130, -76), (1330, 1430, -120), (1440, 1590, -196), (1640, 1790, -120), (1905, 2060, -168),
            (2090, 2200, -128), (2330, 2520, -206), (2560, 2700, -140), (2850, 3040, -262)]):
        s = Toile(t.l, t.t, t.l+t.w, t.t+t.h)
        paroi(s, l, r, h, 118-h, 60+i, False, (8, 7, 7, 6, 6), fond=80)
        s.brume(10, 0, h+190, 120, i)
        t.coller(s)
    sauver('coteau', t)


def reprise(dessin, l, t, r, b, *a):
    """Un ouvrage de la V15 (pont, cabine, station), aux mêmes appuis."""
    p = v15.Plan('jeu', l, t, r, b)
    dessin(p, *a)
    s = Toile(l, t, r, b)
    s.reprendre(p.im, l, t)
    return s


def arbre(t, x, y, h, sens, graine):
    """Un tronc couché par le vent et quatre branches franches."""
    r = Random(graine)

    def branche(x, y, a, n, w, k):
        for j in range(4):
            a += r.uniform(-.3, .3)+sens*.08
            u, v = x+np.sin(a)*n/4, y-np.cos(a)*n/4
            t.trait(1, [(x, y), (u, v)], max(1, round(w*(1-j/6))))
            if w > 3:
                t.trait(4, [(x-1, y), (u-1, v)], 1)
            elif abs(u-x) > 3:
                t.trait(11, [(x, y-1), (u, v-1)], 1)
            if k and j:
                branche(u, v, a+(1 if j % 2 else -1)*r.uniform(.7, 1.2), n*r.uniform(.36, .5), w*.5, k-1)
            x, y = u, v
    branche(x, y, sens*.2, h, 7, 2)


def jeu():
    t = Toile(-40, -620, 3800, 180)
    roches = [b for b in lieu.plateformes() if b['style'] in ('roc', 'gris')]
    joints = {168, 412, 2520, 3050}
    for i, c in enumerate(roches):
        r = 1686 if c['r'] == 1660 else min(c['r'], 3799)
        gouffre = c['l'] >= 1346
        paroi(t, c['l'], r, c['t'], 176-c['t'], 311+i*7, gauche=c['l'] not in joints and c['l'] > 0,
              droite=c['r'] not in joints and r < 3790, fond=120 if gouffre else None)
    for i, c in enumerate(roches):
        eboulis(t, max(0, c['l']), min(3760, c['r']), c['t'], 80+i)
    p = reprise(lambda p: (ligne.pont(p), ligne.culee(p), ligne.cabine(p), ligne.seuil(p)), -40, -760, 3800, 180)
    # Les pieds des ouvrages rejoignent la même nappe que les falaises.
    x, y = p.grille()
    n = np.round(np.clip((y+40+6*bruit(x/30, 0*y, 3))/110, 0, 1)*4)/4
    m = (p.a >= 0) & (p.a <= 12)
    p.a = np.where(m, np.rint(p.a+(9-p.a)*n), p.a).astype(np.int16)
    p.a[(p.a > 12) & (n > .7)] = 9
    t.coller(p)
    for i, (x, y, h, d) in enumerate([(43, -212, 84, -1), (338, -142, 48, 1), (1410, -216, 80, 1), (2888, -302, 48, -1)]):
        arbre(t, x, y, h, d, 5+i)
    bal = []
    for x, y, h, g in [(151, -212, 44, 0), (444, -166, 48, 1), (704, -166, 35, 0), (1378, -216, 34, 0), (1542, -216, 54, 1),
                       (2266, -334, 42, 0), (2424, -302, 46, 1), (3135, -346, 36, 0), (3526, -334, 48, 1)]:
        t.forme(1, [(x-7, y), (x-3, y-7), (x-2, y-h), (x+2, y-h), (x+3, y-7), (x+8, y)])
        t.boite(5, x-2, y-h, 1, h-6)
        t.boite(1, x-5, y-h+5, 10, 3)
        t.boite(11, x-5, y-h+4, 10, 1)
        if g:
            t.boite(1, x-1, y-h-22, 2, 22)
            t.boite(EMAIL, x-1, y-h-24, 2, 3)
        bal.append([x, y-h, bool(g)])
    sauver('jeu', t, miroir='#3f5069', ombre='#566a85', balises=bal)


def avant():
    t = Toile(-40, -620, 3800, 180)
    for i, (l, r, h) in enumerate([(-38, 120, -128), (270, 410, -66), (520, 700, -78), (1360, 1500, -112),
                                   (2150, 2290, -214), (2850, 3010, -190), (3560, 3790, -212)]):
        paroi(t, l, r, h, 176-h, 425+i, False, (2, 1, 1, 0, 0))
    m = t.a != VIDE
    for i, (l, r, y) in enumerate(lieu.PILES):
        t.coller(reprise(v15.pile, l-10, y-2, r+10, lieu.EAU+34, dict(l=l, r=r, t=y), i))
    sauver('avant', t)


def rail(x):
    """Hauteur de caméra : le relief lissé sur environ 300 px, un peu de ciel en plus."""
    xs = np.arange(-20, 3760, 10)
    sol = np.array([next((b['t'] for b in BLOCS if b['l'] <= q < b['r']), np.nan) for q in xs], float)
    ok = ~np.isnan(sol)
    sol = np.interp(xs, xs[ok], sol[ok])
    k = np.exp(-((xs-x)/150.)**2/2)
    return float((sol*k).sum()/k.sum())-38


BLOCS = [b for b in lieu.blocs() if b['l'] >= -20 and b['r'] <= 3800]


def lisiere():
    """Le cadre : masses presque noires en haut et en bas, loin de la course."""
    t = Toile(-60, -640, 4460, 40)
    for i, (cam, dx, w) in enumerate([(300, -300, 150), (560, 210, 90), (1330, -170, 120), (1760, 40, 130),
                                      (2280, 180, 110), (2900, -80, 140), (3420, -260, 120)]):
        r = Random(500+i)
        bas = rail(cam)+158
        x = cam*1.19+dx
        for _ in range(w//5):
            u = x+r.triangular(-w/2, w/2, 0)
            h = r.randint(9, 34)*(1-abs(u-x)/w)+5
            q = r.uniform(-.5, .8)*h
            t.forme(0, [(u-4, bas+30), (u-2, bas-h*.5), (u+q, bas-h), (u+2, bas-h*.45), (u+4, bas+30)])
        m = bruit(np.arange(-w, w)/14, np.zeros(2*w), 40+i)
        for q in range(-w, w):
            hh = (1-(q/w)**2)*13+3*m[q+w]
            if hh > 0:                    # la butte s'efface vers ses bords
                t.boite(0, x+q, bas-hh+(q/w)**4*26, 1, 60)
        for q in (-.3, .25):
            u, h = x+q*w, r.randint(30, 44)
            t.trait(0, [(u, bas), (u+4, bas-h*.7), (u+12, bas-h), (u+18, bas-h+3)], 2)
            t.forme(0, [(u+15, bas-h+1), (u+22, bas-h+2), (u+24, bas-h+11), (u+18, bas-h+12)])
            t.boite(EMAIL, u+18, bas-h+9, 3, 3)
    # Surplombs du haut, avec racines et suspentes.
    for i, (cam, dx, w, h) in enumerate([(300, -330, 210, 44), (2040, 250, 170, 30), (3420, 250, 200, 36)]):
        haut = rail(cam)-202
        x = cam*1.19+dx
        q = np.arange(w*2)
        prof = h*(1-np.abs(q/w-1)**1.7)+7*bruit(q/17, 0*q, 70+i)+3*bruit(q/5, 0*q, 71+i)
        for a, b in zip(q, prof):
            if b > 0:
                t.boite(0, x-w+a, haut-70, 1, 70+b)
        r = Random(i)
        for _ in range(7):
            a = r.randint(w//2, w*3//2)
            t.boite(0, x-w+a, haut, 2, prof[a]+r.randint(8, 26))
    for cam, dx in ((930, 0), (2660, 40)):
        haut, x = rail(cam)-202, cam*1.19+dx
        for d, s, e in ((0, 40, 3), (9, 52, 1)):
            t.cable(0, (x-420, haut-12+d), (x+420, haut-26+d), s, e)
        for q in (-190, -60, 90, 210):
            k = (q+420)/840
            y = haut-12-14*k+160*k*(1-k)
            t.boite(0, x+q, y, 1, 9)
            t.boite(0, x+q-3, y+9, 7, 12)
            t.boite(EMAIL_M, x+q-1, y+12, 3, 6)
    sauver('lisiere', t)


def construire():
    ciel()
    crete('loin', -330, 780, [(-330, -60), (-230, -112), (-150, -70), (-60, -128), (20, -62), (110, -150), (190, -84),
          (300, -58), (390, -138), (470, -74), (560, -160), (650, -80), (780, -120)], 9, 10, 71, 14)
    crete('chaine', -260, 1330, [(-260, -58), (-150, -96), (-60, -34), (60, -70), (150, -26), (260, -88), (380, -30),
          (470, -112), (590, -40), (700, -84), (800, -30), (920, -128), (1040, -52), (1150, -100), (1330, -36)], 8, 9, 26, 16)
    vestiges()
    coteau()
    jeu()
    avant()
    lisiere()
    # La hauteur de caméra est calculée une fois ici, puis lue telle quelle par le jeu.
    trajet = [round(rail(x), 2) for x in range(-20, 3761, 10)]
    (DOSSIER/'plans.json').write_text(json.dumps(dict(plans=META, rail=trajet), separators=(',', ':')))


if __name__ == '__main__':
    construire()
    print({k: (v['w'], v['h']) for k, v in META.items()})
