"""Peint le Bastion « Tôle de la ligne » : les gestes des trois planches de Raph (references/bastion-0*.png), à 32 px de haut.

    python chapitre/peindre_bastion.py           écrit peint/bastion.webp et peint/bastion.json
    python chapitre/peindre_bastion.py planche   écrit aussi /tmp/bastion-poses.png, pour relire les poses

Les formes sont relevées sur les planches, en points de planche (180 × 133 au repos). Une seule machine est décrite, en pièces ;
un geste n'est qu'une suite de réglages (`GESTES`). Chaque rivet, chaque écaille est fixé à sa pièce : il la suit et ne peut ni
paraître ni disparaître d'une image à l'autre. Le corps ne se déplace que de pixels entiers.
Les câbles ne sont pas peints ici : bastion_ligne.js les fait vivre, à partir des attaches notées pour chaque image.
"""
import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

SORTIE = Path(__file__).resolve().parent/'peint'
L, H, AX, AY = 100, 66, 44, 60                   # cellule, et point du sol sous le corps
E = .245                                         # pixels par point de planche
C = dict(noir='#141f22', patte='#223035', joint='#1c2a2d', ombre='#355550', flanc='#2f4a48', mi='#4a7068', clair='#8fa9a0', arete='#a9c0b5',
         feu='#e0a14c', vif='#ffe6ae', cuivre='#b9793f', rouge='#9a4a42', rouge2='#74393a', ecaille='#26383a', verre='#5f7d78', neige='#eef4f1', eteint='#3b4a48')

PLAQUES = [[(244, 181), (255, 168), (268, 168), (268, 176), (257, 190)], [(273, 184), (273, 168), (282, 159), (302, 159), (297, 168), (296, 182), (291, 184)],
           [(233, 201), (233, 190), (243, 181), (257, 191), (250, 201)], [(254, 203), (256, 194), (267, 184), (286, 184), (291, 191), (291, 206), (283, 215), (265, 215)],
           [(294, 204), (294, 189), (304, 181), (310, 183), (319, 194), (318, 204), (310, 211), (299, 211)], [(306, 177), (325, 177), (329, 181), (329, 190), (322, 194)]]
COQUE = [(233, 206), (233, 188), (244, 176), (254, 167), (275, 166), (282, 158), (303, 158), (312, 170), (330, 172), (340, 190), (344, 215), (340, 226), (330, 232), (268, 234), (246, 218)]
ARRIERE = [(256, 212), (233, 214), (223, 230), (221, 261), (237, 261), (240, 245), (252, 231), (266, 227)]
MILIEU = [(262, 224), (268, 235), (263, 246), (263, 261), (277, 261), (277, 250), (288, 240), (292, 224)]
AVANT = [(308, 224), (314, 240), (327, 252), (327, 261), (340, 261), (340, 243), (331, 232), (336, 222)]
# Le bouclier, levé (repos) puis de face (garde) : mêmes sommets dans le même ordre, on passe de l'un à l'autre.
BORD = ([(316, 135), (321, 128), (354, 128), (368, 138), (382, 150), (394, 157), (399, 167), (401, 186), (401, 233), (384, 252), (381, 261), (362, 261), (357, 248), (350, 226), (347, 203), (339, 188), (338, 166), (327, 150)],
        [(313, 160), (315, 155), (357, 155), (370, 159), (381, 167), (388, 174), (394, 184), (396, 196), (396, 240), (384, 254), (378, 261), (330, 261), (325, 252), (318, 236), (312, 214), (311, 198), (311, 180), (312, 168)])
FACE = ([(328, 134), (354, 130), (366, 138), (368, 161), (373, 166), (373, 193), (381, 200), (383, 248), (366, 251), (357, 226), (350, 200), (341, 188), (341, 166), (333, 150)],
        [(315, 158), (352, 157), (354, 160), (354, 180), (354, 196), (355, 210), (366, 222), (367, 256), (334, 257), (326, 250), (319, 234), (313, 212), (313, 190), (313, 170)])
