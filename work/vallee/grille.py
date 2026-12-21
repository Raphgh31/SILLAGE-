"""Remet les images de référence de la vallée sur leur vraie grille (un pixel dessiné = 2 × 2 pixels d'image).

Chaque bloc 2 × 2 prend sa couleur majoritaire, puis la palette commune est réduite par familles et les
points isolés rejoignent leurs voisins. Écrit references/vallee/grille/<nom>.png en 360 × 203 et une
vue agrandie ×4 pour juger.     python vallee/grille.py        (depuis work/)
"""
from pathlib import Path
import numpy as np
from PIL import Image

RACINE = Path(__file__).resolve().parents[2]
SRC = RACINE / 'references' / 'vallee'
OUT = SRC / 'grille'
NOMS = ['Arche', 'Lagon', 'Pont']


def grille(a):
    """Phase de la grille : celle où les blocs 2 × 2 sont les plus uniformes."""
    best = None
    for oy in (0, 1):
        for ox in (0, 1):
            b = a[oy:oy + (a.shape[0] - oy) // 2 * 2, ox:ox + (a.shape[1] - ox) // 2 * 2].astype(int)
            h, w = b.shape[0] // 2, b.shape[1] // 2
            blk = b.reshape(h, 2, w, 2, 3)
            err = np.abs(blk - blk.mean((1, 3), keepdims=True)).sum()
            if best is None or err < best[0]:
                best = (err, ox, oy, blk)
    return best[1], best[2], best[3]


def majoritaire(blk):
    """Couleur majoritaire de chaque bloc 2 × 2 (à égalité, la plus proche de la moyenne)."""
    h, w = blk.shape[0], blk.shape[2]
    px = blk.transpose(0, 2, 1, 3, 4).reshape(h, w, 4, 3)
    out = np.zeros((h, w, 3), int)
    moy = px.mean(2)
    d = np.abs(px - moy[:, :, None, :]).sum(3)
    # un pixel compte double s'il a un jumeau dans le bloc
    proche = (np.abs(px[:, :, :, None, :] - px[:, :, None, :, :]).sum(4) < 18).sum(3)
    score = proche * 100 - d
    idx = score.argmax(2)
    for k in range(4):
        out[idx == k] = px[idx == k][:, k] if False else px[:, :, k][idx == k]
    return out


def palette(imgs, n=64):
    tout = np.concatenate([i.reshape(-1, 3) for i in imgs]).astype(np.uint8)
    q = Image.fromarray(tout.reshape(1, -1, 3)).quantize(n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(q.getpalette()[:n * 3]).reshape(n, 3)
    return pal


def nettoyer(idx):
    """Un point seul au milieu d'un aplat prend la couleur de ses voisins."""
    out = idx.copy()
    h, w = idx.shape
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            v = idx[y, x]
            voisins = [idx[y - 1, x], idx[y + 1, x], idx[y, x - 1], idx[y, x + 1]]
            if v not in voisins:
                vals, cnt = np.unique(voisins, return_counts=True)
                if cnt.max() >= 3:
                    out[y, x] = vals[cnt.argmax()]
    return out


def regrouper(m, seuil=16):
    """Palette par image : les nuances voisines (bruit de compression) fusionnent vers la plus
    fréquente ; les couleurs rares mais franches (oiseau, veine turquoise) gardent leur place."""
    cols, cnt = np.unique(m.reshape(-1, 3), axis=0, return_counts=True)
    ordre = np.argsort(-cnt)
    centres = []
    for i in ordre:
        c = cols[i]
        if centres:
            d = np.sqrt(((np.array(centres) - c) ** 2).sum(1))
            if d.min() < seuil:
                continue
        centres.append(c)
    pal = np.array(centres)
    d = ((m[:, :, None, :] - pal[None, None]) ** 2).sum(3)
    return pal, d.argmin(2)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for nom in NOMS:
        a = np.array(Image.open(SRC / f'{nom}.png').convert('RGB'))
        ox, oy, blk = grille(a)
        m = majoritaire(blk)
        pal, idx = regrouper(m)
        idx = nettoyer(idx)
        im = pal[idx].astype(np.uint8)
        Image.fromarray(im).save(OUT / f'{nom}.png')
        Image.fromarray(im).resize((im.shape[1] * 4, im.shape[0] * 4), Image.NEAREST).save(OUT / f'{nom}-x4.png')
        print(nom, 'phase', ox, oy, len(pal), 'couleurs')
