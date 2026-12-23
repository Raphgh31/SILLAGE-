"""Le Dormeur, couché face au ciel. Proportions d'un vrai profil, volumes éclairés, palette fixe.

Le profil est décrit debout : s va du sommet du crâne (0) au menton (1), d de la nuque vers
l'avant (0 au front). Une hauteur de tête vaut H pixels. Repères : sourcil .42, œil .50,
base du nez .69, bouche .785. La tête est ensuite couchée : s devient x, d monte.
"""
import math

import numpy as np
from PIL import Image, ImageDraw

from trame import Toile, bruit

H = 146
FACE = [(0, -.44), (.012, -.31), (.05, -.19), (.11, -.10), (.19, -.038), (.27, -.008), (.34, .002), (.40, .001), (.445, -.010),
        (.485, -.019), (.52, -.008), (.56, .018), (.60, .044), (.635, .068), (.655, .077), (.672, .071), (.684, .050), (.692, .026),
        (.705, .013), (.725, .016), (.745, .030), (.760, .042), (.774, .040), (.785, .018), (.797, .032), (.812, .035),
        (.830, .020), (.848, .000), (.872, -.003), (.905, .008), (.94, .006), (.97, -.014), (.992, -.048), (1.0, -.09)]
COU = [(.99, -.135), (.97, -.20), (.975, -.245), (1.03, -.275), (1.12, -.295), (1.21, -.29), (1.30, -.25), (1.40, -.215), (1.55, -.20), (1.75, -.22), (1.9, -.30)]
NUQUE = [(1.9, -.95), (1.2, -.95), (.8, -.93), (.4, -.93), (.18, -.86), (.05, -.70), (.005, -.56)]


