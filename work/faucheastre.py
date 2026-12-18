"""Fauche-Astre : lecture des trois planches du joueur et remise sur grille.

Mesure (V63) : les planches (references/fauche-astre-0*.png, 1536 × 1024) sont
un dessin de 768 × 512 pixels agrandi ×2 puis adouci. Chaque vrai pixel est un
bloc de 2 × 2 sous-pixels flous ; selon l'image, la grille est calée sur un point
pair ou impair (le calage est constant par colonne et par rangée). Au repos, le
personnage mesure 56 × 98 pixels.

Lecture : détourage par remplissage depuis les bords de la cellule (les gris du
corps proches du fond restent dans la silhouette), ombre portée retirée, calage
choisi entre 0 et 1 point, puis chaque pixel prend la moyenne de son bloc 2 × 2,
ramenée à une palette commune relevée par familles (gris du corps, orange, crème,
vert). Les teintes sont ensuite stabilisées d'une image à l'autre.

  python faucheastre.py            écrit faucheastre.png, faucheastre.json et faucheastre-planche.png
  python faucheastre.py controle   planches de contrôle (original et relecture côte à côte) dans ../output
"""
from pathlib import Path
from collections import deque
import json, sys
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REF = HERE.parent / 'references'
SHEETS = {
    '01': ('fauche-astre-01-deplacements.png', ['repos', 'marche', 'course', 'recul']),
    '02': ('fauche-astre-02-attaques.png', ['fauchage', 'ascension', 'charge', 'frappe']),
    '03': ('fauche-astre-03-reactions.png', ['revers', 'degats', 'desequilibre', 'mort']),
}
# Centres des colonnes (points de la planche) : les cellules sont espacées de 230,3 points ;
# relevé sur les pieds des poses de garde, qui glissaient de 7 points avec un pas de 229.
COLS = [260 + 230.3 * c for c in range(6)]
FEET = -8.4   # milieu des pieds au repos, par rapport au centre de colonne
BANDS = [(82, 300), (318, 523), (540, 745), (757, 980)]
GROUND = [295, 518, 735, 973]                     # ligne des pieds de chaque rangée
P = 2
BG = np.array([83., 85., 92.])
SHADE = np.array([67., 69., 75.])


def load(key):
    return np.asarray(Image.open(REF / SHEETS[key][0]).convert('RGB')).astype(float)


def components(mask, eight=True):
    """Étiquettes des taches d'un masque (0 = vide), sans dépendance externe."""
    H, W = mask.shape
    lab = np.zeros((H, W), int); n = 0
    steps = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (1, -1), (-1, 1), (-1, -1)] if eight else [])
    for y0, x0 in zip(*np.nonzero(mask)):
        if lab[y0, x0]:
            continue
        n += 1; lab[y0, x0] = n; q = deque([(y0, x0)])
        while q:
            y, x = q.popleft()
            for dy, dx in steps:
                v, u = y + dy, x + dx
                if 0 <= v < H and 0 <= u < W and mask[v, u] and not lab[v, u]:
                    lab[v, u] = n; q.append((v, u))
    return lab, n


_ROWS = {}


def row_mask(a, r):
    """Silhouettes d'une rangée entière, chaque tache rattachée à la colonne la plus proche."""
    key = (id(a), r)
    if key in _ROWS:
        return _ROWS[key]
    y0, y1 = BANDS[r]
    x0, x1 = 182, a.shape[1] - 4
    win = a[y0:y1, x0:x1]
    # Fond atteint depuis les bords de la bande : ce qui reste est la silhouette, avec
    # les gris du corps proches du fond.
    near = np.abs(win - BG).max(-1) <= 10
    lab, n = components(near, eight=False)
    edge = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1])
    edge.discard(0)
    m = ~np.isin(lab, list(edge))
    # Poches de fond enfermées (entre un bras et le corps) : même teinte bleutée que le fond.
    hole = (np.abs(win - BG).max(-1) <= 7) & m
    hl, hn = components(hole, eight=False)
    if hn:
        size = np.bincount(hl.ravel())
        m &= ~((size[hl] >= 10) & (hl > 0))
    # Ombre portée : gris plat, plus sombre que le fond, sous les pieds seulement.
    g = GROUND[r] - y0
    shade = np.abs(win - SHADE).max(-1) < 10
    m[g - 6:, :] &= ~shade[g - 6:, :]
    m[g + 3:, :] = False
    cl, cn = components(m)
    owner = np.full(cn + 1, -1)
    for k in range(1, cn + 1):
        xs = np.nonzero(cl == k)[1]
        cx = x0 + xs.mean()
        owner[k] = int(np.argmin([abs(cx - c) for c in COLS]))
    _ROWS[key] = (win, cl, owner, x0, y0)
    return _ROWS[key]


