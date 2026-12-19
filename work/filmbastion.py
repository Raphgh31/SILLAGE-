"""Films du Bastion (V66). Servir output sur le port 3000 (ou SILLAGE_URL).

  python filmbastion.py relecture   planche d'origine contre pixels relus, 12 animations
  python filmbastion.py gestes      chaque geste joué dans le jeu, vitesse réelle puis ralenti ×4
  python filmbastion.py rencontre   un combat mené par un pilote automatique, avec le son
"""
from pathlib import Path
import base64, io, json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import bastion as B

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'output'
BOLD = ImageFont.truetype(str(HERE / 'polices' / 'DejaVuSans-Bold.ttf'), 24)
FONT = ImageFont.truetype(str(HERE / 'polices' / 'DejaVuSans.ttf'), 20)
MS = {'repos': 180, 'marche': 135, 'garde': 100, 'blocage': 60, 'pilon': 150, 'poussee': 110, 'charge': 120,
      'balayage': 110, 'ouverture': 180, 'degats': 60, 'bris': 140, 'mort': 220}


def ffmpeg(path, fps=60):
    return subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', str(fps), '-i', '-',
                             '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', str(path)],
                            stdin=subprocess.PIPE)


def relecture():
    meta = json.loads((HERE / 'bastion.json').read_text())
    sheet = Image.open(HERE / 'bastion.png')
    cw, ch, (ax, ay) = meta['w'], meta['h'], meta['anchor']
    Z = 5
    proc = ffmpeg(OUT / 'bastion-relecture.mp4')
    for slow in (1, 4):
        for name in B.NAMES:
            key = next(k for k in B.SHEETS if name in B.SHEETS[k][1])
            src = Image.open(B.REF / B.SHEETS[key][0]).convert('RGB')
            a = np.asarray(src).astype(float)
            r = B.SHEETS[key][1].index(name)
            ground = B.row_mask(a, key, r)[5]
            for c in range(6):
                x0, y0 = B.COLS[c] - ax * B.P, ground + 1 - ay * B.P
                org = src.crop((round(x0), round(y0), round(x0 + cw * B.P), round(y0 + ch * B.P))).resize((cw * Z, ch * Z), Image.NEAREST)
                rec = Image.new('RGBA', (cw, ch), (83, 85, 91, 255))
                rec.alpha_composite(sheet.crop((c * cw, B.NAMES.index(name) * ch, (c + 1) * cw, (B.NAMES.index(name) + 1) * ch)))
                rec = rec.convert('RGB').resize((cw * Z, ch * Z), Image.NEAREST)
                im = Image.new('RGB', (cw * Z * 2 + 24, ch * Z + 90), (30, 31, 34))
                im.paste(org, (0, 48)); im.paste(rec, (cw * Z + 24, 48))
                d = ImageDraw.Draw(im)
                d.text((14, 10), f'{name} {c + 1}/6 · planche', font=BOLD, fill=(235, 235, 235))
                d.text((cw * Z + 38, 10), 'pixels relus (76 × 56 au repos)', font=BOLD, fill=(235, 235, 235))
                d.text((14, im.height - 32), 'vitesse réelle' if slow == 1 else 'ralenti ×4', font=FONT, fill=(255, 200, 120))
                buf = io.BytesIO(); im.save(buf, 'PNG')
                for _ in range(max(1, round(MS[name] * slow * 60 / 1000))):
                    proc.stdin.write(buf.getvalue())
    proc.stdin.close(); assert proc.wait() == 0
    print('écrit', OUT / 'bastion-relecture.mp4')


def _browser(pw):
    br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None, args=['--no-sandbox'])
    p = br.new_page(viewport={'width': 1280, 'height': 720})
    p.goto(os.getenv('SILLAGE_URL', 'http://127.0.0.1:3000') + '/?bastion')
    p.wait_for_function('last>0')
    return br, p


GESTES = [('repos', 'Repos', 2.0), ('marche', 'Trot de crabe', 2.0), ('garde', 'Garde puis levée', 2.6), ('blocage', 'Blocage', .9),
          ('pilon', 'Pilon', 2.6), ('poussee', 'Poussée', 1.4), ('charge', 'Charge', 2.6), ('balayage', 'Balayage', 1.5),
          ('bris', 'Bris de garde', 2.6), ('degats', 'Dégâts', .8), ('mort', 'Mort', 6.0)]
GESTE_JS = r"""(name)=>{
 window.requestAnimationFrame=()=>0
 resetRoom();px=5700;py=0;dir=1;ground=true;mode='idle';hearts=5;invuln=99
 ba.x=5840;ba.face=-1;ba.cool={};ba.pressure=[];ba.state='observe';ba.wait=99;baPlay('repos')
 if(name==='marche'){ba.state='marche';baPlay('marche');ba.walkFor=99;px=5560}
 else if(name==='garde'){baGuard();ba.guardUntil=ba.clock+1.4}
 else if(name==='blocage'){ba.state='blocage';baPlay('blocage')}
 else if(name==='bris'){ba.state='bris';baPlay('bris')}
 else if(name==='degats'){ba.state='degats';baPlay('degats')}
 else if(name==='mort'){ba.state='mort';baPlay('mort');ba.hp=0}
 else if(name!=='repos'){if(name==='charge')px=5600;baStart(name)}
 window.shots=(n)=>{const res=[],c=document.querySelector('canvas')
  for(let j=0;j<n;j++){for(let k=0;k<4;k++){tick(1/240);invuln=99;if(ba.state==='observe')ba.wait=99;if(ba.state==='marche')ba.walkFor=99
   cam=name==='charge'||name==='marche'?clamp(ba.x-40,5560,6160):5780}
   render();res.push(c.toDataURL('image/png').split(',')[1])}
  return res}
}"""


