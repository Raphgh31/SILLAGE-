"""Essai de sous-menu : un seul choix à la fois, en grand dans la corniche noire, entre deux flèches. Hors du jeu.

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

MOTS = ('JOUER', 'RÉGLAGES', 'CRÉDITS', 'QUITTER')
CX, CY = 54, 158                                                        # le milieu de la roche pleine
POLICES = Path(__file__).parents[1]/'polices'

PIXELS = dict(zip('JOUERGLASCDITQ', (s.split() for s in (
    '....## ....## ....## ....## ....## ....## ##..## ###### .####.',
    '.####. ###### ##..## ##..## ##..## ##..## ##..## ###### .####.',
    '##..## ##..## ##..## ##..## ##..## ##..## ##..## ###### .####.',
    '###### ###### ##.... ##.... #####. ##.... ##.... ###### ######',
    '#####. ###### ##..## ##..## #####. ####.. ##.##. ##..## ##..##',
    '.##### ###### ##.... ##.... ##.### ##..## ##..## ###### .####.',
    '##.... ##.... ##.... ##.... ##.... ##.... ##.... ###### ######',
    '.####. ###### ##..## ##..## ###### ###### ##..## ##..## ##..##',
    '.##### ###### ##.... ##.... .####. ....## ....## ###### #####.',
    '.##### ###### ##.... ##.... ##.... ##.... ##.... ###### .#####',
    '#####. ###### ##..## ##..## ##..## ##..## ##..## ###### #####.',
    '## ## ## ## ## ## ## ## ##',
    '###### ###### ..##.. ..##.. ..##.. ..##.. ..##.. ..##.. ..##..',
    '.####. ###### ##..## ##..## ##..## ##..## ##.### ###### .###.#'))))


def pixels(mot, cx, h):
    """Lettres posées sur la grille du jeu, 9 pixels de haut."""
    a = np.zeros((H, L))
    g = [PIXELS['E' if c == 'É' else c] for c in mot]
    w = sum(len(q[0])+2 for q in g)-2
    x, y = round(cx-w/2), CY-4
    for c, q in zip(mot, g):
        for j, l in enumerate(q):
            for i, p in enumerate(l):
                if p == '#' and 0 <= x+i < L:
                    a[y+j, x+i] = 1
        if c == 'É':
            a[y-3, x+3:x+5] = a[y-2, x+2:x+4] = 1
        x += len(q[0])+2
    return np.kron(a, np.ones((E, E))), w


def fil(t):
    def f(mot, cx, h):
        w = largeur(mot, h, t)
        return ecrire([(mot, cx-w/2, CY-h/2, h)], t), w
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


LETTRES = dict(fil=('Fil, comme le titre', fil(9)), epais=('Fil épais', fil(17)), stele=('Stèle (Marcellus)', libre('titre/marcellus-400.ttf')),
               large=('Large (Syncopate)', libre('titre/syncopate-700.ttf', .06)), pixel=('Pixel', pixels))
# Chaque flèche de droite, autour de (0, 0) ; celle de gauche est son reflet.
FLECHES = dict(
    triangle=('Triangle', [[(-2, -3), (2.4, 0), (-2, 3)]]),
    losange=('Losange', [[(-3, 0), (0, -3), (3, 0), (0, 3)]]),
    pointe=('Losange étiré', [[(-4.4, 0), (-1.4, -2.6), (5, 0), (-1.4, 2.6)]]),
    double=('Losange + triangle', [[(-4.6, 0), (-3, -1.6), (-1.4, 0), (-3, 1.6)], [(0, -3), (4.2, 0), (0, 3)]]),
    eclat=('Losange fendu', [[(-3, 0), (-.5, -3), (-.5, 3)], [(.6, -3), (4.6, 0), (.6, 3)]]))


def fleches(forme, ecart, cote=None, u=0.):
    """`cote` et `u` : la flèche poussée par le joystick avance un peu."""
    z = 3*E
    im = Image.new('L', (L*z, H*z)); D = ImageDraw.Draw(im)
    for s in (-1, 1):
        for p in FLECHES[forme][1]:
            D.polygon([((CX+s*(ecart+x+(2*u if s == cote else 0)))*z, (CY+y)*z) for x, y in p], 255)
    return np.asarray(im.resize((L*E, H*E), Image.LANCZOS))/255.


def peindre(base, mot, lettres='fil', h=9, forme='double', ecart=None, glisse=0., voile=1., cote=None, u=0.):
    """`ecart` : fixe d'un mot à l'autre, pour que les flèches ne sautent pas."""
    s = SimpleNamespace(im=base.astype(float), x=X, y=Y)
    m, _ = LETTRES[lettres][1](mot, CX+glisse, h)
    m = m*voile
    f = fleches(forme, ecart or max(LETTRES[lettres][1](q, CX, h)[1] for q in MOTS)/2+6.5, cote, u)
    roche = base.sum(2) < 95
    teindre(s, '#a8582c', np.exp(-(((X-CX)/34)**2+((Y-143)/14)**2)*1.5)*roche*.42)
    teindre(s, '#ff9d45', np.clip(flou(m, 1.8*E)*1.2, 0, .38))
    teindre(s, '#ffe9bd', m)
    teindre(s, '#f08a3c', f)
    return Image.fromarray(np.clip(s.im+.5, 0, 255).astype(np.uint8))


Y, X = (np.mgrid[0:H*E, 0:L*E]+.5)/E


def fond():
    return np.asarray(immensite.composer('aube', lanterne=CX))


def planche(base, essais, chemin):
    F = ImageFont.truetype(str(POLICES/'DejaVuSans.ttf'), 20)
    W = Image.new('RGB', (1720, len(essais)*320-6), '#0b0f18'); D = ImageDraw.Draw(W)
    for i, (nom, kw) in enumerate(essais):
        D.text((8, i*320+4), f'{i+1}. {nom}', '#efe6dc', F)
        for j, mot in enumerate(('JOUER', 'RÉGLAGES')):
            W.paste(peindre(base, mot, **kw).crop((0, 800, 855, 1080)), (j*865, i*320+32))
    W.save(chemin)


if __name__ == '__main__':
    D = Path(sys.argv[1]); D.mkdir(exist_ok=True, parents=True)
    b = fond()
    planche(b, [(t, dict(lettres=k, h=6.5 if k == 'large' else 9)) for k, (t, _) in LETTRES.items()], D/'enseigne-polices.png')
    planche(b, [(t, dict(h=h)) for t, h in (('Moyen', 7), ('Grand', 9), ('Très grand', 10.5))], D/'enseigne-tailles.png')
    planche(b, [(t, dict(forme=k)) for k, (t, _) in FLECHES.items()], D/'enseigne-fleches.png')
    peindre(b, 'JOUER').save(D/'enseigne.png')
    peindre(b, 'RÉGLAGES').save(D/'enseigne-reglages.png')
