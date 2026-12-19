"""Sillage · Reel « Évolution » : rendu 1080×1920, 60 i/s.
Chaque image de jeu capturée (360×640 points du canvas, 2 points par pixel de l'héroïne) est
agrandie ×3 au plus proche voisin : un pixel de l'héroïne = 6 pixels de la vidéo, dans tous les plans.
usage : python3 render.py captures sortie.mp4 [--stills 0,180,...]
"""
import os, sys, json, math, argparse, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edl
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, 'polices')
LOGO = os.path.join(HERE, 'logo.png')
FPS, OW, OH, UP = edl.FPS, 1080, 1920, 3
GOLD = (242, 196, 109); INK = (33, 21, 34); WHITE = (255, 250, 242)
LX, TOP = 84, 300                       # textes : y entre 230 et 1580, x < 920
MID = 860                               # bande de gauche à mi-hauteur : ni le saut, ni les arcs, ni les traînées n'y passent
def font(n, s): return ImageFont.truetype(f'{FONTS}/{n}.ttf', s)
BLACK = lambda s: font('ArchivoBlack', s); BOLD = lambda s: font('Archivo-800', s); ITAL = lambda s: font('Archivo-800i', s)
def clamp(x, a=0.0, c=1.0): return max(a, min(c, x))
def ease_out_cubic(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_out_back(x, s=2.0): x = clamp(x) - 1; return x * x * ((s + 1) * x + s) + 1

def text_layer(text, fnt, fill=WHITE, shadow=INK, off=(0, 8), pad=24, tracking=0):
    """texte avec ombre portée nette (prune), sans flou."""
    widths = [fnt.getlength(c) for c in text]
    tw = int(sum(widths) + tracking * (len(text) - 1))
    asc, desc = fnt.getmetrics()
    im = Image.new('RGBA', (tw + pad * 2 + off[0], asc + desc + pad * 2 + off[1]), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def put(x, y, col):
        for c, w in zip(text, widths): d.text((x, y), c, font=fnt, fill=col); x += w + tracking
    if shadow is not None: put(pad + off[0], pad + off[1], shadow)
    put(pad, pad, fill)
    return im
def row(parts):
    pad = 24; out = Image.new('RGBA', (sum(i.width - 2 * pad for i in parts) + 2 * pad, max(i.height for i in parts)), (0, 0, 0, 0)); x = 0
    for i in parts: out.alpha_composite(i, (x, out.height - i.height)); x += i.width - 2 * pad
    return out
def sticker(text, fnt, fg, bg, padx=22, pady=14, tracking=2, shadow=(0, 8)):
    widths = [fnt.getlength(c) for c in text]; tw = int(sum(widths) + tracking * (len(text) - 1))
    bb = fnt.getbbox('Ay'); th = bb[3] - bb[1]
    im = Image.new('RGBA', (tw + padx * 2, th + pady * 2), bg + (255,)); d = ImageDraw.Draw(im); x = padx
    for c, w in zip(text, widths): d.text((x, pady - bb[1]), c, font=fnt, fill=fg); x += w + tracking
    out = Image.new('RGBA', (im.width + shadow[0], im.height + shadow[1]), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, INK + (255,)); out.alpha_composite(sh, shadow); out.alpha_composite(im, (0, 0)); return out

# ---------------------------------------------------------------- compteur de versions
SLOTS = [(s['a'], int(s['label'])) for s in edl.SHOTS if s['name'][0] in 'ABNC']
def roll_numbers(a, b, f0, f1):
    """défilement des versions a..b (exclues) entre les images f0 et f1. Seulement là où ces
    versions font exactement le même pas de course que la prise affichée (vérifié au pixel)."""
    nums = list(range(a + 1, b)); out = {}
    for f in range(f0, f1):
        out[f] = nums[min(len(nums) - 1, int((f - f0) / (f1 - f0) * len(nums)))]
    return out
ROLL = {}
ROLL.update(roll_numbers(1, 21, 168, 180))     # V2 à V20 : course identique à la V1
ROLL.update(roll_numbers(21, 38, 232, 240))    # V22 à V37 : course identique à la V21
ROLL.update(roll_numbers(44, 55, 412, 420))    # V45 à V54 : course identique à la V44
def version_at(f):
    if f in ROLL: return ROLL[f], True
    v = None
    for a, n in SLOTS:
        if f >= a: v = n
    return v, False

_num_cache = {}
def counter_img(n):
    if n not in _num_cache:
        _num_cache[n] = row([text_layer('v', BLACK(118), fill=WHITE, off=(0, 9)), text_layer(str(n), BLACK(170), fill=GOLD, off=(0, 11))])
    return _num_cache[n]

# ---------------------------------------------------------------- textes fixes
T_DAY = text_layer('day 1', BLACK(150), fill=GOLD, off=(0, 11))
T_OF = text_layer('of my game', BOLD(76), off=(0, 8))
T_TODAY = text_layer('today', ITAL(84), off=(0, 8))
S_DAY1 = sticker('day 1', BLACK(64), INK, GOLD)
S_NOW = sticker('today', BLACK(64), INK, GOLD)
T_FOL1 = text_layer('follow to join', BOLD(88), off=(0, 9))
T_FOL2 = text_layer('the adventure', BLACK(104), fill=GOLD, off=(0, 10))

def place(canvas, img, x, y, k, anim='pop', rem=99):
    alpha, scale = 1.0, 1.0
    if anim == 'pop':
        p = k / 7.0; alpha = clamp(k / 3.0); scale = 0.86 + 0.14 * ease_out_back(p); y += (1 - ease_out_cubic(p)) * 18
    elif anim == 'bump':                         # changement de version : petit rebond
        scale = 1.0 + 0.12 * (1 - ease_out_cubic(k / 6.0))
    if rem < 4: alpha *= rem / 4.0
    if scale != 1.0:
        w, h = img.size; img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.BICUBIC)
        y -= (img.height - h) * 0.5
    if alpha < 1.0:
        img = img.copy(); A = np.asarray(img.getchannel('A'), np.float32) * alpha; img.putalpha(Image.fromarray(A.astype(np.uint8)))
    canvas.alpha_composite(img, (int(round(x)), int(round(y))))

def overlays(canvas, f, logo):
    A, B, N, C, D, E = (edl.SECTIONS[k] for k in 'ABNCDE')
    if f < 168:
        place(canvas, T_DAY, LX - 24, MID - 40, f + 7, rem=168 - f)
        place(canvas, T_OF, LX - 20, MID + 150, f + 7, rem=168 - f)
    elif f < C[1]:
        n, rolling = version_at(f)
        start = max(a for a, _ in SLOTS if a <= f)
        k = 99 if rolling or f < A[1] else f - start
        img = counter_img(n)
        if N[0] <= f < N[1]:
            # ennemis : l'héroïne est à gauche et saute haut → compteur en haut à droite (bord droit x = 920)
            place(canvas, img, 920 + 24 - img.width, TOP - 70, k, anim='bump')
        else:
            place(canvas, img, LX - 24, MID - 50, k, anim='bump')
        if f >= C[0]:
            place(canvas, T_TODAY, LX - 18, MID + 170, f - C[0], rem=C[1] - f)
    elif f < D[1]:
        k = f - D[0]
        place(canvas, S_DAY1, 40, 232, k, rem=D[1] - f)
        place(canvas, S_NOW, 540 + 40, 232, k, rem=D[1] - f)
    else:
        k = f - E[0]
        lg = logo.resize((logo.width * 8, logo.height * 8), Image.NEAREST)
        sh = Image.new('RGBA', (lg.width, lg.height + 8), (0, 0, 0, 0)); ink = Image.new('RGBA', lg.size, INK + (255,)); ink.putalpha(lg.getchannel('A'))
        sh.alpha_composite(ink, (0, 8)); sh.alpha_composite(lg, (0, 0))
        place(canvas, sh, LX, TOP - 40, k)
        place(canvas, T_FOL1, LX - 24, TOP + 120, k - 6)
        place(canvas, T_FOL2, LX - 24, TOP + 220, k - 12)

# ---------------------------------------------------------------- image de jeu
def vignette():
    y, x = np.mgrid[0:OH, 0:OW].astype(np.float32)
    r = np.sqrt(((x - OW / 2) / (OW * 0.75)) ** 2 + ((y - OH * 0.55) / (OH * 0.72)) ** 2)
    return (1 - 0.16 * np.clip(r - 0.35, 0, 1) ** 1.6)[..., None]
VIG = None
def shot_frame(root, name, g):
    return Image.open(f'{root}/{name}/{g:04d}.png').convert('RGB')
def game_image(root, f):
    D = edl.SECTIONS['D']
    if D[0] <= f < D[1]:
        out = Image.new('RGB', (OW, OH))
        for i, nm in enumerate(['D_v1', 'D_v67']):
            im = shot_frame(root, nm, f).crop((110, 0, 290, 640)).resize((540, OH), Image.NEAREST)   # colonne centrée sur l'héroïne (HX = 20)
            out.paste(im, (i * 540, 0))
        d = ImageDraw.Draw(out); d.rectangle((536, 0, 543, OH), fill=INK)
        return out
    sh = [s for s in edl.SHOTS if s['name'][0] in 'ABNCE' and s['a'] <= f < s['e']][0]
    return shot_frame(root, sh['name'], f).resize((OW, OH), Image.NEAREST)

# ---------------------------------------------------------------- bruitages (images)
# temps forts des ennemis, placés à l'œil sur les planches (image globale, bruitage, gain)
ENEMY_FX = [(488, 'boom', 0.8), (506, 'impact', 0.7), (514, 'impact', 0.55),      # Gardien : colère, météores
            (556, 'slash', 1.0), (559, 'crack', 0.5),                              # Bretteur : grand coup
            (606, 'swoosh', 0.7), (622, 'dash', 0.9),                              # Scarabraise : charge
            (664, 'slash', 1.0),                                                   # Fauche-Astre : fauchage
            (726, 'swoosh', 0.9), (744, 'crack', 0.6)]                             # Bastion : charge
def sfx_events(root):
    ev = list(ENEMY_FX)
    used = [s for s in edl.SHOTS if s['name'] != 'D_v1']
    for s in used:
        meta = json.load(open(f"{root}/{s['name']}/meta.json"))
        for i, m in enumerate(meta):
            g = m['g']
            if (i and not m['ground'] and meta[i - 1]['ground']) or (i == 0 and not m['ground']): ev.append((g, 'jump', 1.0))
            if i and m['ground'] and not meta[i - 1]['ground']: ev.append((g, 'land', 1.0))
            if 'step' in m['fx'] and m['ground'] and m['mode'] == 'run': ev.append((g, 'step', 0.55))
            if 'slash' in m['fx']: ev.append((g, 'slash', 1.0))
        if s.get('salto') is not None: ev.append((s['salto'] + 4, 'swish', 0.9))
        dd = s.get('dash'); dd = dd if isinstance(dd, tuple) else (dd,)
        for g in dd:
            if g is not None and s['a'] <= g < s['e']: ev.append((g, 'dash', 1.0))
        if s.get('fury') is not None and s['a'] <= s['fury'] < s['e']: ev.append((s['fury'], 'fury', 1.0))
    last = None
    for f in sorted(ROLL):
        if ROLL[f] != last: ev.append((f, 'tick', 0.5)); last = ROLL[f]
    return sorted(ev)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('root'); ap.add_argument('out'); ap.add_argument('--stills', default=''); ap.add_argument('--crf', default='14')
    ap.add_argument('--events', default='')
    A = ap.parse_args()
    if A.events:
        json.dump(sfx_events(A.root), open(A.events, 'w')); print('bruitages', A.events); return
    global VIG
    VIG = vignette(); logo = Image.open(LOGO).convert('RGBA')
    stills = [int(x) for x in A.stills.split(',') if x]
    proc = None
    if not stills:
        proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                                 '-c:v', 'libx264', '-preset', 'slow', '-crf', A.crf, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
                                 '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', A.out], stdin=subprocess.PIPE)
    for f in (stills or range(edl.TOTAL)):
        im = game_image(A.root, f)
        arr = np.asarray(im, np.float32) * VIG
        canvas = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert('RGBA')
        overlays(canvas, f, logo)
        rgb = canvas.convert('RGB')
        if stills: rgb.save(f'{A.out}_{f:04d}.png')
        else: proc.stdin.write(rgb.tobytes())
        if f % 240 == 0: print('image', f, '/', edl.TOTAL, flush=True)
    if proc: proc.stdin.close(); proc.wait()

if __name__ == '__main__':
    main()
