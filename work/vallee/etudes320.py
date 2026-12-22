"""Études de la Vallée au format 320 × 180, hors du jeu : le Dormeur redessiné, avant et après.

    python vallee/etudes320.py        (depuis work/, écrit dans vallee/etudes320/)

Pour intégrer après accord : reporter les remplacements REPRISES dans peindre320.py.
"""
import inspect
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

import apercu320
import dormeur
import menu320
import peindre320

SORTIE = Path(__file__).resolve().parent/'etudes320'
# Tête remontée, plus sombre que les neiges ; deux éperons abaissés qui cachaient la bouche.
REPRISES = {'vestiges': ('visage(s, 462, -10), .10, 44, 70, 7, 9)', 'visage(s, 458, -24), .06, 44, 62, 7, 9, .3)'),
            'coteau': ('(668, 716, -62), (724, 800, -100)', '(668, 716, -40), (724, 800, -58)')}


def main():
    SORTIE.mkdir(exist_ok=True)
    cams = (1560, 1860, 2150)
    planche = Image.new('RGB', (2*640+10, len(cams)*370-10))
    vues = lambda x: [planche.paste(apercu320.vue(c).resize((640, 360), 0), (x, i*370)) for i, c in enumerate(cams)]
    vues(0)
    peindre320.visage = dormeur.visage
    with TemporaryDirectory() as d:
        peindre320.DOSSIER = Path(d)
        for nom, (avant, apres) in REPRISES.items():
            source = inspect.getsource(getattr(peindre320, nom))
            assert source.count(avant) == 1, nom
            exec(source.replace(avant, apres), peindre320.__dict__)
            getattr(peindre320, nom)()
            apercu320.I[nom] = Image.open(Path(d)/f'{nom}.png').convert('RGBA')
    vues(650)
    planche.save(SORTIE/'dormeur-avant-apres.png')
    apercu320.vue(1860).resize((1280, 720), 0).save(SORTIE/'dormeur.png')
    menu320.image(menu320.composer()).resize((1280, 720), 0).save(SORTIE/'menu.png')


if __name__ == '__main__':
    main()
