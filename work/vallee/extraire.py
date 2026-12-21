"""Découpe, dans les images remises sur grille, les éléments recopiés au pixel près.

Méthode : on relève les couleurs du fond autour de l'élément (bandes témoins), puis on garde la
composante connexe des pixels qui n'en font pas partie et qui contient les germes. Des polygones
peuvent ajouter ou retrancher une zone quand une couleur est partagée (neige de la main et neige des
sommets). Sorties : work/vallee/elements/<nom>.png (RGBA, un pixel par pixel dessiné) et
<nom>-controle.png (l'élément sur fond vert, ×4) pour vérifier la découpe.

    python vallee/extraire.py          (depuis work/, après vallee/grille.py)
"""
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ICI = Path(__file__).resolve().parent
GRILLE = ICI.parents[1] / 'references' / 'vallee' / 'grille'
OUT = ICI / 'elements'


def charger(nom):
    return np.array(Image.open(GRILLE / f'{nom}.png').convert('RGB')).astype(int)


def poly(shape, pts):
    im = Image.new('1', (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon(pts, fill=1)
    return np.array(im, bool)


def decouper(img, boite, temoins, germes, seuil=10, ajout=(), retrait=(), garde=None, proteger=()):
    """boite : (x0, y0, x1, y1) ; temoins : rectangles de fond ; germes : points dans l'élément."""
    h, w, _ = img.shape
    fond = set()
    for (a, b, c, d) in temoins:
        for col in img[b:d, a:c].reshape(-1, 3):
            fond.add(tuple(col))
    # Les couleurs des germes (et celles qu'on protège) appartiennent à l'élément, même si le fond les emprunte.
    garder = {tuple(img[y, x]) for x, y in germes} | {tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in proteger}
    fond = np.array(sorted(fond - garder))
    d = np.sqrt(((img[:, :, None, :] - fond[None, None]) ** 2).sum(3)).min(2)
    libre = d > seuil
    x0, y0, x1, y1 = boite
    cadre = np.zeros((h, w), bool)
    cadre[y0:y1, x0:x1] = True
    libre &= cadre
    for p in ajout:
        libre |= poly((h, w), p) & cadre
    for p in retrait:
        libre &= ~poly((h, w), p)
    m = np.zeros((h, w), bool)
    q = deque(g for g in germes if libre[g[1], g[0]])
    for x, y in q:
        m[y, x] = True
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = x + dx, y + dy
            if 0 <= u < w and 0 <= v < h and libre[v, u] and not m[v, u]:
                m[v, u] = True
                q.append((u, v))
    if garde is not None:
        m &= poly((h, w), garde)
    # Combler les trous d'un pixel à l'intérieur de l'élément.
    plein = m.copy()
    for _ in range(2):
        n = (np.roll(plein, 1, 0).astype(int) + np.roll(plein, -1, 0) + np.roll(plein, 1, 1) + np.roll(plein, -1, 1))
        plein |= (n >= 3) & cadre
    m = plein
    ys, xs = np.nonzero(m)
    a, b, c, e = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    rgba = np.zeros((e - b, c - a, 4), np.uint8)
    rgba[..., :3] = img[b:e, a:c]
    rgba[..., 3] = m[b:e, a:c] * 255
    return rgba, (int(a), int(b))


def decouper_rangs(img, garde, cotes, germes, seuil=9, neige_prof=14, exclure=(), ajout=()):
    """Découpe par modèle de fond en rangées.

    garde : polygone large autour de l'élément ; cotes : liste de (x0, x1) des colonnes de fond témoin ;
    pour chaque rangée, le fond attendu = couleurs des colonnes témoins sur y-2..y+2. Un pixel de la garde
    est à l'élément si sa couleur n'est pas du fond de sa rangée. La neige (tons clairs) qui repose sur
    l'élément (de la peau sous elle à moins de neige_prof px) est rattachée. Enfin la composante
    connexe des germes, trous bouchés.
    """
    h, w, _ = img.shape
    g = poly((h, w), garde)
    for p in exclure:
        g &= ~poly((h, w), p)
    elem = np.zeros((h, w), bool)
    for y in range(h):
        if not g[y].any():
            continue
        fond = []
        for (a, b) in cotes:
            fond.append(img[max(0, y - 2):y + 3, a:b].reshape(-1, 3))
        fond = np.unique(np.concatenate(fond), axis=0)
        xs = np.nonzero(g[y])[0]
        d = np.sqrt(((img[y, xs][:, None, :] - fond[None]) ** 2).sum(2)).min(1)
        elem[y, xs] = d > seuil
    lum = img.mean(2)
    clair = lum > 196
    # Neige posée : un pixel clair de la garde avec de la peau (non claire) dessous, à moins de neige_prof px.
    peau = elem & ~clair
    dessous = np.zeros((h, w), bool)
    acc = np.zeros((h, w), bool)
    for k in range(1, neige_prof + 1):
        acc |= np.roll(peau, -k, 0)
    elem |= g & clair & acc
    for p in ajout:
        elem |= poly((h, w), p)
    # Composante des germes.
    m = np.zeros((h, w), bool)
    q = deque(gm for gm in germes if elem[gm[1], gm[0]])
    for x, y in q:
        m[y, x] = True
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = x + dx, y + dy
            if 0 <= u < w and 0 <= v < h and elem[v, u] and not m[v, u]:
                m[v, u] = True
                q.append((u, v))
    # Trous : tout pixel de la garde entouré par l'élément (horizontalement et verticalement).
    for _ in range(3):
        gauche = np.maximum.accumulate(m, 1)
        droite = np.maximum.accumulate(m[:, ::-1], 1)[:, ::-1]
        haut = np.maximum.accumulate(m, 0)
        bas = np.maximum.accumulate(m[::-1], 0)[::-1]
        trou = g & ~m & gauche & droite & haut & bas
        voisins = (np.roll(m, 1, 0).astype(int) + np.roll(m, -1, 0) + np.roll(m, 1, 1) + np.roll(m, -1, 1))
        m |= trou & (voisins >= 2)
    ys, xs = np.nonzero(m)
    a, b, c, e = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    rgba = np.zeros((e - b, c - a, 4), np.uint8)
    rgba[..., :3] = img[b:e, a:c]
    rgba[..., 3] = m[b:e, a:c] * 255
    return rgba, (int(a), int(b))


def decouper_noyau(img, garde, fond_rects, germes, rim=2, ajout=(), exclure=(), jaune=None):
    """Noyau sûr (couleurs absentes du fond relevé) + tons partagés à moins de rim px du noyau.

    Les tons lavande de l'ombre de la neige sont aussi ceux des montagnes : on ne les garde que collés à la
    main, comme l'œil lit le contour.
    """
    h, w, _ = img.shape
    g = poly((h, w), garde)
    for p in exclure:
        g &= ~poly((h, w), p)
    fond = np.unique(np.concatenate([img[b:d, a:c].reshape(-1, 3) for (a, b, c, d) in fond_rects]), axis=0)
    # Le blanc pur de la neige posée sur la main n'est jamais du fond, même si une traînée de brume l'emprunte.
    fond = fond[fond.min(1) < 246] if len(fond) else fond
    d = np.sqrt(((img[:, :, None, :] - fond[None, None]) ** 2).sum(3)).min(2)
    r, gg, b = img[..., 0], img[..., 1], img[..., 2]
    rose = (r - gg > 55) & (r > 200)          # le ciel rose derrière le bout des doigts
    noyau = g & (d > 6) & ~rose
    for p in ajout:
        noyau |= poly((h, w), p)
    oiseau = np.zeros((h, w), bool)
    if jaune is not None:
        # L'oiseau : seulement ses pixels jaunes et orangés, sans le ciel autour.
        x0, y0, x1, y1 = jaune
        oiseau[y0:y1, x0:x1] = ((r > 200) & (gg > 150) & (b < 175))[y0:y1, x0:x1]
        noyau |= oiseau
    proche = noyau.copy()
    for _ in range(rim):
        proche = proche | np.roll(proche, 1, 0) | np.roll(proche, -1, 0) | np.roll(proche, 1, 1) | np.roll(proche, -1, 1)
    sombre = img.mean(2) < 75                  # la roche bleu nuit de la falaise, derrière
    elem = (noyau | (proche & g)) & ~(rose & ~oiseau) & ~sombre
    m = np.zeros((h, w), bool)
    q = deque(gm for gm in germes if elem[gm[1], gm[0]])
    for x, y in q:
        m[y, x] = True
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = x + dx, y + dy
            if 0 <= u < w and 0 <= v < h and elem[v, u] and not m[v, u]:
                m[v, u] = True
                q.append((u, v))
    for _ in range(3):
        gauche = np.maximum.accumulate(m, 1)
        droite = np.maximum.accumulate(m[:, ::-1], 1)[:, ::-1]
        haut = np.maximum.accumulate(m, 0)
        bas = np.maximum.accumulate(m[::-1], 0)[::-1]
        voisins = (np.roll(m, 1, 0).astype(int) + np.roll(m, -1, 0) + np.roll(m, 1, 1) + np.roll(m, -1, 1))
        serre = (np.roll(m, 1, 0) & np.roll(m, -1, 0)) | (np.roll(m, 2, 0) & np.roll(m, -1, 0)) | (np.roll(m, 1, 0) & np.roll(m, -2, 0))
        m |= g & ~m & gauche & droite & haut & bas & ((voisins >= 3) | serre) & ~rose
    ys, xs = np.nonzero(m)
    a, b, c, e = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    rgba = np.zeros((e - b, c - a, 4), np.uint8)
    rgba[..., :3] = img[b:e, a:c]
    rgba[..., 3] = m[b:e, a:c] * 255
    return rgba, (int(a), int(b))


def boucher(rgba):
    """Remplit les trous entièrement enclos (inaccessibles depuis le bord) avec la couleur d'origine."""
    m = rgba[..., 3] > 0
    h, w = m.shape
    dehors = np.zeros((h, w), bool)
    q = deque((x, y) for x in range(w) for y in (0, h - 1) if not m[y, x])
    q.extend((x, y) for y in range(h) for x in (0, w - 1) if not m[y, x])
    for x, y in q:
        dehors[y, x] = True
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = x + dx, y + dy
            if 0 <= u < w and 0 <= v < h and not m[v, u] and not dehors[v, u]:
                dehors[v, u] = True
                q.append((u, v))
    rgba[..., 3] = np.where(m | ~dehors, 255, 0)
    return rgba


def sauver(nom, rgba, origine, infos):
    rgba = boucher(rgba)
    OUT.mkdir(exist_ok=True)
    Image.fromarray(rgba, 'RGBA').save(OUT / f'{nom}.png')
    ctrl = Image.new('RGBA', (rgba.shape[1], rgba.shape[0]), (40, 200, 90, 255))
    ctrl.alpha_composite(Image.fromarray(rgba, 'RGBA'))
    ctrl.resize((rgba.shape[1] * 4, rgba.shape[0] * 4), Image.NEAREST).save(OUT / f'{nom}-controle.png')
    infos[nom] = {'origine': origine, 'taille': [rgba.shape[1], rgba.shape[0]]}


if __name__ == '__main__':
    import json
    infos = {}
    lagon = charger('Lagon')
    # La main du lagon : paume vers le ciel, neige dans le creux, oiseau sur le pouce, veine turquoise.
    rgba, o = decouper_noyau(
        lagon,
        garde=[(163, 131), (163, 122), (166, 100), (175, 95), (186, 92), (197, 92), (205, 97), (212, 98),
               (224, 100), (236, 110), (250, 118), (262, 116), (266, 98), (270, 86), (284, 86), (290, 95),
               (300, 99), (314, 107), (324, 115), (334, 125), (340, 140), (345, 156), (345, 162), (205, 162),
               (185, 152), (170, 140)],
        fond_rects=[(0, 84, 130, 130), (346, 86, 360, 126), (346, 142, 360, 162)],
        germes=[(240, 145), (300, 140), (190, 120), (280, 110)], jaune=(268, 84, 286, 97))
    sauver('main-lagon', rgba, o, infos)
    pont = charger('Pont')
    # La main-pont : doigts posés sur la falaise de gauche, pouce dans le vide, dos qui monte vers le
    # poignet à droite. L'héroïne de l'image est retirée (elle se tient au-dessus de la neige).
    rgba, o = decouper_noyau(
        pont,
        garde=[(160, 158), (175, 149), (190, 139), (205, 132), (220, 125), (240, 120), (262, 118),
               (290, 113), (320, 103), (345, 95), (360, 92), (360, 158), (330, 158), (291, 158),
               (287, 180), (245, 184), (225, 183), (208, 186), (195, 181), (180, 177), (164, 172)],
        fond_rects=[(126, 104, 200, 140), (126, 95, 360, 104), (140, 181, 225, 190), (300, 170, 360, 190)],
        germes=[(200, 150), (300, 130), (250, 140), (340, 120), (270, 165)],
        exclure=[[(248, 102), (282, 102), (282, 126), (248, 126)]])
    sauver('main-pont', rgba, o, infos)
    # Arbres : pixels sombres dans leur cadre (le fond lavande est bien plus clair).
    arche = charger('Arche')
    for nom, img, boite, lum in [('pin-1', arche, (2, 36, 34, 70), 110), ('pin-2', arche, (26, 72, 48, 98), 110),
                                 ('pin-3', arche, (4, 96, 22, 118), 110), ('buisson', lagon, (14, 112, 42, 144), 110),
                                 ('arbre-pont', pont, (10, 122, 66, 171), 165)]:
        x0, y0, x1, y1 = boite
        sub = img[y0:y1, x0:x1]
        m = sub.mean(2) < lum
        if nom == 'arbre-pont':
            # le tronc mauve et ses racines, sans la neige ni la falaise bleu nuit
            m &= sub.mean(2) > 75
            m[46:, :] = False
        rgba = np.zeros(sub.shape[:2] + (4,), np.uint8)
        rgba[..., :3] = sub
        rgba[..., 3] = m * 255
        sauver(nom, rgba, (x0, y0), infos)
    # L'arche lointaine et le soleil levant dans son ouverture.
    rgba, o = decouper_noyau(arche, garde=[(212, 104), (262, 104), (262, 131), (212, 131)],
                             fond_rects=[(180, 104, 210, 131), (266, 104, 300, 131)],
                             germes=[(220, 125), (238, 122), (250, 125)], rim=1)
    sauver('arche-loin', rgba, o, infos)
    # ---- Le sol jouable, recopié des trois images ----------------------------------
    # Chaque pièce : falaise bleu nuit, chapeau de neige, corniches, stalactites, rochers et herbes.
    def piece(nom, img, garde, fond_rects, germes, exclure=(), boucher_horiz=(), retirer=None, chapeau=True):
        h, w, _ = img.shape
        g = poly((h, w), garde)
        for q in exclure:
            g &= ~poly((h, w), q)
        fond = np.unique(np.concatenate([img[b:d, a:c].reshape(-1, 3) for (a, b, c, d) in fond_rects]), axis=0)
        fond = fond[fond.min(1) < 246]
        d = np.sqrt(((img[:, :, None, :] - fond[None, None]) ** 2).sum(3)).min(2)
        coeur = g & ((d > 6) | (img.mean(2) < 90))
        m = np.zeros((h, w), bool)
        q = deque(gm for gm in germes if coeur[gm[1], gm[0]])
        for x, y in q:
            m[y, x] = True
        while q:
            x, y = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = x + dx, y + dy
                if 0 <= u < w and 0 <= v < h and coeur[v, u] and not m[v, u]:
                    m[v, u] = True
                    q.append((u, v))
        if retirer is not None:
            m &= ~retirer
        rgba = np.zeros((h, w, 4), np.uint8)
        rgba[..., :3] = img
        rgba[..., 3] = m * 255
        # Zones masquées (l'héroïne de l'image) : le dessus de la neige est relié d'un bord à l'autre,
        # puis chaque colonne reprend la colonne de gauche, décalée à la bonne hauteur.
        for (x0, x1, ybas) in boucher_horiz:
            def dessus(x):
                col = np.nonzero(rgba[:ybas, x, 3])[0]
                return int(col.min()) if len(col) else ybas
            ta, tb = dessus(x0 - 1), dessus(x1)
            for x in range(x0, x1):
                t = round(ta + (tb - ta) * (x - x0) / (x1 - x0))
                rgba[:ybas, x, 3] = 0
                for y in range(t, ybas):
                    src = tb + (y - t)
                    rgba[y, x] = rgba[min(src, h - 1), x1 + ((x - x0) % 4)]
                    rgba[y, x, 3] = 255
        # Toute roche nue à l'air libre reçoit son chapeau de neige (comme partout dans les images).
        neige, ombre = np.array([0xfe, 0xfe, 0xfe, 255], np.uint8), np.array([0xc6, 0xc2, 0xf3, 255], np.uint8)
        for x in range(w if chapeau else 0):
            col = np.nonzero(rgba[:, x, 3])[0]
            if not len(col):
                continue
            t = col.min()
            if rgba[t, x, :3].mean() < 90 and t >= 3:
                rgba[t - 3:t - 1, x] = neige
                rgba[t - 1, x] = ombre if x % 5 else neige
        ys, xs = np.nonzero(rgba[..., 3])
        a0, b0, c0, e0 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        sauver(nom, rgba[b0:e0, a0:c0].copy(), (int(a0), int(b0)), infos)

    arche_fond = [(150, 120, 230, 175), (100, 60, 200, 100), (0, 100, 30, 135)]
    piece('sol-arche-gauche', arche, [(0, 139), (30, 140), (60, 142), (92, 143), (117, 147), (121, 158), (113, 170),
                                      (122, 178), (142, 190), (152, 203), (0, 203)], arche_fond,
          [(30, 180), (60, 170), (110, 190)], exclure=[[(52, 100), (94, 100), (94, 146), (52, 146)]])
    piece('sol-arche-droite', arche, [(234, 160), (262, 154), (288, 148), (322, 143), (326, 134), (360, 132),
                                      (360, 203), (234, 203)], arche_fond, [(300, 190), (250, 195), (350, 180)])
    # La paroi lavande aux trois pins, contre le bord gauche de l'Arche : le fond du monde à gauche.
    # Le ciel a une bande du même lavande que la roche : le contour est relevé à la main, terrasse par
    # terrasse, et les trois pins déjà découpés sont reposés à leur place.
    h, w, _ = arche.shape
    contour = poly((h, w), [(0, 63), (4, 63), (21, 83), (21, 92), (37, 100), (37, 127), (40, 131), (44, 138),
                            (47, 146), (0, 146)])
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[..., :3] = arche
    rgba[..., 3] = contour * 255
    for nom in ('pin-1', 'pin-2', 'pin-3'):
        pin = np.array(Image.open(OUT / f'{nom}.png').convert('RGBA'))
        ox, oy = infos[nom]['origine']
        zone = rgba[oy:oy + pin.shape[0], ox:ox + pin.shape[1]]
        a = pin[..., 3] > 0
        zone[a] = pin[a]
    ys, xs = np.nonzero(rgba[..., 3])
    a0, b0 = xs.min(), ys.min()
    sauver('paroi-arche', rgba[b0:ys.max() + 1, a0:xs.max() + 1].copy(), (int(a0), int(b0)), infos)
    lagon_fond = [(150, 150, 240, 178), (0, 60, 100, 100)]
    piece('sol-lagon-rive', lagon, [(0, 128), (12, 129), (35, 136), (50, 144), (60, 156), (75, 163), (100, 166),
                                    (120, 168), (135, 170), (138, 180), (131, 185), (152, 192), (164, 203), (0, 203)],
          lagon_fond, [(20, 190), (60, 190), (110, 190), (20, 150)],
          # L'héroïne assise (colonnes 55 à 78) et sa cape : retirées ; la corniche de neige reprend dessous.
          boucher_horiz=[(55, 80, 172)],
          exclure=[[(55, 110), (80, 110), (80, 170), (55, 170)], [(36, 110), (55, 110), (55, 164), (36, 164)]])
    pont_main = np.zeros(pont.shape[:2], bool)
    mp = np.array(Image.open(OUT / 'main-pont.png'))[..., 3] > 0
    ox, oy = infos['main-pont']['origine']
    pont_main[oy:oy + mp.shape[0], ox:ox + mp.shape[1]] = mp
    pont_fond = [(105, 140, 125, 175), (0, 100, 120, 130), (230, 140, 280, 150)]
    piece('sol-pont-gauche', pont, [(0, 158), (20, 154), (45, 156), (70, 163), (92, 170), (104, 174), (104, 203),
                                    (0, 203)], pont_fond, [(20, 190), (60, 190), (90, 190)],
          exclure=[[(8, 118), (68, 118), (68, 160), (8, 160)]])
    piece('sol-pont-milieu', pont, [(124, 150), (292, 150), (292, 203), (124, 203)], pont_fond,
          [(200, 195), (150, 195), (260, 195)], retirer=pont_main)
    piece('sol-pont-droite', pont, [(286, 150), (360, 150), (360, 203), (286, 203)], pont_fond,
          [(320, 195), (300, 195), (350, 195)], retirer=pont_main)
    # Plaques de glace du Lagon : le blanc, la tranche bleu clair, l'ombre.
    for nom, (x0, y0, x1, y1) in [('plaque-grande', (308, 176, 360, 194)), ('plaque-moyenne', (180, 183, 232, 195)),
                                  ('plaque-petite', (140, 174, 172, 183))]:
        sub = lagon[y0:y1, x0:x1]
        m = sub.mean(2) > 175
        rgba = np.zeros(sub.shape[:2] + (4,), np.uint8)
        rgba[..., :3] = sub
        rgba[..., 3] = m * 255
        ys, xs = np.nonzero(m)
        sauver(nom, rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy(), (x0 + int(xs.min()), y0 + int(ys.min())), infos)
    (OUT / 'elements.json').write_text(json.dumps(infos, indent=1))
    print(json.dumps(infos))
