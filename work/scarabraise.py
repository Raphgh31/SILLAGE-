"""Scarabraise, ennemi de base du monde du feu : remise sur grille de la planche.

La planche (references/scarabraise.png) compte 7 rangées de 6 images : repos,
marche, préparation, charge, freinage, dégâts et mort. Elle n'est pas en pixel
art exact : bords adoucis, pixels d'environ 3,5 points. Chaque cellule est
détourée par remplissage depuis ses bords, puis remise sur une grille de 3,5
points ancrée au centre de la cellule et à la ligne des pieds de sa rangée :
l'animation ne tremble pas d'une image à l'autre. La couleur de chaque pixel
est celle qui domine son bloc, dans une palette commune relevée par familles
(turquoise, orange, crème, gris). Les points isolés sont ensuite effacés.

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


def build():
    A, masks, info = cells()
    cols=[320+i*217.6 for i in range(6)]
    names=['repos','marche','preparation','charge','freinage','degats','mort']
    base=[max(info[f'{r}_{c}']['box'][3] for c in range(6)) for r in range(7)]
    # palette commune sur tous les pixels des sprites
    pix=[]
    for r in range(7):
      for c in range(6):
        m=masks[f'{r}_{c}']; ox,oy=info[f'{r}_{c}']['origin']
        ys,xs=np.where(m); pix.append(A[ys+oy,xs+ox])
    pix=np.concatenate(pix)
    r_,g_,b_=pix[:,0],pix[:,1],pix[:,2]
    teal=(g_-r_>45)&(g_>b_-10); orange=(r_-b_>90)&(r_>150); light=(~teal)&(~orange)&(pix.mean(1)>140); dark=~(teal|orange|light)
    def qz(sel,n):
        img=Image.fromarray(pix[sel].reshape(-1,1,3).astype(np.uint8))
        q=img.quantize(colors=n,method=Image.Quantize.MEDIANCUT)
        return np.array(q.getpalette()[:n*3]).reshape(-1,3)
    pal=np.concatenate([qz(teal,3),qz(orange,4),qz(light,2),qz(dark,8)])
    P=3.5; CW,CH=66,34; AX,AY=33,31   # cadre natif, ancre (milieu, ligne des pieds)
    frames={}
    for r in range(7):
      for c in range(6):
        m=masks[f'{r}_{c}']; ox,oy=info[f'{r}_{c}']['origin']
        full=np.zeros(A.shape[:2],bool); full[oy:oy+m.shape[0],ox:ox+m.shape[1]]=m
        cx,by=cols[c],base[r]+1
        out=np.zeros((CH,CW,4),np.uint8)
        for j in range(CH):
          for i in range(CW):
            x0=cx+(i-AX)*P; y0=by+(j-AY)*P
            xa,xb=int(round(x0)),int(round(x0+P)); ya,yb=int(round(y0)),int(round(y0+P))
            if xa<0 or ya<0 or xb>A.shape[1] or yb>A.shape[0]:continue
            blk=full[ya:yb,xa:xb]
            if blk.size==0 or blk.mean()<.5:continue
            cols_=A[ya:yb,xa:xb][blk]
            d=((cols_[:,None,:]-pal[None])**2).sum(-1).argmin(1)
            k=np.bincount(d,minlength=len(pal)).argmax()
            out[j,i,:3]=pal[k];out[j,i,3]=255
        # Points isolés : un pixel dont les quatre voisins pleins s'accordent sur une autre couleur la prend.
        for _ in range(2):
          a=out.copy()
          for j in range(1,CH-1):
            for i in range(1,CW-1):
              if not out[j,i,3]:continue
              nb=[tuple(out[j+dy,i+dx,:3]) for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)) if out[j+dy,i+dx,3]]
              if len(nb)==4 and nb.count(nb[0])>=3 and tuple(out[j,i,:3]) not in nb:a[j,i,:3]=nb[0]
          out=a
        # Pixel plein sans aucun voisin : poussière de rééchantillonnage, sauf éclats et étincelles (rangées 3 à 6).
        if r<3:
          a=out.copy()
          for j in range(CH):
            for i in range(CW):
              if out[j,i,3] and not any(0<=j+dy<CH and 0<=i+dx<CW and out[j+dy,i+dx,3] for dy in (-1,0,1) for dx in (-1,0,1) if dy or dx):a[j,i,3]=0
          out=a
        frames[f'{r}_{c}']=out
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
    meta = {'w': CW, 'h': CH, 'anchor': [AX, AY], 'rows': ROWS, 'cols': 6, 'boxes': boxes,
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
