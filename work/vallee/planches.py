"""Planches de comparaison du titre.   python vallee/planches.py dossier   (après immensite.py, depuis work/)"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import titre

D = Path(sys.argv[1])
F = ImageFont.truetype(str(Path(__file__).resolve().parent.parent/'polices/DejaVuSans.ttf'), 18)


def planche(nom, noms):
    W = Image.new('RGB', (1300, len(noms)*400-6), '#0b0f18')
    d = ImageDraw.Draw(W)
    for i, (p, t) in enumerate(noms.items()):
        W.paste(Image.open(D/f'titre-{p}-sarcelle.png').crop((620, 660, 1920, 1024)), (0, i*400+30))
        d.text((8, i*400+5), t, '#efe6dc', F)
    W.save(D/nom)


planche('planche-lettres.png', dict(sillage='1. Le S laisse un sillage', balise='2. Le I est une balise allumée', gradins='3. Les deux L en gradins', orbite="4. Un éclat d'anneau dans le G"))
planche('planche-epaisseurs.png', dict(fin='Fin', moyen='Moyen', fort='Fort'))
