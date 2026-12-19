"""Planche d'échelles d'un nouvel adversaire, à côté de l'héroïne et du Fauche-Astre, en 720p.

Le jeu est capturé tel qu'il s'affiche en 1280 × 720 (vue de 360 px : deux points
d'écran par pixel de l'héroïne). Chaque option pose l'image de repos de l'adversaire
sur le sol, avec sa propre taille de pixel.

  python echelles.py faucheastre    écrit ../output/echelles-faucheastre.png
"""
from pathlib import Path
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'output'
FONT = HERE / 'polices' / 'DejaVuSans-Bold.ttf'
FONT_R = HERE / 'polices' / 'DejaVuSans.ttf'
K = 2            # points d'écran par pixel de l'héroïne, en 720p
FLOOR = 542      # haut du sol à l'écran
BX = 470         # repère (Fauche-Astre), à gauche de l'héroïne, loin des blocs du décor


def capture():
    from playwright.sync_api import sync_playwright
    from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
    from functools import partial
    from threading import Thread

    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(OUT))) as srv:
        Thread(target=srv.serve_forever, daemon=True).start()
        with sync_playwright() as pw:
            exe = os.getenv('CHROMIUM') or next((p for p in ['/opt/pw-browsers/chromium'] if Path(p).exists()), None)
            br = pw.chromium.launch(executable_path=exe, args=['--no-sandbox'])
            p = br.new_page(viewport={'width': 1280, 'height': 720})
            p.goto(f'http://127.0.0.1:{srv.server_port}/')
            p.wait_for_function('last>0')
            p.wait_for_timeout(2500)
            shot = p.screenshot()
            br.close()
        srv.shutdown()
    import io
    return Image.open(io.BytesIO(shot)).convert('RGBA')


def trim(im):
    a = np.asarray(im)[..., 3]
    ys, xs = np.nonzero(a)
    return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def repere(name='bastion'):
    """V68 : le repère de taille est une créature à ×1 déjà en jeu (le Bretteur est retiré)."""
    m = json.loads((HERE / f'{name}.json').read_text())
    sheet = Image.open(HERE / f'{name}.png')
    return trim(sheet.crop((0, 0, m['w'], m['h'])))


def reduce(im, f):
    """Aperçu d'un redessin à une résolution plus faible : couleur dominante de chaque bloc."""
    a = np.asarray(im)
    H, W = a.shape[:2]
    h, w = int(round(H * f)), int(round(W * f))
    out = np.zeros((h, w, 4), np.uint8)
    for j in range(h):
        for i in range(w):
            blk = a[int(j / f):max(int((j + 1) / f), int(j / f) + 1), int(i / f):max(int((i + 1) / f), int(i / f) + 1)].reshape(-1, 4)
            full = len(blk)
            blk = blk[blk[:, 3] > 0]
            if len(blk) * 2 >= full:
                v, n = np.unique(blk, axis=0, return_counts=True)
                out[j, i] = v[n.argmax()]
    return Image.fromarray(out, 'RGBA')


