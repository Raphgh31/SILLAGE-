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
    # 1 · Armé. Le genou proche remonte contre la poitrine, l'autre jambe file vers le bas,
    # pointe tendue. Le sabre est levé au-dessus de la tête, lame pointée vers l'arrière.
    pose(x=64, y=52, a=-10, head=-8,
         near=(72, 63, 1), far=(58, 82, 1), toes=(70, 85),
         wrist=(57, 25), elbow=-1, sword=172, behind=True,
         free=((77, 40), -1), cloth=-58, hair=(-45, -72, -88)),
    # 2 · Bascule. Le buste part vers l'avant, le bras armé passe au-dessus de la tête,
    # la lame vers le haut. Les jambes commencent à se replier vers l'arrière.
    pose(x=66, y=50, a=30, head=36,
         near=(66, 70, 1), far=(50, 70, 1), toes=(95, 110),
         wrist=(84, 24), elbow=-1, sword=74,
         free=((52, 54), 1), cloth=-25, hair=(-5, -25, -45)),
    # 3 · Plongée. Buste penché à 58°, regard vers le bas, genoux repliés sous le corps.
    # La lame tranche en diagonale devant et vers le bas ; le bras libre rejeté en arrière.
    pose(x=67, y=49, a=58, head=72,
         near=(56, 70, 1), far=(49, 62, 1), toes=(125, 135),
         wrist=(94, 56), elbow=1, sword=-50,
         free=((50, 30), 1), cloth=12, hair=(12, 18, 30)),
    # 4 · Tour, passage de dos (dessin retourné : le personnage regarde en arrière).
    # Les bras s'ouvrent à l'horizontale, la lame balaie à hauteur de taille.
    pose(x=66, y=53, a=8, head=12, mirror=True,
         near=(78, 74, 1), far=(54, 80, 1), toes=(60, 110),
         wrist=(46, 55), elbow=1, sword=184,
         free=((86, 38), -1), cloth=-35, hair=(-15, -35, -50)),
    # 5 · Retour face à droite : la lame revient devant, à plat, et ferme le tour.
    pose(x=66, y=53, a=12, head=14,
         near=(76, 73, 1), far=(52, 79, 1), toes=(70, 110),
         wrist=(88, 56), elbow=1, sword=-2,
         free=((47, 40), 1), cloth=-30, hair=(0, -18, -35)),
    # 6 · Garde. Redressée, genou proche levé haut, jambe éloignée tendue vers le bas.
    # Le sabre est ramené contre la poitrine, pointe vers l'avant ; le bras libre en arrière.
    pose(x=64, y=52, a=-4, head=-2,
         near=(74, 62, 1), far=(60, 82, 1), toes=(65, 88),
         wrist=(74, 41), elbow=-1, sword=8,
         free=((51, 30), 1), cloth=-55, hair=(-45, -70, -88)),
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
    cell = draw(key, (p['hair'][1], p['hair'][2], 25),
                second_arm=(local(*fe), local(*fw), local(*fh)),
                point=(p['toes'][0] - a, p['toes'][1] - a),
                palm=local(*grip), leg_art=landing_leg, drape=(.82, 1.14))
    return cell, (wx, wy)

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
    cell, hand = body(p)
    s = p['sword']
    if i == 0:
        blade(cell, hand, s, behind=True)
    elif i == 1:
        # Le croissant part de la lame armée derrière la tête et passe au-dessus.
        c = (hand[0] - 4, hand[1] + 10)
        stamp(cell, crescent(c, 30, 175, 78, 13), behind=True)
        blade(cell, hand, s)
    elif i == 2:
        # La diagonale : grand croissant de l'arrière-haut jusqu'à la pointe, devant en bas.
        c = (hand[0] - 12, hand[1] - 8)
        stamp(cell, crescent(c, 36, 100, -48, 16))
        blade(cell, hand, s)
    elif i == 3:
        # Anneau horizontal : la moitié arrière passe derrière le corps, la traîne devant.
        blade(cell, hand, s)
        cell = mirror(cell)
        c = (66, 58)
        stamp(cell, crescent(c, 46, 195, 345, 11, 'mid', sy=.28, tilt=-5), behind=True)
        stamp(cell, crescent(c, 46, -40, 8, 9, 'head', sy=.28, tilt=-5), behind=True)
    elif i == 4:
        c = (64, 58)
        stamp(cell, crescent(c, 47, 150, -4, 12, 'head', sy=.3, tilt=-4))
        blade(cell, hand, s)
    elif i == 5:
        # Traîne du tour : fin croissant qui remonte de l'arrière jusqu'à la lame.
        c = (hand[0] - 22, hand[1] + 2)
        stamp(cell, crescent(c, 40, 200, 12, 6, 'head', sy=.32, tilt=-4), behind=True)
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
