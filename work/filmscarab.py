"""Films du Scarabraise.

  python filmscarab.py animations   les 7 animations : planche d'origine et jeu
                                    côte à côte, vitesse réelle puis ralenti ×0,25
  python filmscarab.py rencontre    une rencontre en jeu, avec le son
                                    (servir output sur le port 3000)
"""
import os, sys, io, json, base64, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
OUTDIR = HERE.parent / 'output'
font = ImageFont.truetype(str(HERE / 'polices' / 'DejaVuSans.ttf'), 22)
bold = ImageFont.truetype(str(HERE / 'polices' / 'DejaVuSans-Bold.ttf'), 26)
ANIM = [('Repos', 150, True), ('Marche', 105, True), ('Préparation', 150, False), ('Charge', 55, True),
        ('Freinage', 80, False), ('Dégâts', 55, False), ('Mort', 95, False)]


def animations():
    meta = json.load(open(HERE / 'scarabraise.json'))
    sheet = Image.open(HERE / 'scarabraise.png').convert('RGBA')
    src = Image.open(HERE.parent / 'references' / 'scarabraise.png').convert('RGB')
    rows = [(118, 240), (243, 362), (365, 487), (490, 600), (603, 715), (718, 836), (839, 965)]
    W, H, Z = meta['w'], meta['h'], 9
    out = OUTDIR / 'scarabraise-animations-v62.mp4'
    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', '60', '-i', '-',
                             '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', str(out)],
                            stdin=subprocess.PIPE)
    for slow in (False, True):
        for r, (name, ms, loop) in enumerate(ANIM):
            cycles = 2 if loop and not slow else 1
            total = 6 * ms * cycles + (500 if not loop else 0)
            for f in range(int(total / 1000 * 60 * (4 if slow else 1))):
                t = f / 60 * 1000 / (4 if slow else 1)
                k = int(t // ms)
                k = (k if k < 6 else 2 + (k - 2) % 4) if name == 'Charge' else k % 6 if loop else min(5, k)
                canvas = Image.new('RGB', (W * Z * 2 + 90, H * Z + 110), (40, 40, 42))
                y0, y1 = rows[r]
                cx = 320 + k * 217.6
                cell = src.crop((int(cx - 110), y0 + 3, int(cx + 110), y1 - 3))
                cell = cell.resize((W * Z, round(cell.height * W * Z / cell.width)), Image.LANCZOS)
                canvas.paste(cell, (30, 60 + (H * Z - cell.height) // 2))
                g = sheet.crop((k * W, r * H, (k + 1) * W, (r + 1) * H)).resize((W * Z, H * Z), Image.NEAREST)
                back = Image.new('RGBA', g.size, (150, 152, 155, 255)); back.alpha_composite(g)
                canvas.paste(back.convert('RGB'), (W * Z + 60, 60))
                d = ImageDraw.Draw(canvas)
                d.text((30, 16), f'{name} · image {k + 1}/6', fill=(245, 245, 240), font=bold)
                d.text((W * Z + 60, 20), f"Jeu · grille de {str(meta['grid']).replace('.', ',')} points, sans clignotement", fill=(220, 220, 214), font=font)
                d.text((30, H * Z + 72), ('Ralenti ×0,25' if slow else 'Vitesse réelle') + f' · {ms} ms par image · planche du joueur à gauche', fill=(190, 190, 186), font=font)
                buf = io.BytesIO(); canvas.save(buf, 'PNG'); proc.stdin.write(buf.getvalue())
    proc.stdin.close(); assert proc.wait() == 0
    print(out)


SCRIPT = r"""
(()=>{
 window.requestAnimationFrame=()=>0
 resetRoom();px=1040;cam=1150;py=0;dir=1;ground=true;mode='idle'
 const s=scarabs[0];s.x=1330;s.dir=-1;s.state='repos';s.wait=.4
 let time=0,hits=0
 const ac=new OfflineAudioContext(1,24000*16,24000),demo=createMix(ac)
 window.acScar=ac
 fx=(kind,gain=1)=>demo.play(kind,gain,time)
 window.filmAudio={ctx:ac,out:demo.out,time:()=>time}
 window.film=()=>{
  const res=[],c=document.querySelector('canvas')
  for(let j=0;j<20;j++){
   const t=time
   // S'approcher et attendre face à lui, sauter la charge, se retourner et frapper.
   keys.delete('ArrowRight');keys.delete('ArrowLeft')
   const close=Math.abs(s.x-px)
   if(s.state!=='charge')window.jumped=0
   if(!window.engaged){if(px<s.x-175)keys.add('ArrowRight');else window.engaged=1}
   else if(s.state==='charge'){if(ground&&close<85&&!window.jumped){jumpPress();window.jumped=1}}
   else if(s.hp>0&&s.state!=='preparation'||s.hp>0&&close<70){
    if(close<62){if(mode!=='attack'&&ground){dir=Math.sign(s.x-px)||dir;action('attack')}}
    else if(ground)keys.add(s.x>px?'ArrowRight':'ArrowLeft')
   }
   for(let n=0;n<4;n++){tick(1/240);time+=1/240;cam=clamp(cam,px-150,px+150)}
   render();res.push(c.toDataURL('image/png').split(',')[1])
  }
  return res
 }
})()
"""


def rencontre(seconds=8, slow=(1.4, 4.4)):
    from playwright.sync_api import sync_playwright
    out = OUTDIR / 'scarabraise-v62.mp4'
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None, args=['--no-sandbox'])
        p = br.new_page(viewport={'width': 1280, 'height': 720})
        p.goto(os.getenv('SILLAGE_URL', 'http://127.0.0.1:3000') + '/?scarabees')
        p.wait_for_function('last>0')
        p.evaluate(SCRIPT)
        v = Path(tmp) / 'v.mp4'
        proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '60', '-i', '-',
                                 '-vf', 'scale=1280:720:flags=neighbor', '-pix_fmt', 'yuv420p', '-crf', '18', str(v)], stdin=subprocess.PIPE)
        for _ in range(int(seconds * 3)):
            for fr in p.evaluate('film()'):
                proc.stdin.write(base64.b64decode(fr))
        proc.stdin.close(); assert proc.wait() == 0
        print(p.evaluate("JSON.stringify({hearts,scar:scarabs.map(s=>[s.state,s.hp])})"))
        audio = p.evaluate("""async()=>{const a=(await acScar.startRendering()).getChannelData(0);let b='';for(const v of a){const s=Math.max(-32767,Math.min(32767,Math.round(v*32767)));b+=String.fromCharCode(s&255,(s>>8)&255)}return btoa(b)}""")
        real = Path(tmp) / 'real.mp4'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(v), '-f', 's16le', '-ar', '24000', '-ac', '1', '-i', '-', '-shortest',
                        '-c:v', 'copy', '-c:a', 'aac', str(real)], input=base64.b64decode(audio), check=True)
        sl = Path(tmp) / 'slow.mp4'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(slow[0]), '-to', str(slow[1]), '-i', str(v),
                        '-vf', f"setpts=4*PTS,drawtext=fontfile={HERE / 'polices' / 'DejaVuSans.ttf'}:text='Ralenti ×0,25':x=24:y=h-48:fontsize=26:fontcolor=white:box=1:boxcolor=black@0.45:boxborderw=8",
                        '-r', '60', '-an', '-pix_fmt', 'yuv420p', '-crf', '18', str(sl)], check=True)
        sa = Path(tmp) / 'slowa.mp4'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(sl), '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono', '-shortest', '-c:v', 'copy', '-c:a', 'aac', str(sa)], check=True)
        lst = Path(tmp) / 'l.txt'; lst.write_text(f"file '{real}'\nfile '{sa}'\n")
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c:v', 'libx264', '-crf', '22',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-movflags', '+faststart', str(out)], check=True)
    print(out)


