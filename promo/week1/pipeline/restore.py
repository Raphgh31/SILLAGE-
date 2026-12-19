"""Restauration des pixels du jeu dans la capture d'écran floue.
La capture montre 1,875 px par pixel de jeu (grille de fond 64 px = 120 px). Le personnage est
reconstruit sur sa propre grille (phase cherchée à chaque image) puis chaque pixel prend la couleur
exacte de la palette du jeu (normale ou Fury). Le décor, fait d'aplats, reçoit un filtre de contraste
« bascule » (min/max local) qui rend les arêtes franches sans créer de halo.
"""
import numpy as np
import cv2
from scipy.ndimage import map_coordinates, binary_dilation

P = 1.875
NORMAL = [2168098, 3482417, 5717578, 7681860, 12410965, 11823684, 15317102, 16175281, 13011571, 13143121,
          16774885, 7550788, 9453893, 10373448, 11490639, 9979207]
FURY = [2495524, 3744054, 7356496, 10692166, 16733536, 16746821, 16774842, 16768959, 14587252, 16761943,
        16776431, 10035261, 13710921, 14959440, 16271962, 14434381]
def rgb(v): return [(v >> 16) & 255, (v >> 8) & 255, v & 255]
PAL = {'normal': np.array([rgb(v) for v in NORMAL], np.float32), 'fury': np.array([rgb(v) for v in FURY], np.float32)}
# gris neutres du décor (classes « transparentes »)
GREYS = np.array([[g, g + 1, g + 3] for g in range(40, 200, 4)], np.float32)

def to_lab(x):
    x = np.asarray(x, np.float32) / 255.0
    x = np.where(x > 0.04045, ((x + 0.055) / 1.055) ** 2.4, x / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]], np.float32)
    xyz = x @ M.T / np.array([0.9505, 1.0, 1.089], np.float32)
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    L = 116 * f[..., 1] - 16; a = 500 * (f[..., 0] - f[..., 1]); b = 200 * (f[..., 1] - f[..., 2])
    return np.stack([L, a, b], -1)

LAB = {k: to_lab(v) for k, v in PAL.items()}
LABG = to_lab(GREYS)

def sample(img, xs, ys):
    """échantillonne img (H,W,3) aux centres (ys,xs) par interpolation bilinéaire."""
    out = np.empty(xs.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = map_coordinates(img[..., c].astype(np.float32), [ys, xs], order=1, mode='nearest')
    return out

def char_box(img, pad=10):
    s = img.max(2).astype(np.int16) - img.min(2).astype(np.int16)
    bright = img.min(2) > 205                    # éclats crème des coups d'épée
    m = (s > 40) | bright
    m = binary_dilation(m, iterations=2)
    ys, xs = np.nonzero(m)
    if len(xs) < 20: return None
    return max(0, xs.min() - pad), min(img.shape[1], xs.max() + pad), max(0, ys.min() - pad), min(img.shape[0], ys.max() + pad)

def classify(samp_lab, pal_lab, w_l=1.0):
    """renvoie index palette (-1 = fond) et erreur."""
    d_s = ((samp_lab[..., None, :] - pal_lab) ** 2 * [w_l, 1, 1]).sum(-1)
    d_g = ((samp_lab[..., None, :] - LABG) ** 2 * [w_l, 1, 1]).sum(-1)
    i = d_s.argmin(-1); ds = d_s.min(-1); dg = d_g.min(-1)
    idx = np.where(ds < dg, i, -1)
    return idx, np.minimum(ds, dg)

def restore_character(img, which, w_l=1.2):
    """→ (patch RGBA en pixels de jeu, x0, y0 en px de capture du coin du patch) ou None."""
    bx = char_box(img)
    if bx is None: return None
    x0, x1, y0, y1 = bx
    nx, ny = int((x1 - x0) / P) + 2, int((y1 - y0) / P) + 2
    pal_lab = LAB[which]
    lab = to_lab(img[max(0, y0 - 4):y1 + 4, max(0, x0 - 4):x1 + 4])
    ox, oy = max(0, x0 - 4), max(0, y0 - 4)
    def samp(fx, fy):
        acc = 0
        for dx in (-0.15, 0.15):
            for dy in (-0.15, 0.15):
                gx = x0 + fx + (np.arange(nx) + 0.5 + dx) * P - ox
                gy = y0 + fy + (np.arange(ny) + 0.5 + dy) * P - oy
                XX, YY = np.meshgrid(gx, gy)
                acc = acc + sample(lab, XX, YY)
        return acc / 4
    def score(fx, fy):
        s = samp(fx, fy); idx, err = classify(s, pal_lab, w_l); return float(err.sum()), idx
    # recherche grossière puis fine de la phase
    best = min(((score(fx, fy)[0], fx, fy) for fy in np.arange(4) / 4 * P for fx in np.arange(4) / 4 * P))
    _, bfx, bfy = best
    cand = [((bfx + dx) % P, (bfy + dy) % P) for dx in (-P / 8, 0, P / 8) for dy in (-P / 8, 0, P / 8)]
    e, fx, fy = min(((score(fx, fy)[0], fx, fy) for fx, fy in cand))
    _, idx = score(fx, fy)
    pal = PAL[which]
    patch = np.zeros(idx.shape + (4,), np.uint8)
    on = idx >= 0
    k = cv2.filter2D(on.astype(np.uint8), -1, np.ones((3, 3), np.float32), borderType=cv2.BORDER_CONSTANT)
    on = on & (k > 1)                      # pixels isolés retirés
    patch[on, :3] = pal[idx[on]].astype(np.uint8); patch[on, 3] = 255
    return patch, x0 + fx, y0 + fy

def clean_background(img, patch, px, py, grow=3):
    """efface le personnage (et son halo flou) du décor par reconstruction des alentours."""
    m = np.zeros(img.shape[:2], np.uint8)
    a = patch[..., 3] > 0
    big = cv2.resize(a.astype(np.uint8) * 255, (int(round(a.shape[1] * P)), int(round(a.shape[0] * P))), interpolation=cv2.INTER_NEAREST)
    x, y = int(round(px)), int(round(py))
    h, w = big.shape
    xa, ya = max(0, x), max(0, y); xb, yb = min(img.shape[1], x + w), min(img.shape[0], y + h)
    m[ya:yb, xa:xb] = big[ya - y:yb - y, xa - x:xb - x]
    # couleurs vives et crème hors patch (étincelles) aussi
    s = img.max(2).astype(np.int16) - img.min(2).astype(np.int16)
    m |= ((s > 40) | (img.min(2) > 205)).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((2 * grow + 1, 2 * grow + 1), np.uint8))
    return cv2.inpaint(img, m, 4, cv2.INPAINT_TELEA)

def toggle(img, r):
    """filtre bascule : chaque pixel prend le min ou le max local le plus proche."""
    k = np.ones((2 * r + 1, 2 * r + 1), np.uint8)
    mx = cv2.dilate(img, k); mn = cv2.erode(img, k)
    dmx = np.abs(mx.astype(np.int16) - img).sum(2); dmn = np.abs(img.astype(np.int16) - mn).sum(2)
    flat = (mx.astype(np.int16) - mn).sum(2) < 12     # aplats et dégradés : on ne touche pas
    out = np.where((dmx < dmn)[..., None], mx, mn)
    out[flat] = img[flat]
    return out
