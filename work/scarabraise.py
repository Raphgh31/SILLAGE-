"""Scarabraise, ennemi de base du monde du feu : remise sur grille de la planche.

La planche (references/scarabraise.png) compte 7 rangées de 6 images : repos,
marche, préparation, charge, freinage, dégâts et mort. Elle n'est pas en pixel
art exact : bords adoucis, pixels d'environ 3,5 points. Chaque cellule est
détourée par remplissage depuis ses bords, puis remise sur une grille de 3,5
points ancrée au centre de la cellule et à la ligne des pieds de sa rangée :
l'animation ne tremble pas d'une image à l'autre. La couleur de chaque pixel
est celle qui domine son bloc, dans une palette resserrée relevée par familles
(2 turquoise, 3 orange, 2 crème, 4 gris). V62 : grille de 4,2 points (créature
plus petite), et stabilisation d'une image à l'autre : un pixel garde sa couleur
tant que la planche ne change pas vraiment à cet endroit, ce qui supprime le
clignotement des nuances. Les pixels isolés sont fondus dans leur aplat.

  python scarabraise.py   écrit scarabraise.png, scarabraise.json et scarabraise-planche.png
"""
from pathlib import Path
import json
import numpy as np
from PIL import Image
from collections import deque

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'references' / 'scarabraise.png'
ROWS = ['repos', 'marche', 'preparation', 'charge', 'freinage', 'degats', 'mort']


def cells():
    masks, info = {}, {}
    im=np.asarray(Image.open(SOURCE).convert('RGB')).astype(int)
    bg=np.array([67,67,66])
    rows=[(118,240),(243,362),(365,487),(490,600),(603,715),(718,836),(839,965)]
    cols=[320+i*217.6 for i in range(6)]
    names=['repos','marche','preparation','charge','freinage','degats','mort']
    info={}
    for r,(y0,y1) in enumerate(rows):
      y0+=3;y1-=3
      for c,cx in enumerate(cols):
        x0,x1=max(int(cx-110),216),int(cx+110)
        a=im[y0:y1,x0:x1]
        near=np.abs(a-bg).max(-1)<=9
        H,W=near.shape; out=np.zeros_like(near); dq=deque()
        for y in range(H):
          for x in (0,W-1):
            if near[y,x] and not out[y,x]: out[y,x]=True; dq.append((y,x))
        for x in range(W):
          for y in (0,H-1):
            if near[y,x] and not out[y,x]: out[y,x]=True; dq.append((y,x))
        while dq:
          y,x=dq.popleft()
          for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            v,u=y+dy,x+dx
            if 0<=v<H and 0<=u<W and near[v,u] and not out[v,u]: out[v,u]=True; dq.append((v,u))
        m=~out
        ys,xs=np.where(m)
        info[f'{r}_{c}']=dict(box=[int(xs.min()+x0),int(ys.min()+y0),int(xs.max()+x0),int(ys.max()+y0)],origin=[x0,y0])
        masks[f'{r}_{c}']=m
    return im, masks, info


