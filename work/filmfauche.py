"""Films du Fauche-Astre : la planche du joueur à côté de la relecture sur grille.

  python filmfauche.py relecture [rangée ...]   ../output/faucheastre-relecture.mp4
      chaque rangée jouée à vitesse réelle (deux tours), puis au ralenti (×4) ;
      à gauche la planche d'origine, à droite les pixels relus.
"""
from pathlib import Path
import json, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import faucheastre as F

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'output'
Z = 4                   # agrandissement des pixels relus (2 points de planche = 1 pixel)
MS = {'repos': 160, 'course': 90, 'recul': 110, 'fauchage': 110, 'ascension': 110, 'charge': 100,
      'frappe': 120, 'revers': 100, 'degats': 80, 'desequilibre': 140, 'mort': 150, 'marche': 120}


def frames(rows):
    meta = json.loads((HERE / 'faucheastre.json').read_text())
    sheet = Image.open(HERE / 'faucheastre.png')
    cw, ch, (ax, ay) = meta['w'], meta['h'], meta['anchor']
    cells = F.read_all()
    font = ImageFont.truetype(str(HERE / 'polices' / 'DejaVuSans-Bold.ttf'), 22)
    out = []
    for name in rows:
        rn = F.NAMES.index(name)
        key = next(k for k in F.SHEETS if name in F.SHEETS[k][1])
        a = Image.open(F.REF / F.SHEETS[key][0]).convert('RGB')
        r = F.SHEETS[key][1].index(name)
        seq = []
        for c in range(6):
            if name == 'repos':
                win, m, x0, y0 = F.mask_of(np.asarray(a).astype(float), r, c)
                px = F.feet_mid(m, x0, y0, r)
            else:
                px = F.COLS[c] + F.FEET
            py = F.GROUND[r] + 1
            # Planche d'origine : même cadre que la cellule de jeu (2 points par pixel).
            src = a.crop((int(round(px - ax * F.P)), int(py - ay * F.P), int(round(px - ax * F.P)) + cw * F.P, int(py - ay * F.P) + ch * F.P))
            src = src.resize((cw * Z, ch * Z), Image.NEAREST)
            rec = Image.new('RGBA', (cw, ch), (83, 85, 92, 255))
            rec.alpha_composite(sheet.crop((c * cw, rn * ch, (c + 1) * cw, (rn + 1) * ch)))
            rec = rec.convert('RGB').resize((cw * Z, ch * Z), Image.NEAREST)
            im = Image.new('RGB', (cw * Z * 2 + 24, ch * Z + 92), (30, 31, 34))
            im.paste(src, (0, 50)); im.paste(rec, (cw * Z + 24, 50))
            d = ImageDraw.Draw(im)
            d.text((14, 12), f'{name} {c + 1}/6 · planche', font=font, fill=(235, 235, 235))
            d.text((cw * Z + 38, 12), 'relecture sur grille (2 points = 1 pixel)', font=font, fill=(235, 235, 235))
            seq.append(im)
        out.append((name, seq))
    return out


def film(rows, path):
    tmp = Path(tempfile.mkdtemp())
    n = 0
    fps = 50
    for name, seq in frames(rows):
        for speed, label, loops in ((1, 'vitesse réelle', 3), (4, 'ralenti ×4', 1)):
            for _ in range(loops):
                for im in seq:
                    shown = im.copy()
                    ImageDraw.Draw(shown).text((14, shown.height - 34), label, font=ImageFont.truetype(str(HERE / 'polices' / 'DejaVuSans.ttf'), 20), fill=(255, 200, 120))
                    for _ in range(max(1, round(MS[name] * speed * fps / 1000))):
                        shown.save(tmp / f'{n:05d}.png'); n += 1
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', str(tmp / '%05d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', str(path)], check=True)
    print('écrit', path, n, 'images')


if __name__ == '__main__':
    if sys.argv[1] == 'relecture':
        rows = sys.argv[2:] or ['repos']
        film(rows, OUT / 'faucheastre-relecture.mp4')
