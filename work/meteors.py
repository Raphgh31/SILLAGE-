"""Météorites du boss, dessinées pixel par pixel à l'échelle du boss.

D'après la planche de prototypes (references/meteorites.png), on garde :
  magma    A · roche en plaques séparées par des fissures de lave
  rune     C · éclats d'ardoise, fissures rares, glyphe turquoise et liseré
  cristal  D · roche fissurée hérissée de cristaux orange
  anneau   B · roche magmatique ceinte d'un anneau incandescent (gros blocs)
Le vortex (E) n'est pas repris : il ne se lit pas comme une pierre qui tombe.

Chaque roche est une sphère bosselée découpée en plaques (Voronoï sur la
sphère). Elle tourne en 3D autour d'un axe incliné propre à chaque variante,
la lumière restant fixe en haut à gauche : douze dessins par tour, rendus
chacun sans interpolation. La palette est relevée sur la planche.

  python meteors.py   écrit meteors.png et meteors-planche.png (contrôle)
"""
from pathlib import Path
import json
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent

def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

# Palette de la planche, complétée de deux tons intermédiaires.
INK = hexrgb('1d1d1c')
SLATE = hexrgb('3c3d42')
MAUVE = hexrgb('644e54')
WARM = hexrgb('79635e')
LIGHT = hexrgb('8f7871')
ORANGE = hexrgb('f58831')
GOLD = hexrgb('fab438')
PALE = hexrgb('fadc99')
EMBER = hexrgb('8c4a36')
DEEP = hexrgb('2b2a2f')
TEAL = hexrgb('419275')
CYAN = hexrgb('52d8bc')
EDGE = hexrgb('c4652a')
# Ardoise plus froide pour la météorite runique.
COOL = [DEEP, hexrgb('323339'), hexrgb('42434b'), hexrgb('55555f'), hexrgb('6a6874')]
WARMS = [DEEP, SLATE, hexrgb('4f454b'), MAUVE, WARM]

FRAMES = 12
LIGHT_DIR = np.array([-0.55, -0.66, 0.52])
LIGHT_DIR /= np.linalg.norm(LIGHT_DIR)


