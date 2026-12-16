"""Comparatif de l'attaque V57 et V58, caméra fixe, mêmes appuis, deux sens.

Servir la racine du dépôt sur le port 3001 (python -m http.server 3001), puis :
  python filmattack.py
Le film montre la séquence à vitesse réelle puis au quart de la vitesse.
Un point jaune signale l'appui, le mot « coup » l'apparition de l'arc blanc.
"""
import os, io, base64, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = os.getenv('SILLAGE_ROOT', 'http://127.0.0.1:3001')
OUT = Path(__file__).resolve().parents[1] / 'output' / 'comparatif-attaque-v58.mp4'
font = ImageFont.truetype(str(Path(__file__).with_name('polices') / 'DejaVuSans.ttf'), 20)
bold = ImageFont.truetype(str(Path(__file__).with_name('polices') / 'DejaVuSans-Bold.ttf'), 22)
SECONDS = 6.4
# (instant, sens, appuis) : un coup seul puis un enchaînement, vers la droite puis la gauche.
SCRIPT = [(0.3, 1, [0]), (1.5, 1, [0, .15]), (3.2, -1, [0]), (4.4, -1, [0, .15])]

def film(page_url):
    frames = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None, args=['--no-sandbox'])
        p = br.new_page(viewport={'width': 1280, 'height': 720})
        p.goto(ROOT + page_url)
        p.wait_for_function('last>0')
        p.evaluate("""(script)=>{
         window.requestAnimationFrame=()=>0
         resetRoom();px=1440;cam=1440;base=0
         const presses=[]
         for(const [at,side,taps] of script)for(const d of taps)presses.push([at+d,side,d===0])
         let time=0
         window.grab=()=>{
          const now=[]
          for(let n=0;n<4;n++){
           for(const [at,side,first] of presses)if(time<at&&time+1/240>=at){
            if(first){px=side>0?1400:1500;dir=side}
            action('attack');now.push(at)
           }
           tick(1/240);time+=1/240;cam=1440;base=0
          }
          render()
          const ox=wide/2-cam,oy=VIEW*.75-base
          return [document.querySelector('canvas').toDataURL('image/png').split(',')[1],
           Math.round((1290+ox)*scale),Math.round((-150+oy)*scale),Math.round(300*scale),Math.round(170*scale),
           presses.some(([at])=>time-at>=0&&time-at<.16),pose===12||pose===19,mode]
         }
        }""", SCRIPT)
        for _ in range(int(SECONDS * 60)):
            data, x, y, w, h, pressed, arc, mode = p.evaluate('grab()')
            im = Image.open(io.BytesIO(base64.b64decode(data))).convert('RGB').crop((x, y, x + w, y + h))
            frames.append((im.resize((600, 340), Image.NEAREST), pressed, arc))
        br.close()
    return frames

old = film('/versions/v57/index.html')
new = film('/output/index.html')

def compose(a, b, slow):
    pad = 20
    c = Image.new('RGB', (600 * 2 + pad * 3, 340 + 110), (38, 38, 40))
    d = ImageDraw.Draw(c)
    for k, ((im, pressed, arc), label) in enumerate(((a, 'V57 · avant'), (b, 'V58 · attaque réactive'))):
        x = pad + k * (600 + pad)
        c.paste(im, (x, 56))
        d.text((x, 16), label, fill=(242, 242, 238), font=bold)
        if pressed:
            d.ellipse((x + 10, 66, x + 26, 82), fill=(255, 205, 60))
            d.text((x + 34, 64), 'appui', fill=(255, 220, 120), font=font)
        if arc:
            d.text((x + 520, 64), 'coup', fill=(255, 255, 255), font=bold)
    d.text((pad, 340 + 70), ('Ralenti ×0,25' if slow else 'Vitesse réelle') + ' · caméra fixe · coup seul puis enchaînement, vers la droite puis vers la gauche',
           fill=(190, 190, 186), font=font)
    return c

proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', '60', '-i', '-',
                         '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-pix_fmt', 'yuv420p', '-preset', 'slow', '-crf', '20',
                         '-movflags', '+faststart', str(OUT)], stdin=subprocess.PIPE)
for slow in (False, True):
    for a, b in zip(old, new):
        buf = io.BytesIO()
        compose(a, b, slow).save(buf, 'PNG')
        for _ in range(4 if slow else 1):
            proc.stdin.write(buf.getvalue())
proc.stdin.close()
assert proc.wait() == 0
print(OUT)
