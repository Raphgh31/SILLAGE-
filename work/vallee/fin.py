"""Passage au grain de l'héroïne : un pixel dessiné des références (2 × 2 pixels du monde) devient
quatre pixels, par Scale2x (EPX) : les escaliers des diagonales s'adoucissent, les aplats et les
couleurs restent exactement ceux de l'image. Les détails fins s'ajoutent ensuite par-dessus."""
import numpy as np


def _pack(rgba):
    a = rgba.astype(np.uint32)
    return (a[..., 0] << 24) | (a[..., 1] << 16) | (a[..., 2] << 8) | a[..., 3]


def scale2x(rgba):
    p = _pack(rgba)
    pad = np.pad(p, 1, mode='edge')
    A, B, C, D = pad[:-2, 1:-1], pad[1:-1, 2:], pad[1:-1, :-2], pad[2:, 1:-1]   # haut, droite, gauche, bas
    h, w = p.shape
    idx = np.zeros((2 * h, 2 * w), np.int64)
    src = np.stack([np.arange(h * w).reshape(h, w)] * 4)
    # Pour chaque sous-pixel, l'indice (dans la grille d'origine) du pixel dont il prend la couleur.
    ii, jj = np.mgrid[0:h, 0:w]
    lin = ii * w + jj
    up = np.clip(ii - 1, 0, h - 1) * w + jj
    dn = np.clip(ii + 1, 0, h - 1) * w + jj
    lf = ii * w + np.clip(jj - 1, 0, w - 1)
    rt = ii * w + np.clip(jj + 1, 0, w - 1)
    e0 = np.where((C == A) & (C != D) & (A != B), up, lin)
    e1 = np.where((A == B) & (A != C) & (B != D), rt, lin)
    e2 = np.where((D == C) & (D != B) & (C != A), lf, lin)
    e3 = np.where((B == D) & (B != A) & (D != C), rt, lin)
    e3 = np.where((B == D) & (B != A) & (D != C), dn, e3)
    idx[0::2, 0::2], idx[0::2, 1::2], idx[1::2, 0::2], idx[1::2, 1::2] = e0, e1, e2, e3
    return rgba.reshape(-1, 4)[idx]


def _decaler(m, dy, dx, fond=False):
    out = np.full_like(m, fond)
    h, w = m.shape[:2]
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = m[ys, xs]
    return out


VOISINS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def eroder(m):
    out = m.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            out &= _decaler(m, dy, dx, False)
    return out


def dilater(m):
    out = m.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            out |= _decaler(m, dy, dx, False)
    return out


def profondeur(m, n=60):
    """Distance (en échiquier) au bord de la silhouette, plafonnée à n."""
    d = np.zeros(m.shape, np.int32)
    cur = m.copy()
    for k in range(n):
        if not cur.any():
            break
        d += cur
        cur = eroder(cur)
    return d


def affiner(rgba):
    """Les traits de deux pixels nés de l'agrandissement (liserés, contours, bords de neige) reviennent à
    un pixel : on garde la moitié tournée vers l'extérieur, l'autre prend la couleur de l'intérieur."""
    img = rgba.copy()
    a = img[..., 3] > 0
    code = _pack(img)
    d = profondeur(a)
    mince = np.zeros(a.shape, bool)
    for c in np.unique(code[a]):
        m = code == c
        mince |= m & ~dilater(eroder(m))
    nouveau = img.copy()
    for dy, dx in VOISINS:
        # Voisin dehors (vers le bord) de même couleur, voisin dedans d'une autre couleur, pleine.
        dehors_meme = _decaler(code, dy, dx) == code
        d_dehors = _decaler(d, dy, dx)
        dedans_code = _decaler(code, -dy, -dx)
        d_dedans = _decaler(d, -dy, -dx)
        dedans_plein = _decaler(a & ~mince, -dy, -dx)
        ok = mince & a & dehors_meme & (d_dehors < d) & (d_dedans > d) & dedans_plein & (dedans_code != code)
        src = _decaler(img, -dy, -dx)
        nouveau[ok] = src[ok]
    return nouveau