def courbe(pts, n=10, ferme=False):
    """Catmull-Rom : passe par chaque point."""
    p = np.array(pts, float)
    q = np.vstack([p[-1], p, p[:2]]) if ferme else np.vstack([p[0], p, p[-1]])
    k = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = [.5*(2*b+(c-a)*k+(2*a-5*b+4*c-d)*k**2+(3*b-a-3*c+d)*k**3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return np.vstack(out+[p[-1:]] if not ferme else out)


class Tete:
    def __init__(self, x, y):
        self.x0, self.y0 = x, y                         # sommet du crâne, hauteur du front
        self.t = Toile(x-24, y-22, x+round(1.95*H), y+round(1.0*H))
        gx, gy = self.t.grille()
        self.s, self.d = (gx+.5-x)/H, (y-gy-.5)/H

    def px(self, s, d):
        return self.x0+s*H, self.y0-d*H

    def masque(self, pts):
        e = 4
        im = Image.new('1', (self.t.w*e, self.t.h*e))
        ImageDraw.Draw(im).polygon([((self.x0+s*H-self.t.l)*e, (self.y0-d*H-self.t.t)*e) for s, d in pts], 1)
        return np.array(im).reshape(self.t.h, e, self.t.w, e).mean((1, 3)) >= .5

    def bosse(self, s, d, a, b, angle=0):
        k = math.radians(angle)
        u, v = self.s-s, self.d-d
        return np.exp(-((u*math.cos(k)+v*math.sin(k))/a)**2-((v*math.cos(k)-u*math.sin(k))/b)**2)

    def ligne(self, c, pts, ep=1):
        self.t.trait(c, [self.px(*p) for p in courbe(pts)], ep)


def gonfler(m, tours=2600):
    """Relief d'un masque : une membrane tendue sur son contour."""
    z = np.zeros(m.shape)
    p = np.pad(m, 1)
    for _ in range(tours):
        q = np.pad(z, 1)
        z = np.where(m, (q[:-2, 1:-1]+q[2:, 1:-1]+q[1:-1, :-2]+q[1:-1, 2:])/4+1, 0)
    return np.sqrt(z)


def dessiner(x, y):
    h = Tete(x, y)
    t = h.t
    face = courbe(FACE)
    corps = h.masque(np.vstack([face, courbe(COU), courbe(NUQUE)]))
    z = gonfler(corps)*.9
    # Modelé du visage. Creux négatifs, pleins positifs, en pixels de relief.
    B = h.bosse
    z += -3.4*B(.480, -.110, .050, .085) + 1.9*B(.500, -.105, .024, .046)          # orbite, globe de l'œil
    z += 1.2*B(.415, -.075, .034, .100, 8)                                         # arcade
    z += 2.4*B(.62, -.165, .11, .10, 25)                                          # pommette
    z += -2.6*B(.755, -.17, .07, .09)                                              # creux de la joue
    z += 1.3*B(.665, .004, .026, .030) - 1.5*B(.662, -.030, .032, .014, 20)        # aile du nez et son sillon
    z += 1.8*B(.762, -.005, .012, .040) + 2.0*B(.808, -.005, .015, .036)           # lèvres
    z += -1.6*B(.785, -.055, .020, .018)                                           # coin de la bouche
    z += 2.6*B(.93, -.055, .045, .055)                                             # menton
    # Mâchoire : le cou passe derrière, plus bas et dans l'ombre.
    machoire = courbe([(.66, -.46), (.74, -.44), (.81, -.375), (.87, -.29), (.935, -.19), (.985, -.13), (1.01, -.09)])
    cou = h.masque(np.vstack([machoire, [(1.95, -.05), (1.95, -1), (.66, -1)]])) & corps
    gy, gx = np.gradient(z)
    n = np.sqrt(gx**2+gy**2+1.0)
    lum = (.22*-gx + .80*gy + .50)/n                                               # jour d'en haut, un peu de gauche
    lum[cou] -= .14+.16*np.exp(-((h.s[cou]-.95)/.16)**2)
    lum += .018*bruit(gx*0+h.s*H/7, h.d*H/5, 4)
    ton = np.select([lum > .955, lum > .84, lum > .67, lum > .47, lum > .27], [10, 9, 8, 7, 6], 5)
    t.a[corps] = ton[corps]
    # Chevelure : des nappes tirées vers l'arrière, comme taillées dans la même pierre.
    lisiere = courbe([(.15, -.055), (.20, -.10), (.265, -.165), (.34, -.225), (.43, -.262), (.50, -.315), (.545, -.40), (.60, -.46), (.68, -.52), (.72, -.62), (.76, -1.0)])
    dehors = courbe([(.60, -1.0), (.2, -1.0), (-.10, -.97), (-.115, -.80), (-.065, -.62), (-.035, -.46), (-.020, -.31), (.018, -.19), (.07, -.105), (.12, -.062), (.15, -.055)])
    chev = h.masque(np.vstack([lisiere, dehors]))
    zc = gonfler(chev, 1500)
    # Les mèches s'enroulent autour d'un point noyé dans la brume. Largeurs inégales,
    # un seul sillon sombre sur trois : on lit une masse coiffée, pas des rayures.
    r = np.hypot(h.s-.62, h.d+.78)
    a = np.arctan2(h.d+.78, h.s-.62)
    m = r*15+.75*np.sin(a*2.3+.4)+.9*bruit(r*6, a*.9, 8)+.16*bruit(a*7, r*20, 9)
    no, f = np.floor(m).astype(int) % 7, m % 1
    gy, gx = np.gradient(zc)
    lc = (.22*-gx+.80*gy+.50)/np.sqrt(gx**2+gy**2+1.0)
    base = np.select([lc > .90, lc > .70, lc > .42], [9, 8, 7], 6)
    sillon = np.array([2, 1, 1, 2, 1, 1, 1])[no]
    reflet = np.array([1, 0, 1, 0, 0, 1, 0])[no]
    fin = (m*3 % 1 < .3) & (bruit(a*6, m, 12) > .05)
    cheveu = np.where(f < .15, base-sillon, np.where((f > .3) & (f < .6), base+reflet, base-fin))
    t.a[chev] = np.clip(cheveu, 4, 10)[chev]
    h.ligne(5, [(.15, -.055), (.20, -.10), (.265, -.165), (.34, -.225), (.43, -.262), (.50, -.315), (.545, -.40)])
    # Col articulé : deux anneaux embrassent le cou.
    for q, c in ((1.085, 5), (1.095, 9), (1.135, 5), (1.145, 8)):
        pts = courbe([(q+.03, -.24), (q+.012, -.36), (q+.02, -.50), (q+.06, -.66)])
        im = Image.new('1', (t.w, t.h))
        ImageDraw.Draw(im).line([(round(u-t.l), round(v-t.t)) for u, v in (h.px(*p) for p in pts)], 1)
        t.a[np.array(im) & corps] = c
    # Traits du visage : peu, mais à leur place.
    h.ligne(6, [(.420, -.040), (.402, -.085), (.394, -.135), (.408, -.190)])       # sourcil
    h.ligne(3, [(.505, -.060), (.521, -.088), (.525, -.118), (.518, -.148), (.503, -.176), (.490, -.190)])  # paupière close
    for s, d in ((.534, -.092), (.537, -.114), (.534, -.136), (.527, -.158)):         # cils
        t.boite(3, *h.px(s, d), 2, 1)
    h.ligne(5, [(.684, .030), (.680, .018), (.683, .008)])                            # narine
    h.ligne(6, [(.688, .000), (.674, -.015), (.655, -.012)])
    h.ligne(4, [(.785, .016), (.787, -.010), (.784, -.034), (.780, -.046)])           # bouche
    # Pierre jointoyée : trois coupes franches, une fêlure sur la joue.
    h.ligne(6, [(.27, -.012), (.285, -.07), (.27, -.13), (.285, -.18)])
    h.ligne(6, [(.60, -.20), (.63, -.245), (.62, -.29), (.66, -.34), (.65, -.39)])
    return h


def visage(t, x, y):
    """Même point d'appel que l'ancien visage : x au milieu du visage, y sous la ligne d'horizon."""
    h = dessiner(x-66, y-32)
    # La pierre reste plus sombre que les neiges du fond : la silhouette se lit de loin.
    a = h.t.a
    a[:] = np.where(a >= 0, np.array([0, 1, 2, 3, 4, 4, 5, 6, 6, 7, 8, 9, 9])[a], a)
    # Un liseré de jour court sur le profil, du front au menton.
    vide = np.pad(a, ((1, 0), (0, 0)), constant_values=-1)[:-1] < 0
    a[(a >= 5) & vide & (h.s > .17) & (h.s < .985)] = 10
    a[(a >= 5) & np.pad(vide & (a >= 0), ((1, 0), (0, 0)))[:-1] & (h.s > .2) & (h.s < .96)] = 8
    relais(h)
    t.coller(h.t)


def relais(h):
    """Le relais greffé à l'oreille : c'est lui qui répond quand la ligne se réveille."""
    t = h.t
    x, y = (round(v) for v in h.px(.575, -.43))
    gx, gy = t.grille()
    d = np.hypot(gx-x, gy-y)
    for r, c in ((14.5, 4), (13.2, 8), (11, 5), (8, 8), (6.5, 4), (3.2, 9)):
        t.a[d < r] = c
    t.a[(d < 13.2) & (d >= 11) & (gx-x > (gy-y)*-1+4)] = 6
    for a in range(0, 360, 45):
        q = math.radians(a+20)
        t.boite(7, x+9.5*math.cos(q), y+9.5*math.sin(q), 1, 1)