def mask_of(a, r, c):
    win, cl, owner, x0, y0 = row_mask(a, r)
    m = (owner[cl] == c) & (cl > 0)
    xs = np.nonzero(m.any(0))[0]
    lo, hi = int(max(xs.min() - 4, 0)), int(min(xs.max() + 5, m.shape[1]))
    return win[:, lo:hi], m[:, lo:hi], int(x0 + lo), y0


def block_err(win, m, ox, oy):
    H, W = m.shape
    jx = (np.arange(W) - ox) // P; jy = (np.arange(H) - oy) // P
    jx -= jx.min(); jy -= jy.min()
    k = (jy[:, None] * (jx.max() + 1) + jx[None, :]).ravel()[m.ravel()]
    n = np.bincount(k); e = 0
    for ch in range(3):
        v = win[..., ch].ravel()[m.ravel()]
        s = np.bincount(k, v); s2 = np.bincount(k, v * v)
        e += (s2 - s * s / np.maximum(n, 1)).sum()
    return e / max(m.sum(), 1)


def read_cell(a, r, c):
    """Couleurs (h, w, 3) et couverture (h, w) d'une image, avec la position du pixel (0, 0).

    Un pixel prend la moyenne de ses sous-pixels nets : au bord de la silhouette, les
    points mêlés au fond (flou de l'agrandissement) sont écartés, sinon les contours
    s'éclaircissent en halo."""
    win, m, x0, y0 = mask_of(a, r, c)
    # Calage absolu sur la planche (pair ou impair), choisi par la netteté des blocs.
    e, ox, oy = min((block_err(win, m, (ax - x0) % P, (ay - y0) % P), (ax - x0) % P, (ay - y0) % P)
                    for ax in (0, 1) for ay in (0, 1))
    H, W = m.shape
    nx, ny = (W - ox) // P, (H - oy) // P
    sub = win[oy:oy + ny * P, ox:ox + nx * P].reshape(ny, P, nx, P, 3).transpose(0, 2, 1, 3, 4).reshape(ny, nx, P * P, 3)
    msk = m[oy:oy + ny * P, ox:ox + nx * P].reshape(ny, P, nx, P).transpose(0, 2, 1, 3).reshape(ny, nx, P * P)
    cov = msk.mean(-1)
    sharp = msk & (np.abs(sub - BG).max(-1) >= 24)
    use = np.where(sharp.any(-1, keepdims=True), sharp, msk)
    w = use[..., None].astype(float)
    col = (sub * w).sum(2) / np.maximum(w.sum(2), 1)
    return col, cov, (x0 + ox, y0 + oy), e


def family(c):
    """0 gris du corps, 1 orange, 2 crème, 3 vert."""
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    green = (g - r > 30) & (g >= b - 15)
    orange = (r - b > 70) & (r > 120)
    cream = ~green & ~orange & (c.mean(-1) > 150)
    return np.where(green, 3, np.where(orange, 1, np.where(cream, 2, 0)))


NAMES = [n for k in SHEETS for n in SHEETS[k][1]]
# V63 · palette en rampes à crans bien espacés, pour des aplats francs comme les
# autres personnages. Seuils de luminosité relevés sur l'histogramme des 72 images :
# gris (noir, moyen, liseré), orange (bord, lame, éclat), crème (ombre,
# crâne), vert (ombre, écharpe, losange). Chaque teinte est la médiane de sa tranche.
STEPS = {0: [52, 98], 1: [122, 162], 2: [192], 3: [84, 122]}


def read_all():
    cells = {}
    for key in SHEETS:
        a = load(key)
        for r in range(4):
            for c in range(6):
                cells[(SHEETS[key][1][r], c)] = read_cell(a, r, c) + (r,)
    return cells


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
                # Losange, éclats de lame : la teinte de leurs pixels les plus vifs.
                S = S[S.mean(1) >= np.percentile(S.mean(1), 60)]
            pal.append(np.median(S, 0).round()); fams.append(k); rank.append(i)
    return np.array(pal, float), np.array(fams), np.array(rank)


def label(col, pal, fams):
    """Teinte de la palette : famille du pixel, puis tranche de luminosité."""
    f, st = step_of(col)
    base = np.cumsum([0] + [len(STEPS[k]) + 1 for k in range(3)])
    return base[f] + st


CW, CH = 132, 116          # cellule de la planche de jeu, en pixels
AX, AY = 66, 108           # ancre : milieu des pieds, ligne sous les pieds


