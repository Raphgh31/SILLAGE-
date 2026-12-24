"""Peinture en palette fixe pour l'image de jeu 640 × 360.

Une toile ne contient que des numéros de couleur. La brume, la neige et la
distance déplacent ces numéros le long d'une même rampe : aucun mélange ne peut
créer de teinte hors palette, et tous les ouvrages restent accordés.
"""
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

# Rampe froide, du premier plan à la neige éclairée (0 à 12).
FROIDS = ['#0d1422', '#161f31', '#212c42', '#2e3c55', '#3f5069', '#566a85', '#7088a2',
          '#8ca3ba', '#a8bccd', '#c2d2de', '#d8e4eb', '#eaf2f5', '#fbfdfd']
# Émail, lampes et couchant (13 à 21).
CHAUDS = ['#4a2830', '#7d3a35', '#b95238', '#ea8a45', '#ffc46b', '#fff0b8', '#e6dfd6', '#f3e8d4', '#fbf4e2']
EMAIL_O, EMAIL_M, EMAIL, FEU_O, FEU, FEU_C, AUBE_O, AUBE, AUBE_C = range(13, 22)
TEINTES = np.array([[int(c[i:i+2], 16) for i in (1, 3, 5)] for c in FROIDS + CHAUDS], np.uint8)
VIDE = -1


@lru_cache(maxsize=512)
def _table(graine):
    return np.random.default_rng(graine).uniform(-1, 1, (256, 256))


def bruit(x, y, graine):
    """Bruit de valeur continu."""
    table = _table(int(graine))
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    a, b = x-i, y-j
    a, b = a*a*(3-2*a), b*b*(3-2*b)
    f = lambda d: table[(j+d) % 256, i % 256]*(1-a) + table[(j+d) % 256, (i+1) % 256]*a
    return f(0)*(1-b) + f(1)*b


