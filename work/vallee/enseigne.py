"""Essai de sous-menu : un seul choix à la fois, en grand dans la corniche noire, entre deux losanges étirés. Hors du jeu.

python vallee/enseigne.py dossier
"""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import immensite
from menus import ecrire, largeur, teindre
from titre import E, H, L, flou

MOTS = ('Jouer', 'Réglages', 'Crédits', 'Quitter')
CX, CY = 53, 157                                                        # le milieu de la roche pleine
POLICES = Path(__file__).parents[1]/'polices'

def fil(t, blanc=20):
    def f(mot, cx, h):
        w = largeur(mot, h, t, blanc)
        return ecrire([(mot, cx-w/2, CY-h/2, h)], t, blanc), w
    return f


def libre(nom, blanc=.12):
    def f(mot, cx, h):
        z = 3*E
        p = ImageFont.truetype(str(POLICES/nom), 1000)
        haut = -p.getbbox('H', anchor='ls')[1]
        p = ImageFont.truetype(str(POLICES/nom), round(1000*h*z/haut))
        w = sum(p.getlength(c) for c in mot)+blanc*h*z*(len(mot)-1)
        im = Image.new('L', (L*z, H*z)); D = ImageDraw.Draw(im)
        x = cx*z-w/2
        for c in mot:
            D.text((x, (CY+h/2)*z), c, 255, p, anchor='ls')
            x += p.getlength(c)+blanc*h*z
        return np.asarray(im.resize((L*E, H*E), Image.LANCZOS))/255., w/z
    return f


LETTRES = dict(fil=fil(10), epais=fil(15), stele=libre('titre/marcellus-400.ttf', .05))
# Le losange de Raph : deux petits côtés vers le mot, deux grands qui s'affinent vers l'extérieur, en contour, avec une lueur.
# creux : 0 côtés droits, 1 très creusés ; ep : épaisseur du trait ; lueur : force du halo ; coeur : lumière à l'intérieur.
LONG, COURT, HAUT = 8.4, 2.8, 3.2
LOSANGES = dict(
    leger=('À peine incurvé', dict(creux=.25)),
    moyen=('Un peu plus incurvé', dict(creux=.5)),
    large=('Trait plus large', dict(creux=.35, ep=1.35)),
    lumineux=('Lueur plus forte', dict(creux=.35, lueur=.85)),
    braise=('Braise : le cœur rougeoie', dict(creux=.35, coeur=.38)),
    clair=('Trait clair, lueur orange', dict(creux=.35, couleur='#ffce8c', lueur=.7)))


def courbe(a, b, creux, n=60):
    """De a à b, en se creusant vers le centre du losange."""
    c = [(a[i]+b[i])/2*(1-.62*creux) for i in (0, 1)]
    return [tuple((1-q)**2*a[i]+2*q*(1-q)*c[i]+q*q*b[i] for i in (0, 1)) for q in np.linspace(0, 1, n)]


def losanges(ecart, creux, ep=1.1, cote=None, u=0.):
    """Le trait et l'intérieur. `cote` et `u` : le losange poussé par le joystick avance un peu."""
    z = 3*E
    coins = [(-COURT, 0), (0, -HAUT), (LONG, 0), (0, HAUT)]
    tour = [p for a, b in zip(coins, coins[1:]+coins[:1]) for p in courbe(a, b, creux)]
    w, h = int(13*z), int(8*z)
    im = Image.new('L', (w, h)); ImageDraw.Draw(im).polygon([((x+3.5)*z, (y+4)*z) for x, y in tour], 255)
    plein = np.asarray(im) > 0
    y, x = np.nonzero(plein)
    T = (np.array(tour)+(3.5, 4))*z
    creuse = np.zeros((h, w), bool)
    creuse[y, x] = np.hypot(x[:, None]-T[:, 0], y[:, None]-T[:, 1]).min(1) > ep*z     # même épaisseur partout
    out = []
    for m in (plein & ~creuse, creuse):
        W = Image.new('L', (L*z, H*z))
        for s in (-1, 1):
            q = Image.fromarray((m[:, ::s]*255).astype(np.uint8))
            o = CX+s*(ecart+(1.6*u if s == cote else 0))
            W.paste(q, (round((o-(3.5 if s == 1 else 9.5))*z), round((CY+.5-4)*z)), q)
        out.append(np.asarray(W.resize((L*E, H*E), Image.LANCZOS))/255.)
    return out


