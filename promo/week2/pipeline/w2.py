"""Reel « Sillage · Week 2 » : découpage, sources, caméras, textes, rendu.
usage : SILLAGE_LANG=en|fr python3 w2.py out.mp4 [--stills f1,f2]
120 BPM, 60 i/s : 1 temps = 30 images. 56 temps = 28 s. Drop au temps 36 (18 s).
"""
import os, sys, io, math, json, re, argparse, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter1d

HERE = os.path.dirname(os.path.abspath(__file__))
W2 = os.path.dirname(HERE)
FONTS = '/tmp/claude-0/s/130165061848/scratchpad/fonts'
LOGO = '/home/user/SILLAGE-/work/logo.png'
LANG = os.environ.get('SILLAGE_LANG', 'en')
FPS, BEAT = 60, 30
OW, OH = 1080, 1920
UP = 4
def b(x): return int(round(x * BEAT))

GOLD = (242, 196, 109); CORAL = (224, 103, 90); INK = (33, 21, 34); WHITE = (255, 250, 242)

# ------------------------------------------------------------------ sources
class Video:
    """Vidéo à cadence quelconque : images décodées à la demande, avec leur instant réel."""
    def __init__(self, path, allowed):
        self.path, self.allowed = path, allowed
        self.cache = None
    def load(self, ta, tb):
        if self.cache and self.cache[0] <= ta and tb <= self.cache[1]: return
        a, z = max(0, ta - 0.25), tb + 0.25
        cmd = ['ffmpeg', '-hide_banner', '-ss', f'{a:.3f}', '-i', self.path, '-t', f'{z - a:.3f}',
               '-vf', 'showinfo', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        ts = [float(m) + a for m in re.findall(r'pts_time:([-0-9.]+)', p.stderr.decode())]
        probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height:stream_side_data=rotation',
                                '-of', 'json', self.path], stdout=subprocess.PIPE).stdout
        st = json.loads(probe)['streams'][0]
        w, h = st['width'], st['height']
        rot = any(abs(d.get('rotation', 0)) == 90 for d in st.get('side_data_list', []))
        if rot: w, h = h, w
        arr = np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 3)
        n = min(len(arr), len(ts))
        self.frames, self.ts = arr[:n], np.array(ts[:n])
        self.cache = (a + 0.05, z - 0.05)
    def at(self, t):
        i = int(np.searchsorted(self.ts, t + 1e-4, 'right') - 1)
        i = max(0, min(len(self.ts) - 1, i))
        return self.frames[i], float(self.ts[i])

class Seq:
    """Suite d'images PNG (capture du jeu ou rendu de la semaine 1) à cadence fixe."""
    def __init__(self, pattern, fps, allowed=None, n=None):
        self.pattern, self.fps, self.allowed = pattern, fps, allowed
        self.n = n
    def cx(self, t):
        if not hasattr(self, 'mx'):
            m = json.load(open(self.pattern.rsplit('_', 1)[0] + '.json'))
            self.mx = gaussian_filter1d(np.array([v[0] for v in m], np.float32), 10, mode='nearest')
        i = int(math.floor(t * self.fps + 1e-6)); i = max(0, min(len(self.mx) - 1, i))
        return float(self.mx[i])
    def at(self, t):
        i = int(math.floor(t * self.fps + 1e-6))
        if self.n: i = min(self.n - 1, i)
        im = np.asarray(Image.open(self.pattern % i).convert('RGB'))
        return im, i / self.fps

FILMS = f'{W2}/films'
SRC = {
    'boss': lambda: Video(f'{FILMS}/boss-v60.mp4', (0, 40, 1280, 720)),
    'duel': lambda: Video(f'{FILMS}/duel-v60.mp4', (0, 40, 1280, 720)),
    'fa': lambda: Video(f'{FILMS}/faucheastre-v65.mp4', (0, 40, 1280, 720)),
    'scar': lambda: Video(f'{FILMS}/scarabraise-v62.mp4', (0, 40, 1280, 720)),
    'b': lambda: Video(f'{W2}/src/b.mov', (0, 458, 2532, 1000)),
    'c': lambda: Video(f'{W2}/src/c.mov', (0, 460, 1430, 1000)),
    'dash': lambda: Seq(f'{W2}/cap/dash_%04d.png', 120, (0, 0, 1200, 928), 120),
    'fury': lambda: Seq(f'{W2}/cap/fury_%04d.png', 120, (0, 0, 1200, 928), 273),
    'w1': lambda: Seq(f'{W2}/w1/%04d.png', 60, None, 100),
}
_open = {}
def source(name):
    if name not in _open: _open[name] = SRC[name]()
    return _open[name]

