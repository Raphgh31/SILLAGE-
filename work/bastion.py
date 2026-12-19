"""Bastion : lecture des trois planches du joueur et remise sur grille (V66).

Les planches (references/bastion-0*.png, 1536 × 1024) sont un dessin agrandi
d'environ ×2,37 puis adouci : au repos, la créature occupe 180 × 133 points, soit
76 × 56 pixels (la taille demandée par le joueur). Chaque pixel est lu au cœur de
son bloc (les sous-pixels du bord, mêlés aux voisins, sont écartés), sur une grille
recalée image par image. Puis, comme pour le Fauche-Astre : palette en rampes,
aplats, contours francs, stabilisation d'une image à l'autre et ancrage aux pieds.

  python bastion.py            écrit bastion.png, bastion.json et bastion-planche.png
"""
from pathlib import Path
import json, sys
import numpy as np
from PIL import Image
from faucheastre import components, shift

HERE = Path(__file__).resolve().parent
REF = HERE.parent / 'references'
SHEETS = {
    '01': ('bastion-01-deplacements.png', ['repos', 'marche', 'garde', 'blocage']),
    '02': ('bastion-02-attaques.png', ['pilon', 'poussee', 'charge', 'balayage']),
    '03': ('bastion-03-reactions.png', ['ouverture', 'degats', 'bris', 'mort']),
}
NAMES = [n for k in SHEETS for n in SHEETS[k][1]]
P = 133 / 56                     # points de planche par pixel : 76 × 56 au repos
COLS = [310.5 + 221.9 * c for c in range(6)]
BANDS = [(109, 276), (346, 498), (566, 720), (790, 950)]   # sous les numéros de colonne
BG = np.array([83., 85., 91.])
CW, CH = 112, 72                 # cellule de la planche de jeu, en pixels
AX, AY = 56, 66                  # ancre : centre du corps, ligne sous les pieds
_ROWS = {}


def load(key):
    return np.asarray(Image.open(REF / SHEETS[key][0]).convert('RGB')).astype(float)


def row_mask(a, key, r):
    """Silhouettes d'une rangée entière, chaque tache rattachée à la colonne la plus proche."""
    k = (key, r)
    if k in _ROWS:
        return _ROWS[k]
    y0, y1 = BANDS[r]
    x0 = 205
    win = a[y0:y1, x0:a.shape[1] - 4]
    near = np.abs(win - BG).max(-1) <= 10
    lab, n = components(near, eight=False)
    edge = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1])
    edge.discard(0)
    m = ~np.isin(lab, list(edge))
    hole = (np.abs(win - BG).max(-1) <= 7) & m
    hl, hn = components(hole, eight=False)
    if hn:
        size = np.bincount(hl.ravel())
        m &= ~((size[hl] >= 8) & (hl > 0))
    cl, cn = components(m)
    owner = np.full(cn + 1, -1)
    size = np.bincount(cl.ravel())
    for c in range(1, cn + 1):
        xs = np.nonzero(cl == c)[1]
        owner[c] = int(np.argmin([abs(x0 + xs.mean() - cc) for cc in COLS]))
    # Ligne des pieds : bas de la plus grande tache de la première image (garde debout).
    body = [c for c in range(1, cn + 1) if owner[c] == 0]
    main = max(body, key=lambda c: size[c])
    ground = y0 + np.nonzero((cl == main).any(1))[0].max()
    _ROWS[k] = (win, cl, owner, x0, y0, ground)
    return _ROWS[k]


def mask_of(a, key, r, c):
    win, cl, owner, x0, y0, ground = row_mask(a, key, r)
    m = (owner[cl] == c) & (cl > 0)
    xs = np.nonzero(m.any(0))[0]
    lo, hi = int(max(xs.min() - 4, 0)), int(min(xs.max() + 5, m.shape[1]))
    return win[:, lo:hi], m[:, lo:hi], x0 + lo, y0, ground


