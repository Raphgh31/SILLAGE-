"""Essai de sous-menu : un seul choix à la fois, en grand dans la corniche noire, entre deux losanges étirés. Hors du jeu.

python vallee/enseigne.py dossier
"""
import sys
from concurrent.futures import ThreadPoolExecutor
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
# Le losange de Raph : deux petits côtés vers le mot, deux grands qui s'affinent vers l'extérieur.
# Celui de droite, autour de (0, 0) : (points, couleur). Celui de gauche est son reflet. Couleur None : évidé.
CLAIR, ORANGE, SOMBRE = '#ffc27a', '#f08a3c', '#bf5a26'


def courbe(a, c, b, n=24):
    return [tuple((1-q)**2*a[i]+2*q*(1-q)*c[i]+q*q*b[i] for i in (0, 1)) for q in np.linspace(0, 1, n)]


LOSANGES = dict(
    franc=('Franc', [([(-2.4, 0), (0, -2.8), (7.6, 0), (0, 2.8)], ORANGE)]),
    fin=('Fin et long', [([(-1.9, 0), (0, -2), (9, 0), (0, 2)], ORANGE)]),
    courbe=('Côtés creusés', [([(-2.4, 0), (0, -3.2)]+courbe((0, -3.2), (1.7, -.5), (8.6, 0))+courbe((8.6, 0), (1.7, .5), (0, 3.2)), ORANGE)]),
    taille=('Taillé comme une pierre', [([(-2.4, 0), (0, -2.8), (0, 0)], ORANGE), ([(0, -2.8), (7.6, 0), (0, 0)], CLAIR),
                                       ([(-2.4, 0), (0, 2.8), (0, 0)], SOMBRE), ([(0, 2.8), (7.6, 0), (0, 0)], ORANGE)]),
    contour=('Contour seul', [([(-2.6, 0), (0, -3), (8, 0), (0, 3)], ORANGE), ([(-1.5, 0), (.15, -1.95), (5.3, 0), (.15, 1.95)], None)]),
    fendu=('Fendu', [([(-2.8, 0), (-.45, -2.7), (-.45, 2.7)], ORANGE), ([(.45, -2.7), (8, 0), (.45, 2.7)], ORANGE)]))


def losanges(forme, ecart, cote=None, u=0.):
    """Un masque par couleur. `cote` et `u` : le losange poussé par le joystick avance un peu."""
    z = 3*E
    ims = {}
    for s in (-1, 1):
        for pts, c in LOSANGES[forme][1]:
            p = [((CX+s*(ecart+x+(1.6*u if s == cote else 0)))*z, (CY+.5+y)*z) for x, y in pts]
            for k in ([c] if c else list(ims)):
                im = ims.setdefault(k, Image.new('L', (L*z, H*z)))
                ImageDraw.Draw(im).polygon(p, 255 if c else 0)
    return {c: np.asarray(i.resize((L*E, H*E), Image.LANCZOS))/255. for c, i in ims.items()}


def ecart_fixe(lettres, h, mots=MOTS):
    """Le même pour tous les mots : les losanges ne sautent pas quand on défile."""
    return max(LETTRES[lettres](q, CX, h)[1] for q in mots)/2+6.2


def peindre(base, mot, lettres='fil', h=9, forme='franc', ecart=None, glisse=0., voile=1., cote=None, u=0., casse=str):
    s = SimpleNamespace(im=base.astype(float), x=X, y=Y)
    ecart = ecart or ecart_fixe(lettres, h, [casse(q) for q in MOTS])
    m = LETTRES[lettres](casse(mot), CX+glisse, h)[0]*voile
    roche = base.sum(2) < 95
    teindre(s, '#a8582c', np.exp(-(((X-CX)/34)**2+((Y-143)/14)**2)*1.5)*roche*.42)
    teindre(s, '#ff9d45', np.clip(flou(m, 1.8*E)*1.2, 0, .38))
    teindre(s, '#ffe9bd', m)
    for c, f in losanges(forme, ecart, cote, u).items():
        teindre(s, c, f)
    return Image.fromarray(np.clip(s.im+.5, 0, 255).astype(np.uint8))


def marges(base, forme, lettres='fil', h=9):
    """Distance, en pixels du jeu, de chaque pointe au bord de l'image et au vide."""
    bout = max(x for pts, _ in LOSANGES[forme][1] for x, _ in pts)+ecart_fixe(lettres, h)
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
        for j, mot in enumerate(MOTS[:2]):
            W.paste(peindre(base, mot, **kw).crop((0, 800, 855, 1080)), (j*865, i*320+32))
    W.save(chemin)


if __name__ == '__main__':
    D = Path(sys.argv[1]); D.mkdir(exist_ok=True, parents=True)
    b = fond()
    for k in LOSANGES:
        print(k, 'bord et vide :', marges(b, k))
    planches = [
        ([('Capitales, pour comparer', dict(h=8, casse=str.upper)), ('Minuscules', {}), ('Tout en minuscules', dict(casse=str.lower)),
          ('Minuscules, trait épais', dict(lettres='epais')), ('Minuscules, Stèle', dict(lettres='stele'))], D/'enseigne-minuscules.png'),
        ([(t, dict(forme=k)) for k, (t, _) in LOSANGES.items()], D/'enseigne-losanges.png')]
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda a: planche(b, *a), planches))
        for i, q in enumerate(('jouer', 'reglages')):
            peindre(b, MOTS[i], forme='courbe').save(D/f'enseigne-{q}.png')
