"""Générateur de mains de géant, dans le style des mains des images de Raph (Lagon, Pont).

Ce que les mains des références font, et que le générateur reproduit :
- une teinte de peau presque plate (pas de modelé en dégradé), marbrée de quelques taches plus sombres ;
- un liseré clair et froid sur le contour (la lumière du ciel), jamais de contour noir ;
- le dessous des doigts et de la paume dans une bande plus sombre, et un filet sombre tout en bas ;
- de la neige seulement là où elle tient : bouts des doigts, dessus des phalanges peu pentus, creux de
  la paume ; blanc bleuté, avec un filet lavande dessous ;
- une veine turquoise qui court du poignet vers la paume.

Une main = des capsules (phalanges, pouce, avant-bras) et une paume, posées dans l'ordre de la
profondeur. Tout est calculé au pixel de l'héroïne (1 px du monde).
"""
import math

import numpy as np

from fin import eroder, dilater, _decaler


def c(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)] + [255], np.uint8)


# Palettes : relevées sur la main du Lagon (lavande) ; pierre grise pour le blizzard.
PALETTES = {
    'lagon': dict(peau='#ab86bd', tache='#a079b5', dessous='#8a6aab', fond='#7d70b5', liseré='#b6aeec',
                  liseré2='#c0c0f4', neige='#e6e8fd', neige_h='#f1f4fe', neige_o='#cdcef9', veine='#5fd4e1',
                  ongle='#bb9bcb'),
    'pierre': dict(peau='#6f7a90', tache='#667087', dessous='#525c72', fond='#434c60', liseré='#97a3b8',
                   liseré2='#aeb8ca', neige='#e9eef5', neige_h='#f7f9fc', neige_o='#c3ccdb', veine='#5fd4e1',
                   ongle='#808ba0'),
}


def bayer4(x, y):
    B = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
    return (B[y & 3][x & 3] + .5) / 16