FLANC = ([(367, 139), (382, 150), (394, 157), (399, 167), (400, 186), (400, 231), (386, 245), (385, 200), (374, 192), (374, 164), (368, 160)],
         [(355, 157), (370, 160), (381, 167), (388, 175), (395, 190), (395, 238), (370, 256), (369, 222), (358, 210), (356, 190), (355, 170)])
NERVURE = ([(366, 139), (369, 164), (372, 194), (382, 204), (382, 246)], [(355, 158), (355, 180), (356, 208), (368, 221), (368, 254)])
RIVETS = ([(336, 141), (357, 139), (346, 168), (362, 168), (352, 212), (376, 212), (364, 241), (376, 241), (392, 166), (394, 226)],
          [(321, 164), (347, 164), (320, 184), (347, 184), (326, 222), (356, 226), (336, 248), (358, 248), (382, 176), (390, 230)])
ECAILLES = ([(340, 152), (344, 155), (352, 222), (356, 225), (372, 232), (395, 205), (392, 209)], [(330, 170), (334, 173), (330, 230), (334, 233), (352, 238), (388, 208), (384, 212)])
LAMPE = ((387, 212), (380, 214))
PIVOT = (343, 200)


def rvb(c):
    return tuple(int(c[i:i+2], 16) for i in (1, 3, 5))


def mel(a, b, k):
    return [(x+(u-x)*k, y+(v-y)*k) for (x, y), (u, v) in zip(a, b)]


class Toile:
    def __init__(self):
        self.a = np.zeros((H, L, 4), np.uint8)

    def poly(self, pts, c, dans=None):
        k = 8; im = Image.new('L', (L*k, H*k)); ImageDraw.Draw(im).polygon([(x*k, y*k) for x, y in pts], fill=255)
        m = np.asarray(im.resize((L, H), Image.BOX)) >= 122
        if dans is not None:
            m = m & dans
        self.a[m] = (*rvb(C[c]), 255); return m

    def px(self, x, y, c, dans=None):
        x, y = math.floor(x), math.floor(y)
        if 0 <= x < L and 0 <= y < H and (dans is None or dans[y, x]):
            self.a[y, x] = (*rvb(C[c]), 255)

    def ligne(self, p, c, dans=None):
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            n = max(1, math.ceil(max(abs(x1-x0), abs(y1-y0))))
            for i in range(n+1):
                self.px(x0+(x1-x0)*i/n, y0+(y1-y0)*i/n, c, dans)


# Réglages d'une pose. dx, dy : corps, en pixels (dy vers le bas). th : bouclier, en degrés, le bas en avant. lf : garde au sol du
# bouclier. sx : bouclier en avant. g : garde (0 levé, 1 de face). e : écart des pattes. o : trappe ouverte (0 à 2). l : lampe.
# c : chute des pièces à la mort. t : demi-tour (1 de profil, 0 de face). p : phase du pas, None à l'arrêt ; a : longueur du pas.
REPOS = dict(dx=0, dy=0, th=0, lf=0, sx=0, g=0, e=0, o=0, l=1, c=0, t=1, p=None, a=5)


