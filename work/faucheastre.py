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
    """Couleurs moyennes (h, w, 3) et couverture (h, w) d'une image, avec la position du pixel (0, 0)."""
    win, m, x0, y0 = mask_of(a, r, c)
    # Calage absolu sur la planche (pair ou impair), choisi par la netteté des blocs.
    e, ox, oy = min((block_err(win, m, (ax - x0) % P, (ay - y0) % P), (ax - x0) % P, (ay - y0) % P)
                    for ax in (0, 1) for ay in (0, 1))
    H, W = m.shape
    nx, ny = (W - ox) // P, (H - oy) // P
    sub = win[oy:oy + ny * P, ox:ox + nx * P].reshape(ny, P, nx, P, 3)
    msk = m[oy:oy + ny * P, ox:ox + nx * P].reshape(ny, P, nx, P)
    cov = msk.mean((1, 3))
    col = sub.mean((1, 3))
    return col, cov, (x0 + ox, y0 + oy), e


def family(c):
    """0 gris du corps, 1 orange, 2 crème, 3 vert."""
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    green = (g - r > 30) & (g >= b - 15)
    orange = (r - b > 70) & (r > 120)
    cream = ~green & ~orange & (c.mean(-1) > 150)
    return np.where(green, 3, np.where(orange, 1, np.where(cream, 2, 0)))


NAMES = [n for k in SHEETS for n in SHEETS[k][1]]
COUNTS = {0: 6, 1: 4, 2: 3, 3: 4}   # gris, orange, crème, vert : 17 couleurs


def read_all():
    cells = {}
    for key in SHEETS:
        a = load(key)
        for r in range(4):
            for c in range(6):
                cells[(SHEETS[key][1][r], c)] = read_cell(a, r, c) + (r,)
    return cells


def palette(cells):
    X = np.concatenate([col[cov >= .5] for col, cov, *_ in cells.values()])
    fam = family(X)
    pal, fams = [], []
    for k in range(4):
        S = X[fam == k]
        img = Image.fromarray(S.reshape(-1, 1, 3).astype(np.uint8))
        q = img.quantize(colors=COUNTS[k], method=Image.Quantize.MEDIANCUT)
        cols = np.array(q.getpalette()[:COUNTS[k] * 3]).reshape(-1, 3)
        cols = cols[np.argsort(cols.sum(1))]
        pal += list(cols); fams += [k] * len(cols)
    return np.array(pal, float), np.array(fams)


def label(col, pal, fams):
    """Couleur de palette la plus proche, dans la famille du pixel."""
    f = family(col)
    d = ((col[..., None, :] - pal) ** 2).sum(-1)
    d = d + 1e9 * (fams[None, None, :] != f[..., None])
    return d.argmin(-1)


def build():
    cells = read_all()
    pal, fams = palette(cells)
    frames = {}
    for name in NAMES:
        seq = []
        for c in range(6):
            col, cov, org, e, r = cells[(name, c)]
            lab = np.where(cov >= .5, label(col, pal, fams), -1)
            seq.append([col, lab, org, r])
        # Stabilisation : d'une image à l'autre, un pixel garde sa teinte tant que la
        # planche ne change pas vraiment à cet endroit (même famille, teinte proche).
        loops = name in ('repos', 'marche', 'course')
        order = list(range(1, 6)) + ([0] + list(range(1, 6)) if loops else [])
        for c in order:
            pc, pl, po, _ = seq[c - 1]; cc, cl, co, _ = seq[c]
            # Les deux images sont alignées par la ligne des pieds et le centre de colonne.
            dx = (co[0] - po[0]) // P; dy = (co[1] - po[1]) // P
            H, W = cl.shape
            for j in range(H):
                for i in range(W):
                    v, u = j + dy, i + dx
                    if cl[j, i] < 0 or not (0 <= v < pl.shape[0] and 0 <= u < pl.shape[1]) or pl[v, u] < 0:
                        continue
                    if fams[pl[v, u]] == fams[cl[j, i]] and np.abs(cc[j, i] - pc[v, u]).max() < 22:
                        cl[j, i] = pl[v, u]
        frames[name] = seq
    return cells, pal, fams, frames


CW, CH = 132, 116          # cellule de la planche de jeu, en pixels
AX, AY = 66, 108           # ancre : milieu des pieds, ligne sous les pieds


def feet_mid(m, x0, y0, r):
    cl, n = components(m)
    body = cl == (np.bincount(cl.ravel())[1:].argmax() + 1)
    g = GROUND[r] - y0
    xs = np.nonzero(body[g - 12:g + 1].any(0))[0]
    return x0 + (xs.min() + xs.max()) / 2


def place(cells, frames, pal):
    """Pose chaque image dans sa cellule, pieds sur l'ancre. Renvoie la planche RGBA et les boîtes."""
    sheet = np.zeros((len(NAMES) * CH, 6 * CW, 4), np.uint8)
    anchors = {}
    for rn, name in enumerate(NAMES):
        key = next(k for k in SHEETS if name in SHEETS[k][1])
        a = load(key)
        for c in range(6):
            col, lab, (gx, gy), r = frames[name][c]
            if name == 'repos':
                win, m, x0, y0 = mask_of(a, r, c)
                ax = feet_mid(m, x0, y0, r)        # pieds posés : ancre exacte
            else:
                ax = COLS[c] + FEET
            ay = GROUND[r] + 1
            i0 = int(np.floor((gx - ax) / P + .5)) + AX
            j0 = (gy - ay) // P + AY
            H, W = lab.shape
            for j in range(H):
                for i in range(W):
                    if lab[j, i] < 0:
                        continue
                    v, u = j0 + j, i0 + i
                    if 0 <= v < CH and 0 <= u < CW:
                        sheet[rn * CH + v, c * CW + u, :3] = pal[lab[j, i]]
                        sheet[rn * CH + v, c * CW + u, 3] = 255
            anchors[(name, c)] = (ax, ay)
    return sheet


def churn(sheet, rn, a, b):
    A = sheet[rn * CH:(rn + 1) * CH, a * CW:(a + 1) * CW].astype(int)
    B = sheet[rn * CH:(rn + 1) * CH, b * CW:(b + 1) * CW].astype(int)
    both = (A[..., 3] > 0) & (B[..., 3] > 0)
    return ((np.abs(A[..., :3] - B[..., :3]).max(-1) > 0) & both).sum() / both.sum()


if __name__ == '__main__' and sys.argv[1:2] != ['controle']:
    cells, pal, fams, frames = build()
    sheet = place(cells, frames, pal)
    Image.fromarray(sheet, 'RGBA').save(HERE / 'faucheastre.png')
    meta = {'w': CW, 'h': CH, 'anchor': [AX, AY], 'rows': NAMES, 'cols': 6, 'grid': P,
            'palette': [list(map(int, c)) for c in pal]}
    (HERE / 'faucheastre.json').write_text(json.dumps(meta))
    plate = Image.new('RGBA', (sheet.shape[1], sheet.shape[0]), (150, 152, 155, 255))
    plate.alpha_composite(Image.fromarray(sheet, 'RGBA'))
    plate.resize((plate.width * 3, plate.height * 3), Image.NEAREST).save(HERE / 'faucheastre-planche.png')
    for rn, name in enumerate(NAMES[:4]):
        v = [churn(sheet, rn, k, (k + 1) % 6) for k in range(6)]
        print(name, 'pixels qui changent :', ' '.join(f'{x:.0%}' for x in v), 'moyenne', f'{sum(v) / 6:.0%}')
    print(len(pal), 'couleurs')