def ecart_fixe(lettres, h, mots=MOTS):
    """Le même pour tous les mots : les losanges ne sautent pas quand on défile."""
    return max(LETTRES[lettres](q, CX, h)[1] for q in mots)/2+6.2


def peindre(base, mot, lettres='fil', h=9, forme='moyen', ecart=None, glisse=0., voile=1., cote=None, u=0., casse=str):
    s = SimpleNamespace(im=base.astype(float), x=X, y=Y)
    ecart = ecart or ecart_fixe(lettres, h, [casse(q) for q in MOTS])
    m = LETTRES[lettres](casse(mot), CX+glisse, h)[0]*voile
    roche = base.sum(2) < 95
    teindre(s, '#a8582c', np.exp(-(((X-CX)/34)**2+((Y-143)/14)**2)*1.5)*roche*.42)
    teindre(s, '#ff9d45', np.clip(flou(m, 1.8*E)*1.2, 0, .38))
    teindre(s, '#ffe9bd', m)
    r = dict(couleur='#f08a3c', lueur=.5, coeur=.0, ep=1.1) | LOSANGES[forme][1]
    trait, dedans = losanges(ecart, r['creux'], r['ep'], cote, u)
    plein = trait+dedans
    teindre(s, '#ff8a35', np.clip(flou(plein, 3*E)*1.1+flou(plein, 1.1*E)*.6, 0, 1)*r['lueur']*.8)
    teindre(s, '#ff9d45', dedans*r['coeur'])
    teindre(s, r['couleur'], trait)
    return Image.fromarray(np.clip(s.im+.5, 0, 255).astype(np.uint8))


def marges(base, lettres='fil', h=9):
    """Distance, en pixels du jeu, de chaque pointe au bord de l'image et au vide."""
    bout = LONG+ecart_fixe(lettres, h)
    clair = base[E//2::E, E//2::E].sum(2) > 330
    clair &= np.roll(clair, 1, 0) & np.roll(clair, -1, 0) & np.roll(clair, 1, 1) & np.roll(clair, -1, 1)       # sans les flocons
    y, x = np.nonzero(clair)
    vide = np.hypot(x-(CX+bout), y-CY-.5).min()-1                       # dans toutes les directions
    return round(float(CX-bout), 1), round(float(vide), 1)


Y, X = (np.mgrid[0:H*E, 0:L*E]+.5)/E


def fond():
    return np.asarray(immensite.composer('aube', lanterne=CX))


def planche(base, essais, chemin):
    F = ImageFont.truetype(str(POLICES/'DejaVuSans.ttf'), 20)
    W = Image.new('RGB', (1720, len(essais)*320-6), '#0b0f18'); D = ImageDraw.Draw(W)
    for i, (nom, kw) in enumerate(essais):
        D.text((8, i*320+4), f'{i+1}. {nom}', '#efe6dc', F)
        im = peindre(base, 'Réglages', **kw)
        W.paste(im.crop((0, 800, 855, 1080)), (0, i*320+32))
        W.paste(im.crop((425, 910, 638, 980)).resize((852, 280), Image.LANCZOS), (865, i*320+32))      # quatre fois plus gros
    W.save(chemin)


if __name__ == '__main__':
    D = Path(sys.argv[1]); D.mkdir(exist_ok=True, parents=True)
    b = fond()
    print('bord et vide :', marges(b))
    planche(b, [(t, dict(forme=k)) for k, (t, _) in LOSANGES.items()], D/'enseigne-losanges.png')
    for i, q in enumerate(('jouer', 'reglages')):
        peindre(b, MOTS[i]).save(D/f'enseigne-{q}.png')
