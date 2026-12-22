"""Planches de comparaison du titre.   python vallee/planches.py dossier   (après immensite.py, depuis work/)"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import titre

D = Path(sys.argv[1])
F = ImageFont.truetype(str(Path(__file__).resolve().parent.parent/'polices/DejaVuSans.ttf'), 18)
NOMS = dict(obelisque='A. Obélisque', anneau='B. Anneau', monolithe='C. Monolithe')
W = Image.new('RGB', (1500, 3*310-8), '#0b0f18')
d = ImageDraw.Draw(W)
for i, (p, c) in enumerate(titre.ESSAIS):
    x, y = i % 2*755, i//2*310
    W.paste(Image.open(D/f'titre-{p}-{c}.png').crop((420, 390, 1280, 700)).resize((745, 269), Image.LANCZOS), (x, y+30))
    d.text((x+8, y+5), f'{NOMS[p]}, {c}', '#efe6dc', F)
W.save(D/'planche-titres.png')
