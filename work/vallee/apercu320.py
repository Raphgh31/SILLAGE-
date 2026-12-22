"""Assemble des images 320 × 180 hors du jeu, pour juger la peinture sans reconstruire."""
import json, sys
from pathlib import Path
from PIL import Image
D = Path(__file__).resolve().parent/'plans320'
M = json.loads((D/'plans.json').read_text())
I = {n: Image.open(D/f'{n}.png').convert('RGBA') for n in M['plans']}


def vue(cam, qui=None):
    k = min(len(M['rail'])-1, max(0, round((cam+20)/10)))
    base, cam = M['rail'][k]/2, max(cam, 300)/2
    o = Image.new('RGBA', (320, 180), '#eaf2f5')
    for n, p in M['plans'].items():
        o.alpha_composite(I[n].crop((0, 0, *I[n].size)), (0, 0)) if False else None
        x, y = round(160-cam*p['fx'])+p['u'], round(101-base*p['fy'])+p['v']
        o.paste(I[n], (x, y), I[n])
    return o.convert('RGB')


if __name__ == '__main__':
    cams = [int(a) for a in sys.argv[2:]]
    o = Image.new('RGB', (2*650, (len(cams)+1)//2*370))
    for i, c in enumerate(cams):
        o.paste(vue(c).resize((640, 360), 0), (i % 2*650, i//2*370))
    o.save(sys.argv[1])
