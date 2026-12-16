"""Pirouette au sabre (V54), d'après la première ligne de la planche du joueur.

Quatre temps de la référence, rendus face à droite :
  1. armé en l'air, genou avant remonté, sabre tenu au-dessus de la tête, lame vers l'arrière ;
  2. plongée : le buste bascule vers l'avant, la lame descend en diagonale devant ;
  3. tour horizontal : le corps tourne sur lui-même, la lame balaie à hauteur de taille ;
  4. garde : redressé, genou levé, lame ramenée à la poitrine, pointe vers l'avant.

Coordonnées de la cellule (160 × 112, sol à y = 94, ancrage 66, 94).
Le corps est dessiné par salto.draw avec les jambes de la réception (feline.landing_leg),
comme le salto arrière et la réception validés. Le sabre et les arcs blancs reprennent
les aplats de l'attaque d'origine : lame blanche de deux pixels, garde sombre, croissants
pleins sans contour, épais du côté de la lame et effilés à la traîne.
"""
from math import cos, sin, radians, hypot, atan2, degrees
from hover import Image, ImageDraw, np, pal
from salto import draw
from feline import landing_leg, joint

BLADE = 25          # longueur de la lame (l'arme d'origine en fait une vingtaine)

def pose(**k): return k

# x, y : bassin ; a : inclinaison du buste (degrés, positif vers l'avant) ;
# head : orientation absolue de la tête ; near/far : chevilles (jambe proche, jambe éloignée)
# et sens du genou (+1 vers l'avant) ; toes : angles absolus des bottes ;
# wrist : poignet du bras armé, elbow : sens du coude ; sword : angle de la lame
# (degrés, 0 = vers l'avant, 90 = vers le haut) ; free : poignet du bras libre et sens du coude ;
# cloth : cape (relative au buste) ; hair : racine, milieu, pointe (angles absolus) ;
# behind : la lame passe derrière le corps ; mirror : dessin retourné (passage de dos).
POSES = [
    # 1 · Armé pendant la montée. Le buste s'incline déjà, les deux genoux se replient
    # sous le corps, le sabre est armé au-dessus de l'épaule, lame vers l'arrière.
    pose(x=64, y=54, a=14, head=10,
         near=(71, 67, 1), far=(55, 73, 1), toes=(80, 100),
         wrist=(60, 30), elbow=-1, sword=160, behind=True,
         free=((77, 57), 1), cloth=-40, hair=(-30, -60, -80)),
    # 2 · Bascule au sommet. Le buste plonge à 48°, le bras armé passe au-dessus
    # de la tête, lame vers le haut ; les jambes se déplient vers l'arrière.
    pose(x=66, y=50, a=48, head=56,
         near=(55, 66, 1), far=(46, 58, 1), toes=(140, 150),
         wrist=(83, 25), elbow=-1, sword=80,
         free=((51, 51), 1), cloth=0, hair=(4, -10, -26)),
    # 3 · Plongée tête la première. Le buste dépasse l'horizontale vers le sol, les jambes
    # filent en arrière et vers le haut, la lame tranche vers le sol devant elle.
    pose(x=62, y=46, a=96, head=108,
         near=(40, 34, 1), far=(37, 45, 1), toes=(200, 210),
         wrist=(88, 60), elbow=1, sword=-72,
         free=((58, 55), 1), cloth=-40, hair=(22, 14, 6)),
    # 4 · Vrille, passage de dos. Toujours couchée dans l'axe de la plongée,
    # la lame passe sous le corps, le visage est caché par la chevelure.
    pose(x=63, y=48, a=82, head=96, back=True,
         near=(41, 39, 1), far=(40, 51, 1), toes=(190, 200),
         wrist=(70, 66), elbow=1, sword=-150,
         free=((86, 40), -1), cloth=-30, hair=(18, 8, -2)),
    # 5 · Retour de face, la lame remonte devant et ferme la vrille.
    pose(x=64, y=50, a=62, head=70,
         near=(47, 62, 1), far=(42, 52, 1), toes=(170, 185),
         wrist=(89, 45), elbow=1, sword=12,
         free=((50, 46), 1), cloth=-25, hair=(12, 0, -14)),
    # 6 · Garde, toujours penchée vers l'avant : genou proche levé, jambe éloignée
    # tendue en arrière, sabre contre la poitrine pointe en avant, bras libre en arrière.
    pose(x=64, y=52, a=28, head=30,
         near=(71, 66, 1), far=(47, 74, 1), toes=(85, 140),
         wrist=(80, 44), elbow=-1, sword=4,
         free=((50, 36), 1), cloth=-30, hair=(-5, -25, -45)),
]
MS = [80, 40, 64, 42, 48, 90]