def avant_apres():
    """V61 (grille de 3,5 points) et V62 (4,2 points, stabilisée) côte à côte, à la même taille d'écran."""
    # Planche V61 conservée à côté pour la comparaison.
    old = Image.open(HERE / 'scarabraise-v61.png').convert('RGBA')
    old_meta = json.load(open(HERE / 'scarabraise-v61.json'))
    meta = json.load(open(HERE / 'scarabraise.json')); new = Image.open(HERE / 'scarabraise.png').convert('RGBA')
    Z = 6  # points d'écran par pixel de l'héroïne : ×1,5 → 9 points par pixel du Scarabraise
    out = OUTDIR / 'comparatif-scarabraise-v62.mp4'
    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', '60', '-i', '-',
                             '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    pw = int(old_meta['w'] * 1.5 * Z); ph = int(old_meta['h'] * 1.5 * Z)
    for slow in (False, True):
        for r, (name, ms, loop) in enumerate(ANIM):
            total = 6 * ms * (2 if loop and not slow else 1) + (400 if not loop else 0)
            for f in range(int(total / 1000 * 60 * (4 if slow else 1))):
                t = f / 60 * 1000 / (4 if slow else 1)
                k = int(t // ms)
                k = (k if k < 6 else 2 + (k - 2) % 4) if name == 'Charge' else k % 6 if loop else min(5, k)
                canvas = Image.new('RGB', (pw * 2 + 90, ph + 110), (40, 40, 42))
                for n, (img, m, label) in enumerate(((old, old_meta, 'V61 · avant'), (new, meta, 'V62 · net, plus petit'))):
                    cell = img.crop((k * m['w'], r * m['h'], (k + 1) * m['w'], (r + 1) * m['h']))
                    s = 1.5 * Z
                    cell = cell.resize((int(m['w'] * s), int(m['h'] * s)), Image.NEAREST)
                    back = Image.new('RGBA', (pw, ph), (150, 152, 155, 255))
                    # Pieds sur la même ligne dans les deux cadres.
                    back.alpha_composite(cell, (pw // 2 - int(m['anchor'][0] * s), ph - 30 - int(m['anchor'][1] * s)))
                    canvas.paste(back.convert('RGB'), (30 + n * (pw + 30), 60))
                    ImageDraw.Draw(canvas).text((30 + n * (pw + 30), 18), label, fill=(245, 245, 240), font=bold)
                ImageDraw.Draw(canvas).text((30, ph + 72), f'{name} · image {k + 1}/6 · ' + ('ralenti ×0,25' if slow else 'vitesse réelle'), fill=(190, 190, 186), font=font)
                buf = io.BytesIO(); canvas.save(buf, 'PNG'); proc.stdin.write(buf.getvalue())
    proc.stdin.close(); assert proc.wait() == 0
    print(out)


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] == 'animations':
        animations()
    if len(sys.argv) < 2 or sys.argv[1] == 'rencontre':
        rencontre()
    if len(sys.argv) > 1 and sys.argv[1] == 'avant-apres':
        avant_apres()