def peindre(**q):
    r = {**REPOS, **q}; I = Toile(); att = {}
    dx, dy = round(r['dx']), round(r['dy']); c = r['c']; tas = 1-.74*min(1, max(0, c*1.25))
    def P(x, y, k=1.):                                                      # point du corps ; k : part du mouvement du corps
        Y = -(261-y)*tas*E+dy*k*(1 if c == 0 else tas)
        return AX+((x-310)*E+dx*k)*r['t'], AY+min(Y, 0)
    def jambe(pts, ph, arr=False):
        fx = lv = 0
        if r['p'] is not None:
            u = (r['p']+ph) % 1; a = r['a']
            fx, lv = (a-2*a*u/.6, 0) if u < .6 else (-a+2*a*(u-.6)/.4, 3*math.sin((u-.6)/.4*math.pi))
        else:
            fx = -min(2, r['e']) if arr else r['e'] if pts is AVANT else 0
        fx, lv = round(fx), round(lv); v = []
        for x, y in pts:
            k = min(1, max(0, (y-222)/30)); X, Y = P(x, y, 1-k); v.append((X+fx*k*r['t'], Y-lv*k*tas))
        m = I.poly(v, 'patte'); pied = AY-1-lv
        if r['t'] == 1:                                                       # tendue, la patte garde son épaisseur
            hx, hy = P(258, 222) if arr else P(sum(p[0] for p in pts[-2:])/2, 226); px_ = P(pts[3][0]+7, 261, 0)[0]+fx; w = 2 if c else 3
            m |= I.poly([(hx-w/2, hy-1), (hx+w/2, hy+1), (px_+w/2+.4, AY-lv), (px_-w/2-.4, AY-lv-(1 if arr else 0))], 'patte')
        I.a[pied][m[pied]] = (*rvb(C['noir']), 255)
        if arr:
            for y, x in zip(*np.nonzero(m & ~np.roll(m, 1, 0))):
                if x < P(248, 0)[0]+fx*.4 and y < P(0, 236)[1]:
                    I.a[y, x, :3] = rvb(C['arete'])
    jambe(ARRIERE, .25, True); jambe(MILIEU, 0); jambe(AVANT, .5)
    # Isolateurs : ils tiennent à la carapace, et se couchent avec elle.
    for i, (x, y) in enumerate(((263, 168), (286, 159))):
        X, Y = P(x, y); X, Y = math.floor(X+.5), math.floor(Y+.5); w = math.radians(-78*min(1, c*1.6)); s, k = math.sin(w), math.cos(w)
        for j in range(1, 6):
            for u in ((-1, 0, 1) if j in (2, 4) else (0,)):
                I.px(X+round(u*k+j*s), Y-round(j*k-u*s), ('clair', 'verre', 'verre')[u+1] if j in (2, 4) else 'joint')
        if not i:
            att['fil'] = [X+5*s, Y-5*k]
    # Le cou, puis la carapace.
    th = math.radians(4*round(r['th']/4)); g = r['g']; cs, sn = math.cos(th), math.sin(th)
    bord = mel(*BORD, g)
    def tourne(x, y):
        return PIVOT[0]+(x-PIVOT[0])*cs+(y-PIVOT[1])*sn, PIVOT[1]-(x-PIVOT[0])*sn+(y-PIVOT[1])*cs
    bas = max(tourne(*p)[1] for p in bord); haut = -(bas-261)*E-round(r['lf'])
    def Q(x, y):
        X, Y = tourne(x, y); return AX+((X-310)*E+dx+round(r['sx']))*r['t'], AY+(Y-261)*E+haut
    if c < .5:
        a, b = P(318, 186), P(330, 214); u, v = Q(344, 184), Q(352, 212)
        I.poly([a, u, v, b], 'joint'); I.ligne([((a[0]+b[0])/2, (a[1]+b[1])/2), ((u[0]+v[0])/2, (u[1]+v[1])/2)], 'patte')
    coque = I.poly([P(*p) for p in COQUE], 'joint')
    for i, pl in enumerate(PLAQUES):
        d = min(1, max(0, c*1.9-.13*i)); v = [P(*p) if not d else (AX+(p[0]-310)*E+dx, AY+(p[1]-261)*E+dy) for p in pl]
        if d:                                                                # la plaque glisse et se couche au sol
            cx = sum(p[0] for p in v)/len(v); cy = sum(p[1] for p in v)/len(v); w = math.radians((-50, 24, -80, -14, 30, 12)[i]*d); by = d*d
            v = [(cx+x_*math.cos(w)-y_*math.sin(w)+(-6, 1, -9, -5, -2, 1)[i]*d, cy+x_*math.sin(w)+y_*math.cos(w)) for x_, y_ in ((x-cx, y-cy) for x, y in v)]
            v = [(x, y+(AY-(0, 4, 0, 0, 1, 3)[i]-max(q[1] for q in v))*by) for x, y in v]
        if d:                                                                # tombée, elle garde son bord sombre
            for ex, ey in ((-1, 0), (1, 0), (0, -1)):
                I.poly([(x+ex, y+ey) for x, y in v], 'joint')
        m = I.poly(v, 'mi' if i in (3, 4) else 'ombre', None if d else coque); x0, x1 = min(p[0] for p in v), max(p[0] for p in v)
        for y, x in zip(*np.nonzero(m & ~np.roll(m, 1, 0))):
            if i < 2 or x <= x0+.72*(x1-x0):
                I.a[y, x, :3] = rvb(C['arete' if i < 3 else 'clair'])
        if i == 3 and not d:
            I.poly([v[0], v[7], v[6], v[5], (v[5][0]-1, v[5][1]-1.6), (v[0][0]+2, v[0][1]-.3)], 'ombre', m)
    # La trappe du ventre : ouverte, on voit la bobine encore chaude. C'est là qu'il faut frapper.
    x, y = P(299, 226); x, y = round(x), round(y)
    if c < .4:
        for j, l in ((-2, 3), (-1, 4), (0, 4), (1, 3)):
            for i in range(-l, l):
                k = i*r['t']; I.px(x+k, y+j, 'clair' if j == -2 or i in (-l, l-1) else 'noir')
        if r['o'] > .5:
            for i in range(-3, 3):
                I.px(x+i*r['t'], y-1, 'feu'); I.px(x+i*r['t'], y, 'vif' if -2 <= i < 2 and r['o'] > 1.5 else 'feu')
        u, v = map(round, P(332, 208)); I.px(u, v, 'clair'); I.px(u, v+1, 'ombre')
    att['trappe'] = [x, y]; att['arriere'] = list(P(239, 200)); att['rouge'] = [x-1, y+1]; att['brins'] = [x+1, y+1]
    # Le bouclier.
    vide = I.a[..., 3] == 0
    face, flanc = mel(*FACE, g), mel(*FLANC, g); b = I.poly([Q(*p) for p in bord], 'joint'); f = I.poly([Q(*p) for p in face], 'mi', b); fl = I.poly([Q(*p) for p in flanc], 'flanc', b)
    t = max(.2, r['t']); jo = np.zeros((H, L), bool)
    for y, x in zip(*np.nonzero(b)):                                          # tons lus dans le repère du bouclier : la bande tourne avec lui
        X, Y = ((x+.5-AX)/t-dx-round(r['sx']))/E+310-PIVOT[0], (y+.5-AY-haut)/E+261-PIVOT[1]
        u, v = PIVOT[0]+X*cs-Y*sn, PIVOT[1]+X*sn+Y*cs
        k = v-176-10*g+.12*(u-310)
        if f[y, x] or fl[y, x]:
            if 0 <= k < 16:
                I.a[y, x, :3] = rvb(C['rouge' if f[y, x] else 'rouge2'])
            elif f[y, x] and v > 200+10*g:
                I.a[y, x, :3] = rvb(C['ombre'])
        jo[y, x] = v < 172 or th > .5
    for y, x in zip(*np.nonzero(b & ~np.roll(b, 1, 0) & np.roll(vide, 1, 0) & jo)):
        I.a[y, x, :3] = rvb(C['arete'])
    I.ligne([Q(*p) for p in mel(*NERVURE, g)], 'joint', b)
    for p in mel(*RIVETS, g):
        I.px(*Q(*p), 'clair', b)
    for p in mel(*ECAILLES, g):
        I.px(*Q(*p), 'ecaille', b)
    x, y = Q(*mel([LAMPE[0]], [LAMPE[1]], g)[0]); x, y = round(x), round(y); vive = r['l'] > .5
    for i in (0, 1):
        for j in (0, 1):
            I.px(x+i, y+j, ('vif' if i == j == 0 else 'feu') if vive else ('verre' if i == j == 0 else 'eteint'), b)
    att['lampe'] = [x+1, y+1, int(vive)]
    if r['t'] == 1:                                                           # un reste de neige sur l'arête
        a, z = Q(326, 128) if g < .5 else Q(318, 155), Q(352, 128) if g < .5 else Q(352, 155)
        for k in range(round(a[0]), round(z[0])):
            col = np.nonzero(b[:, k])[0]
            if len(col) and vide[col[0]-1, k]:
                I.px(k, col[0]-1, 'neige')
    m = I.a[..., 3] > 0; ys, xs = np.nonzero(m)
    corps = [int(xs.min()), int(ys.min()), int(xs.max())+1, int(ys.max())+1]; ys, xs = np.nonzero(b)
    att['corps'] = corps; att['bouclier'] = [int(xs.min()), int(ys.min()), int(xs.max())+1, int(ys.max())+1]
    for k in att:                                                             # tout est donné depuis le point du sol
        att[k] = [round(float(v)-(AX if i % 2 == 0 else AY), 1) if i < 2 or k in ('corps', 'bouclier') else v for i, v in enumerate(att[k])]
    return I.a, att


