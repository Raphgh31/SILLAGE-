"""Comparatif du GIF de référence et de l'adversaire en jeu, côte à côte.

Servir output sur le port 3000 (ou SILLAGE_URL), puis :
  python filmcompare.py          Gardien des météores (77 images)
  python filmcompare.py duel     Bretteur (79 images, orientation d'origine)
Le canvas du jeu est à sa résolution propre (un pixel du GIF = un pixel du
jeu) : les deux images sont agrandies ×4 au plus proche voisin. Le film montre
l'animation à vitesse réelle, puis au quart de la vitesse.
"""
import os, sys, base64, io, json, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

DUEL = len(sys.argv) > 1 and sys.argv[1] == 'duel'
if DUEL:
    import duel as source
    meta = json.load(open('duel.json'))
    OUT = Path(__file__).resolve().parents[1] / 'output' / 'comparatif-bretteur-v59.mp4'
    ax, ay = meta['anchor']
    l, t = source.ANCHOR_X - ax, source.FEET - ay
    title = 'Bretteur'
else:
    import boss as source
    meta = json.load(open('boss.json'))
    OUT = Path(__file__).resolve().parents[1] / 'output' / 'comparatif-gardien-v59.mp4'
    _, _, (l, t, _r, _b), _, _ = source.extract()
    title = 'Gardien'
N = source.native_frames()
w, h = meta['w'], meta['h']
Z = 4
W, H = w * Z, h * Z
font = ImageFont.truetype(str(Path(__file__).with_name('polices') / 'DejaVuSans.ttf'), 22)

def gif_frame(i):
    a = np.clip(N[i, t:t + h, l:l + w].round(), 0, 255).astype(np.uint8)
    return Image.fromarray(a).resize((W, H), Image.NEAREST)

frames = []
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None, args=['--no-sandbox'])
    p = br.new_page(viewport={'width': 1600, 'height': 928})
    p.goto(os.getenv('SILLAGE_URL', 'http://127.0.0.1:3000') + ('/?duel' if DUEL else '/?boss'))
    p.wait_for_function('last>0')
    p.evaluate("""(duelMode)=>{
     window.requestAnimationFrame=()=>0
     window.clockFilm=0
     if(duelMode){
      resetRoom();px=3470;cam=4100;duel.x=4100
      window.grab=()=>{
       for(let n=0;n<4;n++){tick(1/240);clockFilm+=1/240}
       const i=Math.min(DUEL.frames-1,Math.floor(clockFilm*1000/DUEL.ms))
       // Orientation d'origine, position fixe : l'image du GIF telle quelle.
       duel.state='guard';duel.wait=99;duel.x=4100;duel.face=1;duel.frame=i;duel.hurt=-1;cam=4100
       render()
       const ox=Math.round(wide/2-cam)+quake[0],oy=Math.round(VIEW*.75-base)+quake[1]
       return [document.querySelector('canvas').toDataURL('image/png').split(',')[1],ox+duel.x-DUEL.anchor[0],oy-DUEL.anchor[1],i,clockFilm<DUEL.frames*DUEL.ms/1000]
      }
     }else{
      resetRoom();px=cam=2420;rain=()=>{}
      bossBob=()=>0
      window.grab=()=>{
       for(let n=0;n<4;n++)tick(1/240)
       render()
       const ox=Math.round(wide/2-cam)+quake[0],oy=Math.round(VIEW*.75-base)+quake[1]
       const i=boss.state==='cast'?Math.min(BOSS.frames-1,Math.floor(boss.clock*1000/BOSS.ms)):0
       return [document.querySelector('canvas').toDataURL('image/png').split(',')[1],ox+BX-BOSS.anchor[0],oy+BY-BOSS.anchor[1],i,boss.state==='cast']
      }
     }
    }""", DUEL)
    if not DUEL:
        while not p.evaluate('grab()')[4]:
            pass
    while True:
        data, x, y, i, going = p.evaluate('grab()')
        if not going:
            break
        game = Image.open(io.BytesIO(base64.b64decode(data))).convert('RGB').crop((x, y, x + w, y + h)).resize((W, H), Image.NEAREST)
        frames.append((gif_frame(i), game, i))
    br.close()

def compose(ref, game, i, slow):
    pad = 24
    canvas = Image.new('RGB', (W * 2 + pad * 3, H + 104), (40, 40, 42))
    canvas.paste(ref, (pad, 60))
    canvas.paste(game, (W + pad * 2, 60))
    d = ImageDraw.Draw(canvas)
    d.text((pad, 18), 'GIF de référence', fill=(240, 240, 236), font=font)
    d.text((W + pad * 2, 18), f'En jeu · V59 · {title}, grille unique', fill=(240, 240, 236), font=font)
    d.text((pad, H + 66), f'image {i + 1:02d}/{meta["frames"]}' + ('   ·   ralenti ×0,25' if slow else '   ·   vitesse réelle') + '   ·   le sol et le reflet du GIF ne sont pas repris', fill=(180, 180, 176), font=font)
    return canvas

proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', '60', '-i', '-',
                         '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-pix_fmt', 'yuv420p', '-preset', 'slow', '-crf', '20',
                         '-movflags', '+faststart', str(OUT)], stdin=subprocess.PIPE)
for slow in (False, True):
    for ref, game, i in frames:
        buf = io.BytesIO()
        compose(ref, game, i, slow).save(buf, 'PNG')
        for _ in range(4 if slow else 1):
            proc.stdin.write(buf.getvalue())
proc.stdin.close()
assert proc.wait() == 0
# Écart mesuré au-dessus du sol du GIF (sa bande claire et son reflet ne sont pas repris).
rows = H if DUEL else (source.BAND - t) * Z
diffs = [np.abs(np.asarray(g, int)[:rows] - np.asarray(r, int)[:rows]).max(-1).mean() for r, g, i in frames if str(i) not in meta['veil']]
print(OUT, len(frames), 'images, écart moyen par pixel', round(float(np.mean(diffs)), 2))