def local_of(p):
    C, S = cos(radians(p['a'])), sin(radians(p['a']))
    def local(X, Y):
        return (X - p['x']) * C + (Y - p['y']) * S, (Y - p['y']) * C - (X - p['x']) * S
    def world(u, v):
        return p['x'] + u * C - v * S, p['y'] + u * S + v * C
    return local, world

def body(p):
    """Le personnage seul (indices de palette), face à droite."""
    local, world = local_of(p)
    a = p['a']
    def leg(ankle, sign):
        X, Y = ankle
        knee = joint(p['x'], p['y'], X, Y, 15, sign)
        # jambe trop courte pour la cible : on garde la direction, longueur 30
        d = hypot(X - p['x'], Y - p['y'])
        if d > 29.5:
            X, Y = p['x'] + (X - p['x']) * 29.5 / d, p['y'] + (Y - p['y']) * 29.5 / d
            knee = joint(p['x'], p['y'], X, Y, 15, sign)
        return (*local(*knee), *local(X, Y))
    near = leg(p['near'][:2], p['near'][2])
    far = leg(p['far'][:2], p['far'][2])
    sx, sy = world(-3, -13)
    wx, wy = p['wrist']
    d = hypot(wx - sx, wy - sy)
    if d > 19.5:
        wx, wy = sx + (wx - sx) * 19.5 / d, sy + (wy - sy) * 19.5 / d
    elbow = joint(sx, sy, wx, wy, 10, p['elbow'])
    # La main ferme le poing sur la poignée, dans l'axe de la lame.
    s = radians(p['sword'])
    grip = (wx + 3 * cos(s), wy - 3 * sin(s))
    fw, fsign = p['free']
    fsx, fsy = world(2, -13)
    d = hypot(fw[0] - fsx, fw[1] - fsy)
    if d > 19.5:
        fw = (fsx + (fw[0] - fsx) * 19.5 / d, fsy + (fw[1] - fsy) * 19.5 / d)
    fe = joint(fsx, fsy, fw[0], fw[1], 10, fsign)
    fh = (fw[0] + 3 * (fw[0] - fe[0]) / 10, fw[1] + 3 * (fw[1] - fe[1]) / 10)
    key = (a, p['x'] - 66, p['y'] - 57, near, far, (*local(*elbow), *local(wx, wy)),
           p['head'] - a, p['hair'][0] - a, p['cloth'])
    if p.get('back'):
        # De dos : le bras armé passe derrière le corps, le bras libre devant.
        key = key[:5] + ((*local(*fe), *local(*fw)),) + key[6:]
        far_arm = (local(*elbow), local(wx, wy), local(*grip))
    else:
        far_arm = (local(*fe), local(*fw), local(*fh))
    cell = draw(key, (p['hair'][1], p['hair'][2], 25), second_arm=far_arm,
                point=(p['toes'][0] - a, p['toes'][1] - a),
                palm=None if p.get('back') else local(*grip), leg_art=landing_leg, drape=(.82, 1.14))
    if p.get('back'):
        # La chevelure couvre le visage : on ne voit que l'arrière de la tête.
        nod = p['head'] - a
        hx, hy = world(1 + nod * .09, -21 + nod * .09)
        ys, xs = np.mgrid[0:112, 0:160]
        near_head = (xs - hx) ** 2 + (ys - hy) ** 2 < 7.5 ** 2
        skin = near_head & np.isin(cell, (8, 9))
        cell[skin] = 7
        cell[skin & ((xs + ys) % 3 == 0)] = 6
    return cell, (wx, wy), (sx, sy)