# ---- Les gestes. Une suite de poses clefs : (durée du passage en ms, réglages, allure). Les durées sont celles de bastion.js (V68).
# Allures : 'd' part vite et se pose, 'a' part doucement et tombe, 's' douce aux deux bouts. Un rôle marque les images d'un même temps.
def G(*clefs, depart=None):
    return depart or {}, clefs


GARDE = dict(g=1, dy=4, th=0)
OUVERT = dict(o=2)
GESTES = {
    'repos': G((420, dict(dy=1), 's', ''), (120, dict(dy=1), 's', ''), (420, {}, 's', ''), (120, {}, 's', '')),
    'gardeIn': G((420, GARDE, 's', ''), (60, {**GARDE, 'dy': 5}, 'd', '')),
    'gardeTiens': G((520, GARDE, 's', ''), (520, {**GARDE, 'dy': 5}, 's', ''), depart={**GARDE, 'dy': 5}),
    'gardeOut': G((300, dict(dy=-1, th=4, lf=1), 's', ''), (80, {}, 's', ''), depart={**GARDE, 'dy': 5}),
    'blocage': G((40, {**GARDE, 'dx': -1, 'th': 8, 'sx': -2, 'dy': 5}, 'd', ''), (80, {**GARDE, 'dx': -3, 'th': 12, 'sx': -2, 'dy': 6, 'e': 1}, 'd', ''),
                 (110, {**GARDE, 'dx': -1, 'th': 4, 'dy': 5}, 's', ''), (160, {**GARDE, 'dy': 5}, 's', ''), depart={**GARDE, 'dy': 5}),
    'pilon': G((60, dict(dy=1), 's', ''), (190, dict(th=16, lf=6, dy=0, dx=-1, e=1), 's', 'tell'), (170, dict(th=32, lf=13, dy=-1, dx=-2, e=1), 'd', 'tell'), (140, dict(th=36, lf=14, dy=-1, dx=-3, e=1), 's', 'tell'),
               (45, dict(th=12, lf=0, dy=4, dx=3, e=2, o=1), 'a', 'hit'), (60, dict(th=8, dy=6, dx=3, e=3, o=2), 'd', 'open'), (120, dict(th=16, dy=4, dx=2, e=2, o=2), 's', 'open'),
               (260, dict(th=32, dy=3, dx=1, e=1, o=2), 's', 'open'), (230, dict(th=48, dy=3, dx=0, o=2), 's', 'open'), (220, dict(th=48, dy=4, o=2), 's', 'open'), (150, dict(th=16, dy=1, lf=1), 's', ''), (130, {}, 's', '')),
    'poussee': G((60, dict(dy=1), 's', ''), (260, dict(dx=-4, dy=3, th=8, sx=-2, e=1), 'd', 'tell'), (140, dict(dx=-5, dy=4, th=8, sx=-3, e=1), 's', 'tell'),
                 (60, dict(dx=4, dy=2, th=16, lf=4, sx=5, e=2), 'a', 'hit'), (110, dict(dx=5, dy=2, th=20, lf=4, sx=5, e=2), 'd', 'hit'), (190, dict(dx=1, dy=1, th=8, lf=2, sx=1, e=1, o=1), 's', 'open'), (130, {}, 's', '')),
    # Demande de Raph : sorti de sa garde, un coup de bouclier vers le haut. Il s'écrase, puis le bas du bouclier remonte devant lui.
    'revers': G((130, {**GARDE, 'dx': -2, 'dy': 6, 'th': -8, 'e': 1}, 'd', 'tell'), (210, {**GARDE, 'dx': -5, 'dy': 7, 'th': -16, 'sx': -2, 'e': 2}, 's', 'tell'), (130, {**GARDE, 'dx': -6, 'dy': 7, 'th': -16, 'sx': -3, 'e': 2}, 's', 'tell'),
                (70, dict(g=.4, dx=4, dy=-1, th=36, lf=12, sx=4, e=2), 'a', 'hit'), (130, dict(dx=4, dy=-3, th=52, lf=18, sx=3, e=1), 'd', 'hit'), (230, dict(dx=1, dy=1, th=28, lf=8, sx=1, e=1, o=1), 's', 'open'), (150, {}, 's', ''),
                depart={**GARDE, 'dy': 5}),
    'charge': G((70, dict(dy=1), 's', ''), (310, dict(dy=5, th=28, dx=-3, e=1), 's', 'tell'), (260, dict(dy=5, th=28, lf=2, dx=-5, e=2), 's', 'tell'), (120, dict(dy=4, th=28, lf=3, dx=-6, e=2), 's', 'tell')),
    'ruee': G((264, {}, 'pas', 'dash'), depart=dict(dy=4, th=28, lf=3, dx=2, p=0, a=8)),
    'frein': G((60, dict(dy=6, th=12, dx=4, e=4), 'd', 'brake'), (220, dict(dy=5, th=16, dx=2, e=3), 's', 'brake'), (320, dict(dy=3, th=32, dx=0, e=1, o=2), 's', 'open'), (160, dict(dy=2, th=16, o=2), 's', 'open'), (140, {}, 's', ''),
               depart=dict(dy=4, th=28, lf=3, dx=2, e=2)),
    'balayage': G((80, dict(dy=2, g=.5), 's', ''), (250, dict(th=28, lf=11, dx=-3, e=1), 's', 'tell'), (140, dict(th=32, lf=12, dy=-1, dx=-4, e=1), 's', 'tell'),
                  (55, dict(th=48, lf=2, dy=4, dx=2, sx=2, e=2), 'a', 'hit'), (120, dict(th=64, dy=6, dx=3, sx=3, e=3), 'd', 'hit'), (210, dict(th=28, lf=3, dy=3, dx=1, o=1, e=1), 's', 'open'), (150, {}, 's', '')),
    'degats': G((70, dict(dx=-3, dy=1, th=-4, e=1), 'd', ''), (70, dict(dx=-4, dy=3, th=-8, sx=-1, e=1), 'd', ''), (120, dict(dx=-1, dy=1, th=4, lf=1), 's', ''), (100, {}, 's', '')),
    'bris': G((90, dict(g=.4, th=8, lf=6, dx=-4, dy=1, e=1), 'd', ''), (180, dict(th=32, dy=4, dx=-2, e=2, o=1), 'a', ''), (120, dict(th=60, dy=6, e=3, o=2), 'a', 'down'), (520, dict(th=64, dy=5, e=3, o=2), 's', 'down'), (520, dict(th=64, dy=6, e=3, o=2), 's', 'down'), (240, dict(th=60, dy=5, e=3, o=2), 's', 'down'),
              (190, dict(th=16, lf=2, dy=1, e=1), 's', ''), (150, {}, 's', ''), depart={**GARDE, 'dy': 5}),
    'mort': G((90, dict(dx=-3, dy=2, th=-4, e=1), 'd', ''), (80, dict(dx=-3, dy=3, th=0, e=2, l=0), 's', ''), (70, dict(dx=-2, dy=3, th=8, e=2, l=1), 's', ''), (140, dict(dx=-1, dy=5, th=24, e=3, l=0), 's', ''),
              (170, dict(dy=6, th=48, e=4, l=0), 'a', ''), (170, dict(dy=6, th=64, e=4, l=0, c=.12), 'a', ''), (520, dict(dy=6, th=72, e=5, sx=2, l=0, c=1), 'a', ''), (60, dict(dy=6, th=72, e=5, sx=2, l=0, c=1), 's', 'remains')),
}
PAS = 1000/30
ALLURE = dict(d=lambda k: 1-(1-k)**2.2, a=lambda k: k**2, s=lambda k: k*k*(3-2*k), pas=lambda k: k)


