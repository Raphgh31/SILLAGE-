"""Rendu image du Reel « Sillage · Week 1 » (1080x1920, 60 i/s).
usage : python3 render.py out.mp4 [--from F --to F] [--stills f1,f2,...]
"""
import sys, json, math, subprocess, argparse, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0, os.path.dirname(__file__))
import edl
from edl import FPS, BEAT, b, GOLD, CORAL, INK, WHITE

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('PROMO_DIR', os.path.join(HERE, 'travail'))   # dossier de travail (non versionné)
SRC = os.environ.get('PROMO_SRC', f'{ROOT}/gameplay.mp4')
F = os.path.join(HERE, 'polices')
LOGO = os.path.join(HERE, '..', '..', '..', 'work', 'logo.png')
OW, OH = 1080, 1920
SW, SH = 1280, 708
UP = 4

def font(name, size): return ImageFont.truetype(f'{F}/{name}.ttf', size)

track = json.load(open(f'{HERE}/track.json'))
PTS = np.array([float(x.strip().strip(',')) for x in open(f'{HERE}/pts.txt') if x.strip()])
def real_index(t):
    return int(np.searchsorted(PTS, t + 1e-4, 'right') - 1)
TX = np.array([t[0] for t in track]); TY = np.array([t[1] for t in track])