# ------------------------------------------------------------------ découpage
# cam : images clés (instant source, centre x, haut y du cadre, largeur) ; hauteur = largeur × 16/9
SHOTS = [
    dict(name='hook', src='boss', segs=[(3.875, 1.0, 150)], cam=[(3.875, 690, -300, 480)]),
    dict(name='w1', src='w1', segs=[(0.0, 1.0, 90)], full=True),
    dict(name='nacre', src='b', segs=[(0.05, 1.0, 120)], track=True, w=310, floor=985),
    dict(name='dash', src='dash', segs=[(0.10, 1.0, 12), (0.30, 0.5, 78)], seqtrack=True, y0=250, w=400),
    dict(name='fury', src='fury', segs=[(0.05, 1.0, 30), (1.53, 0.5, 60)], seqtrack=True, y0=250, w=400),
    dict(name='scar', src='b', segs=[(7.70, 1.0, 30), (8.20, 0.5, 60), (8.70, 1.0, 60)],
         cam=[(7.7, 1200, 320, 440), (8.0, 1110, 320, 440), (8.35, 1150, 320, 440), (8.7, 1240, 320, 440), (9.7, 1320, 320, 440)]),
    dict(name='duel', src='duel', segs=[(18.25, 0.5, 60), (18.75, 1.0, 30), (24.30, 1.0, 60)],
         cam=[(18.25, 530, -540, 700), (19.25, 560, -540, 700), (24.30, 650, -170, 480), (25.30, 650, -170, 480)]),
    dict(name='fa', src='fa', segs=[(2.60, 1.0, 36), (3.20, 0.5, 54), (3.65, 1.0, 30)],
         cam=[(2.6, 720, -150, 470), (3.2, 640, -150, 470), (3.65, 580, -150, 470), (4.15, 560, -150, 470)]),
    dict(name='bosspre', src='boss', segs=[(24.10, 1.0, 120)], cam=[(24.1, 690, -300, 480)]),
    dict(name='boss', src='boss', segs=[(26.10, 1.0, 240)], cam=[(26.1, 690, -300, 480), (30.1, 700, -300, 480)]),
]
VOTE_START = sum(sum(s[2] for s in sh['segs']) for sh in SHOTS)
VOTE_LEN = b(12)
TOTAL = VOTE_START + VOTE_LEN

def shot_starts():
    t = 0; out = []
    for sh in SHOTS:
        n = sum(s[2] for s in sh['segs']); out.append((t, t + n, sh)); t += n
    return out
def src_time(sh, k):
    for s0, v, n in sh['segs']:
        if k < n: return s0 + k * v / FPS
        k -= n
    s0, v, n = sh['segs'][-1]; return s0 + n * v / FPS
def speed_at(f):
    for a, e, sh in shot_starts():
        if a <= f < e:
            k = f - a
            for s0, v, n in sh['segs']:
                if k < n: return v
                k -= n
    return 1.0
def out_frame_of_src(name, src):
    for a, e, sh in shot_starts():
        if sh['name'] != name: continue
        k = 0
        for s0, v, n in sh['segs']:
            s1 = s0 + n * v / FPS
            if s0 - 1e-6 <= src <= s1 + 1e-6: return a + k + (src - s0) * FPS / v
            k += n
    return None
ST = {sh['name']: (a, e) for a, e, sh in shot_starts()}