def blocks(win, m, ox, oy):
    """Lecture au cœur des blocs : couleurs (h, w, 3) et couverture (h, w)."""
    H, W = m.shape
    nx, ny = int((W - ox) // P), int((H - oy) // P)
    col = np.zeros((ny, nx, 3)); cov = np.zeros((ny, nx)); var = 0.0
    for j in range(ny):
        ya = oy + j * P
        r0, r1 = int(np.ceil(ya)), int(np.floor(ya + P))
        c0_, c1_ = int(round(ya + P * .25)), int(round(ya + P * .75))
        for i in range(nx):
            xa = ox + i * P
            blk = m[r0:r1, int(np.ceil(xa)):int(np.floor(xa + P))]
            cov[j, i] = blk.mean() if blk.size else 0
            if cov[j, i] < .5:
                continue
            core = win[c0_:max(c1_, c0_ + 1), int(round(xa + P * .25)):max(int(round(xa + P * .75)), int(round(xa + P * .25)) + 1)]
            cm = m[c0_:max(c1_, c0_ + 1), int(round(xa + P * .25)):max(int(round(xa + P * .75)), int(round(xa + P * .25)) + 1)]
            px = core[cm] if cm.any() else core.reshape(-1, 3)
            col[j, i] = np.median(px, 0)
            var += ((px - px.mean(0)) ** 2).sum()
    return col, cov, var


def read_cell(a, key, r, c):
    win, m, x0, y0, ground = mask_of(a, key, r, c)
    best = None
    for ox in np.arange(0, P, P / 6):
        for oy in np.arange(0, P, P / 6):
            col, cov, var = blocks(win, m, ox, oy)
            if best is None or var < best[0]:
                best = (var, ox, oy, col, cov)
    _, ox, oy, col, cov = best
    return col, cov, (x0 + ox, y0 + oy), ground


def family(c):
    """0 obsidienne, 1 noyau orange, 2 poussière crème, 3 nervures émeraude."""
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    green = (g - r > 30) & (g >= b - 25)
    orange = (r - b > 70) & (r > 120)
    cream = ~green & ~orange & (c.mean(-1) > 150) & (r >= b)
    return np.where(green, 3, np.where(orange, 1, np.where(cream, 2, 0)))


# Rampes à crans espacés (luminosité) : obsidienne (contour, ombre, plaque, arête),
# noyau (braise, flamme, cœur), poussière (ombre, clair), émeraude (ombre, nervure).
STEPS = {0: [38, 58, 82], 1: [120, 175], 2: [185], 3: [110]}
BASE = np.cumsum([0] + [len(STEPS[k]) + 1 for k in range(3)])


def step_of(col):
    f = family(col); l = col.mean(-1)
    out = np.zeros(f.shape, int)
    for k, cuts in STEPS.items():
        out = np.where(f == k, np.searchsorted(np.array(cuts), l), out)
    return f, out


def palette(cells):
    X = np.concatenate([col[cov >= .5] for col, cov, *_ in cells.values()])
    f, st = step_of(X)
    pal, fams, rank = [], [], []
    for k, cuts in STEPS.items():
        for i in range(len(cuts) + 1):
            S = X[(f == k) & (st == i)]
            if i == len(cuts) and k in (1, 3):
                S = S[S.mean(1) >= np.percentile(S.mean(1), 55)]
            pal.append(np.median(S, 0).round() if len(S) else np.array([128, 128, 128.]))
            fams.append(k); rank.append(i)
    return np.array(pal, float), np.array(fams), np.array(rank)


def label(col, pal, fams):
    f, st = step_of(col)
    return BASE[f] + st


def read_all():
    cells = {}
    for key in SHEETS:
        a = load(key)
        for r in range(4):
            for c in range(6):
                cells[(SHEETS[key][1][r], c)] = read_cell(a, key, r, c) + (r,)
    return cells


def placed(cells, name, c, pal, fams):
    col, cov, (gx, gy), ground, r = cells[(name, c)]
    ax, ay = COLS[c], ground + 1
    i0 = int(np.floor((gx - ax) / P + .5)) + AX
    j0 = int(np.floor((gy - ay) / P + .5)) + AY
    lab = np.full((CH, CW), -1); mes = np.zeros((CH, CW, 3))
    L = np.where(cov >= .5, label(col, pal, fams), -1)
    for j in range(L.shape[0]):
        for i in range(L.shape[1]):
            v, u = j0 + j, i0 + i
            if L[j, i] >= 0 and 0 <= v < CH and 0 <= u < CW:
                lab[v, u] = L[j, i]; mes[v, u] = col[j, i]
    return lab, mes


def tidy(lab, fams, rank):
    """Points détachés effacés (sauf poussière et étincelles), aplats sans grain.
    Le cran le plus clair de l'obsidienne (arêtes) et de l'émeraude reste un dessin."""
    top = np.array([rank[i] == len(STEPS[fams[i]]) and fams[i] in (0, 3) for i in range(len(fams))])
    on = lab >= 0
    cl, n = components(on)
    if n:
        size = np.bincount(cl.ravel())
        famof = np.where(on, fams[np.maximum(lab, 0)], -1)
        for k in range(1, n + 1):
            pts = cl == k
            if size[k] <= 1 or (size[k] <= 4 and (famof[pts] == 0).all()):
                lab[pts] = -1
    H, W = lab.shape
    for _ in range(3):
        out = lab.copy()
        for j in range(1, H - 1):
            for i in range(1, W - 1):
                l = lab[j, i]
                if l < 0:
                    continue
                nb = np.delete(lab[j - 1:j + 2, i - 1:i + 2].ravel(), 4)
                nb = nb[nb >= 0]
                if len(nb) < 5:
                    continue
                v, k = np.unique(nb, return_counts=True)
                m = v[k.argmax()]
                if top[l] or top[m]:
                    continue
                if m != l and k.max() >= 5 and fams[m] == fams[l] and abs(rank[m] - rank[l]) == 1:
                    out[j, i] = m
        lab = out
    return lab


def steady(prev, cur, pm, cm, fams, rank):
    same = (prev >= 0) & (cur >= 0)
    p, c = np.maximum(prev, 0), np.maximum(cur, 0)
    keep = same & (fams[p] == fams[c]) & (np.abs(rank[p] - rank[c]) == 1) & (np.abs(pm - cm).max(-1) < 30)
    cur[keep] = prev[keep]


def register(ref, lab):
    best = (0, 0)
    for dx in range(-6, 7):
        m = shift(lab, dx, 0, -1) >= 0
        iou = (m & ref).sum() / max((m | ref).sum(), 1)
        if iou > best[0]:
            best = (iou, dx)
    return best


def build():
    cells = read_all()
    pal, fams, rank = palette(cells)
    frames, ref = {}, None
    for name in NAMES:
        seq = [list(placed(cells, name, c, pal, fams)) for c in range(6)]
        if name == 'repos':
            ref = seq[0][0] >= 0
        # Toutes les poses debout de la planche tombent sur le repos : la première et la
        # dernière image de chaque rangée sont recalées, les autres suivent par interpolation.
        ends = {c: register(ref, seq[c][0]) for c in (0, 5)}
        ok = {c: v for c, v in ends.items() if v[0] > .6}
        for c in range(6):
            if len(ok) == 2:
                dx = round(ok[0][1] * (1 - c / 5) + ok[5][1] * c / 5)
            elif ok:
                dx = list(ok.values())[0][1]
            else:
                dx = 0
            seq[c][0] = shift(seq[c][0], dx, 0, -1); seq[c][1] = shift(seq[c][1], dx, 0, 0)
        for f in seq:
            # Le Bastion ne quitte jamais le sol : chaque image est posée sur la ligne par
            # le bas de son corps (pattes, ou pince posée à terre), au pixel près. Le pas
            # de 2,37 points laissait sinon les pattes une ligne trop haut ou trop bas.
            cl, n = components(f[0] >= 0)
            if n:
                main = cl == np.bincount(cl.ravel())[1:].argmax() + 1
                gap = AY - 1 - np.nonzero(main.any(1))[0].max()
                if abs(gap) <= 4:
                    f[0] = shift(f[0], 0, gap, -1); f[1] = shift(f[1], 0, gap, 0)
            # Rien sous le sol (poussière et éclats posés dessus).
            f[0][AY:] = -1
            f[0] = tidy(f[0], fams, rank)
        loops = name in ('repos', 'marche')
        order = list(range(1, 6)) + ([0] + list(range(1, 6)) if loops else [])
        for c in order:
            steady(seq[c - 1][0], seq[c][0], seq[c - 1][1], seq[c][1], fams, rank)
        frames[name] = [f[0] for f in seq]
    return pal, fams, rank, frames


def zones(frames, fams):
    """Corps (plus grande tache) et bouclier (plus grande tache émeraude, élargie à la
    plaque qui la porte), en pixels depuis l'ancre."""
    body, shield = [], []
    for name in NAMES:
        for lab in frames[name]:
            on = lab >= 0
            cl, n = components(on)
            if n:
                big = cl == np.bincount(cl.ravel())[1:].argmax() + 1
                ys, xs = np.nonzero(big)
                body.append([int(xs.min()) - AX, int(ys.min()) - AY, int(xs.max()) + 1 - AX, int(ys.max()) + 1 - AY])
            else:
                body.append(None)
            f = np.where(on, fams[np.maximum(lab, 0)], -1)
            ys, xs = np.nonzero(f == 3)
            shield.append([int(xs.min()) - AX, int(ys.min()) - AY, int(xs.max()) + 1 - AX, int(ys.max()) + 1 - AY] if len(xs) else None)
    return {'body': body, 'shield': shield}


def render(frames, pal):
    sheet = np.zeros((len(NAMES) * CH, 6 * CW, 4), np.uint8)
    for rn, name in enumerate(NAMES):
        for c, lab in enumerate(frames[name]):
            on = lab >= 0
            cell = sheet[rn * CH:(rn + 1) * CH, c * CW:(c + 1) * CW]
            cell[on, :3] = pal[lab[on]]; cell[on, 3] = 255
    return sheet


def flicker(sheet, rn, a, b):
    A = sheet[rn * CH:(rn + 1) * CH, a * CW:(a + 1) * CW].astype(int)
    B = sheet[rn * CH:(rn + 1) * CH, b * CW:(b + 1) * CW].astype(int)
    both = (A[..., 3] > 0) & (B[..., 3] > 0)
    diff = (np.abs(A[..., :3] - B[..., :3]).max(-1) > 0) & both
    seen = np.zeros_like(diff)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            S = np.roll(np.roll(A, dy, 0), dx, 1)
            seen |= (np.abs(S[..., :3] - B[..., :3]).max(-1) == 0) & (S[..., 3] > 0)
    return (diff & ~seen).sum() / both.sum()


if __name__ == '__main__':
    pal, fams, rank, frames = build()
    sheet = render(frames, pal)
    Image.fromarray(sheet, 'RGBA').save(HERE / 'bastion.png')
    meta = {'w': CW, 'h': CH, 'anchor': [AX, AY], 'rows': NAMES, 'cols': 6, 'grid': P,
            'palette': [list(map(int, c)) for c in pal], **zones(frames, fams)}
    (HERE / 'bastion.json').write_text(json.dumps(meta))
    plate = Image.new('RGBA', (sheet.shape[1], sheet.shape[0]), (150, 152, 155, 255))
    plate.alpha_composite(Image.fromarray(sheet, 'RGBA'))
    plate.resize((plate.width * 3, plate.height * 3), Image.NEAREST).save(HERE / 'bastion-planche.png')
    for rn, name in enumerate(NAMES[:2]):
        v = [flicker(sheet, rn, k, (k + 1) % 6) for k in range(6)]
        print(name, 'clignotement :', ' '.join(f'{x:.0%}' for x in v), 'moyenne', f'{sum(v) / 6:.0%}')
    on = sheet[:CH, :CW, 3] > 0
    ys, xs = np.nonzero(on)
    print('repos :', xs.max() - xs.min() + 1, '×', ys.max() - ys.min() + 1, 'pixels ;', len(pal), 'couleurs')
    # V68 : trot et ruée (pattes de crabe), ajoutés après les 72 images d'origine.
    from bastion_pattes import build as pattes
    pattes()
