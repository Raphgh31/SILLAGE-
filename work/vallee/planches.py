"""Planches de comparaison du titre.   python vallee/planches.py dossier   (après immensite.py, depuis work/)"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import titre

D = Path(sys.argv[1])
F = ImageFont.truetype(str(Path(__file__).resolve().parent.parent/'polices/DejaVuSans.ttf'), 18)
NOMS = dict(relique='Relique', bloc='Bloc', traine='Traîne', stele='Stèle', marcellus='Marcellus', federo='Federo', syncopate='Syncopate', unica='Unica')


def planche(nom, essais, legende):
    n = (len(essais)+1)//2
    W = Image.new('RGB', (1500, n*350-8), '#0b0f18')
    d = ImageDraw.Draw(W)
    for i, (p, c) in enumerate(essais):
        x, y = i//n*755, i % n*350
        W.paste(Image.open(D/f'titre-{p}-{c}.png').crop((420, 330, 1280, 690)).resize((745, 312), Image.LANCZOS), (x, y+30))
        d.text((x+8, y+5), legende(i, p, c), '#efe6dc', F)
    W.save(D/nom)


planche('planche-polices.png', titre.FORMES, lambda i, p, c: f'{i+1}. {NOMS[p]} ({"pixels" if i < 4 else "net"}), {c}')
planche('planche-couleurs.png', [(p, c) for p in ('bloc', 'stele') for c in titre.COULEURS], lambda i, p, c: f'{NOMS[p]}, {c}')
