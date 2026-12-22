"""Planche des bâtiments : chaque ouvrage à la taille du jeu, avec l'héroïne pour échelle."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import batir
from trame import AUBE, AUBE_O, FEU, Toile, VIDE, bruit

ICI = Path(__file__).resolve().parent


def heroine():
    """Pose de repos aux couleurs du jeu (relevée dans le jeu)."""
    return Image.open(ICI/'heroine640.png').convert('RGBA')


def fond(w, h, graine, soleil):
    t = Toile(0, -h+30, w, 30)
    x, y = t.grille()
    n = (y+h-30)/h*4.4+7.4+.34*bruit(x/150, y/7, graine)
    t.a[:] = np.clip(np.rint(n), 7, 11)
    sx, sy, r = soleil
    d = np.hypot(x-sx, y-sy)
    t.a[d < r*1.55] = np.maximum(t.a[d < r*1.55], 10)
    t.a[d < r*1.25] = AUBE_O
    t.a[d < r] = AUBE
    for k, (ton, base, amp) in enumerate([(9, -96, 46), (8, -48, 34)]):
        c = base+amp*bruit(x/60, 0*y, graine+k+3)+amp*.4*bruit(x/17, 0*y, graine+k+9)+5*bruit(x/5, 0*y, graine+k)
        m = (y > c) & (y < -8+6*bruit(x/40, 0*y, k))
        t.a[m] = ton
    return t


def vignette(nom, dessin, w=320, h=230, graine=1, soleil=(90, -150, 26), loin=.0, sol=True):
    t = fond(w, h, graine, soleil)
    b = Toile(-60, -h-60, w+60, 30)
    dessin(b)
    b.patine(1, graine)
    b.neige()
    b.brume(10, loin, 26, 44, graine)
    b.nettoyer()
    t.coller(b)
    if sol:
        x, y = t.grille()
        c = 5+4*bruit(x/50, 0*y, graine+20)+1.5*bruit(x/9, 0*y, graine+21)
        t.a[y > c] = 10
        t.a[(y > c) & (y < c+3)] = 12
        t.a[y > c+13+3*bruit(x/22, 0*y, 5)] = 8
    im = t.image().convert('RGB')
    im.paste(heroine(), (w-70, h-30+5-88), heroine())
    return nom, im


def planche(sortie):
    v = [
        vignette('Tour-relais', lambda t: batir.relais(t, 150, 6, 168, 25, True, 4), graine=2, soleil=(76, -140, 26)),
        vignette('Grand puits', lambda t: batir.usine(t, 150, 8, 260), graine=5, soleil=(258, -150, 30)),
        vignette('Immeubles morts', lambda t: (batir.ruine(t, 188, 14, 146, 24, .42, 9), batir.ruine(t, 84, 8, 170, 28, 0, 3)),
                 graine=8, soleil=(168, -150, 34)),
        vignette('Viaduc de la Ligne', lambda t: batir.viaduc(t, 36, 14, 4, 80, 2), graine=11, soleil=(210, -170, 24)),
        vignette('Gare des voyageurs', lambda t: batir.gare(t, 142, 8), graine=14, soleil=(66, -150, 28)),
        vignette('Premier relais', lambda t: batir.sanctuaire(t, 146, 8), graine=17, soleil=(146, -118, 62)),
    ]
    k, m, th = 3, 24, 44
    W, H = 320*k, 230*k
    o = Image.new('RGB', (2*W+3*m, 3*(H+th)+m), '#0d1422')
    d = ImageDraw.Draw(o)
    f = ImageFont.truetype(str(ICI.parent/'polices/DejaVuSans-Bold.ttf'), 24)
    for i, (nom, im) in enumerate(v):
        x, y = m+i % 2*(W+m), th+i//2*(H+th)
        o.paste(im.resize((W, H), Image.NEAREST), (x, y))
        d.text((x, y-36), nom, '#eaf2f5', f)
    o.save(sortie)
    print(sortie, o.size, max(len(set(im.getdata())) for _, im in v), 'couleurs au plus')


def bosse(t, l, r, base, amp, ton, g, bord=None):
    """Masse sombre de premier plan, bord déchiré."""
    x, y = t.grille()
    k = np.clip((x-l)/(r-l), 0, 1)
    c = base-amp*np.sin(np.pi*k)**.7+5*bruit(x/17, 0*y, g)+2*bruit(x/5, 0*y, g+1)
    t.a[(y > c) & (x >= l) & (x < r)] = ton
    if bord is not None:
        t.a[(y > c) & (y < c+2) & (x >= l) & (x < r)] = bord


def ronces(t, x, y, n, g, h=26):
    r = np.random.default_rng(g)
    for _ in range(n):
        a, q = x+r.integers(-30, 31), r.integers(8, h)
        t.trait(0, [(a, y+4), (a+r.integers(-4, 5), y-q*.6), (a+r.integers(-12, 13), y-q)], 2)


def cite():
    """Étude 1 · La cité couchée. Deux astres pâles, quatre distances, un seul grain."""
    t = Toile(0, 0, 640, 360)
    x, y = t.grille()
    t.a[:] = np.clip(np.rint(8.6+y/360*2.4+.3*bruit(x/170, y/7, 1)), 8, 11)
    for sx, sy, r in ((432, 84, 60), (366, 146, 25)):
        d = np.hypot(x-sx, y-sy)
        t.a[d < r+7] = 10
        t.a[d < r] = 11 if r > 40 else AUBE_O
    t.a[np.hypot(x-432, y-84) < 52] = AUBE
    # Une montagne couchée, à peine plus sombre que l'air.
    c = np.interp(x[0], [0, 60, 150, 250, 330, 470, 560, 640], [110, 96, 128, 150, 176, 214, 200, 188])
    m = (y > c+7*bruit(x/21, 0*y, 3)+3*bruit(x/6, 0*y, 4)) & (y < 250+12*bruit(x/40, 0*y, 6))
    t.a[m] = 9
    t.a[m & (y > c+46+16*bruit(x/70, y/6, 7))] = 10

    def rang(dessin, loin, bas, haut, g, air=10):
        s = Toile(-120, -120, 760, 400)
        dessin(s)
        s.neige(6, 1, 11, 10)
        s.brume(air, loin, bas, haut, g)
        s.nettoyer()
        t.coller(s)
    rang(lambda s: (batir.ruine(s, 296, 318, 112, 19, -.72, 31), batir.ruine(s, 150, 320, 104, 16, 0, 32),
                    batir.relais(s, 566, 320, 160, 20, False, 5)), .64, 322, 110, 2)
    rang(lambda s: (batir.ruine(s, 226, 330, 168, 19, 0, 34), batir.ruine(s, 330, 336, 196, 25, .80, 35),
                    batir.ruine(s, 420, 338, 66, 24, .06, 36)), .40, 334, 120, 4)
    rang(lambda s: (batir.ruine(s, 516, 338, 222, 34, 0, 42), batir.ruine(s, 44, 300, 142, 30, 0, 38)), .12, 340, 100, 6)
    # Les décombres relient les tours : rien ne flotte.
    for a, b, base, amp, ton, g in ((120, 520, 334, 16, 8, 11), (170, 470, 346, 12, 6, 12)):
        bosse(t, a, b, base, amp, ton, g, ton+2)
    s = Toile(-120, -120, 860, 460)
    batir.ruine(s, 598, 386, 262, 46, .46, 44, (2, 1, 0, 0))
    t.coller(s)
    # Corniche de l'héroïne.
    bosse(t, -90, 214, 268, 6, 1, 21, None)
    m = (y > 262) & (x < 190-(y-262)*.55+7*bruit(y/9, 0*x, 5)+3*bruit(y/3, 0*x, 6))
    t.a[(x < 260) & (y > 250) & ~m & (t.a == 1)] = VIDE
    t.a[t.a == VIDE] = 10
    t.a[m] = 1
    t.a[m & (y < 266+2*bruit(x/9, 0*y, 8))] = 11
    t.a[m & (y > 300+10*bruit(x/24, 0*y, 9))] = 0
    batir.coursive(t, 184, 276, 34, 1)
    bosse(t, 60, 330, 372, 26, 0, 14)
    bosse(t, 440, 720, 366, 44, 0, 15)
    ronces(t, 236, 348, 9, 3, 40)
    ronces(t, 492, 334, 9, 4, 34)
    # Surplomb et suspentes.
    q = np.arange(640)
    p = np.clip(82-q*.42, 0, 99)+8*bruit(q/19, 0*q, 16)+3*bruit(q/5, 0*q, 17)
    for a in range(230):
        t.boite(0, a, 0, 1, max(0, p[a]))
    for a, h in ((22, 118), (68, 84), (96, 70), (133, 52), (590, 60), (602, 96)):
        t.boite(0, a, 0, 2, h)
    t.cable(0, (150, 8), (640, 12), 16, 2)
    return t, (74, 263)


def sanctuaire():
    """Étude 2 · La Veilleuse. Tout ramène à l'anneau : colonnes, câbles, marches."""
    t = Toile(0, 0, 640, 360)
    x, y = t.grille()
    t.a[:] = np.where(np.abs(x-320) < 190, 9, 8)
    t.a[np.abs(x-320) < 62] = 10
    # Colonnes de la salle, plus claires vers le centre, chacune avec fût, arête et bague.
    for c, w, ton in ((66, 30, 6), (150, 34, 7), (490, 34, 7), (574, 30, 6), (236, 24, 9), (404, 24, 9)):
        t.boite(ton, c-w//2, 0, w, 330)
        t.boite(min(11, ton+2), c-w//2+(w-5 if c < 320 else 0), 0, 5, 330)
        t.boite(ton-1, c-w//2+(0 if c < 320 else w-8), 0, 8, 330)
        for v in (62, 196):
            t.boite(ton-2, c-w//2-3, v, w+6, 5)
            t.boite(min(11, ton+2), c-w//2-3, v, w+6, 1)
        if ton < 8:
            batir.clef(t, c, 130, 30)
    # Verrière et rai de jour, en aplats.
    for a, l in ((-34, 12), (-6, 18), (30, 8)):
        m = np.abs((x-320-a)-(y-150)*-.42) < l/2
        t.a[m & (t.a >= 9) & (y < 290)] = 11
    # Anneau du relais.
    cx, cy, r = 320, 128, 82
    for ton, dr, ep in ((7, 3, 1), (12, 0, 3)):
        t.anneau(ton, cx, cy, r+dr, ep, ((-86, 38), (46, 134), (142, 266)))
    for a in range(0, 360, 30):
        q = np.radians(a+15)
        t.trait(12, [(cx+(r+3)*np.cos(q), cy+(r+3)*np.sin(q)), (cx+(r+9)*np.cos(q), cy+(r+9)*np.sin(q))], 2)
    batir.clef(t, cx, cy-r, 30, True)
    s = Toile(-60, -60, 700, 380)
    v = batir.marches(s, 320, 330, 172, 9, 10, 5)
    s.volume([(254, v), (258, v-12), (382, v-12), (386, v)], (7, 5, 3))
    s.boite(2, 252, v-1, 136, 1)
    batir.veilleuse(s, 320, v-12, 156, True)
    for d in (-1, 1):
        u, b = 320+d*122, 330-5*5
        s.volume([(u-5, b), (u-4, b-40), (u+4, b-40), (u+5, b)], (7, 5, 2))
        s.boite(2, u-7, b-42, 14, 4)
        s.boite(FEU, u-1, b-35, 2, 8)
        s.cable(3, (320+d*24, v-118), (320+d*122, b-42), 14, 2)
        s.cable(4, (320+d*14, v-150), (320+d*250, -20), 60, 1)
    s.neige(6, 2, 12, 9)
    t.coller(s)
    # Sol et cadre.
    t.a[y > 330] = 4
    t.a[(y > 330) & (y < 332)] = 9
    for q in range(26):
        t.boite(3 if q % 2 else 5, (q*137) % 640, 334+q % 9*3, 26+q*7 % 40, 1)
    for cote in (-1, 1):
        k = x if cote < 0 else 639-x
        g = 30 if cote < 0 else 50
        b = 58+26*np.cos(y/46+g)+9*bruit(y/15, 0*x, g)+3*bruit(y/5, 0*x, g+1)+np.maximum(0, y-270)*.75+np.maximum(0, 70-y)*1.7
        t.a[k < b+9] = np.minimum(t.a, 3)[k < b+9]
        t.a[k < b] = 0
    ronces(t, 118, 352, 10, 7, 34)
    ronces(t, 524, 352, 10, 8, 34)
    for a, h in ((150, 60), (176, 34), (470, 44), (500, 70)):
        t.boite(0, a, 0, 2, h)
    return t, (216, 332)


def scene(nom, sortie):
    t, (hx, hy) = {'cite': cite, 'veilleuse': sanctuaire}[nom]()
    im = t.image().convert('RGB')
    im.paste(heroine(), (hx-45, hy-88), heroine())
    print(nom, len(set(im.getdata())), 'couleurs')
    im.save(sortie)


if __name__ == '__main__':
    # python etudes640.py planche|cite|veilleuse sortie.png
    planche(sys.argv[2]) if sys.argv[1] == 'planche' else scene(sys.argv[1], sys.argv[2])
