"""Rendu image du Reel « Sillage · Week 1 » (version courte, 1080x1920, 60 i/s).
Les pixels de la capture sont déjà nets : aucun travail de restauration.
Chaque image est recadrée autour du personnage, agrandie au plus proche voisin ×4,
puis réduite à la taille de sortie par moyenne de zone (bords francs, sans halo).
usage : python3 render.py out.mp4 [--from F --to F] [--stills f1,f2,...]
"""
import sys, json, math, subprocess, argparse, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0, os.path.dirname(__file__))
import edl
from edl import TXT, FPS, b, GOLD, CORAL, INK, WHITE

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('PROMO_DIR', os.path.join(HERE, 'travail'))
SRC = os.environ.get('PROMO_SRC', f'{ROOT}/gameplay.mp4')
F = os.path.join(HERE, 'polices')
LOGO = os.path.join(HERE, '..', '..', '..', 'work', 'logo.png')
OW, OH = 1080, 1920
UP = 4
GAME_PX = 4.516          # pixels de capture par pixel de jeu (grille de 64 px du décor : 289 px)

TR = json.load(open(f'{HERE}/track.json'))
SW, SH = TR['size']
FR = TR['frames']
N = len(FR)
def bubble_at(i):
    """zone de la bulle à l'image source i : (x_max, y_min) ou None (fausses alertes exclues)."""
    if FR[i][7] is None or any(a <= i / FPS <= b_ for a, b_ in edl.NOT_BUBBLE): return None
    return tuple(FR[i][7])
MARGIN = 18      # 0,3 s : la bulle apparaît et disparaît en fondu

def series(i):
    v = np.array([np.nan if f[i] is None else f[i] for f in FR], float)
    ok = ~np.isnan(v)
    return np.interp(np.arange(N), np.nonzero(ok)[0], v[ok])
TX, TY = series(0), series(1)