def feet_mid(m, x0, y0, r):
    cl, n = components(m)
    body = cl == (np.bincount(cl.ravel())[1:].argmax() + 1)
    g = GROUND[r] - y0
    xs = np.nonzero(body[g - 12:g + 1].any(0))[0]
    return x0 + (xs.min() + xs.max()) / 2


def anchor(name, c, r, a):
    if name == 'repos':
        win, m, x0, y0 = mask_of(a, r, c)
        return feet_mid(m, x0, y0, r)        # pieds posés : ancre exacte
    return COLS[c] + FEET


def placed(cells, name, c, pal, fams):
    """Image posée dans sa cellule (pieds sur l'ancre) : étiquettes et couleurs mesurées."""
    col, cov, (gx, gy), e, r = cells[(name, c)]
    key = next(k for k in SHEETS if name in SHEETS[k][1])
    ax, ay = anchor(name, c, r, load(key)), GROUND[r] + 1
    i0 = int(np.floor((gx - ax) / P + .5)) + AX
    j0 = (gy - ay) // P + AY
    lab = np.full((CH, CW), -1); mes = np.zeros((CH, CW, 3))
    L = np.where(cov >= .5, label(col, pal, fams), -1)
    H, W = L.shape
    for j in range(H):
        for i in range(W):
            v, u = j0 + j, i0 + i
            if L[j, i] >= 0 and 0 <= v < CH and 0 <= u < CW:
                lab[v, u] = L[j, i]; mes[v, u] = col[j, i]
    return lab, mes


def tidy(lab, fams, rank):
    """Netteté : points détachés effacés, aplats sans grain.

    Le cran le plus clair du gris (liserés des membres) et du vert (losange de
    l'écharpe) est un dessin, pas du grain : il n'est jamais fondu."""
    top = np.array([rank[i] == len(STEPS[fams[i]]) and fams[i] in (0, 3) for i in range(len(fams))])
    on = lab >= 0
    cl, n = components(on)
    if n:
        size = np.bincount(cl.ravel())
        famof = np.where(on, fams[np.maximum(lab, 0)], -1)
        for k in range(1, n + 1):
            pts = cl == k
            # Grains de flou autour du corps (gris) ; poussière et étincelles (crème, orange) gardées.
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
                # Un cran d'écart dans la même rampe : le pixel rejoint l'aplat qui l'entoure.
                # Les contrastes forts (liserés clairs, orbites, bords de lame) restent.
                if top[l] or top[m]:
                    continue
                if m != l and k.max() >= 5 and fams[m] == fams[l] and abs(rank[m] - rank[l]) == 1:
                    out[j, i] = m
                # Pixel pris en sandwich (gauche et droite, ou haut et bas) dans sa rampe.
                elif fams[l] >= 0:
                    for a_, b_ in ((lab[j, i - 1], lab[j, i + 1]), (lab[j - 1, i], lab[j + 1, i])):
                        if a_ == b_ and a_ >= 0 and a_ != l and not top[a_] and fams[a_] == fams[l] and abs(rank[a_] - rank[l]) == 1 and k[v == a_].sum() >= 4:
                            out[j, i] = a_
                            break
        lab = out
    return lab