def build(P=4.2):
    """P : points de la planche par pixel du jeu (4,2 : créature un peu plus petite et plus simple)."""
    A, masks, info = cells()
    cols = [320 + i * 217.6 for i in range(6)]
    base = [max(info[f'{r}_{c}']['box'][3] for c in range(6)) for r in range(7)]
    full = {}
    pix = []
    for key, m in masks.items():
        ox, oy = info[key]['origin']
        f = np.zeros(A.shape[:2], bool); f[oy:oy + m.shape[0], ox:ox + m.shape[1]] = m
        full[key] = f
        pix.append(A[f])
    pix = np.concatenate(pix)
    r_, g_, b_ = pix[:, 0], pix[:, 1], pix[:, 2]
    teal = (g_ - r_ > 45) & (g_ > b_ - 10); orange = (r_ - b_ > 90) & (r_ > 150)
    light = (~teal) & (~orange) & (pix.mean(1) > 140); dark = ~(teal | orange | light)

    def qz(sel, n):
        img = Image.fromarray(pix[sel].reshape(-1, 1, 3).astype(np.uint8))
        q = img.quantize(colors=n, method=Image.Quantize.MEDIANCUT)
        return np.array(q.getpalette()[:n * 3]).reshape(-1, 3)
    # Palette resserrée : 2 turquoise, 3 orange, 2 crème, 4 gris francs.
    pal = np.concatenate([qz(teal, 2), qz(orange, 3), qz(light, 2), qz(dark, 4)])
    family = np.array([0, 0, 1, 1, 1, 2, 2, 3, 3, 3, 3])
    CW, CH = int(np.ceil(220 / P)) + 1, int(np.ceil(118 / P)) + 1
    AX, AY = CW // 2, CH - 2
    frames = {}
    for r in range(7):
        rows = []
        for c in range(6):
            fm = full[f'{r}_{c}']; cx, by = cols[c], base[r] + 1
            cov = np.zeros((CH, CW)); mean = np.zeros((CH, CW, 3)); lab = np.full((CH, CW), -1)
            for j in range(CH):
                for i in range(CW):
                    xa, xb = int(round(cx + (i - AX) * P)), int(round(cx + (i - AX + 1) * P))
                    ya, yb = int(round(by + (j - AY) * P)), int(round(by + (j - AY + 1) * P))
                    if xa < 0 or ya < 0 or xb > A.shape[1] or yb > A.shape[0]:
                        continue
                    blk = fm[ya:yb, xa:xb]
                    if not blk.size:
                        continue
                    cov[j, i] = blk.mean()
                    if cov[j, i] < .5:
                        continue
                    cs = A[ya:yb, xa:xb][blk]
                    mean[j, i] = cs.mean(0)
                    d = ((cs[:, None, :] - pal[None]) ** 2).sum(-1).argmin(1)
                    lab[j, i] = np.bincount(d, minlength=len(pal)).argmax()
            rows.append((cov, mean, lab))
        # Stabilisation : un pixel garde la couleur de l'image précédente tant que la
        # planche ne change pas vraiment à cet endroit (même famille, teinte proche).
        loop = r in (0, 1, 3)
        def settle(prev, cur):
            pc, pm, pl = prev; cc, cm, cl = cur
            same = (pl >= 0) & (cl >= 0) & (np.abs(cm - pm).max(-1) < 26) & (family[np.maximum(pl, 0)] == family[np.maximum(cl, 0)])
            cl[same] = pl[same]
        for c in range(1, 6):
            settle(rows[c - 1], rows[c])
        if loop:
            settle(rows[5], rows[0])
            for c in range(1, 6):
                settle(rows[c - 1], rows[c])
        for c in range(6):
            lab = rows[c][2].copy()
            # Aplats : un pixel isolé prend la couleur que portent au moins 5 de ses 8 voisins.
            for j in range(1, CH - 1):
                for i in range(1, CW - 1):
                    if lab[j, i] < 0:
                        continue
                    nb = lab[j - 1:j + 2, i - 1:i + 2].ravel(); nb = np.delete(nb, 4); nb = nb[nb >= 0]
                    if len(nb) >= 6:
                        v, n = np.unique(nb, return_counts=True)
                        if n.max() >= 5 and v[n.argmax()] != lab[j, i] and not (lab[j, i] == nb).any():
                            lab[j, i] = v[n.argmax()]
            out = np.zeros((CH, CW, 4), np.uint8)
            on = lab >= 0
            out[on, :3] = pal[lab[on]]; out[on, 3] = 255
            if r < 3:
                # Poussière de rééchantillonnage : pixel plein sans voisin.
                pad = np.pad(on, 1)
                alone = on & ~(sum(np.roll(np.roll(pad, dy, 0), dx, 1)[1:-1, 1:-1] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx) > 0)
                out[alone, 3] = 0
            frames[f'{r}_{c}'] = out
    order = [frames[f'{r}_{c}'] for r in range(7) for c in range(6)]
    sheet = np.zeros((7 * CH, 6 * CW, 4), np.uint8)
    boxes = []
    for n, f in enumerate(order):
        r, c = divmod(n, 6)
        sheet[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW] = f
        # Zone de contact : la plus grande tache, sans traits de vitesse, poussière ni étincelles.
        solid = f[..., 3] > 0
        seen = np.zeros_like(solid); best = None
        for y0, x0 in zip(*np.nonzero(solid)):
            if seen[y0, x0]:
                continue
            q, pts = deque([(y0, x0)]), []
            seen[y0, x0] = True
            while q:
                y, x = q.popleft(); pts.append((y, x))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    v, u = y + dy, x + dx
                    if 0 <= v < CH and 0 <= u < CW and solid[v, u] and not seen[v, u]:
                        seen[v, u] = True; q.append((v, u))
            if best is None or len(pts) > len(best):
                best = pts
        ys, xs = zip(*best)
        boxes.append([int(min(xs)) - AX, int(min(ys)) - AY, int(max(xs)) + 1 - AX, int(max(ys)) + 1 - AY])
    meta = {'w': CW, 'h': CH, 'anchor': [AX, AY], 'rows': ROWS, 'cols': 6, 'boxes': boxes, 'grid': P,
            'palette': [list(map(int, p)) for p in pal]}
    return Image.fromarray(sheet, 'RGBA'), meta


if __name__ == '__main__':
    image, meta = build()
    image.save(HERE / 'scarabraise.png')
    (HERE / 'scarabraise.json').write_text(json.dumps(meta))
    w, h = image.size
    plate = Image.new('RGBA', (w, h), (150, 152, 155, 255))
    plate.alpha_composite(image)
    plate.resize((w * 6, h * 6), Image.NEAREST).save(HERE / 'scarabraise-planche.png')
    print(image.size, meta['boxes'][0])