class Toile:
    """Numéros de couleur, en coordonnées du monde (y vers le bas)."""
    def __init__(self, l, t, r, b):
        self.l, self.t, self.w, self.h = l, t, r-l, b-t
        self.a = np.full((self.h, self.w), VIDE, np.int16)

    def grille(self):
        y, x = np.mgrid[self.t:self.t+self.h, self.l:self.l+self.w]
        return x, y

    def masque(self, pts):
        im = Image.new('1', (self.w, self.h))
        ImageDraw.Draw(im).polygon([(round(x-self.l), round(y-self.t)) for x, y in pts], 1)
        return np.array(im)

    def forme(self, c, pts):
        self.a[self.masque(pts)] = c

    def boite(self, c, x, y, w, h):
        x, y, w, h = round(x)-self.l, round(y)-self.t, round(w), round(h)
        self.a[max(0, y):max(0, y+h), max(0, x):max(0, x+w)] = c

    def trait(self, c, pts, ep=1):
        im = Image.new('1', (self.w, self.h))
        ImageDraw.Draw(im).line([(round(x-self.l), round(y-self.t)) for x, y in pts], 1, ep)
        self.a[np.array(im)] = c

    def volume(self, pts, tons, seuils=(.24, .62), graine=0):
        """Pan éclairé par la gauche : arête claire, face, côté à l'ombre.
        Les limites avancent par blocs francs, comme une maçonnerie."""
        m = self.masque(pts)
        x = np.arange(self.w)[None]
        plein = m.any(1)
        g = np.where(plein, m.argmax(1), 0)[:, None]
        d = np.where(plein, self.w-1-m[:, ::-1].argmax(1), 0)[:, None]
        cale = np.random.default_rng(graine % 9973).integers(-1, 2, self.h//5+2)
        pas = np.repeat(cale, 5)[:self.h, None]
        n = np.maximum(d-g+1, 1)
        u = x-g-np.where(n > 18, pas, 0)       # pas de crénelage sur les membrures fines
        c = np.full(m.shape, tons[-1], np.int16)
        for s, ton in list(zip(seuils, tons))[::-1]:
            c = np.where(u < n*s, ton, c)
        self.a[m] = c[m]
        return m

    def cable(self, c, a, b, creux, ep=1):
        k = np.linspace(0, 1, 70)
        self.trait(c, [(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t+4*creux*t*(1-t)) for t in k], ep)

    def anneau(self, c, x, y, r, ep=1, arcs=((0, 360),)):
        for a, b in arcs:
            for q in range(ep):
                ts = np.radians(np.arange(a, b, 28/r))
                self.trait(c, [(x+(r-q)*np.cos(t), y+(r-q)*np.sin(t)) for t in ts])

    def neige(self, mini=4, ep=2, ton=12, sous=10):
        """Un dépôt sur tout ce qui regarde le ciel et porte au moins `mini` pixels."""
        plein = self.a != VIDE
        haut = plein.copy()
        haut[1:] &= ~plein[:-1]
        haut[0] = False
        haut[:-2] &= plein[1:-1] & plein[2:]        # ni les câbles ni les garde-corps
        for j, i in zip(*np.nonzero(haut)):
            if i and haut[j, i-1]:
                continue
            n = 1
            while i+n < self.w and haut[j, i+n]:
                n += 1
            if n < mini:
                continue
            self.a[j, i:i+n] = ton
            for q in range(1, ep):
                if j+q < self.h:
                    bas = self.a[j+q, i+q:i+n-q]
                    bas[bas != VIDE] = sous

    def patine(self, densite=1., graine=1):
        """Coulures et reprises de parement : un ton d'écart, deux pixels de large."""
        r = np.random.default_rng(graine)
        for _ in range(int((self.a != VIDE).sum()/210*densite)):
            j, i = r.integers(0, self.h-18), r.integers(0, self.w-9)
            c = self.a[j, i]
            if not 3 <= c <= 8:
                continue
            l, h = (2, r.integers(5, 17)) if r.random() < .7 else (r.integers(4, 9), 2)
            zone = self.a[j:j+h, i:i+l]
            zone[zone == c] = c+(-1 if r.random() < .62 else 1)

    def brume(self, vers=10, loin=0., bas=None, haut_brume=90, graine=1, relief=7):
        """Distance puis nappe au pied, en paliers francs vers la valeur de l'air."""
        froid = (self.a >= 0) & (self.a <= 12)
        x, y = self.grille()
        k = np.full(self.a.shape, loin, float)
        if bas is not None:
            onde = relief*bruit(x/46, y/14, graine)+relief*.45*bruit(x/13, y/6, graine+1)
            v = np.clip((y+onde-(bas-haut_brume))/haut_brume, 0, 1)
            k = loin+(1-loin)*np.round(v*5)/5
        c = np.rint(self.a+(vers-self.a)*k)
        self.a = np.where(froid, c, self.a).astype(np.int16)
        chaud = (self.a > 12) & (k > .5)
        self.a[chaud] = vers

    def nettoyer(self, passes=1):
        """Un pixel sans aucun voisin de sa valeur prend celle qui l'entoure."""
        for _ in range(passes):
            p = np.pad(self.a, 1, constant_values=-9)
            v = np.stack([p[1+j:1+j+self.h, 1+i:1+i+self.w]
                          for j in (-1, 0, 1) for i in (-1, 0, 1) if i or j])
            seul = (v == self.a).sum(0) == 0
            seul &= (self.a >= 0) & (self.a <= 12)
            meilleur, compte = self.a.copy(), np.zeros(self.a.shape, int)
            for q in range(8):
                n = (v == v[q]).sum(0)
                ok = (n > compte) & (v[q] >= 0)
                meilleur[ok], compte[ok] = v[q][ok], n[ok]
            self.a = np.where(seul, meilleur, self.a)

    def coller(self, t):
        """Pose une autre toile à ses coordonnées du monde."""
        l, h = max(self.l, t.l), max(self.t, t.t)
        r, b = min(self.l+self.w, t.l+t.w), min(self.t+self.h, t.t+t.h)
        if r <= l or b <= h:
            return
        s = t.a[h-t.t:b-t.t, l-t.l:r-t.l]
        c = self.a[h-self.t:b-self.t, l-self.l:r-self.l]
        c[s != VIDE] = s[s != VIDE]

    def reprendre(self, image, l, t, froids=None):
        """Ramène un dessin RVB existant aux couleurs de la palette."""
        im = np.array(image.convert('RGBA')).astype(int)
        lot, inv = np.unique(im.reshape(-1, 4), axis=0, return_inverse=True)
        poids = np.array([.30, .45, .25])
        no = (((lot[:, None, :3]-TEINTES[None].astype(int))**2)*poids).sum(2)
        no[:, 19:] = 1e9                       # l'aube est réservée au ciel
        c = no.argmin(1)
        c[lot[:, 3] < 128] = VIDE
        s = Toile(l, t, l+im.shape[1], t+im.shape[0])
        s.a = c[inv].reshape(im.shape[:2]).astype(np.int16)
        self.coller(s)

    def image(self):
        out = np.zeros((self.h, self.w, 4), np.uint8)
        m = self.a != VIDE
        out[m, :3] = TEINTES[self.a[m]]
        out[m, 3] = 255
        return Image.fromarray(out)

    def enregistrer(self, chemin):
        """PNG à palette : les numéros de la toile, tels quels. Le dernier est le vide."""
        n = len(TEINTES)
        im = Image.fromarray(np.where(self.a == VIDE, n, self.a).astype(np.uint8), 'P')
        im.putpalette(TEINTES.tobytes()+bytes(3))
        im.save(chemin, optimize=True, transparency=n)