def images():
    """Rend (liste d'images uniques, gestes) ; un geste est une suite de [image, durée, rôle]."""
    vues, table, gestes = [], {}, {}
    def poser(q):
        a, att = peindre(**q); k = a.tobytes()+json.dumps(att).encode()
        if k not in table:
            table[k] = len(vues); vues.append((a, att))
        return table[k]
    for nom, (depart, clefs) in GESTES.items():
        s = []; q0 = {**REPOS, **depart}
        for ms, q, al, role in clefs:
            q1 = {**REPOS, **q}; n = max(1, round(ms/PAS))
            for i in range(n):
                k = ALLURE[al]((i+1)/n); r = {}
                for c in REPOS:
                    r[c] = q1[c] if c in ('l', 'o') or q0[c] is None or q1[c] is None else q0[c]+(q1[c]-q0[c])*k
                if al == 'pas':
                    r = {**q0, 'p': i/n}
                im = poser(r)
                if s and s[-1][0] == im and s[-1][2] == role:
                    s[-1][1] += ms/n
                else:
                    s.append([im, ms/n, role])
            q0 = q1
        gestes[nom] = [[a, round(b), c] for a, b, c in s]
    # Le pas : la phase vient de la distance parcourue, les pieds ne glissent donc pas.
    gestes['marche'] = [[poser(dict(p=i/16, dy=-(1 if i % 8 in (2, 3, 4, 5) else 0), th=4, lf=2, a=5)), 40, ''] for i in range(16)]
    gestes['tour'] = [[poser(dict(t=t, dy=1, th=8, lf=2)), 32, ''] for t in (.86, .62, .34)]
    return vues, gestes