# ------------------------------------------------------------------ textes
TXT = {
    'en': dict(big=('WEEK ', '2'), sub=['of making my own', 'video game'], aside='(last week she had no enemies)',
               before=['her colors,', 'last week:'], after=['new colors:', '*option 1*'],
               dash='NEW · DASH', fury='NEW · FURY', enemies=['and now:', '*enemies.*'],
               names=['SCARABRAISE', 'BRETTEUR', 'FAUCHE-ASTRE', 'GARDIEN DES MÉTÉORES'],
               gloss=['a fire beetle', 'a swordsman', 'a star reaper', 'the first boss'],
               boss='BOSS', bosssub='30 HP · meteor rain',
               h1=[('favorite enemy?', 0)], c1=[('comment ', 0), ('1 to 4', 1)], c2=[('see you in ', 0), ('week 3', 1)]),
    'fr': dict(big=('SEMAINE ', '2'), sub=['de la création de', 'mon jeu vidéo'], aside="(la semaine dernière, aucun ennemi)",
               before=['ses couleurs,', 'la semaine dernière :'], after=['nouvelles couleurs :', '*la n°1*'],
               dash='NOUVEAU · DASH', fury='NOUVELLE FURY', enemies=['et maintenant :', '*des ennemis.*'],
               names=['SCARABRAISE', 'BRETTEUR', 'FAUCHE-ASTRE', 'GARDIEN DES MÉTÉORES'],
               gloss=['un scarabée de braise', 'un duelliste', 'un faucheur d\'étoiles', 'le premier boss'],
               boss='BOSS', bosssub='30 PV · pluie de météores',
               h1=[('ton ennemi préféré ?', 0)], c1=[('commente ', 0), ('de 1 à 4', 1)], c2=[('rendez-vous ', 0), ('semaine 3', 1)]),
}[LANG]

def texts():
    T = []
    T.append(dict(a=0, e=ST['hook'][1], kind='title'))
    T.append(dict(a=b(2), e=ST['hook'][1], kind='aside', text=TXT['aside']))
    a, e = ST['w1']; T.append(dict(a=a + 4, e=e, kind='cap', lines=TXT['before'], stagger=8))
    a, e = ST['nacre']; T.append(dict(a=a + 6, e=e, kind='cap', lines=TXT['after'], stagger=14))
    a, e = ST['dash']; T.append(dict(a=a, e=e, kind='label', text=TXT['dash']))
    a, e = ST['fury']; T.append(dict(a=a, e=e, kind='label', text=TXT['fury']))
    a, e = ST['scar']; T.append(dict(a=a, e=a + b(2.2), kind='cap', lines=TXT['enemies'], stagger=12))
    for i, name in enumerate(['scar', 'duel', 'fa', 'bosspre']):
        a, e = ST[name]
        if name == 'scar': a = a + b(2.2)
        T.append(dict(a=a, e=e, kind='enemy', num=f'{i + 1:02d}', text=TXT['names'][i], gloss=TXT['gloss'][i]))
    a, e = ST['boss']; T.append(dict(a=a, e=e, kind='boss'))
    T.append(dict(a=a + b(1.5), e=e, kind='bosssub', text=TXT['bosssub']))
    return T

# ------------------------------------------------------------------ bruitages synchronisés
def sfx_events():
    E = []
    def at(name, src, kind, g=1.0):
        f = out_frame_of_src(name, src)
        if f is not None: E.append((f, kind, g))
    at('hook', 4.375, 'impact', 1.0)          # colère du Gardien
    at('hook', 5.55, 'boom', 0.8)             # météore à anneau
    at('scar', 8.25, 'slash', 1.0); at('scar', 8.62, 'crack', 0.9)
    at('duel', 18.40, 'swoosh', 0.9); at('duel', 19.05, 'slash', 0.7); at('duel', 24.42, 'slash', 0.9)
    at('fa', 3.25, 'swoosh', 0.9); at('fa', 3.75, 'slash', 0.6)
    at('bosspre', 24.62, 'slash', 0.9); at('bosspre', 25.40, 'zap', 0.7)
    at('boss', 26.95, 'impact', 1.0); at('boss', 28.25, 'boom', 0.8); at('boss', 26.35, 'boom', 0.5)
    at('dash', 0.34, 'dash', 0.9)
    at('fury', 0.07, 'shine', 0.8); at('fury', 1.60, 'dash', 0.9)
    return sorted(E)