def gestes():
    from playwright.sync_api import sync_playwright
    out = OUT / 'bastion-gestes-v68.mp4'
    with sync_playwright() as pw:
        br, p = _browser(pw)
        clips = []
        for name, label, secs in GESTES:
            p.evaluate('(' + GESTE_JS + f")('{name}')")
            frames = []
            for _ in range(int(secs * 60 / 20) + 1):
                frames += p.evaluate('shots(20)')
            clips.append((label, frames))
        br.close()
    proc = ffmpeg(out)
    for slow in (1, 4):
        for label, frames in clips:
            for fr in frames:
                im = Image.open(io.BytesIO(base64.b64decode(fr))).convert('RGB').crop((640 - 330, 300, 640 + 330, 660))
                d = ImageDraw.Draw(im)
                d.rectangle((0, 0, im.width, 40), fill=(34, 35, 38))
                d.text((14, 7), label, font=BOLD, fill=(245, 245, 240))
                d.rectangle((0, im.height - 34, im.width, im.height), fill=(34, 35, 38))
                d.text((14, im.height - 29), 'vitesse réelle' if slow == 1 else 'ralenti ×4', font=FONT, fill=(255, 200, 120))
                buf = io.BytesIO(); im.save(buf, 'PNG')
                for _ in range(slow):
                    proc.stdin.write(buf.getvalue())
    proc.stdin.close(); assert proc.wait() == 0
    print('écrit', out)


RENCONTRE_JS = r"""
(()=>{
 window.requestAnimationFrame=()=>0
 resetRoom();px=5540;cam=5640;py=0;dir=1;ground=true;mode='idle'
 let time=0
 const ac=new OfflineAudioContext(1,24000*50,24000),demo=createMix(ac)
 window.acBa=ac
 fx=(kind,gain=1)=>demo.play(kind,gain,time)
 window.filmAudio={ctx:ac,out:demo.out,time:()=>time}
 window.film=()=>{
  const res=[],c=document.querySelector('canvas')
  for(let j=0;j<20;j++){
   keys.delete('ArrowRight');keys.delete('ArrowLeft')
   const d=Math.abs(ba.x-px),to=Math.sign(ba.x-px)||1,r=baRole()
   const cornered=(to>0&&px<BA_L+110)||(to<0&&px>BA_R-110)
   // Dos à la porte : elle saute par-dessus lui au lieu de reculer.
   const away=()=>{if(!ground)return;if(cornered){keys.add(to>0?'ArrowRight':'ArrowLeft');if(d<130)jumpPress()}else keys.add(to>0?'ArrowLeft':'ArrowRight')},close=()=>{if(ground)keys.add(to>0?'ArrowRight':'ArrowLeft')}
   const hit=()=>{if(mode!=='attack'&&ground){dir=to;action('attack')}}
   if(hearts<3)hearts=5
   if(ba.state==='gone'||ba.state==='mort'){}
   else if(ba.state==='act'&&ba.move==='charge'&&(r==='dash'||r==='tell')){if(r==='dash'&&ground&&d<120)jumpPress();else if(r==='tell'&&d<200)away()}
   else if(ba.state==='act'&&ba.move==='balayage'&&r==='tell'){if(d<110&&ground&&ba.t>250)jumpPress()}
   else if(ba.state==='act'&&(r==='tell'||r==='hit')){if(d<130)away()}
   else if(r==='open'||r==='down'||ba.state==='bris'){if(d<62)hit();else close()}
   // En garde : elle insiste pour briser la pince, ou la contourne d'un saut.
   else if(baGuarding()){if(d<62)hit();else close()}
   else if(ba.state==='wait'||ba.state==='observe'||ba.state==='marche'||ba.state==='degats'){if(d>150)close();else if(d<62)hit();else close()}
   for(let n=0;n<4;n++){tick(1/240);time+=1/240}
   render();res.push(c.toDataURL('image/png').split(',')[1])
  }
  return res
 }
})()
"""


def rencontre(seconds=44, slow=(3.0, 10.0)):
    from playwright.sync_api import sync_playwright
    out = OUT / 'bastion-v68.mp4'
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        br, p = _browser(pw)
        p.evaluate(RENCONTRE_JS)
        v = Path(tmp) / 'v.mp4'
        proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '60', '-i', '-',
                                 '-pix_fmt', 'yuv420p', '-crf', '18', str(v)], stdin=subprocess.PIPE)
        for _ in range(int(seconds * 3)):
            for fr in p.evaluate('film()'):
                proc.stdin.write(base64.b64decode(fr))
        proc.stdin.close(); assert proc.wait() == 0
        print(p.evaluate("JSON.stringify({hearts,ba:[ba.state,ba.hp]})"))
        audio = p.evaluate("""async()=>{const a=(await acBa.startRendering()).getChannelData(0);let b='';for(const v of a){const s=Math.max(-32767,Math.min(32767,Math.round(v*32767)));b+=String.fromCharCode(s&255,(s>>8)&255)}return btoa(b)}""")
        br.close()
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
    print('écrit', out)


if __name__ == '__main__':
    {'relecture': relecture, 'gestes': gestes, 'rencontre': rencontre}[sys.argv[1]]()