def blade(cell, hand, angle, behind=False, length=BLADE):
    """Lame blanche de deux pixels, effilée, garde sombre contre le poing."""
    s = radians(angle)
    ux, uy = cos(s), -sin(s)
    nx, ny = -uy, ux
    hx, hy = hand[0] + 2.5 * ux, hand[1] + 2.5 * uy
    pts = []
    for t in np.arange(-1.5, length + .01, .25):
        w = 1.15 if t < length - 6 else 1.15 * max(.2, (length - t) / 6)
        for o in np.arange(-w, w + .01, .25):
            pts.append((t, hx + t * ux + o * nx, hy + t * uy + o * ny))
    for t, x, y in pts:
        X, Y = int(round(x)), int(round(y))
        if not (0 <= X < 160 and 0 <= Y < 112): continue
        if behind and cell[Y, X] != 0: continue
        cell[Y, X] = 1 if t < 2.5 else 11

def crescent(center, r, a0, a1, width, profile='head', sx=1.0, sy=1.0, tilt=0.0, n=90):
    """Croissant plein le long d'un arc de cercle (ou d'ellipse) : angles en degrés,
    sens mathématique (y vers le haut). width : épaisseur maximale, vers l'intérieur.
    profile 'head' : épais côté a1 (la lame), effilé côté a0 ; 'mid' : épais au milieu."""
    cx, cy = center
    ct, st = cos(radians(tilt)), sin(radians(tilt))
    def P(ang, rad):
        x, y = rad * cos(radians(ang)) * sx, -rad * sin(radians(ang)) * sy
        return cx + x * ct - y * st, cy + x * st + y * ct
    outer, inner = [], []
    for i in range(n + 1):
        u = i / n
        ang = a0 + (a1 - a0) * u
        if profile == 'head':
            w = width * (u ** 1.35)
        else:
            w = width * sin(np.pi * u) ** .8
        outer.append(P(ang, r))
        inner.append(P(ang, r - w))
    return outer + inner[::-1]

def stamp(cell, polygon, behind=False, colour=11, mask=None):
    im = Image.new('L', (160, 112)); ImageDraw.Draw(im).polygon([(round(x), round(y)) for x, y in polygon], 1)
    m = np.array(im) > 0
    if mask is not None: m &= mask
    if behind: m &= cell == 0
    cell[m] = colour

def mirror(cell):
    """Retourne le dessin autour de l'ancrage x = 66."""
    out = np.zeros_like(cell)
    out[:, 0:133] = cell[:, 132::-1]
    return out

def frame(i):
    p = POSES[i]
    cell, hand, shoulder = body(p)
    s = p['sword']
    tip = (hand[0] + (BLADE + 2.5) * cos(radians(s)), hand[1] - (BLADE + 2.5) * sin(radians(s)))
    R = hypot(tip[0] - shoulder[0], tip[1] - shoulder[1])
    end = degrees(atan2(shoulder[1] - tip[1], tip[0] - shoulder[0]))
    def smear(sweep, width, behind=False):
        # Croissant tracé autour de l'épaule, jusqu'à la pointe réelle de la lame.
        stamp(cell, crescent(shoulder, R + 1, end + sweep, end, width), behind=behind)
    waist = (p['x'] + 6 * sin(radians(p['a'])), p['y'] - 6 * cos(radians(p['a'])))
    ring = dict(sx=.34, tilt=p['a'] - 90)
    if i == 0:
        blade(cell, hand, s, behind=True)
    elif i == 1:
        smear(95, 13, behind=True)
        blade(cell, hand, s)
    elif i == 2:
        smear(150, 16)
        blade(cell, hand, s)
    elif i == 3:
        # Vrille : anneau autour de la taille, perpendiculaire à l'axe du corps.
        blade(cell, hand, s, behind=True)
        stamp(cell, crescent(waist, 30, 100, 260, 9, 'mid', **ring), behind=True)
        stamp(cell, crescent(waist, 30, 260, 300, 8, 'head', **ring))
    elif i == 4:
        stamp(cell, crescent(waist, 30, 270, 420, 11, 'head', **ring))
        blade(cell, hand, s)
    elif i == 5:
        # Traîne : fin croissant derrière la lame, qui s'efface.
        smear(-70, 5, behind=True)
        blade(cell, hand, s)
    cell[96:] = 0
    return cell

def frames():
    return [frame(i) for i in range(len(POSES))]

def append(sheet):
    out = Image.new('RGBA', (1280, sheet.height + 112))
    out.paste(sheet)
    for i, cell in enumerate(frames()):
        out.paste(Image.fromarray(pal[cell]), (160 * i, sheet.height))
    return out