def edges(lab, fams, rank, debris=False):
    """Contours uniformes : pas de pixel sombre qui traîne au bord d'une forme orange ou
    verte (cornes, lames, épaulières, écharpe). Ces points viennent du flou de la planche,
    où la couleur se mêle au fond ; le dessin n'y a que de l'orange ou du vert."""
    H, W = lab.shape
    for _ in range(3):
        on = lab >= 0
        f = np.where(on, fams[np.maximum(lab, 0)], -1)
        pad = np.pad(f, 1, constant_values=-1)
        nb = np.stack([pad[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx])
        bg = (nb == -1).sum(0); grey = (nb == 0).sum(0)
        warm = ((nb == 1) | (nb == 3)).sum(0)
        dark = on & (f == 0)
        # Au bord (contre le fond) : le point sombre appartient à la forme colorée qu'il longe.
        drop = dark & (bg >= 1) & (warm >= 2) & (grey <= 1)
        # Dedans : un point sombre cerné par l'orange prend l'orange qui l'entoure.
        fill = dark & (bg == 0) & (warm >= 6)
        if not (drop.any() or fill.any()):
            break
        lab[drop] = -1
        for j, i in zip(*np.nonzero(fill)):
            win = lab[max(j - 1, 0):j + 2, max(i - 1, 0):i + 2].ravel()
            win = win[(win >= 0) & np.isin(fams[np.maximum(win, 0)], (1, 3))]
            v, k = np.unique(win, return_counts=True)
            lab[j, i] = v[k.argmax()]
    # Traits sombres enfermés dans une traînée de lame (ou un reste d'ombre au sol, détaché
    # du corps) : ils ne touchent que l'orange, le vert ou le fond.
    on = lab >= 0
    f = np.where(on, fams[np.maximum(lab, 0)], -1)
    cl, n = components(on & (f == 0))
    whole, wn = components(on)
    main = np.bincount(whole.ravel())[1:].argmax() + 1 if wn else 0
    orange_main = np.flatnonzero((fams == 1) & (rank == 1))[0]
    for k in range(1, n + 1):
        pts = cl == k
        ring = np.zeros_like(pts)
        ring[:-1] |= pts[1:]; ring[1:] |= pts[:-1]; ring[:, :-1] |= pts[:, 1:]; ring[:, 1:] |= pts[:, :-1]
        ring &= ~pts
        around = f[ring]
        size = pts.sum()
        if size <= 60 and not (around == 0).any() and not (around == 2).any():
            warm = np.isin(around, (1, 3)).sum()
            if warm > (around == -1).sum():
                lab[pts] = orange_main
            else:
                lab[pts] = -1
        elif not debris and size <= 14 and not (whole[pts] == main).any():
            lab[pts] = -1
    # Bord d'une forme orange : le brun sombre isolé (flou) rejoint l'orange de la lame.
    on = lab >= 0
    f = np.where(on, fams[np.maximum(lab, 0)], -1)
    rim = on & (f == 1) & (np.where(on, rank[np.maximum(lab, 0)], -1) == 0)
    pad = np.pad(np.where(rim, 1, 0), 1)
    same = sum(pad[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)
    lone = rim & (same <= 1)
    lab[lone] = np.flatnonzero((fams == 1) & (rank == 1))[0]
    return lab


def steady(prev, cur, pm, cm, fams, rank):
    """D'une image à l'autre, dans le repère des pieds : un pixel garde la teinte de l'image
    précédente au même endroit si elle n'est qu'à un cran dans la même rampe et que la
    planche n'y change pas vraiment."""
    same = (prev >= 0) & (cur >= 0)
    p, c = np.maximum(prev, 0), np.maximum(cur, 0)
    keep = same & (fams[p] == fams[c]) & (np.abs(rank[p] - rank[c]) == 1) & (np.abs(pm - cm).max(-1) < 30)
    cur[keep] = prev[keep]


def shift(a, dx, dy, fill):
    out = np.full_like(a, fill)
    H, W = a.shape[:2]
    ys, yd = slice(max(-dy, 0), H - max(dy, 0)), slice(max(dy, 0), H - max(-dy, 0))
    xs, xd = slice(max(-dx, 0), W - max(dx, 0)), slice(max(dx, 0), W - max(-dx, 0))
    out[yd, xd] = a[ys, xs]
    return out


def register(ref, lab):
    """Décalage (dx, dy) qui superpose au mieux une pose de garde au repos, et sa qualité."""
    best = (0, 0, 0)
    for dx in range(-6, 7):
        for dy in (0,):   # les pieds restent sur la ligne de sol
            m = shift(lab, dx, dy, -1) >= 0
            iou = (m & ref).sum() / max((m | ref).sum(), 1)
            if iou > best[0]:
                best = (iou, dx, dy)
    return best


def build():
    cells = read_all()
    pal, fams, rank = palette(cells)
    frames = {}
    ref = None
    for name in NAMES:
        seq = [list(placed(cells, name, c, pal, fams)) for c in range(6)]
        if name == 'repos':
            ref = seq[0][0] >= 0
        else:
            # Les poses de garde qui ouvrent et ferment l'animation tombent sur le repos :
            # pas de saut quand le Fauche-Astre passe de la garde à un geste. Entre les deux,
            # le décalage est réparti.
            ends = {c: register(ref, seq[c][0]) for c in (0, 5)}
            ok = {c: v for c, v in ends.items() if v[0] > .6}
            for c in range(6):
                if len(ok) == 2:
                    t = c / 5
                    dx = round(ok[0][1] * (1 - t) + ok[5][1] * t); dy = round(ok[0][2] * (1 - t) + ok[5][2] * t)
                elif ok:
                    (_, dx, dy), = ok.values()
                else:
                    dx = dy = 0
                seq[c][0] = shift(seq[c][0], dx, dy, -1)
                seq[c][1] = shift(seq[c][1], dx, dy, 0)
            print(name, 'recalage', {c: (round(v[0], 2), v[1], v[2]) for c, v in ends.items()})
        for f in seq:
            # Pieds au sol : une image qui flotte d'un ou deux pixels (relevé de la
            # planche) est reposée sur la ligne ; au-delà, c'est un vrai saut (recul).
            rows = np.nonzero((f[0] >= 0).any(1))[0]
            gap = AY - 1 - rows.max() if len(rows) else 0
            if 1 <= gap <= 2:
                f[0] = shift(f[0], 0, gap, -1); f[1] = shift(f[1], 0, gap, 0)
            f[0] = edges(tidy(f[0], fams, rank), fams, rank, debris=name == 'mort')
        loops = name in ('repos', 'marche', 'course')
        order = list(range(1, 6)) + ([0] + list(range(1, 6)) if loops else [])
        for c in order:
            steady(seq[c - 1][0], seq[c][0], seq[c - 1][1], seq[c][1], fams, rank)
        frames[name] = [f[0] for f in seq]
    return pal, fams, rank, frames


def zones(frames, fams):
    """Zones de contact relevées sur le dessin, en pixels depuis l'ancre (gauche, haut,
    droite, bas) : le corps (silhouette sans la lame ni sa traînée) et la lame (plus grande
    tache orange de l'image, traînée comprise)."""
    body, blade = [], []
    for name in NAMES:
        for lab in frames[name]:
            on = lab >= 0
            f = np.where(on, fams[np.maximum(lab, 0)], -1)
            cl, n = components(on & (f == 1))
            big = None
            if n:
                size = np.bincount(cl.ravel())[1:]
                big = cl == size.argmax() + 1
                ys, xs = np.nonzero(big)
                blade.append([int(xs.min()) - AX, int(ys.min()) - AY, int(xs.max()) + 1 - AX, int(ys.max()) + 1 - AY])
            else:
                blade.append(None)
            rest = on & ~(big if big is not None else False)
            rl, rn_ = components(rest)
            if rn_:
                main = rl == np.bincount(rl.ravel())[1:].argmax() + 1
                ys, xs = np.nonzero(main)
                body.append([int(xs.min()) - AX, int(ys.min()) - AY, int(xs.max()) + 1 - AX, int(ys.max()) + 1 - AY])
            else:
                body.append(None)
    # Crâne (centre des pixels crème) : repère du corps pour poser les images d'un saut
    # sur une même trajectoire, sans à-coup d'une pose à l'autre.
    head = []
    for name in NAMES:
        for lab in frames[name]:
            on = lab >= 0
            f = np.where(on, fams[np.maximum(lab, 0)], -1)
            ys, xs = np.nonzero(f == 2)
            head.append([round(float(xs.mean()) - AX, 1), round(float(ys.mean()) - AY, 1)] if len(xs) else None)
    return {'body': body, 'blade': blade, 'head': head}


def render(frames, pal):
    sheet = np.zeros((len(NAMES) * CH, 6 * CW, 4), np.uint8)
    for rn, name in enumerate(NAMES):
        for c, lab in enumerate(frames[name]):
            on = lab >= 0
            cell = sheet[rn * CH:(rn + 1) * CH, c * CW:(c + 1) * CW]
            cell[on, :3] = pal[lab[on]]; cell[on, 3] = 255
    return sheet


def flicker(sheet, rn, a, b):
    """Part des pixels qui changent de teinte sans que le mouvement l'explique (aucun pixel
    de cette couleur à un pixel près dans l'image précédente)."""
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


if __name__ == '__main__' and sys.argv[1:2] != ['controle']:
    pal, fams, rank, frames = build()
    sheet = render(frames, pal)
    Image.fromarray(sheet, 'RGBA').save(HERE / 'faucheastre.png')
    meta = {'w': CW, 'h': CH, 'anchor': [AX, AY], 'rows': NAMES, 'cols': 6, 'grid': P,
            'palette': [list(map(int, c)) for c in pal], **zones(frames, fams)}
    (HERE / 'faucheastre.json').write_text(json.dumps(meta))
    plate = Image.new('RGBA', (sheet.shape[1], sheet.shape[0]), (150, 152, 155, 255))
    plate.alpha_composite(Image.fromarray(sheet, 'RGBA'))
    plate.resize((plate.width * 3, plate.height * 3), Image.NEAREST).save(HERE / 'faucheastre-planche.png')
    for rn, name in enumerate(NAMES[:4]):
        v = [flicker(sheet, rn, k, (k + 1) % 6) for k in range(6)]
        print(name, 'clignotement :', ' '.join(f'{x:.0%}' for x in v), 'moyenne', f'{sum(v) / 6:.0%}')
    print(len(pal), 'couleurs')