# ---------- utilitaires d'animation
def clamp(x, a=0.0, c=1.0): return max(a, min(c, x))
def ease_out_cubic(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in_out(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease_out_back(x, s=1.7):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1
def ease_in_quad(x): x = clamp(x); return x * x

# ---------- décodage des plans
def decode(f0, f1):
    """Images source f0..f1 incluses (index d'image à 60 i/s)."""
    n = f1 - f0 + 1
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{max(0, f0 / FPS - 1.0):.4f}', '-i', SRC,
           '-vf', f"select='gte(n\\,{f0 - max(0, int(round((f0 / FPS - 1.0) * FPS))) if f0 / FPS > 1.0 else f0})',setpts=N/{FPS}/TB",
           '-frames:v', str(n), '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, SH, SW, 3)
    assert len(a) == n, (len(a), n, f0, f1)
    return a

def decode_exact(f0, f1):
    # décodage depuis le début : lent mais exact à l'image près
    n = f1 - f0 + 1
    cmd = ['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f"select='between(n\\,{f0}\\,{f1})'",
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
    if sh['name'] == 'build': return z0 + (z1 - z0) * ease_in_quad(k / (n - 1))
    if sh['name'] == 'fury': return z0 + (z1 - z0) * ease_out_cubic(k / 26)
    return z0 + (z1 - z0) * (k / (n - 1))

def camera_path(sh):
    """Trajectoire lissée (x, y du perso) sur les images source couvertes par le plan, avec marge."""
    n = sum(s[2] for s in sh['segs'])
    ts = [edl.src_time(sh, k) for k in range(n)]
    f0 = max(0, int(math.floor(min(ts) * FPS)) - 60); f1 = min(len(TX) - 1, int(math.ceil(max(ts) * FPS)) + 60)
    xs = gaussian_filter1d(TX[f0:f1 + 1], sh.get('sx', 9), mode='nearest')
    ys = gaussian_filter1d(TY[f0:f1 + 1], sh.get('sy', 16), mode='nearest')
    def at(t):
        u = t * FPS - f0; i = int(math.floor(u)); fr = u - i
        i = max(0, min(len(xs) - 2, i))
        return xs[i] * (1 - fr) + xs[i + 1] * fr, ys[i] * (1 - fr) + ys[i + 1] * fr
    return at

VIG = None
def vignette():
    global VIG
    if VIG is None:
        y, x = np.mgrid[0:OH, 0:OW].astype(np.float32)
        d = np.sqrt(((x - OW / 2) / (OW * 0.62)) ** 2 + ((y - OH * 0.52) / (OH * 0.62)) ** 2)
        VIG = (1 - 0.13 * np.clip(d - 0.55, 0, 1) ** 1.6 / 0.45 ** 1.6).clip(0.85, 1)[..., None]
    return VIG

def frame_crop(img, cx, cy, zoom, ty, lead):
    h = SH / zoom; w = h * OW / OH
    x0 = cx - w * (0.5 - lead); y0 = cy - h * ty
    x0 = clamp(x0, 0, SW - w); y0 = clamp(y0, 0, SH - h)
    ix0, iy0 = int(math.floor(x0)), int(math.floor(y0))
    ix1, iy1 = min(SW, int(math.ceil(x0 + w)) + 1), min(SH, int(math.ceil(y0 + h)) + 1)
    sub = img[iy0:iy1, ix0:ix1]
    up = np.repeat(np.repeat(sub, UP, 0), UP, 1)
    im = Image.fromarray(up)
    box = ((x0 - ix0) * UP, (y0 - iy0) * UP, (x0 - ix0 + w) * UP, (y0 - iy0 + h) * UP)
    return im.resize((OW, OH), Image.BOX, box=box)

# ---------- typographie
def text_layer(text, fnt, fill=WHITE, shadow=INK, off=(0, 7), stroke=0, tracking=0, pad=24):
    """Texte avec ombre portée nette (façon pixel)."""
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
    """Une ligne en plusieurs couleurs : [(texte, couleur), ...]"""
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
    asc, desc = fnt.getmetrics()
    bb = fnt.getbbox('A')
    th = bb[3] - bb[1]
    im = Image.new('RGBA', (tw + padx * 2, th + pady * 2), bg + (255,)); d = ImageDraw.Draw(im)
    x = padx
    for c, w in zip(text, widths):
        d.text((x, pady - bb[1]), c, font=fnt, fill=fg); x += w + tracking
    return im

def with_shadow(im, off=(8, 8), col=INK):
    out = Image.new('RGBA', (im.width + off[0], im.height + off[1]), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, col + (255,)); sh.putalpha(im.getchannel('A'))
    out.alpha_composite(sh, off); out.alpha_composite(im, (0, 0)); return out

# Pré-rendu des éléments de texte
FT = {
    'black': lambda s: font('ArchivoBlack', s), 'bold': lambda s: font('Archivo-800', s),
    'ital': lambda s: font('Archivo-800i', s), 'pix': lambda s: font('Silkscreen-B', s),
    'pixr': lambda s: font('Silkscreen', s),
}
LX = 84          # marge gauche
TOP = 300        # haut de la zone texte (sous l'interface Instagram)

def colored(line):
    # '*mot*' → or
    parts = []; gold = False
    for i, chunk in enumerate(line.split('*')):
        if chunk: parts.append((chunk, GOLD if gold else WHITE))
        gold = not gold
    return parts

def build_text_items():
    items = []   # chaque item : dict(img, x, y, a, e, anim)
    for T in edl.texts():
        k = T['kind']
        if k == 'title':
            big = multi([('WEEK ', WHITE), ('1', GOLD)], FT['black'](214), off=(0, 12))
            items.append(dict(img=big, x=LX - 30, y=TOP - 40, a=T['a'], e=T['e'], anim='hold0'))
            for i, line in enumerate(['of making my own', 'video game']):
                sub = text_layer(line, FT['bold'](86), off=(0, 8))
                items.append(dict(img=sub, x=LX - 24, y=TOP + 196 + i * 100, a=T['a'], e=T['e'], anim='hold0'))
        elif k == 'aside':
            im = text_layer(T['text'], FT['ital'](58), fill=GOLD, off=(0, 6)).rotate(2.2, resample=Image.BICUBIC, expand=True)
            items.append(dict(img=im, x=LX - 30, y=TOP + 410, a=T['a'], e=T['e'], anim='pop'))
        elif k == 'cap':
            for i, line in enumerate(T['lines']):
                parts = colored(line)
                im = multi(parts, FT['bold'](92), off=(0, 8))
                items.append(dict(img=im, x=LX - 24, y=TOP + i * 108, a=T['a'] + i * T.get('stagger', 8), e=T['e'], anim='pop'))
        elif k == 'label':
            num = sticker(T['num'], FT['pix'](68), INK, GOLD, padx=24, pady=18)
            lab = sticker(T['text'], FT['pix'](68), WHITE, INK, padx=24, pady=18)
            im = Image.new('RGBA', (num.width + lab.width, num.height), (0, 0, 0, 0))
            im.alpha_composite(num, (0, 0)); im.alpha_composite(lab, (num.width, 0))
            items.append(dict(img=with_shadow(im, (0, 8), (0, 0, 0)), x=LX, y=TOP + 10, a=T['a'], e=T['e'], anim='slide'))
        elif k == 'fury':
            im = text_layer('FURY', FT['pix'](236), fill=GOLD, shadow=CORAL, off=(10, 10), tracking=6, pad=30)
            im = with_shadow(im, (0, 10), INK)
            items.append(dict(img=im, x=LX - 34, y=TOP - 50, a=T['a'], e=T['e'], anim='slam'))
        elif k == 'furysub':
            for i, line in enumerate(T['lines']):
                im = text_layer(line, FT['bold'](80), off=(0, 8))
                items.append(dict(img=im, x=LX - 24, y=TOP + 250 + i * 96, a=T['a'] + i * 8, e=T['e'], anim='pop'))
        elif k == 'stat':
            n = text_layer(T['num'], FT['black'](250), fill=GOLD, off=(0, 12))
            t = text_layer(T['text'], FT['bold'](80), off=(0, 8))
            a2 = text_layer(T['aside'], FT['ital'](50), off=(0, 6)).rotate(1.6, resample=Image.BICUBIC, expand=True)
            items.append(dict(img=n, x=LX - 34, y=TOP - 70, a=T['a'], e=T['e'], anim='count', count=int(T['num'])))
            items.append(dict(img=t, x=LX - 24, y=TOP + 210, a=T['a'] + 6, e=T['e'], anim='pop'))
            items.append(dict(img=a2, x=LX - 30, y=TOP + 320, a=T['aside_at'], e=T['e'], anim='pop'))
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
    elif an == 'slam':
        p = k / 9.0; scale = 1.0 + 0.55 * (1 - ease_out_cubic(p)); alpha = clamp(k / 2.0)
    elif an == 'count':
        alpha = clamp(k / 3.0)
        n = int(round(it['count'] * ease_out_cubic(k / 32.0)))
        if n != it['count']:
            img = text_layer(str(n), FT['black'](250), fill=GOLD, off=(0, 12))
    elif an == 'hold0':
        pass
    if rem <= 4 and an != 'hold0':
        alpha *= rem / 4.0
    if f == e - 1 and an == 'hold0':
        alpha = 1.0
    if scale != 1.0:
        w, h = img.size
        img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.BICUBIC)
        x -= (img.width - w) * 0.15; y -= (img.height - h) * 0.5
    if alpha < 1.0:
        img = img.copy(); A = np.array(img.getchannel('A'), np.float32) * alpha
        img.putalpha(Image.fromarray(A.astype(np.uint8)))
    canvas.alpha_composite(img, (int(round(x)), int(round(y))))

# ---------- effets
def shake_at(f, events):
    dx = dy = 0.0
    for t0, amp, dur in events:
        k = f - t0
        if 0 <= k < dur:
            d = (1 - k / dur) ** 2
            dx += amp * d * math.sin(k * 2.7 + t0); dy += amp * d * math.cos(k * 3.3 + t0 * 0.7)
    return dx, dy

# ---------- séquence de vote
def load_idle():
    tiles = []
    for p in range(1, 7):
        fr = []
        for i in range(150):
            im = Image.open(f'{ROOT}/idle/p{p}/{i:03d}.png').convert('RGB')
            fr.append(im)
        tiles.append(fr)
    return tiles

def vote_frame(f, idle, logo):
    k = f - edl.VOTE_START
    bg = Image.new('RGBA', (OW, OH), (28, 26, 33, 255))
    d = ImageDraw.Draw(bg)
    # en-tête
    items = []
    h1 = multi([('help me pick', WHITE)], FT['bold'](92), off=(0, 8))
    h2 = multi([('her ', WHITE), ('colors', GOLD)], FT['bold'](92), off=(0, 8))
    items.append(dict(img=h1, x=LX - 24, y=262, a=0, e=10 ** 6, anim='pop'))
    items.append(dict(img=h2, x=LX - 24, y=370, a=6, e=10 ** 6, anim='pop'))
    # grille 2 x 3
    TW, TH, GX, GY = 404, 292, 26, 26
    x0s = [LX - 6, LX - 6 + TW + GX]; y0 = 540
    for i in range(6):
        ap = 15 + i * 15                     # apparition sur chaque croche
        if k < ap: continue
        p = ease_out_back((k - ap) / 9.0, 1.4)
        cx, cy = x0s[i % 2], y0 + (i // 2) * (TH + GY)
        src = idle[i][(k * 1 + i * 23) % 150]
        # cadrage du perso : la capture fait 240x200, perso vers (120,110)
        crop = src.crop((20, 40, 214, 180))
        tile = crop.resize((crop.width * UP, crop.height * UP), Image.NEAREST).resize((TW, int(TW * crop.height / crop.width)), Image.BOX)
        tile = tile.crop((0, (tile.height - TH) // 2, TW, (tile.height - TH) // 2 + TH)).convert('RGBA')
        s = 0.8 + 0.2 * p
        tw, th = int(TW * s), int(TH * s)
        t2 = tile.resize((tw, th), Image.BICUBIC) if s != 1 else tile
        A = clamp((k - ap) / 4.0)
        frame = Image.new('RGBA', (tw + 8, th + 8), (0, 0, 0, 255))
        frame.alpha_composite(t2, (0, 0))
        badge = sticker(str(i + 1), FT['pix'](52), INK, GOLD, padx=16, pady=10)
        frame.alpha_composite(badge, (14, 14))
        if A < 1:
            al = np.array(frame.getchannel('A'), np.float32) * A; frame.putalpha(Image.fromarray(al.astype(np.uint8)))
        bg.alpha_composite(frame, (int(cx + (TW - tw) / 2), int(cy + (TH - th) / 2)))
    # appel à commenter
    c1 = multi([('comment ', WHITE), ('1 to 6', GOLD)], FT['bold'](80), off=(0, 8))
    items.append(dict(img=c1, x=LX - 24, y=y0 + 3 * (TH + GY) + 8, a=b(4.5), e=b(8.5), anim='pop'))
    c2 = multi([('results in ', WHITE), ('week 2', GOLD)], FT['bold'](80), off=(0, 8))
    items.append(dict(img=c2, x=LX - 24, y=y0 + 3 * (TH + GY) + 8, a=b(8.5), e=10 ** 6, anim='pop'))
    for it in items: place(bg, it, k)
    # flèche dessinée vers les commentaires
    if b(4.5) + 4 <= k < b(8.5):
        ax = LX - 24 + 24 + c1.width - 4; ay = y0 + 3 * (TH + GY) + 40
        bob = 6 * math.sin(k / 6.0)
        pts = [(ax, ay + bob), (ax + 34, ay + bob), (ax + 34, ay + 30 + bob), (ax + 50, ay + 30 + bob), (ax + 17, ay + 62 + bob), (ax - 16, ay + 30 + bob), (ax, ay + 30 + bob)]
        d2 = ImageDraw.Draw(bg)
        d2.polygon([(x + 0, y + 6) for x, y in pts], fill=INK + (255,)); d2.polygon(pts, fill=GOLD + (255,))
    # logo du jeu
    if k >= b(9):
        p = ease_out_cubic((k - b(9)) / 10.0)
        lg = logo.resize((logo.width * 5, logo.height * 5), Image.NEAREST)
        lg = with_shadow(lg, (0, 5), INK)
        A = p
        if A < 1:
            al = np.array(lg.getchannel('A'), np.float32) * A; lg = lg.copy(); lg.putalpha(Image.fromarray(al.astype(np.uint8)))
        bg.alpha_composite(lg, (LX - 6, int(176 - 20 * (1 - p))))
    return bg

# ---------- boucle principale
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('--from', dest='f0', type=int, default=0)
    ap.add_argument('--to', dest='f1', type=int, default=edl.TOTAL)
    ap.add_argument('--stills', default='')
    ap.add_argument('--crf', default='14')
    A = ap.parse_args()
    stills = set(int(x) for x in A.stills.split(',') if x)
    items = build_text_items()
    idle = load_idle()
    logo = Image.open(LOGO).convert('RGBA')
    vig = vignette()
    st = edl.shot_starts()
    # secousses : drop Fury + coups d'épée
    fury0 = [a for a, e, sh in st if sh['name'] == 'fury'][0]
    shakes = [(fury0, 9.0, 22)] + [(int(t), 2.2, 8) for t, kind, g in edl.sfx_events() if kind == 'slash'] \
             + [(int(t), 3.0, 10) for t, kind, g in edl.sfx_events() if kind == 'plant' and g >= 0.95]
    proc = None
    if not stills:
        proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}',
                                 '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', A.crf,
                                 '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                                 '-movflags', '+faststart', A.out], stdin=subprocess.PIPE)
    want = sorted(stills) if stills else list(range(A.f0, A.f1))
    cache = {}
    for f in want:
        if f >= edl.VOTE_START:
            canvas = vote_frame(f, idle, logo)
        else:
            a, e, sh = [s for s in st if s[0] <= f < s[1]][0]
            k = f - a; n = e - a
            if sh['name'] not in cache:
                cache.clear()
                ts = [edl.src_time(sh, j) for j in range(n)]
                fa, fb = real_index(min(ts)), real_index(max(ts))
                cache[sh['name']] = (fa, decode_exact(fa, fb), camera_path(sh))
            fa, frames, cam = cache[sh['name']]
            t = edl.src_time(sh, k)
            r = real_index(t)
            img = frames[r - fa]
            cx, cy = cam(PTS[r])   # caméra calée sur l'instant réel de l'image affichée
            dx, dy = shake_at(f, shakes)
            z = zoom_at(sh, k, n)
            im = frame_crop(img, cx + dx / 4, cy + dy / 4, z, sh['ty'], sh['lead'])
            arr = np.asarray(im, np.float32) * vig
            # flash blanc au drop
            if 0 <= f - fury0 < 10:
                w = (1 - (f - fury0) / 10) ** 2 * 0.9
                arr = arr * (1 - w) + 255 * w
            canvas = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert('RGBA')
            for it in items: place(canvas, it, f)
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
