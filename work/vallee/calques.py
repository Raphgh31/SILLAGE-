"""Découpe le fond du menu en plans transparents, que le jeu anime (aube.js).

    python vallee/calques.py        (depuis work/, écrit dans vallee/aube/)
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parent)]
import immensite as I
import titre
import voyageuse

ASTRE = I.SOLEILS['aureole']


def scene():
    return I.Scene('aube', I.MARGE)


def mot(s):
    """Le titre se peint dans le cadre d'origine."""
    vu = np.s_[s.h*I.E:(s.h+I.H)*I.E, s.g*I.E:(s.g+I.L)*I.E]
    titre.poser(SimpleNamespace(im=s.im[vu], x=s.x[vu], y=s.y[vu]))


def epave(s):
    t = I.plan(); I.epave(t)
    s.poser(t, .17, 12, astre=ASTRE)


def cadre(s):
    t = I.plan(); I.cadre(t, cables=False)
    s.poser(t, .0, 0, astre=ASTRE)


PLANS = dict(antennes=lambda s: I.antennes(s, ASTRE), souffle=lambda s: I.souffle(s, ASTRE), tours=lambda s: I.tours(s, ASTRE),
             colosse=lambda s: I.grande(s, ASTRE), titre=mot, epave=epave, cadre=cadre)


def calque(peindre):
    """Chaque geste mélange l'image vers une couleur : sur fond noir puis blanc, il livre sa couleur et sa transparence."""
    out = []
    for fond in (0., 255.):
        s = scene()
        s.im = np.full_like(s.im, fond)
        peindre(s)
        out.append(s.im)
    a = np.clip(1-(out[1]-out[0]).mean(2)/255, 0, 1)
    c = out[0]/np.maximum(a, 1e-4)[..., None]
    return a, c


def ecrire(nom):
    if nom == 'ciel':
        s = scene(); I.soleil(s, 'aureole', anime=True)
        Image.fromarray(np.clip(s.im+.5, 0, 255).astype(np.uint8)).save(ICI/'aube'/'ciel.webp', quality=92, method=6)
        return nom, [-s.g, -s.h]
    if nom == 'rayons':                                                 # seulement ce que les rayons ajoutent
        s = scene(); I.soleil(s, 'aureole', anime='rayons')
        z = scene()
        loin = np.clip((np.hypot((z.x-ASTRE[0])*.8, z.y-ASTRE[1])-70)/150, 0, 1)
        z.im *= (1-.26*loin)[..., None]
        z.lumiere(ASTRE[0], ASTRE[1]+6, 165, .8, z.a['halo']); z.lumiere(*ASTRE, 88, .55, z.a['astre'])
        A = I.rvb(z.a['astre'])
        a = np.clip(((s.im-z.im)*(A-z.im)).sum(2)/np.maximum(((A-z.im)**2).sum(2), 1), 0, 1)
        a[np.hypot(z.x-ASTRE[0], z.y-ASTRE[1]) < 41] = 0
        c = np.broadcast_to(A, z.im.shape)
    else:
        a, c = calque(PLANS[nom])
    a[a < 1/300] = 0
    ys, xs = np.nonzero(a)
    E = I.E
    x0, y0, x1, y1 = xs.min()//E, ys.min()//E, xs.max()//E+1, ys.max()//E+1
    z = np.dstack([np.clip(c, 0, 255), a*255])[y0*E:y1*E, x0*E:x1*E]
    Image.fromarray((z+.5).astype(np.uint8), 'RGBA').save(ICI/'aube'/f'{nom}.webp', quality=92, alpha_quality=100, method=6, exact=True)
    return nom, [int(x0)-I.MARGE[0], int(y0)-I.MARGE[1]]


if __name__ == '__main__':
    noms = ['ciel', 'rayons', *PLANS]
    with ProcessPoolExecutor(4) as ex:
        places = dict(ex.map(ecrire, noms))
    data = dict(calques=places, brumes=I.BRUMES, cables=[[*c, *q] for c, q in zip(I.CABLES, ((0, 1), (0, 1), (0, 1.75), (-.75, 1.12)))], astre=ASTRE, voyageuse=voyageuse.lignes('H'), couleurs=voyageuse.COULEURS)
    (ICI/'aube'/'aube.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')))
