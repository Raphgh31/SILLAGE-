"""Planches de comparaison du titre.   python vallee/planches.py dossier   (après immensite.py, depuis work/)"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import titre

D = Path(sys.argv[1])
F = ImageFont.truetype(str(Path(__file__).resolve().parent.parent/'polices/DejaVuSans.ttf'), 18)
NOMS = dict(halo='1. Halo', fil='2. Fil', lame='3. Lame', eclipse='4. Éclipse', arche='5. Arche')
n = len(NOMS)
W = Image.new('RGB', (1500, n*300-6), '#0b0f18')
d = ImageDraw.Draw(W)
for i, (p, c) in enumerate(titre.ESSAIS):
    x, y = i % 2*755, i//2*300
    W.paste(Image.open(D/f'titre-{p}-{c}.png').crop((630, 640, 1920, 1090)).resize((745, 260), Image.LANCZOS), (x, y+30))
    d.text((x+8, y+5), f'{NOMS[p]}, {c}', '#efe6dc', F)
W.save(D/'planche-titres.png')