def panel(bg, foe, s, title, note, hero_h=68, ref='bastion', ref_label='Bastion', foe_label='Fauche-Astre'):
    p = bg.copy()
    d = ImageDraw.Draw(p)
    x = 760
    b = repere(ref)
    bw, bh = b.size
    bb = b.resize((int(bw * K), int(bh * K)), Image.NEAREST)
    p.alpha_composite(bb, (BX - bb.width // 2, FLOOR - bb.height))
    fw, fh = foe.size
    ff = foe.resize((int(round(fw * s * K)), int(round(fh * s * K))), Image.NEAREST)
    p.alpha_composite(ff, (x - ff.width // 2, FLOOR - ff.height))
    f = ImageFont.truetype(str(FONT), 30)
    fr = ImageFont.truetype(str(FONT_R), 22)
    d.rectangle((0, 0, p.width, 62), fill=(34, 35, 38, 255))
    d.text((20, 14), title, font=f, fill=(245, 245, 245, 255))
    d.rectangle((0, p.height - 64, p.width, p.height), fill=(84, 85, 88, 255))
    d.text((20, p.height - 48), note, font=fr, fill=(240, 240, 240, 255))
    fs = ImageFont.truetype(str(FONT_R), 18)
    d.text((BX - 40, FLOOR + 8), ref_label, font=fs, fill=(235, 235, 235, 255))
    d.text((x - 50, FLOOR + 8), foe_label, font=fs, fill=(235, 235, 235, 255))
    d.text((600, FLOOR + 8), 'héroïne', font=fs, fill=(235, 235, 235, 255))
    return p


def faucheastre():
    m = json.loads((HERE / 'faucheastre.json').read_text())
    sheet = Image.open(HERE / 'faucheastre.png')
    idle = trim(sheet.crop((0, 0, m['w'], m['h'])))
    w, h = idle.size
    bg = capture()
    hero = 68
    small = reduce(idle, 2 / 3)
    opts = [
        (idle, 1, 'A · ×1, pixels de l’héroïne (dessin intact)', w, h),
        (idle, 1.5, 'B · ×1,5, pixels des autres adversaires', w, h),
        (small, 1.5, 'C · ×1,5 sur un dessin réduit aux 2/3', *small.size),
        (idle, 2, 'D · ×2, trop grand', w, h),
    ]
    panels = []
    for im, s, title, pw_, ph_ in opts:
        H = ph_ * s
        note = (f'Héroïne {hero} px · Fauche-Astre {pw_} × {ph_} pixels, {round(pw_ * s)} × {round(H)} px, '
                f'soit {round(100 * H / hero)} % de sa hauteur · Bastion 56 px · cadre 720p')
        panels.append(panel(bg, im, s, title, note))
    W, H = panels[0].size
    out = Image.new('RGBA', (W * 2 + 20, H * 2 + 20), (30, 31, 34, 255))
    for n, p in enumerate(panels):
        out.alpha_composite(p, ((n % 2) * (W + 20), (n // 2) * (H + 20)))
    out.convert('RGB').save(OUT / 'echelles-faucheastre.png')
    print('écrit', OUT / 'echelles-faucheastre.png', idle.size, small.size)


def bastion():
    """V66 : le Bastion (76 × 56) à ×1, à côté de l'héroïne et du Fauche-Astre (98 px)."""
    def first(name):
        m = json.loads((HERE / f'{name}.json').read_text()); sh = Image.open(HERE / f'{name}.png')
        return trim(sh.crop((0, 0, m['w'], m['h'])))
    ba, fa = first('bastion'), first('faucheastre')
    p = capture()
    d = ImageDraw.Draw(p)
    for im, x, label in ((fa, 470, 'Fauche-Astre 98 px'), (ba, 790, 'Bastion 76 × 56 px')):
        big = im.resize((im.width * K, im.height * K), Image.NEAREST)
        p.alpha_composite(big, (x - big.width // 2, FLOOR - big.height))
        d.text((x - 60, FLOOR + 8), label, font=ImageFont.truetype(str(FONT_R), 18), fill=(235, 235, 235, 255))
    d.text((590, FLOOR + 8), 'héroïne 68 px', font=ImageFont.truetype(str(FONT_R), 18), fill=(235, 235, 235, 255))
    d.rectangle((0, 0, p.width, 62), fill=(34, 35, 38, 255))
    d.text((20, 14), 'Bastion à ×1 (pixels de l’héroïne), 76 × 56 pixels · cadre 720p', font=ImageFont.truetype(str(FONT), 28), fill=(245, 245, 245, 255))
    p.convert('RGB').save(OUT / 'echelles-bastion.png')
    print('écrit', OUT / 'echelles-bastion.png')


if __name__ == '__main__':
    {'faucheastre': faucheastre, 'bastion': bastion}[sys.argv[1]]()
