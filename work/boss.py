"""Boss de la salle grise : copie des 77 images du GIF de référence.

Le GIF (750 x 750) est un pixel art agrandi trois fois puis tramé par
l'encodeur GIF. Chaque bloc de 3 x 3 redevient un pixel, à la couleur moyenne
du bloc, ce qui annule le tramage. Les teintes voisines (écart inférieur à 6)
sont ensuite ramenées à la plus fréquente pour retrouver les aplats.

Le fond du GIF est un gris uni (89, 89, 89) avec une bande plus claire au sol
et un reflet. On ne garde que les pixels qui diffèrent du fond, au-dessus du
reflet. Les halos lumineux restent tels qu'ils apparaissent sur ce gris : le
jeu peint exactement ce gris derrière le boss, la copie est donc conforme.
Sur la bande claire, l'éclat ajouté par le sol est retiré des halos.

Les images 29 à 32 éclaircissent tout l'écran : ce flash est rendu à part,
par un voile plein écran de la teinte et de l'opacité mesurées.

  python boss.py   écrit boss.png (planche) et boss-planche.png (contrôle ×3)
"""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageSequence

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'references' / 'boss.gif'
SCALE = 3          # agrandissement du GIF
BAND = 165         # début de la bande claire du sol (pixels natifs)
MIRROR = 190       # ligne du reflet : rien n'est gardé en dessous
GREY = 89          # fond du GIF
FRAME_MS = 60


def native_frames():
    gif = Image.open(SOURCE)
    frames = [np.asarray(f.convert('RGB'), dtype=float) for f in ImageSequence.Iterator(gif)]
    a = np.stack(frames)
    n, h, w, _ = a.shape
    return a.reshape(n, h // SCALE, SCALE, w // SCALE, SCALE, 3).mean(axis=(2, 4))


def extract():
    N = native_frames()
    n, h, w, _ = N.shape
    # Fond ligne par ligne, mesuré sur les bords gauche et droit de chaque image.
    edge = np.concatenate([N[:, :, :4], N[:, :, -4:]], axis=2)
    bg = np.median(edge, axis=2)
    diff = np.abs(N - bg[:, :, None, :]).max(-1)
    rows = np.arange(h)[None, :, None]
    mask = diff > np.where(rows < BAND, 2.5, 4.5)
    mask[:, MIRROR:] = False
    # Sur la bande claire, un halo a reçu la clarté du sol : on la retire.
    lift = bg - bg[:, :1, :]
    glow = (diff < 40) & (rows >= BAND)
    colors = N - np.where(glow[..., None], lift[:, :, None, :], 0)
    colors = np.clip(colors.round(), 0, 255).astype(int)
    # Aplats : chaque teinte rejoint la plus fréquente à moins de 6 d'écart.
    keys, counts = np.unique(colors[mask], axis=0, return_counts=True)
    order = np.argsort(-counts)
    reps, remap = [], {}
    for k in keys[order]:
        k = tuple(int(v) for v in k)
        close = [r for r in reps if sum((a - b) ** 2 for a, b in zip(k, r)) < 36]
        remap[k] = close[0] if close else k
        if not close:
            reps.append(k)
    flat = colors.copy()
    pixels = colors[mask]
    flat[mask] = np.array([remap[tuple(int(v) for v in p)] for p in pixels])
    ys, xs = np.where(mask.any(0))
    box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    flashes = {}
    for i in range(n):
        top = bg[i, 0, 0]
        if abs(top - GREY) > 1:
            flashes[i] = top
    return flat, mask, box, flashes, len(reps)


def build():
    flat, mask, (l, t, r, b), flashes, palette = extract()
    n = flat.shape[0]
    fw, fh = r - l, b - t
    cols = 11
    sheet = np.zeros(((n + cols - 1) // cols * fh, cols * fw, 4), np.uint8)
    for i in range(n):
        x, y = i % cols * fw, i // cols * fh
        sheet[y:y + fh, x:x + fw, :3] = flat[i, t:b, l:r]
        sheet[y:y + fh, x:x + fw, 3] = mask[i, t:b, l:r] * 255
    image = Image.fromarray(sheet, 'RGBA')
    # Point d'ancrage : la pointe de la jambe, au repos (image 0).
    ys, xs = np.where(mask[0, :, :])
    foot_y = int(ys.max())
    foot_x = int(round(xs[ys == foot_y].mean()))
    # Zone de touche : le corps et la cape de l'image 0, sans les effets.
    body = mask[0]
    bys, bxs = np.where(body)
    hurt = [int(bxs.min() - l), int(bys.min() - t), int(bxs.max() - l + 1), int(bys.max() - t + 1)]
    # Voile : teinte du blanc de l'image 29, opacité pour retrouver le gris mesuré.
    white = flashes.get(29, 243)
    veil = {str(i): round(float((v - GREY) / (white - GREY)), 3) for i, v in flashes.items()}
    meta = {
        'frames': n, 'cols': cols, 'w': fw, 'h': fh, 'ms': FRAME_MS,
        'anchor': [foot_x - l, foot_y - t], 'hurt': hurt,
        'veil': veil, 'veil_rgb': int(round(white)), 'grey': GREY,
        'opens': 3, 'palette': palette,
    }
    return image, meta


if __name__ == '__main__':
    image, meta = build()
    image.save(HERE / 'boss.png')
    (HERE / 'boss.json').write_text(json.dumps(meta))
    print(json.dumps(meta))
    # Planche de contrôle sur le gris du GIF, agrandie trois fois.
    w, h = image.size
    plate = Image.new('RGBA', (w, h), (GREY, GREY, GREY, 255))
    plate.alpha_composite(image)
    plate.resize((w * 3, h * 3), Image.NEAREST).save(HERE / 'boss-planche.png')