# ------------------------------------------------------------------ typographie (identique à la semaine 1)
def font(name, size): return ImageFont.truetype(f'{FONTS}/{name}.ttf', size)
FT = {'black': lambda s: font('ArchivoBlack', s), 'bold': lambda s: font('Archivo-800', s), 'ital': lambda s: font('Archivo-800i', s)}
LX, TOP, MAXW = 84, 300, 930
def clamp(x, a=0.0, c=1.0): return max(a, min(c, x))
def ease_out_cubic(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in_out(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease_out_back(x, s=1.7): x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1
def text_layer(text, fnt, fill=WHITE, shadow=INK, off=(0, 7), pad=24, tracking=0):
    widths = [fnt.getlength(c) for c in text] if tracking else None
    tw = int(sum(widths) + tracking * (len(text) - 1)) if tracking else int(fnt.getlength(text))
    asc, desc = fnt.getmetrics()
    im = Image.new('RGBA', (tw + pad * 2 + abs(off[0]), asc + desc + pad * 2 + abs(off[1])), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def put(x, y, col):
        if tracking:
            for c, w in zip(text, widths): d.text((x, y), c, font=fnt, fill=col); x += w + tracking
        else: d.text((x, y), text, font=fnt, fill=col)
    if shadow is not None: put(pad + off[0], pad + off[1], shadow)
    put(pad, pad, fill)
    return im
def multi(parts, fnt, **kw):
    ims = [text_layer(t, fnt, fill=c, **kw) for t, c in parts]; pad = kw.get('pad', 24)
    out = Image.new('RGBA', (sum(i.width - 2 * pad for i in ims) + 2 * pad, max(i.height for i in ims)), (0, 0, 0, 0)); x = 0
    for i in ims: out.alpha_composite(i, (x, 0)); x += i.width - 2 * pad
    return out
def sticker(text, fnt, fg, bg, padx=22, pady=16, tracking=2):
    widths = [fnt.getlength(c) for c in text]; tw = int(sum(widths) + tracking * (len(text) - 1))
    bb = fnt.getbbox('ÉA'); th = bb[3] - bb[1]
    im = Image.new('RGBA', (tw + padx * 2, th + pady * 2), bg + (255,)); d = ImageDraw.Draw(im); x = padx
    for c, w in zip(text, widths): d.text((x, pady - bb[1]), c, font=fnt, fill=fg); x += w + tracking
    return im
def with_shadow(im, off=(0, 8), col=(0, 0, 0)):
    out = Image.new('RGBA', (im.width + off[0], im.height + off[1]), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, col + (255,)); sh.putalpha(im.getchannel('A'))
    out.alpha_composite(sh, off); out.alpha_composite(im, (0, 0)); return out
def fit(make, size, minsize=36):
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
C2 = (WHITE, GOLD)

def label_img(num, text, size=62):
    lab = sticker(text, FT['black'](size), WHITE, INK, padx=24, pady=18)
    if num:
        n = sticker(num, FT['black'](size), INK, GOLD, padx=22, pady=18)
        im = Image.new('RGBA', (n.width + lab.width, n.height), (0, 0, 0, 0)); im.alpha_composite(n, (0, 0)); im.alpha_composite(lab, (n.width, 0))
    else: im = lab
    if im.width > MAXW + 60 and size > 40: return label_img(num, text, size - 4)
    return with_shadow(im)

def build_text_items():
    items = []
    for T in texts():
        k = T['kind']
        if k == 'title':
            big = fit(lambda s: multi([(TXT['big'][0], WHITE), (TXT['big'][1], GOLD)], FT['black'](s), off=(0, 12)), 214)
            items.append(dict(img=big, x=LX - 30, y=TOP - 40 + (214 - big.height + 72) // 2 if big.height < 280 else TOP - 40, a=T['a'], e=T['e'], anim='hold0'))
            for i, line in enumerate(TXT['sub']):
                im = fit(lambda s: text_layer(line, FT['bold'](s), off=(0, 8)), 86)
                items.append(dict(img=im, x=LX - 24, y=TOP + 196 + i * 100, a=T['a'], e=T['e'], anim='hold0'))
        elif k == 'aside':
            im = fit(lambda s: text_layer(T['text'], FT['ital'](s), fill=GOLD, off=(0, 6)), 56).rotate(2.2, resample=Image.BICUBIC, expand=True)
            items.append(dict(img=im, x=LX - 30, y=TOP + 410, a=T['a'], e=T['e'], anim='pop'))
        elif k == 'cap':
            for i, line in enumerate(T['lines']):
                parts = colored(line)
                im = fit(lambda s: multi(parts, FT['bold'](s), off=(0, 8)), 92)
                items.append(dict(img=im, x=LX - 24, y=TOP + i * 108, a=T['a'] + i * T.get('stagger', 8), e=T['e'], anim='pop'))
        elif k == 'label':
            items.append(dict(img=label_img(None, T['text']), x=LX, y=TOP + 10, a=T['a'], e=T['e'], anim='slide'))
        elif k == 'enemy':
            items.append(dict(img=label_img(T['num'], T['text']), x=LX, y=TOP + 10, a=T['a'], e=T['e'], anim='slide'))
            g = fit(lambda s: text_layer(T['gloss'], FT['ital'](s), fill=WHITE, off=(0, 6)), 52).rotate(1.6, resample=Image.BICUBIC, expand=True)
            items.append(dict(img=g, x=LX - 24, y=TOP + 128, a=T['a'] + 8, e=T['e'], anim='pop'))
        elif k == 'boss':
            im = text_layer(TXT['boss'], FT['black'](260), fill=GOLD, shadow=CORAL, off=(10, 10), tracking=4, pad=30)
            items.append(dict(img=with_shadow(im, (0, 10), INK), x=LX - 34, y=TOP - 60, a=T['a'], e=T['e'], anim='slam'))
        elif k == 'bosssub':
            im = fit(lambda s: text_layer(T['text'], FT['bold'](s), off=(0, 8)), 76)
            items.append(dict(img=im, x=LX - 24, y=TOP + 250, a=T['a'], e=T['e'], anim='pop'))
    return items

def place(canvas, it, f):
    a, e = it['a'], it['e']
    if f < a or f >= e: return
    k = f - a; rem = e - f; img = it['img']; x, y = it['x'], it['y']; alpha = 1.0; scale = 1.0; an = it['anim']
    if an == 'pop':
        p = k / 7.0; alpha = clamp(k / 3.0); scale = 0.86 + 0.14 * ease_out_back(p, 2.2); y += (1 - ease_out_cubic(p)) * 18
    elif an == 'slide':
        p = ease_out_cubic(k / 7.0); x += -60 * (1 - p); alpha = clamp(k / 3.0)
    elif an == 'slam':
        p = k / 9.0; scale = 1.0 + 0.55 * (1 - ease_out_cubic(p)); alpha = clamp(k / 2.0)
    if rem <= 4 and an != 'hold0': alpha *= rem / 4.0
    if scale != 1.0:
        w, h = img.size; img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.BICUBIC)
        x -= (img.width - w) * 0.15; y -= (img.height - h) * 0.5
    if alpha < 1.0:
        img = img.copy(); A = np.array(img.getchannel('A'), np.float32) * alpha; img.putalpha(Image.fromarray(A.astype(np.uint8)))
    canvas.alpha_composite(img, (int(round(x)), int(round(y))))

# ------------------------------------------------------------------ image
def smooth_profile(rows):
    """couleur de prolongement : moyenne des lignes de bord, très lissée horizontalement."""
    p = rows.astype(np.float32).mean(0)
    return gaussian_filter1d(p, 40, axis=0, mode='nearest')

FLOOR = None
def crop_frame(img, allowed, cx, y0, w, size=(OW, OH)):
    """recadre (fractionnaire) avec prolongement du décor hors de la zone autorisée."""
    h = w * size[1] / size[0]
    x0 = cx - w / 2
    ax0, ay0, ax1, ay1 = allowed
    ix0, iy0 = int(math.floor(x0)) - 1, int(math.floor(y0)) - 1
    ix1, iy1 = int(math.ceil(x0 + w)) + 2, int(math.ceil(y0 + h)) + 2
    H, Wd = iy1 - iy0, ix1 - ix0
    xs = np.clip(np.arange(ix0, ix1), ax0, ax1 - 1)
    out = np.empty((H, Wd, 3), np.float32)
    ys = np.arange(iy0, iy1)
    inside = (ys >= ay0) & (ys < ay1)
    if inside.any():
        out[inside] = img[ys[inside]][:, xs].astype(np.float32)
    top = ys < ay0
    if top.any():
        band = img[ay0 + 10:ay0 + 70][:, xs].astype(np.float32)
        g = np.median(band.mean(2), 0)                  # gris neutre, sans les effets colorés
        g = gaussian_filter1d(g, 80, mode='nearest')
        prof = np.repeat(g[:, None], 3, 1) * np.array([0.985, 0.99, 1.0], np.float32)
        # fondu de 60 px entre le décor réel et son prolongement
        for j, yy in enumerate(ys):
            d = yy - ay0
            if 0 <= d < 60:
                u = ease_in_out(d / 60)
                out[j] = out[j] * u + prof * (1 - u)
        d = (ay0 - ys[top]).astype(np.float32)[:, None, None]
        out[top] = prof[None] * (1 - np.clip(d / 900, 0, 0.18))
    bot = ys >= ay1
    if bot.any():
        prof = FLOOR if FLOOR is not None else smooth_profile(img[ay1 - 24:ay1][:, xs])
        out[bot] = prof[None]
    sub = out.clip(0, 255).astype(np.uint8)
    upimg = np.repeat(np.repeat(sub, UP, 0), UP, 1)
    im = Image.fromarray(upimg)
    box = ((x0 - ix0) * UP, (y0 - iy0) * UP, (x0 - ix0 + w) * UP, (y0 - iy0 + h) * UP)
    return im.resize(size, Image.BOX, box=box)

def cam_at(keys, t):
    if len(keys) == 1 or t <= keys[0][0]: return keys[0][1:]
    for (t0, *a), (t1, *c) in zip(keys, keys[1:]):
        if t <= t1:
            u = ease_in_out((t - t0) / max(1e-6, t1 - t0))
            return tuple(p + (q - p) * u for p, q in zip(a, c))
    return keys[-1][1:]

def teal_center(img, allowed):
    ax0, ay0, ax1, ay1 = allowed
    a = img[ay0:ay1, ax0:ax1].astype(np.int16)
    r, g, bb = a[..., 0], a[..., 1], a[..., 2]
    m = (bb > r + 35) & (g > r + 25) & (np.abs(bb - g) < 45) & (a.max(2) < 190)
    hair = (a.min(2) > 225) & (np.abs(r - bb) < 25)
    ys, xs = np.nonzero(m | hair)
    if len(xs) < 30: return None
    return float(np.median(xs)) + ax0, float(np.median(ys)) + ay0

VIG = None
def vignette():
    global VIG
    if VIG is None:
        y, x = np.mgrid[0:OH, 0:OW].astype(np.float32)
        d = np.sqrt(((x - OW / 2) / (OW * 0.62)) ** 2 + ((y - OH * 0.52) / (OH * 0.62)) ** 2)
        VIG = (1 - 0.13 * np.clip(d - 0.55, 0, 1) ** 1.6 / 0.45 ** 1.6).clip(0.85, 1)[..., None]
    return VIG

def tracked_cam(sh):
    """caméra suivant l'héroïne (Nacre), lissée, pour les plans 'track'."""
    S = source(sh['src']); n = sum(s[2] for s in sh['segs'])
    ts = [src_time(sh, k) for k in range(n)]
    S.load(min(ts), max(ts))
    xs, ys = [], []
    for t in S.ts:
        f, _ = S.at(t); c = teal_center(f, S.allowed)
        xs.append(c[0] if c else np.nan); ys.append(c[1] if c else np.nan)
    xs = np.array(xs); ys = np.array(ys)
    for arr in (xs, ys):
        ok = ~np.isnan(arr); arr[~ok] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), arr[ok])
    xs = gaussian_filter1d(xs, 9, mode='nearest'); ys = gaussian_filter1d(ys, 14, mode='nearest')
    tt = S.ts.copy()
    w = sh['w']; h = w * OH / OW
    def cam(t):
        cx = float(np.interp(t, tt, xs)); cy = float(np.interp(t, tt, ys))
        y0 = min(cy - h * 0.62, sh['floor'] + 20 - h)
        return cx, y0, w
    return cam

# ------------------------------------------------------------------ séquence de vote
TILES = [  # (source, t0, t1, cx, y0, w) : boucle de chaque ennemi
    ('scar', 0.0, 1.2, None, 273, 280),
    ('duel', 2.2, 3.4, 900, 160, 460),
    ('fa', 0.85, 2.05, 720, 260, 340),
    ('boss', 22.2, 23.6, 700, -10, 520),
]
def tile_track(i, t):
    if i == 0:   # le Scarabraise avance vers la gauche : on le suit
        return 990
    return TILES[i][3]

def load_tiles(TW, TH):
    tiles = []
    for i, (s, t0, t1, cx, y0, w) in enumerate(TILES):
        S = source(s); S.load(t0, t1); fr = []
        for k in range(int((t1 - t0) * 60)):
            t = t0 + k / 60
            img, rt = S.at(t)
            im = crop_frame(img, S.allowed, tile_track(i, rt - t0), y0, w, (TW, TH))
            fr.append(im.convert('RGBA'))
        tiles.append(fr)
    return tiles

def vote_frame(f, tiles, logo):
    k = f - VOTE_START
    bg = Image.new('RGBA', (OW, OH), (28, 26, 33, 255))
    items = []
    h1 = fit(lambda s: multi([(t, C2[c]) for t, c in TXT['h1']], FT['bold'](s), off=(0, 8)), 96)
    items.append(dict(img=h1, x=LX - 24, y=262, a=0, e=10 ** 6, anim='pop'))
    TW, TH, GX, GY = 402, 420, 26, 26
    x0s = [LX - 6, LX - 6 + TW + GX]; y0 = 420
    nf = ImageFont.truetype(f'{FONTS}/Archivo-800.ttf', 34)
    for i in range(4):
        ap = 12 + i * 15
        if k < ap: continue
        p = ease_out_back((k - ap) / 9.0, 1.4)
        cx, cy = x0s[i % 2], y0 + (i // 2) * (TH + GY)
        tile = tiles[i][(k + i * 17) % len(tiles[i])]
        s = 0.8 + 0.2 * p; tw, th = int(TW * s), int(TH * s)
        t2 = tile.resize((tw, th), Image.BICUBIC) if s != 1 else tile
        A = clamp((k - ap) / 4.0)
        fr = Image.new('RGBA', (tw + 8, th + 8), (0, 0, 0, 255)); fr.alpha_composite(t2, (0, 0))
        badge = sticker(str(i + 1), FT['black'](48), INK, GOLD, padx=16, pady=12); fr.alpha_composite(badge, (14, 14))
        name = TXT['names'][i] if len(TXT['names'][i]) < 14 else TXT['names'][i].split(' ')[0]
        nl = text_layer(name, nf, off=(0, 4), pad=6); fr.alpha_composite(nl, (14, th - nl.height - 8))
        if A < 1:
            al = np.array(fr.getchannel('A'), np.float32) * A; fr.putalpha(Image.fromarray(al.astype(np.uint8)))
        bg.alpha_composite(fr, (int(cx + (TW - tw) / 2), int(cy + (TH - th) / 2)))
    ybot = y0 + 2 * (TH + GY) + 10
    c1 = fit(lambda s: multi([(t, C2[c]) for t, c in TXT['c1']], FT['bold'](s), off=(0, 8)), 84)
    items.append(dict(img=c1, x=LX - 24, y=ybot, a=b(3.5), e=b(8), anim='pop'))
    c2 = fit(lambda s: multi([(t, C2[c]) for t, c in TXT['c2']], FT['bold'](s), off=(0, 8)), 84)
    items.append(dict(img=c2, x=LX - 24, y=ybot, a=b(8), e=10 ** 6, anim='pop'))
    for it in items: place(bg, it, k)
    if b(3.5) + 4 <= k < b(8):
        ax = LX - 24 + 24 + c1.width - 4; ay = ybot + 34; bob = 6 * math.sin(k / 6.0)
        pts = [(ax, ay + bob), (ax + 34, ay + bob), (ax + 34, ay + 30 + bob), (ax + 50, ay + 30 + bob), (ax + 17, ay + 62 + bob), (ax - 16, ay + 30 + bob), (ax, ay + 30 + bob)]
        d2 = ImageDraw.Draw(bg); d2.polygon([(x, y + 6) for x, y in pts], fill=INK + (255,)); d2.polygon(pts, fill=GOLD + (255,))
    if k >= b(8.5):
        p = ease_out_cubic((k - b(8.5)) / 10.0)
        lg = with_shadow(logo.resize((logo.width * 5, logo.height * 5), Image.NEAREST), (0, 5), INK)
        if p < 1:
            al = np.array(lg.getchannel('A'), np.float32) * p; lg = lg.copy(); lg.putalpha(Image.fromarray(al.astype(np.uint8)))
        bg.alpha_composite(lg, (LX - 6, int(160 - 20 * (1 - p))))
    return bg

# ------------------------------------------------------------------ boucle
def shake_at(f, events):
    dx = dy = 0.0
    for t0, amp, dur in events:
        k = f - t0
        if 0 <= k < dur:
            d = (1 - k / dur) ** 2; dx += amp * d * math.sin(k * 2.7 + t0); dy += amp * d * math.cos(k * 3.3 + t0 * 0.7)
    return dx, dy

def main():
    global FLOOR
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--stills', default=''); ap.add_argument('--crf', default='14')
    A = ap.parse_args()
    stills = sorted(int(x) for x in A.stills.split(',') if x)
    items = build_text_items(); vig = vignette()
    logo = Image.open(LOGO).convert('RGBA')
    tiles = None
    ev = sfx_events()
    shakes = [(int(f), 7.0 if k == 'impact' else 4.0, 18) for f, k, g in ev if k in ('impact', 'boom')] + \
             [(int(f), 2.0, 8) for f, k, g in ev if k in ('slash', 'crack')]
    flashes = []   # le jeu fait déjà son propre éclair blanc
    proc = None
    if not stills:
        proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                                 '-c:v', 'libx264', '-preset', 'slow', '-crf', A.crf, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
                                 '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', A.out], stdin=subprocess.PIPE)
    want = stills or list(range(TOTAL))
    cams = {}
    for f in want:
        if f >= VOTE_START:
            if tiles is None: tiles = load_tiles(402, 420)
            canvas = vote_frame(f, tiles, logo)
        else:
            a, e, sh = [s for s in shot_starts() if s[0] <= f < s[1]][0]
            k = f - a; t = src_time(sh, k); S = source(sh['src'])
            if isinstance(S, Video):
                ts = [src_time(sh, j) for j in range(e - a)]; S.load(min(ts), max(ts))
            img, rt = S.at(t)
            if sh.get('full'):
                im = Image.fromarray(img).convert('RGBA')
            else:
                if sh.get('track'):
                    if sh['name'] not in cams: cams[sh['name']] = tracked_cam(sh)
                    cx, y0, w = cams[sh['name']](rt)
                elif sh.get('seqtrack'):
                    cx, y0, w = S.cx(rt), sh['y0'], sh['w']
                else:
                    cx, y0, w = cam_at(sh['cam'], rt)
                dx, dy = shake_at(f, shakes)
                allowed = S.allowed or (0, 0, img.shape[1], img.shape[0])
                FLOOR = np.array([78, 79, 83], np.float32) if sh['src'] == 'b' else None
                im = crop_frame(img, allowed, cx + dx * w / OW, y0 + dy * w / OW, w).convert('RGBA')
                arr = np.asarray(im.convert('RGB'), np.float32) * vig
                for fl in flashes:
                    if 0 <= f - fl < 10:
                        wgt = (1 - (f - fl) / 10) ** 2 * 0.85; arr = arr * (1 - wgt) + 255 * wgt
                im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert('RGBA')
            canvas = im
            for it in items: place(canvas, it, f)
        rgb = canvas.convert('RGB')
        if stills: rgb.save(f'{A.out}_{f:04d}.png')
        else: proc.stdin.write(rgb.tobytes())
        if f % 120 == 0: print('image', f, '/', TOTAL, flush=True)
    if proc: proc.stdin.close(); proc.wait()

if __name__ == '__main__':
    main()
