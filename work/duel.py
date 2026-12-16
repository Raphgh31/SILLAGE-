"""Bretteur de la salle grise : copie des 79 images du GIF de référence.

Même méthode que work/boss.py : le GIF (900 x 567) est un pixel art agrandi
trois fois puis tramé. Chaque bloc de 3 x 3 redevient un pixel à la couleur
moyenne du bloc, les teintes voisines sont ramenées à la plus fréquente, et
seuls les pixels qui diffèrent du fond sont gardés, au-dessus du reflet.

Le fond du GIF est un gris (105, 105, 105) qui s'éclaircit à l'approche du sol.
Le jeu peint ce même fond, ligne par ligne, derrière le bretteur : halos,
étoiles et arcs restent identiques. L'image 62 éclaire tout l'écran : elle est
rendue par un voile plein écran.

Le script relève aussi, pour chaque image, les zones qui blessent : la lame et
ses arcs (blanc, cyan, crème) et le corps, poussière exclue.

  python duel.py   écrit duel.png, duel.json et duel-planche.png (contrôle ×3)
"""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageSequence

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'references' / 'bretteur.gif'
SCALE = 3
FEET = 149          # ligne des pieds (pixels natifs)
MIRROR = 151        # reflet en dessous
ANCHOR_X = 150      # aplomb du corps au repos
FRAME_MS = 70


def native_frames():
    gif = Image.open(SOURCE)
    frames = [np.asarray(f.convert('RGB'), dtype=float) for f in ImageSequence.Iterator(gif)]
    a = np.stack(frames)
    n, h, w, _ = a.shape
    h, w = h // SCALE * SCALE, w // SCALE * SCALE
    a = a[:, :h, :w]
    return a.reshape(n, h // SCALE, SCALE, w // SCALE, SCALE, 3).mean(axis=(2, 4))


def components(mask, minimum):
    """Boîtes des taches d'au moins `minimum` pixels (4-connexité)."""
    seen = np.zeros_like(mask, bool)
    boxes = []
    H, W = mask.shape
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        stack, pts = [(y0, x0)], []
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            pts.append((y, x))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                v, u = y + dy, x + dx
                if 0 <= v < H and 0 <= u < W and mask[v, u] and not seen[v, u]:
                    seen[v, u] = True
                    stack.append((v, u))
        if len(pts) >= minimum:
            ys, xs = zip(*pts)
            boxes.append([int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1])
    return boxes


def extract():
    N = native_frames()
    n, h, w, _ = N.shape
    edge = np.concatenate([N[:, :, :4], N[:, :, -4:]], axis=2)
    bg = np.median(edge, axis=2)
    diff = np.abs(N - bg[:, :, None, :]).max(-1)
    rows = np.arange(h)[None, :, None]
    mask = diff > np.where(rows < 138, 2.5, 6)
    mask[:, MIRROR:] = False
    colors = np.clip(N.round(), 0, 255).astype(int)
    keys, counts = np.unique(colors[mask], axis=0, return_counts=True)
    reps, remap = [], {}
    for k in keys[np.argsort(-counts)]:
        k = tuple(int(v) for v in k)
        close = [r for r in reps if sum((a - b) ** 2 for a, b in zip(k, r)) < 36]
        remap[k] = close[0] if close else k
        if not close:
            reps.append(k)
    flat = colors.copy()
    flat[mask] = np.array([remap[tuple(int(v) for v in p)] for p in colors[mask]])
    flashes = {i: float(bg[i, 0, 0]) for i in range(n) if abs(bg[i, 0, 0] - bg[0, 0, 0]) > 1}
    return N, bg, flat, mask, flashes, len(reps)


def build():
    N, bg, flat, mask, flashes, palette = extract()
    n = flat.shape[0]
    ys, xs = np.where(mask.any(0))
    l, t, r, b = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    fw, fh = r - l, b - t
    cols = 10
    sheet = np.zeros(((n + cols - 1) // cols * fh, cols * fw, 4), np.uint8)
    for i in range(n):
        x, y = i % cols * fw, i // cols * fh
        sheet[y:y + fh, x:x + fw, :3] = flat[i, t:b, l:r]
        sheet[y:y + fh, x:x + fw, 3] = mask[i, t:b, l:r] * 255
    grey = float(bg[0, 0, 0])
    c = flat.astype(int)
    rr, gg, bb = c[..., 0], c[..., 1], c[..., 2]
    # Blanc froid ou cyan : la poussière, crème et plus chaude, n'en fait pas partie.
    bright = mask & (((np.minimum(np.minimum(rr, gg), bb) >= 170) & (np.maximum(np.maximum(rr, gg), bb) >= 225) & (bb >= rr - 6))
                     | ((bb >= 170) & (gg >= 170) & (rr < 175)))
    dust = mask & (np.abs(rr - gg) < 22) & (np.abs(gg - bb) < 26) & (rr > 120) & (rr < 235)
    halo = np.abs(c - grey).max(-1) < 32
    body = mask & ~dust & ~halo
    ax, ay = ANCHOR_X - l, FEET - t
    blades, bodies = [], []
    for i in range(n):
        boxes = components(bright[i, t:b, l:r], 18)
        blades.append([[x0 - ax, y0 - ay, x1 - ax, y1 - ay] for x0, y0, x1, y1 in boxes])
        m = body[i, t:b, l:r]
        if m.any():
            yy, xx = np.nonzero(m)
            # Corps : la tache principale, sans les étoiles isolées.
            big = components(m, 40)
            if big:
                x0 = min(q[0] for q in big); y0 = min(q[1] for q in big)
                x1 = max(q[2] for q in big); y1 = max(q[3] for q in big)
                bodies.append([x0 - ax, y0 - ay, x1 - ax, y1 - ay])
            else:
                bodies.append(None)
        else:
            bodies.append(None)
    # Pointe de la lame au repos (image 2) : la scintillation d'alerte y naît.
    yy, xx = np.nonzero(bright[2, t:b, l:r])
    k = int(np.argmin(xx))
    tip = [int(xx[k]) - ax, int(yy[k]) - ay]
    white = max(flashes.values()) if flashes else 255
    veil = {str(i): round((v - grey) / (white - grey), 3) for i, v in flashes.items()}
    floor = [int(round(v)) for v in bg[0, :FEET + 1, 0]]
    meta = {'frames': n, 'cols': cols, 'w': fw, 'h': fh, 'ms': FRAME_MS, 'anchor': [ax, ay],
            'grey': grey, 'veil': veil, 'veil_rgb': int(round(white)), 'palette': palette,
            'blades': blades, 'bodies': bodies, 'tip': tip,
            # Fond du GIF ligne par ligne, du haut du cadre jusqu'aux pieds.
            'floor': floor}
    return Image.fromarray(sheet, 'RGBA'), meta, (N, l, t, r, b)


if __name__ == '__main__':
    image, meta, _ = build()
    image.save(HERE / 'duel.png')
    (HERE / 'duel.json').write_text(json.dumps(meta))
    print({k: meta[k] for k in ('frames', 'w', 'h', 'anchor', 'veil', 'palette', 'tip')})
    w, h = image.size
    plate = Image.new('RGBA', (w, h), (int(meta['grey']),) * 3 + (255,))
    plate.alpha_composite(image)
    plate.resize((w * 3, h * 3), Image.NEAREST).save(HERE / 'duel-planche.png')