def rotation(axis, angle):
    a = np.asarray(axis, float)
    a /= np.linalg.norm(a)
    x, y, z = a
    c, s = np.cos(angle), np.sin(angle)
    C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
                     [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def sphere_points(n, rng):
    # Fibonacci un peu dérangé : des plaques de taille voisine.
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    theta = np.pi * (1 + 5 ** 0.5) * i
    p = np.stack([np.cos(theta) * np.sin(phi), np.sin(theta) * np.sin(phi), np.cos(phi)], 1)
    p += rng.normal(0, 0.16, p.shape)
    return p / np.linalg.norm(p, axis=1, keepdims=True)


class Rock:
    def __init__(self, kind, d, seed):
        self.kind, self.d = kind, d
        rng = np.random.default_rng(seed)
        self.R = d / 2
        count = {28: 8, 40: 11, 58: 15}.get(d, max(4, int(d * 0.4)))
        self.seeds = sphere_points(count, rng)
        self.bumps = rng.normal(0, 1, (7, 3))
        self.bumps /= np.linalg.norm(self.bumps, axis=1, keepdims=True)
        self.amps = rng.uniform(0.04, 0.11, 7)
        self.axis = np.array([rng.uniform(-.5, .5), 1.0, rng.uniform(.2, .7)])
        self.spin0 = rng.uniform(0, 2 * np.pi)
        # Fissures franches entre les plaques ; la rune n'en garde qu'une sur trois.
        self.cracked = rng.random((count, count)) < (0.34 if kind == 'rune' else 0.8)
        self.cracked = self.cracked | self.cracked.T
        width = rng.uniform(0.55, 1.45, (count, count))
        self.width = (width + width.T) / 2
        self.height = rng.uniform(-1, 1, count)
        if kind == 'rune':
            self.runes = list(rng.choice(count, 2, replace=False))
        if kind == 'cristal':
            # Couronne de trois ou quatre cristaux groupés, dans le plan de rotation.
            k = 3 if d < 30 else 4
            base = rng.uniform(0, 2 * np.pi)
            ang = base + np.linspace(-0.75, 0.75, k) + rng.normal(0, 0.12, k)
            self.crystals = np.stack([np.cos(ang), np.sin(ang), rng.uniform(-.15, .25, k)], 1)
            self.crystals /= np.linalg.norm(self.crystals, axis=1, keepdims=True)
            self.clen = rng.uniform(0.95, 1.45, k) * self.R
            self.clen[k // 2] *= 1.25
            self.cwid = rng.uniform(0.3, 0.4, k) * self.R
            self.axis = np.array([rng.uniform(-.12, .12), rng.uniform(-.12, .12), 1.0])
        if kind == 'anneau':
            self.ring_tilt = rng.uniform(0.32, 0.5)
            self.ring_turn = rng.uniform(-0.5, 0.5)

    def radius(self, p):
        return 1 + (self.amps * np.clip(p @ self.bumps.T, 0, None) ** 3).sum(-1) - self.amps.mean() * 0.35

    def cells(self, p):
        dots = p @ self.seeds.T
        order = np.argsort(-dots, axis=-1)
        i1, i2 = order[..., 0], order[..., 1]
        d1 = np.take_along_axis(dots, i1[..., None], -1)[..., 0]
        d2 = np.take_along_axis(dots, i2[..., None], -1)[..., 0]
        gap = np.linalg.norm(self.seeds[i1] - self.seeds[i2], axis=-1)
        # Distance exacte au plan bissecteur des deux germes, en pixels.
        return i1, i2, (d1 - d2) / np.maximum(gap, 1e-6) * self.R

    def canvas(self):
        if self.kind == 'cristal':
            return int(self.d * 2.1) // 2 * 2
        if self.kind == 'anneau':
            return int(self.d * 1.9) // 2 * 2
        return int(self.d + 10) // 2 * 2

    def render(self, frame):
        C = self.canvas()
        out = np.zeros((C, C, 4), np.uint8)
        rot = rotation(self.axis, self.spin0 + 2 * np.pi * frame / FRAMES)
        inv = rot.T
        c = (C - 1) / 2
        ys, xs = np.mgrid[0:C, 0:C]
        dx, dy = xs - c, ys - c
        r = np.hypot(dx, dy)
        # Silhouette : rayon de la sphère bosselée dans la direction du pixel.
        q = np.stack([dx, dy, np.zeros_like(dx)], -1) / np.maximum(r, 1e-6)[..., None]
        qr = q @ inv.T
        j1, j2, qedge = self.cells(qr)
        # Plaques bombées et fissures en creux jusque sur la silhouette.
        rho = (self.radius(qr) + 0.07 * self.height[j1]
               - 0.09 * np.clip(1 - qedge / 1.6, 0, 1) * self.cracked[j1, j2]) * self.R
        inside = r <= rho
        z = np.sqrt(np.clip(rho ** 2 - r ** 2, 0, None))
        n = np.stack([dx, dy, z], -1) / np.maximum(rho, 1e-6)[..., None]
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        p = n @ inv.T                                  # repère de la roche
        i1, i2, edge = self.cells(p)
        facet = self.seeds[i1] @ rot.T                 # normale de la plaque, vue caméra
        mix = 0.62 * facet + 0.38 * n
        mix /= np.linalg.norm(mix, axis=-1, keepdims=True)
        lum = mix @ LIGHT_DIR
        lum -= 0.34 * np.clip(1 - edge / 2.8, 0, 1)    # plaques bombées
        lum += 0.08 * self.height[i1]
        lum *= 0.62 + 0.38 * n[..., 2]
        tones = COOL if self.kind == 'rune' else WARMS
        steps = np.digitize(lum, [-0.05, 0.22, 0.47, 0.7])
        rgb = np.array(tones)[steps]
        cracked = self.cracked[i1, i2]
        w = {28: 1.1, 40: 1.35, 58: 1.7}.get(self.d, 1.0)
        if self.kind == 'rune':
            w *= 0.8
        w = w * self.width[i1, i2]
        lava = inside & cracked & (edge < w)
        facing = n[..., 2]
        core = lava & (edge < w * 0.42) & (facing > 0.42)
        gold = lava & ~core & (edge < w * 0.78) & (facing > 0.2)
        rgb[lava] = ORANGE
        rgb[gold] = GOLD
        rgb[core] = PALE
        rgb[lava & (facing < 0.22)] = EDGE
        if self.kind != 'rune':
            heat = inside & cracked & ~lava & (edge < w + 1.15) & (steps <= 2)
            rgb[heat] = EMBER
        if self.kind == 'rune':
            for k in self.runes:
                s = self.seeds[k]
                t1 = np.cross(s, [0.3, 1, 0.2]); t1 /= np.linalg.norm(t1)
                t2 = np.cross(s, t1)
                u = (p - s) @ t1 * self.R
                v = (p - s) @ t2 * self.R
                ring = np.abs(u) + np.abs(v)
                size = self.R / 4.2
                on = inside & (i1 == k) & (facet[..., 2] > 0.05)
                glyph = on & (((ring > size * 0.95) & (ring < size * 1.55)) | (ring < size * 0.38))
                rgb[glyph] = np.where((facet[glyph][:, 2] > 0.45)[:, None], CYAN, TEAL)
        # Contour : encre côté ombre, ardoise côté lumière ; la lave le traverse.
        pad = np.pad(inside, 1)
        border = inside & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
        lit = (dx * LIGHT_DIR[0] + dy * LIGHT_DIR[1]) / np.maximum(r, 1e-6) > 0.35
        ink = border & ~lava
        rgb[ink & ~lit] = INK
        rgb[ink & lit] = DEEP
        if self.kind == 'rune':
            rim = border & ~lava & ((dx * 0.7 + dy * 0.7) / np.maximum(r, 1e-6) > 0.45)
            rgb[rim] = TEAL
        out[inside, :3] = rgb[inside]
        out[inside, 3] = 255
        if self.kind == 'cristal':
            out = self.crystal_layer(out, rot, inside, c)
        if self.kind == 'anneau':
            out = self.ring_layer(out, frame, inside, c)
        return out

    def crystal_layer(self, out, rot, inside, c):
        C = out.shape[0]
        ys, xs = np.mgrid[0:C, 0:C]
        back = out.copy()
        front = out.copy()
        for k in np.argsort((self.crystals @ rot.T)[:, 2]):
            dv = rot @ self.crystals[k]
            base = np.array([c, c]) + dv[:2] * self.R * 0.55
            dirv = dv[:2]
            length = np.linalg.norm(dirv)
            if length < 0.2:
                continue
            dirv = dirv / length
            tip = base + dirv * self.clen[k] * length
            side = np.array([-dirv[1], dirv[0]])
            # Losange : du pied (dans la roche) à la pointe, largeur au tiers.
            rel = np.stack([xs - base[0], ys - base[1]], -1)
            along = rel @ dirv
            across = rel @ side
            L = self.clen[k] * length
            prof = np.where(along < L * 0.32, (along + 3) / (L * 0.32 + 3), 1 - (along - L * 0.32) / (L * 0.68))
            half = self.cwid[k] * np.clip(prof, 0, 1)
            shape = (along > -3) & (along < L) & (np.abs(across) <= half)
            lit_side = (across * (side @ LIGHT_DIR[:2]) > 0)
            col = np.where(lit_side[..., None], np.array(GOLD), np.array(ORANGE))
            col = np.where((np.abs(np.abs(across) - half) < 0.7)[..., None] & lit_side[..., None], np.array(PALE), col)
            col = np.where((np.abs(along - L * 0.32) < 0.6)[..., None] & ~lit_side[..., None], np.array(EDGE), col)
            col = np.where((np.abs(across) < 0.6)[..., None] & (along > L * 0.32)[..., None], np.array(PALE), col)
            target = front if dv[2] > -0.15 else back
            target[shape, :3] = col[shape]
            target[shape, 3] = 255
        # Les cristaux de derrière ne dépassent que hors de la roche.
        result = back
        result[inside] = out[inside]
        fr = front[..., 3] > 0
        changed = fr & (np.any(front != out, axis=-1))
        result[changed] = front[changed]
        return result

    def ring_layer(self, out, frame, inside, c):
        tilt = self.ring_tilt
        turn = self.ring_turn + 0.05 * np.sin(2 * np.pi * frame / FRAMES)
        Rr = self.R * 1.5
        t = np.linspace(0, 2 * np.pi, 720, endpoint=False)
        pts = np.stack([np.cos(t) * Rr, np.sin(t) * Rr * tilt, np.sin(t) * Rr], 1)
        ct, st = np.cos(turn), np.sin(turn)
        x = pts[:, 0] * ct - pts[:, 1] * st
        y = pts[:, 0] * st + pts[:, 1] * ct
        zf = pts[:, 2]
        res = out.copy()
        glint = (frame / FRAMES) * 2 * np.pi
        # Anneau épais de plusieurs pixels : bord clair devant, ombre derrière.
        band = max(1, round(self.R / 12))
        for thick in range(band + 1):
            for xi, yi, zi, ti in zip(x, y, zf, t):
                if thick and zi <= 0 and thick >= band:
                    continue
                px = int(round(c + xi))
                py = int(round(c + yi)) + (thick if zi > 0 else -thick)
                if not (0 <= px < out.shape[1] and 0 <= py < out.shape[0]):
                    continue
                if zi < 0 and inside[py, px]:
                    continue
                bright = 0.5 + 0.5 * np.cos(ti - glint)
                if zi > 0:
                    col = (PALE if bright > 0.8 else GOLD) if thick == 0 else ORANGE if thick < band else EDGE
                else:
                    col = EDGE
                res[py, px, :3] = col
                res[py, px, 3] = 255
        return res


def halo(img):
    """Lueur d'un pixel autour de la roche, plus franche au droit de la lave."""
    a = img[..., 3] > 0
    pad = np.pad(a, 1)
    near = (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]) & ~a
    hot = np.zeros_like(a)
    rgb = img[..., :3].astype(int)
    warm = a & (rgb[..., 0] > 200) & (rgb[..., 2] < 160)
    wp = np.pad(warm, 1)
    hot = (wp[:-2, 1:-1] | wp[2:, 1:-1] | wp[1:-1, :-2] | wp[1:-1, 2:]) & near
    out = img.copy()
    out[hot, :3] = ORANGE
    out[hot, 3] = 120
    return out


GROUPS = []
# V59 · Grille unique : diamètres de 28, 40 et 58 pixels, à l'échelle du Gardien (89 px).
for kind, sizes in (('magma', (28, 40, 58)), ('rune', (28, 40, 58)), ('cristal', (40, 58)), ('anneau', (40, 58))):
    for d in sizes:
        for variant in range(2):
            GROUPS.append((kind, d, variant))


def build():
    tiles = []
    for kind, d, variant in GROUPS:
        seed = sum(map(ord, kind)) * 131 + d * 17 + variant * 7919
        rock = Rock(kind, d, seed)
        frames = [rock.render(f) for f in range(FRAMES)]
        crown = None
        if kind == 'cristal':
            crown = []
            for f in range(FRAMES):
                rot = rotation(rock.axis, rock.spin0 + 2 * np.pi * f / FRAMES)
                v = (rock.crystals @ rot.T)[:, :2].mean(0)
                crown.append(round(float(np.arctan2(v[1], v[0])), 3))
        tiles.append((kind, d, variant, frames, crown))
    # Éclats détachés : petites pierres de 5 et 7 pixels, huit dessins.
    for d in (8, 11):
        rock = Rock('magma', d, 400 + d)
        rock.cracked[:] = False
        frames = [rock.render(f * 3 // 2) for f in range(8)]
        tiles.append(('eclat', d, 0, frames, None))
    width = max(len(t[3]) * t[3][0].shape[1] for t in tiles)
    height = sum(t[3][0].shape[0] for t in tiles)
    sheet = np.zeros((height, width, 4), np.uint8)
    meta, y = [], 0
    for kind, d, variant, frames, crown in tiles:
        C = frames[0].shape[0]
        for i, f in enumerate(frames):
            sheet[y:y + C, i * C:(i + 1) * C] = f
        entry = {'kind': kind, 'd': d, 'v': variant, 'y': y, 'c': C, 'n': len(frames)}
        if crown:
            entry['crown'] = crown
        meta.append(entry)
        y += C
    return Image.fromarray(sheet, 'RGBA'), meta


if __name__ == '__main__':
    image, meta = build()
    image.save(HERE / 'meteors.png')
    print(image.size, len(meta))
    w, h = image.size
    plate = Image.new('RGBA', (w, h), (89, 89, 89, 255))
    plate.alpha_composite(image)
    plate.resize((w * 4, h * 4), Image.NEAREST).save(HERE / 'meteors-planche.png')
    (HERE / 'meteors.json').write_text(json.dumps(meta))