def bruit(x, y, s):
    x = np.asarray(x, np.int64)
    y = np.asarray(y, np.int64)
    h = (x * 374761393 + y * 668265263 + s * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 4294967296.0


def lisse(x, y, s, e):
    """Bruit de valeur lissé, d'échelle e pixels."""
    xf, yf = x / e, y / e
    xi, yi = np.floor(xf).astype(np.int64), np.floor(yf).astype(np.int64)
    fx, fy = xf - xi, yf - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = bruit(xi, yi, s), bruit(xi + 1, yi, s)
    cc, d = bruit(xi, yi + 1, s), bruit(xi + 1, yi + 1, s)
    return a + (b - a) * fx + (cc - a) * fy + (a - b - cc + d) * fx * fy


class Capsule:
    """Segment épais, rayon r0 à la base et r1 au bout (en pixels)."""

    def __init__(self, p0, p1, r0, r1, nom='', bout=False, groupe=None):
        self.p0, self.p1, self.r0, self.r1, self.nom, self.bout = np.array(p0, float), np.array(p1, float), r0, r1, nom, bout
        self.groupe = groupe or nom

    def champ(self, xx, yy):
        d = self.p1 - self.p0
        L2 = max(1e-6, d @ d)
        t = np.clip(((xx - self.p0[0]) * d[0] + (yy - self.p0[1]) * d[1]) / L2, 0, 1)
        qx, qy = self.p0[0] + t * d[0], self.p0[1] + t * d[1]
        dist = np.hypot(xx - qx, yy - qy)
        r = self.r0 + (self.r1 - self.r0) * t
        return dist - r, t


def doigt(base, angle, longueurs, largeur, courbe, nom):
    """Trois phalanges depuis `base` ; `angle` en degrés (0 = vers la droite, -90 = vers le haut) ;
    `courbe` : flexion ajoutée à chaque articulation (degrés)."""
    parts, p, a, r = [], np.array(base, float), math.radians(angle), largeur
    for k, L in enumerate(longueurs):
        q = p + L * np.array([math.cos(a), math.sin(a)])
        # Une phalange s'affine à peine ; la dernière garde un bout rond et charnu.
        r1 = r * (.94 if k < len(longueurs) - 1 else .9)
        parts.append(Capsule(p, q, r, r1, f'{nom}{k}', bout=k == len(longueurs) - 1, groupe=nom))
        p, r = q, r1
        a += math.radians(courbe)
    return parts


def peindre_main(parts, paume, taille, palette='lagon', neige=1.0, veine=None, creux=None, graine=1, plateau=None):
    """parts : capsules dans l'ordre (du fond vers l'avant) ; paume : liste de points (polygone) ;
    taille : (largeur, hauteur) ; veine : liste de points ; creux : ellipse (cx, cy, rx, ry) de neige
    dans la paume."""
    W, H = taille
    P = {k: c(v) for k, v in PALETTES[palette].items()}
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    # Masques, du fond vers l'avant ; chaque partie garde son propre bord (les doigts se détachent).
    from PIL import Image, ImageDraw
    im = Image.new('1', (W, H), 0)
    ImageDraw.Draw(im).polygon([tuple(q) for q in paume], fill=1)
    m_paume = np.array(im, bool)
    couches = [('paume', m_paume, None)]
    for cp in parts:
        d, t = cp.champ(xx, yy)
        # Bord un peu irrégulier, comme dessiné : la peau ondule d'un pixel.
        d = d - (lisse(xx, yy, graine + 11, 5) - .5) * 1.6
        couches.append((cp.groupe if cp.groupe not in ('poignet', 'avant-bras') else 'paume', d < 0, (cp, t)))
    tout = np.zeros((H, W), bool)
    qui = np.full((H, W), -1)
    for i, (nom, m, _) in enumerate(couches):
        tout |= m
        qui[m] = i
    img = np.zeros((H, W, 4), np.uint8)
    img[tout] = P['peau']
    # Marbrure : quelques taches plus sombres, loin des bords.
    prof = np.zeros((H, W), int)
    cur = tout.copy()
    for k in range(8):
        prof += cur
        cur = eroder(cur)
    taches = (lisse(xx, yy, graine, 13) > .7) & (lisse(xx, yy, graine + 3, 4) > .55) & (prof > 5)
    img[taches] = P['tache']
    # Un doigt qui passe devant un autre doigt s'en détache par un filet sombre (jamais entre les
    # phalanges d'un même doigt, ni sur la paume).
    groupes = [nom for nom, _, _ in couches]
    for i, (nom, m, _) in enumerate(couches):
        if nom == 'paume':
            continue
        autres = np.zeros((H, W), bool)
        for j in range(i):
            if groupes[j] not in (nom, 'paume'):
                autres |= couches[j][1]
        devant = m & np.isin(qui, [k for k in range(len(couches)) if groupes[k] == nom])
        bord = devant & dilater(autres & ~devant)
        img[bord] = P['dessous']
    # Dessous : une bande sombre sous la silhouette (on voit le dessous à l'ombre), un filet tout en bas.
    vide = ~tout
    for k in range(1, 5):
        sous = tout & _decaler(vide, -k, 0, True)          # vide k pixels plus bas
        img[sous & (k <= 3)] = P['dessous']
        if k == 1:
            img[sous] = P['fond']
    # Côté opposé à la lumière (à droite de chaque forme) : une bande de peau plus sombre, le volume.
    ombre_d = tout & (_decaler(vide, 0, -3, True) | _decaler(vide, 0, -2, True)) & ~_decaler(vide, -2, 0, True)
    img[ombre_d] = P['tache']
    # Liseré clair et froid (la lumière du ciel) : deux pixels sur le haut et le côté gauche, un à droite.
    haut = tout & _decaler(vide, 1, 0, True)
    haut2 = tout & _decaler(vide, 2, 0, True) & ~haut
    gauche = tout & (_decaler(vide, 0, 1, True) | _decaler(vide, 0, 2, True)) & ~_decaler(vide, -1, 0, True)
    droite = tout & _decaler(vide, 0, -1, True) & ~_decaler(vide, -1, 0, True)
    img[haut2 | droite] = P['liseré']
    img[gauche] = P['liseré']
    img[haut] = P['liseré2']
    # Ongles : une tache claire près du bout de chaque dernière phalange.
    for nom, m, info in couches:
        if info and info[0].bout:
            cp, t = info
            ongle = m & (t > .62) & (prof > 1) & (prof < 4)
            img[ongle & ~haut] = P['ongle']
    # Neige : là où le dessus est peu pentu. Pente du bord haut, colonne par colonne.
    if neige > 0:
        hauts = np.where(tout.any(0), tout.argmax(0), H)
        pente = np.abs(np.gradient(hauts.astype(float)))
        for x in range(W):
            if hauts[x] >= H:
                continue
            # Plusieurs dessus par colonne (doigts superposés) : chaque début de plein reçoit sa neige.
            col = tout[:, x]
            debuts = np.nonzero(col & ~np.r_[False, col[:-1]])[0]
            for y0 in debuts:
                p_loc = pente[x] if y0 == hauts[x] else 0.8
                if p_loc > 1.6:
                    continue
                ep = int(round((4 + 3 * lisse(x, y0, graine + 7, 9)) * neige * (1.2 - p_loc / 2)))
                # Bout de doigt : un vrai bonnet de neige, plus épais.
                i_part = qui[y0, x]
                info = couches[i_part][2] if i_part >= 0 else None
                if info and info[0].bout and info[1][y0, x] > .5:
                    ep += 5
                for k in range(ep):
                    y = y0 + k
                    if y >= H or not col[y]:
                        break
                    img[y, x] = P['neige_h'] if k == 0 else P['neige'] if k < ep - 2 else P['neige_o']
                if ep > 0 and y0 + ep < H and col[y0 + ep]:
                    img[y0 + ep, x] = P['liseré']          # sous la neige, le liseré lavande
        if creux is not None:
            cx, cy, rx, ry = creux
            e = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
            e = e + (lisse(xx, yy, graine + 5, 6) - .5) * .7
            flaque = tout & (e < 1) & (prof > 1)
            img[flaque] = P['neige']
            img[flaque & (e > .7) & (yy > cy)] = P['neige_o']
            img[flaque & (e < .25) & (yy < cy)] = P['neige_h']
    if plateau is not None:
        # Une couche de neige à dessus plat dans le creux de la paume : on y marche. Elle couvre la
        # racine des doigts, descend jusqu'à la paume, et s'arrondit aux deux bouts.
        x1, x2, ty = plateau
        for x in range(x1 - 3, x2 + 3):
            if not 0 <= x < W:
                continue
            ys = np.nonzero(m_paume[ty:, x])[0]
            bas = ty + (int(ys[0]) if len(ys) else 6) + 2
            bout = min(x - x1, x2 - 1 - x)
            haut = ty + (0 if bout >= 2 else 2 - bout)
            if bout < -1:
                haut = ty + 3
            for y in range(haut, min(H, bas)):
                k, reste = y - haut, bas - y
                img[y, x] = (P['neige_h'] if k == 0 else P['neige_o'] if reste <= 2 else
                             P['neige'] if k > 2 or bayer4(x, y) < .5 else P['neige_h'])
    if veine is not None:
        for (x0, y0), (x1, y1) in zip(veine, veine[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
            for k in range(n):
                x, y = int(round(x0 + (x1 - x0) * k / n)), int(round(y0 + (y1 - y0) * k / n))
                if 0 <= x < W and 0 <= y < H and tout[y, x]:
                    img[y, x] = P['veine']
    return img


# ---- Poses --------------------------------------------------------------------
def main_ouverte(palette='lagon', graine=1):
    """Paume en l'air, doigts ouverts vers le ciel : la pose de la main du Lagon, pour s'étalonner."""
    W, H = 360, 160
    poignet = (330, 150)
    paume = [(120, 112), (150, 96), (230, 100), (300, 84), (340, 104), (350, 160), (130, 160), (60, 150), (40, 130)]
    parts = []
    parts += doigt((64, 124), -156, [28, 22, 18], 15, 14, 'auriculaire')
    parts += doigt((104, 112), -128, [32, 26, 20], 16, 10, 'annulaire')
    parts += doigt((146, 106), -112, [34, 26, 20], 16, 9, 'majeur')
    parts += doigt((186, 106), -102, [30, 24, 18], 16, 8, 'index')
    parts += doigt((286, 98), -108, [34, 28], 17, -16, 'pouce')
    parts.append(Capsule((300, 130), poignet, 34, 32, 'poignet'))
    return peindre_main(parts, paume, (W, H), palette, neige=1, graine=graine,
                        veine=[(250, 122), (280, 130), (310, 142), (330, 158)], creux=(170, 118, 100, 14))


PLATEAU_TENDUE = (64, 160, 148)     # x1, x2, y du dessus plat de la neige dans la paume (image)


def main_tendue(palette='pierre', graine=4):
    """Une main qui sort de la roche vers le ciel, doigts à demi repliés : une plateforme dans la paume."""
    W, H = 220, 260
    paume = [(60, 150), (160, 140), (176, 190), (150, 230), (80, 236), (50, 200)]
    parts = [Capsule((105, 300), (105, 210), 46, 44, 'avant-bras')]
    parts += doigt((70, 152), -122, [30, 24, 18], 13, 22, 'auriculaire')
    parts += doigt((96, 146), -104, [36, 28, 20], 14, 24, 'annulaire')
    parts += doigt((124, 144), -88, [38, 30, 22], 14, 26, 'majeur')
    parts += doigt((150, 148), -72, [34, 26, 20], 14, 28, 'index')
    parts += doigt((170, 196), -30, [30, 26], 16, -38, 'pouce')
    return peindre_main(parts, paume, (W, H), palette, neige=1.2, graine=graine,
                        veine=[(100, 258), (96, 236), (104, 214), (98, 196)], plateau=PLATEAU_TENDUE)


def poing(palette='pierre', graine=9):
    """Un poing posé, phalanges vers le haut : un rocher qu'on reconnaît à peine."""
    W, H = 240, 170
    paume = [(40, 70), (200, 60), (226, 120), (210, 170), (30, 170), (20, 110)]
    parts = []
    for k, x in enumerate((54, 98, 142, 184)):
        parts.append(Capsule((x, 92), (x + 6, 52 - (k % 2) * 4), 22, 20, f'phalange{k}', bout=True))
    parts += doigt((206, 150), -150, [40, 30], 18, -20, 'pouce')
    return peindre_main(parts, paume, (W, H), palette, neige=1.4, graine=graine)
