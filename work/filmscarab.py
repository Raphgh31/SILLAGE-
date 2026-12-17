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
    out = OUTDIR / 'scarabraise-animations-v61.mp4'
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
                k = k % 6 if loop else min(5, k)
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
                d.text((W * Z + 60, 20), 'Jeu · grille de 3,5 points, palette commune', fill=(220, 220, 214), font=font)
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
    out = OUTDIR / 'scarabraise-v61.mp4'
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


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] == 'animations':
        animations()
    if len(sys.argv) < 2 or sys.argv[1] == 'rencontre':
        rencontre()