def main():
    vues, gestes = images(); n = 12
    pl = np.zeros((-(-len(vues)//n)*H, n*L, 4), np.uint8)
    for i, (a, _) in enumerate(vues):
        pl[i//n*H:(i//n+1)*H, i % n*L:(i % n+1)*L] = a
    Image.fromarray(pl).save(SORTIE/'bastion.webp', lossless=True, quality=90, method=6)
    (SORTIE/'bastion.json').write_text(json.dumps(dict(l=L, h=H, ancre=[AX, AY], n=n, gestes=gestes, images=[q for _, q in vues]), separators=(',', ':')))
    print(len(vues), 'images,', (SORTIE/'bastion.webp').stat().st_size//1024, 'Ko,', (SORTIE/'bastion.json').stat().st_size//1024, 'Ko')
    if 'planche' in sys.argv:
        z = 2; rangs = [(k, [s[0] for s in v]) for k, v in gestes.items()]; m = 14
        o = Image.new('RGB', (m*L*z, len(rangs)*H*z), '#d3dcda'); d = ImageDraw.Draw(o)
        for j, (nom, f) in enumerate(rangs):
            choix = [f[round(i*(len(f)-1)/(m-1))] for i in range(m)] if len(f) > m else f
            for i, k in enumerate(choix):
                im = Image.fromarray(vues[k][0]).resize((L*z, H*z), 0); o.paste(im, (i*L*z, j*H*z), im)
            d.text((4, j*H*z+2), nom, fill='#a03030')
        o.save('/tmp/bastion-poses.png')


if __name__ == '__main__':
    main()
