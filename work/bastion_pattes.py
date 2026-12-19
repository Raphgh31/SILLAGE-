"""Bastion · pattes de crabe (V68).

Dans les planches du joueur, la marche bouge à peine les pattes. Ce script fabrique,
à partir des pixels du repos et de la pose de charge, deux cycles où les pattes
s'alternent très vite, comme un crabe qui détale :
  trot  : 6 images, à partir du repos (marche rapide) ;
  ruee  : 6 images, à partir de la pose de charge (pattes qui pompent pendant la ruée).
Chaque patte est repérée par colonnes sous la hanche. Elle se lève et avance
pendant son élan, puis se pose et recule sous le corps. Les pattes opposées vont
deux à deux, à contretemps. Le déplacement grandit de la hanche (nul) au pied (plein) :
la patte plie au lieu de glisser d'un bloc. La carapace rebondit d'un pixel à chaque appui.
Aucune couleur nouvelle : seuls des pixels existants sont déplacés.
Les deux rangées s'ajoutent après les 72 images d'origine (leurs numéros ne changent pas).

  python bastion_pattes.py     complète bastion.png et bastion.json (à relancer après bastion.py)
"""
from pathlib import Path
import json, math
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
BASE_ROWS = 12
HIP = 9          # la hanche, 9 pixels au-dessus du sol


def legs(cell, ay):
    """Colonnes des pattes : les groupes de colonnes occupées juste au-dessus du sol."""
    band = cell[ay - 6:ay, :, 3] > 0
    cols = band.any(0)
    runs, x = [], 0
    while x < len(cols):
        if cols[x]:
            x0 = x
            while x < len(cols) and cols[x]:
                x += 1
            runs.append((max(x0 - 2, 0), min(x + 2, len(cols))))
        x += 1
    return runs


def stride(cell, ay, phase, lift=3, reach=3, bob=True):
    """Une image du cycle : chaque patte selon sa phase, la carapace selon l'appui."""
    h, w = cell.shape[:2]
    out = cell.copy()
    runs = legs(cell, ay)
    top = ay - HIP
    for n, (x0, x1) in enumerate(runs):
        # Deux groupes à contretemps : pattes 1 et 3 contre 2 et 4.
        p = (phase + (.5 if n % 2 else 0)) % 1
        swing = p < .5
        dy = -lift * math.sin(2 * math.pi * p) if swing else 0
        dx = -reach * math.cos(2 * math.pi * p)
        src = cell[top:ay, x0:x1].copy()
        out[top:ay, x0:x1] = 0
        for j in range(src.shape[0]):
            k = (j + 1) / src.shape[0]                 # 0 à la hanche, 1 au pied
            ox, oy = int(round(dx * k)), int(round(dy * k))
            for i in range(src.shape[1]):
                if src[j, i, 3] == 0:
                    continue
                v, u = top + j + oy, x0 + i + ox
                if 0 <= v < ay and 0 <= u < w and out[v, u, 3] == 0:
                    out[v, u] = src[j, i]
        # Le haut de la patte reste accroché au corps : on recolle la ligne de hanche.
        out[top, x0:x1] = np.where(out[top, x0:x1, 3:4] > 0, out[top, x0:x1], cell[top, x0:x1])
    if bob and (int(phase * 4) % 2):
        # Rebond : à chaque appui, tout ce qui est au-dessus de la hanche descend d'un pixel.
        body = out[:top].copy()
        out[:top] = 0
        shifted = np.zeros_like(out[:top + 1])
        shifted[1:] = body
        mask = shifted[..., 3] > 0
        region = out[:top + 1]
        region[mask] = shifted[mask]
    return out


def build():
    meta = json.loads((HERE / 'bastion.json').read_text())
    sheet = np.asarray(Image.open(HERE / 'bastion.png')).copy()
    W, H = meta['w'], meta['h']
    ax, ay = meta['anchor']
    base = sheet[:BASE_ROWS * H]
    rows = meta['rows'][:BASE_ROWS]
    def cell(r, c):
        return base[r * H:(r + 1) * H, c * W:(c + 1) * W]
    repos = cell(rows.index('repos'), 0)
    charge = cell(rows.index('charge'), 3)
    extra = np.zeros((2 * H, 6 * W, 4), np.uint8)
    for c in range(6):
        ph = c / 6
        extra[0:H, c * W:(c + 1) * W] = stride(repos, ay, ph, lift=5, reach=4, bob=True)
        extra[H:2 * H, c * W:(c + 1) * W] = stride(charge, ay, ph, lift=4, reach=5, bob=False)
    full = np.concatenate([base, extra])
    Image.fromarray(full, 'RGBA').save(HERE / 'bastion.png')
    meta['rows'] = rows + ['trot', 'ruee']
    # Zones de contact : celles de la pose d'origine (les pattes ne changent pas la carapace).
    for key in ('body', 'shield', 'head'):
        if key in meta:
            src = meta[key][:BASE_ROWS * 6]
            meta[key] = src + [src[rows.index('repos') * 6]] * 6 + [src[rows.index('charge') * 6 + 3]] * 6
    (HERE / 'bastion.json').write_text(json.dumps(meta))
    plate = Image.new('RGBA', (full.shape[1], full.shape[0]), (150, 152, 155, 255))
    plate.alpha_composite(Image.fromarray(full, 'RGBA'))
    plate.resize((plate.width * 3, plate.height * 3), Image.NEAREST).save(HERE / 'bastion-planche.png')
    print('pattes : trot et ruée ajoutés ;', len(meta['rows']), 'rangées')


if __name__ == '__main__':
    build()