def clamp(x, a=0.0, c=1.0): return max(a, min(c, x))
def ease_out_cubic(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in_out(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease_out_back(x, s=1.7):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1

# ---------- décodage exact à l'image près (60 i/s constants, comme track.py)
def decode(f0, f1):
    n = f1 - f0 + 1
    cmd = ['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f"fps=60,select='between(n\\,{f0}\\,{f1})'",
           '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, SH, SW, 3)
    assert len(a) == n, (len(a), n)
    return a

# ---------- caméra
def zoom_at(sh, k, n):
    z = sh['zoom']
    if not isinstance(z, tuple): return z
    z0, z1 = z
    u = k / max(1, n - 1)
    return z0 + (z1 - z0) * (ease_out_cubic(u) if z1 < z0 else ease_in_out(u))

HAIR = 70        # la chevelure blanche n'est pas saturée : marge au-dessus du suivi
FEET = 1640      # au-delà, la légende et les boutons d'Instagram (contrainte souple)
ZMAX = 9.0       # jamais plus près (pixels de sortie par pixel de jeu)
def text_bottom(items, f):
    """bas du texte affiché à l'image f (pixels de sortie)."""
    y = 0
    for it in items:
        if it['a'] <= f < it['e'] and it['img'] is not None:
            y = max(y, it['y'] + it['img'].height - 20)
    return y

def camera(sh, a, n, items):
    """Cadrage fixe pendant tout le plan (pas de suivi, pas de zoom), sauf le rapprochement
    lent du dernier plan. Le cadre retenu est celui qui gêne le moins sur toute la durée du plan :
    tête sous le texte affiché, pieds au-dessus de la zone des boutons, personnage entier,
    bulle éventuelle hors champ."""
    from scipy.ndimage import minimum_filter1d, maximum_filter1d
    r = np.array([edl.src_time(sh, k) * FPS for k in range(n)])
    idx = np.clip(np.round(r).astype(int), 0, N - 1)
    def box(i):
        v = np.array([np.nan if f[i] is None else f[i] for f in FR], float)
        ok = ~np.isnan(v); return np.interp(np.arange(N), np.nonzero(ok)[0], v[ok])
    top = minimum_filter1d(box(4), 15)[idx] - HAIR
    bot = maximum_filter1d(box(5), 15)[idx] + 6
    left = minimum_filter1d(box(2), 15)[idx] - 30
    right = maximum_filter1d(box(3), 15)[idx] + 30
    tb = np.array([text_bottom(items, a + k) for k in range(n)], float) + 40
    ycap = np.full(n, float(SH))
    for t0, t1, xm, ym in sh.get('avoid', []):
        hit = (r / FPS >= t0 - 0.3) & (r / FPS <= t1 + 0.3)
        ycap[hit] = ym - 4
    zs = [zoom_at(sh, k, n) for k in range(n)]
    moving = zs[0] != zs[-1]
    # Choix du cadre fixe : zoom voisin de celui demandé (±0,4 au plus) et hauteur de fenêtre
    # qui minimisent la gêne cumulée sur le plan : tête sous le texte (lisibilité, poids fort),
    # pieds au-dessus des boutons d'Instagram (poids faible), pieds toujours dans l'image.
    best = None
    for z in np.arange(zs[0] - 0.2, zs[0] + 0.41, 0.05):
        h = min(SH, OH * GAME_PX / z)
        top_cap = float(np.min(ycap)) - h
        for y in np.linspace(0, max(0.0, min(SH - h, top_cap)), 41):
            head = (top - y) * OH / h; feet = (bot - y) * OH / h
            cost = np.sum(np.maximum(0, tb - head)) * 3.0 + np.sum(np.maximum(0, feet - FEET)) * 0.4 \
                   + np.sum(np.maximum(0, feet - (OH - 25))) * 50 + np.sum(np.maximum(0, 30 - head)) * 50
            cost += abs(z - zs[0]) * n * 25          # rester proche du zoom commun
            if best is None or cost < best[0]: best = (cost, z, h, y)
    _, z, h, y0 = best
    head = (top - y0) * OH / h; feet = (bot - y0) * OH / h
    print(f"  plan {sh['name']:8s} zoom {z:.2f}  tête ≥ {head.min():5.0f} (texte ≤ {(tb - 40).max():4.0f})  pieds ≤ {feet.max():5.0f}", flush=True)
    assert feet.max() <= OH - 10, f"plan {sh['name']} : le personnage sort par le bas"
    assert head.min() >= 0, f"plan {sh['name']} : le personnage sort par le haut"
    w = h * OW / OH
    x0 = clamp((float(np.min(left)) + float(np.max(right))) / 2 - w / 2, 0, SW - w)
    assert np.min(left) >= x0 - 1 and np.max(right) <= x0 + w + 1, f"plan {sh['name']} : le personnage sort du cadre fixe"
    X0, Y0, H = np.full(n, x0), np.full(n, y0), np.full(n, h)
    if moving:
        # dernier plan : rapprochement lent, centré sur le personnage, toujours sous le texte
        cx = (np.min(left) + np.max(right)) / 2
        for k in range(n):
            hk = min(SH, OH * GAME_PX / zs[k]) * (h / min(SH, OH * GAME_PX / zs[0]))
            yk_hi = float(np.min(top - tb * hk / OH)); yk_lo = max(0.0, float(np.max(bot - FEET * hk / OH)))
            Y0[k] = clamp(y0 + (h - hk) * 0.5, yk_lo, max(yk_lo, yk_hi))
            X0[k] = clamp(cx - hk * OW / OH / 2, 0, SW - hk * OW / OH); H[k] = hk
    return X0, Y0, H * OW / OH, H

def frame_crop(img, x0, y0, w, h):
    ix0, iy0 = int(math.floor(x0)), int(math.floor(y0))
    ix1, iy1 = min(SW, int(math.ceil(x0 + w)) + 1), min(SH, int(math.ceil(y0 + h)) + 1)
    sub = img[iy0:iy1, ix0:ix1]
    up = np.repeat(np.repeat(sub, UP, 0), UP, 1)
    box = ((x0 - ix0) * UP, (y0 - iy0) * UP, (x0 - ix0 + w) * UP, (y0 - iy0 + h) * UP)
    return Image.fromarray(up).resize((OW, OH), Image.BOX, box=box)

VIG = None
def vignette():
    global VIG
    if VIG is None:
        y, x = np.mgrid[0:OH, 0:OW].astype(np.float32)
        d = np.sqrt(((x - OW / 2) / (OW * 0.62)) ** 2 + ((y - OH * 0.52) / (OH * 0.62)) ** 2)
        VIG = (1 - 0.11 * np.clip(d - 0.55, 0, 1) ** 1.6 / 0.45 ** 1.6).clip(0.87, 1)[..., None]
    return VIG

# ---------- typographie (reprise de la Week 1)
def font(name, size): return ImageFont.truetype(f'{F}/{name}.ttf', size)
FT = {'black': lambda s: font('ArchivoBlack', s), 'bold': lambda s: font('Archivo-800', s),
      'ital': lambda s: font('Archivo-800i', s)}
LX = 84
MAXW = 930
TOP = 300

def text_layer(text, fnt, fill=WHITE, shadow=INK, off=(0, 7), stroke=0, tracking=0, pad=24):
    if tracking:
        widths = [fnt.getlength(c) for c in text]
        tw = int(sum(widths) + tracking * (len(text) - 1))
    else:
        tw = int(fnt.getlength(text))
    asc, desc = fnt.getmetrics()
    W_, H_ = tw + pad * 2 + abs(off[0]) + stroke * 2, asc + desc + pad * 2 + abs(off[1]) + stroke * 2
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def put(x, y, col):
        if tracking:
            xx = x
            for c, wdt in zip(text, widths):
                d.text((xx, y), c, font=fnt, fill=col, stroke_width=stroke, stroke_fill=shadow); xx += wdt + tracking
        else:
            d.text((x, y), text, font=fnt, fill=col, stroke_width=stroke, stroke_fill=shadow)
    if shadow is not None and off != (0, 0):
        put(pad + stroke + off[0], pad + stroke + off[1], shadow)
    put(pad + stroke, pad + stroke, fill)
    return im

def multi(parts, fnt, **kw):
    ims = [text_layer(t, fnt, fill=c, **kw) for t, c in parts]
    pad = kw.get('pad', 24)
    W_ = sum(i.width - 2 * pad for i in ims) + 2 * pad; H_ = max(i.height for i in ims)
    out = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); x = 0
    for i in ims:
        out.alpha_composite(i, (x, 0)); x += i.width - 2 * pad
    return out

def sticker(text, fnt, fg, bg, padx=22, pady=14, tracking=4):
    widths = [fnt.getlength(c) for c in text]
    tw = int(sum(widths) + tracking * (len(text) - 1))
    bb = fnt.getbbox('A'); th = bb[3] - bb[1]
    im = Image.new('RGBA', (tw + padx * 2, th + pady * 2), bg + (255,)); d = ImageDraw.Draw(im)
    x = padx
    for c, w in zip(text, widths):
        d.text((x, pady - bb[1]), c, font=fnt, fill=fg); x += w + tracking
    return im

def with_shadow(im, off=(8, 8), col=INK):
    out = Image.new('RGBA', (im.width + off[0], im.height + off[1]), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, col + (255,)); sh.putalpha(im.getchannel('A'))
    out.alpha_composite(sh, off); out.alpha_composite(im, (0, 0)); return out

def fit(make, size, minsize=40):
    while True:
        im = make(size)
        if im.width - 48 <= MAXW or size <= minsize: return im
        size -= 4

def colored(line):
    parts = []; gold = False
    for chunk in line.split('*'):
        if chunk: parts.append((chunk, GOLD if gold else WHITE))
        gold = not gold
    return parts

def arrow(bob):
    """flèche dessinée vers les commentaires, avec ombre portée nette."""
    im = Image.new('RGBA', (80, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(16, 2 + bob), (50, 2 + bob), (50, 32 + bob), (66, 32 + bob), (33, 64 + bob), (0, 32 + bob), (16, 32 + bob)]
    d.polygon([(x, y + 6) for x, y in pts], fill=INK + (255,)); d.polygon(pts, fill=GOLD + (255,))
    return im

def build_text_items():
    items = []
    C = (WHITE, GOLD)
    for T in edl.texts():
        k = T['kind']
        if k == 'title':
            big = fit(lambda s: multi([(TXT['big'][0], WHITE), (TXT['big'][1], GOLD)], FT['black'](s), off=(0, 12)), 214)
            items.append(dict(img=big, x=LX - 30, y=TOP - 40, a=T['a'], e=T['e'], anim='hold0'))
            for i, line in enumerate(TXT['sub']):
                sub = fit(lambda s: text_layer(line, FT['bold'](s), off=(0, 8)), 86)
                items.append(dict(img=sub, x=LX - 24, y=TOP + 196 + i * 100, a=T['a'], e=T['e'], anim='hold0'))
        elif k == 'aside':
            im = fit(lambda s: text_layer(T['text'], FT['ital'](s), fill=GOLD, off=(0, 6)), 58).rotate(2.2, resample=Image.BICUBIC, expand=True)
            items.append(dict(img=im, x=LX - 30, y=TOP + 372, a=T['a'], e=T['e'], anim='pop'))
        elif k == 'cap':
            for i, line in enumerate(T['lines']):
                parts = colored(line)
                im = fit(lambda s: multi(parts, FT['bold'](s), off=(0, 8)), 92)
                items.append(dict(img=im, x=LX - 24, y=TOP + i * 108, a=T['a'] + i * T.get('stagger', 8), e=T['e'], anim='pop'))
        elif k == 'label':
            num = sticker(T['num'], FT['black'](62), INK, GOLD, padx=22, pady=18, tracking=2)
            lab = sticker(T['text'], FT['black'](62), WHITE, INK, padx=24, pady=18, tracking=2)
            im = Image.new('RGBA', (num.width + lab.width, num.height), (0, 0, 0, 0))
            im.alpha_composite(num, (0, 0)); im.alpha_composite(lab, (num.width, 0))
            items.append(dict(img=with_shadow(im, (0, 8), (0, 0, 0)), x=LX, y=TOP + 10, a=T['a'], e=T['e'], anim='slide'))
        elif k == 'stat':
            n = text_layer(T['num'], FT['black'](250), fill=GOLD, off=(0, 12))
            t = fit(lambda s: text_layer(T['text'], FT['bold'](s), off=(0, 8)), 80)
            a2 = fit(lambda s: text_layer(T['aside'], FT['ital'](s), off=(0, 6)), 50).rotate(1.6, resample=Image.BICUBIC, expand=True)
            items.append(dict(img=n, x=LX - 34, y=TOP - 70, a=T['a'], e=T['e'], anim='count', count=int(T['num'])))
            items.append(dict(img=t, x=LX - 24, y=TOP + 210, a=T['a'] + 6, e=T['e'], anim='pop'))
            items.append(dict(img=a2, x=LX - 30, y=TOP + 320, a=T['aside_at'], e=T['e'], anim='pop'))
        elif k == 'cta':
            a, e = T['a'], T['e']
            logo = Image.open(LOGO).convert('RGBA')
            lg = with_shadow(logo.resize((logo.width * 5, logo.height * 5), Image.NEAREST), (0, 5), INK)
            items.append(dict(img=lg, x=LX - 6, y=176, a=a + b(3), e=e, anim='rise', last=True))
            q1 = fit(lambda s: multi([(t, C[c]) for t, c in TXT['q1']], FT['bold'](s), off=(0, 8)), 92)
            q2 = fit(lambda s: multi([(t, C[c]) for t, c in TXT['q2']], FT['bold'](s), off=(0, 8)), 92)
            c1 = fit(lambda s: multi([(t, C[c]) for t, c in TXT['c1']], FT['bold'](s), off=(0, 8)), 80)
            items.append(dict(img=q1, x=LX - 24, y=TOP, a=a, e=e, anim='pop', last=True))
            items.append(dict(img=q2, x=LX - 24, y=TOP + 108, a=a + 10, e=e, anim='pop', last=True))
            items.append(dict(img=c1, x=LX - 24, y=TOP + 236, a=a + b(1.5), e=e, anim='pop', last=True))
            items.append(dict(img=None, x=LX - 24 + c1.width - 4, y=TOP + 236 + 32, a=a + b(1.5) + 4, e=e, anim='arrow', last=True))
    return items

def place(canvas, it, f):
    a, e = it['a'], it['e']
    if f < a or f >= e: return
    k = f - a; rem = e - f
    img = it['img']; x, y = it['x'], it['y']
    alpha = 1.0; scale = 1.0
    an = it['anim']
    if an == 'pop':
        p = k / 7.0; alpha = clamp(k / 3.0); scale = 0.86 + 0.14 * ease_out_back(p, 2.2); y += (1 - ease_out_cubic(p)) * 18
    elif an == 'slide':
        p = ease_out_cubic(k / 7.0); x += -60 * (1 - p); alpha = clamp(k / 3.0)
    elif an == 'rise':
        p = ease_out_cubic(k / 10.0); y -= 20 * (1 - p); alpha = p
    elif an == 'arrow':
        img = arrow(round(6 * math.sin(k / 6.0))); alpha = clamp(k / 3.0)
    elif an == 'count':
        alpha = clamp(k / 3.0)
        n = int(round(it['count'] * ease_out_cubic(k / 36.0)))
        if n != it['count']:
            img = text_layer(str(n), FT['black'](250), fill=GOLD, off=(0, 12))
    # fondu de sortie, sauf au plan final (la boucle repart sur l'accroche)
    if rem <= 4 and an != 'hold0' and not it.get('last'):
        alpha *= rem / 4.0
    if scale != 1.0:
        w, h = img.size
        img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.BICUBIC)
        x -= (img.width - w) * 0.15; y -= (img.height - h) * 0.5
    if alpha < 1.0:
        img = img.copy(); A = np.array(img.getchannel('A'), np.float32) * alpha
        img.putalpha(Image.fromarray(A.astype(np.uint8)))
    canvas.alpha_composite(img, (int(round(x)), int(round(y))))

def shake_at(f, events):
    dx = dy = 0.0
    for t0, amp, dur in events:
        k = f - t0
        if 0 <= k < dur:
            d = (1 - k / dur) ** 2
            dx += amp * d * math.sin(k * 2.7 + t0); dy += amp * d * math.cos(k * 3.3 + t0 * 0.7)
    return dx, dy

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('--from', dest='f0', type=int, default=0)
    ap.add_argument('--to', dest='f1', type=int, default=edl.TOTAL)
    ap.add_argument('--stills', default=''); ap.add_argument('--crf', default='14')
    A = ap.parse_args()
    stills = set(int(x) for x in A.stills.split(',') if x)
    st = edl.shot_starts()
    items = build_text_items()
    vig = vignette()
    stat0 = [a for a, e, sh in st if sh['name'] == 'stat'][0]
    ev = edl.sfx_events()
    shakes = []        # caméra fixe : aucune secousse
    proc = None
    if not stills:
        proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}',
                                 '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', A.crf,
                                 '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                                 '-movflags', '+faststart', A.out], stdin=subprocess.PIPE)
    want = sorted(stills) if stills else list(range(A.f0, A.f1))
    cache = {}
    for f in want:
        a, e, sh = [s for s in st if s[0] <= f < s[1]][0]
        k = f - a; n = e - a
        if sh['name'] not in cache:
            cache.clear()
            ts = [edl.src_time(sh, j) for j in range(n)]
            fa, fb = int(round(min(ts) * FPS)), int(round(max(ts) * FPS))
            cache[sh['name']] = (fa, decode(fa, fb), camera(sh, a, n, items))
        fa, frames, cam = cache[sh['name']]
        t = edl.src_time(sh, k)
        r = int(round(t * FPS))
        img = frames[r - fa]
        dx, dy = shake_at(f, shakes)
        X0, Y0, W_, H_ = cam
        sc = H_[k] / OH
        x0 = clamp(X0[k] + dx * sc, 0, SW - W_[k]); y0 = clamp(Y0[k] + dy * sc, 0, SH - H_[k]); w, h = W_[k], H_[k]
        im = frame_crop(img, x0, y0, w, h)
        arr = np.asarray(im, np.float32) * vig
        if 0 <= f - stat0 < 8:                       # éclair bref au drop
            wgt = (1 - (f - stat0) / 8) ** 2 * 0.55
            arr = arr * (1 - wgt) + 255 * wgt
        canvas = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert('RGBA')
        for it in items: place(canvas, it, f)
        # contrôle : aucune trace de la bulle dans le cadre, à 0,3 s près
        for j in range(max(0, r - MARGIN), min(N, r + MARGIN + 1)):
            bz = bubble_at(j)
            if bz is None: continue
            xm, ym = bz
            for t0, t1, axm, aym in sh.get('avoid', []):
                if t0 - 0.3 <= j / FPS <= t1 + 0.3: xm, ym = axm, aym
            assert not (x0 < xm and y0 + h > ym), f"bulle dans le cadre : plan {sh['name']}, source {j / FPS:.2f} s"
        rgb = canvas.convert('RGB')
        if stills:
            rgb.save(f'{A.out}_{f:04d}.png')
        else:
            proc.stdin.write(rgb.tobytes())
        if f % 120 == 0: print('image', f, '/', edl.TOTAL, flush=True)
    if proc:
        proc.stdin.close(); proc.wait()

if __name__ == '__main__':
    main()
