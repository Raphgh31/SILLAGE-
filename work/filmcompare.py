"""Comparatif du GIF de référence et du boss en jeu, côte à côte.

Servir output sur le port 3000 (ou SILLAGE_URL), puis : python filmcompare.py
Le jeu est rendu à l'échelle 2 (un pixel du GIF = 4 pixels d'écran, comme le
GIF agrandi 4/3). Les pierres sont coupées pour laisser le boss seul. Le film
montre un cycle à vitesse réelle, puis le même au quart de la vitesse.
"""
import os, base64, io, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
import boss as source

OUT = Path(__file__).resolve().parents[1] / 'output' / 'comparatif-boss-v57.mp4'
meta = __import__('json').load(open('boss.json'))
N = source.native_frames()
_, _, (l, t, r, b), _, _ = source.extract()
Z = 4
W, H = (r - l) * Z, (b - t) * Z
font = ImageFont.truetype(str(Path(__file__).with_name('polices') / 'DejaVuSans.ttf'), 22)

def gif_frame(i):
    a = np.clip(N[i, t:b, l:r].round(), 0, 255).astype(np.uint8)
    return Image.fromarray(a).resize((W, H), Image.NEAREST)

frames = []
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None, args=['--no-sandbox'])
    p = br.new_page(viewport={'width': 1600, 'height': 928})
    p.goto(os.getenv('SILLAGE_URL', 'http://127.0.0.1:3000') + '/?boss')
    p.wait_for_function('last>0')
    p.evaluate("""()=>{
     window.requestAnimationFrame=()=>0
     resetRoom();px=cam=2420;rain=()=>{}
     // Lévitation figée pour superposer exactement les deux images.
     bossBob=()=>0
     window.grab=()=>{
      for(let n=0;n<4;n++)tick(1/240)
      render()
      const ox=wide/2-cam+quake[0],oy=VIEW*.75-base+quake[1]
      const x=Math.round((ox+BX-BOSS.anchor[0]*BP)*scale),y=Math.round((oy+BY-BOSS.anchor[1]*BP)*scale)
      return [document.querySelector('canvas').toDataURL('image/png').split(',')[1],x,y,boss.state,boss.clock]
     }
    }""")
    assert abs(p.evaluate('scale') - 2) < 1e-9
    # Attente au repos puis un cycle complet.
    while True:
        data, x, y, state, clock = p.evaluate('grab()')
        if state == 'cast' and clock > 0:
            break
    for k in range(int(4.9 * 60)):
        data, x, y, state, clock = p.evaluate('grab()')
        game = Image.open(io.BytesIO(base64.b64decode(data))).convert('RGB').crop((x, y, x + W, y + H))
        i = min(meta['frames'] - 1, int(clock * 1000 // meta['ms'])) if state == 'cast' else 0
        frames.append((gif_frame(i), game, i))
    br.close()

def compose(ref, game, i, slow):
    pad = 24
    canvas = Image.new('RGB', (W * 2 + pad * 3, H + 104), (40, 40, 42))
    canvas.paste(ref, (pad, 60))
    canvas.paste(game, (W + pad * 2, 60))
    d = ImageDraw.Draw(canvas)
    d.text((pad, 18), 'GIF de référence', fill=(240, 240, 236), font=font)
    d.text((W + pad * 2, 18), 'En jeu · V57', fill=(240, 240, 236), font=font)
    d.text((pad, H + 66), f'image {i + 1:02d}/77' + ('   ·   ralenti ×0,25' if slow else '   ·   vitesse réelle') + '   ·   le sol et le reflet du GIF ne sont pas repris', fill=(180, 180, 176), font=font)
    return canvas

proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', '60', '-i', '-',
                         '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-pix_fmt', 'yuv420p', '-crf', '14',
                         '-movflags', '+faststart', str(OUT)], stdin=subprocess.PIPE)
for slow in (False, True):
    for ref, game, i in frames:
        buf = io.BytesIO()
        compose(ref, game, i, slow).save(buf, 'PNG')
        for _ in range(4 if slow else 1):
            proc.stdin.write(buf.getvalue())
proc.stdin.close()
assert proc.wait() == 0
# Écart mesuré sur les images communes, hors voile plein écran.
band = (source.BAND - t) * Z
diffs = [np.abs(np.asarray(g, int)[:band] - np.asarray(r, int)[:band]).max(-1).mean() for r, g, i in frames if str(i) not in meta['veil']]
print(OUT, 'écart moyen par pixel', round(float(np.mean(diffs)), 2))
