"""Films du Fauche-Astre : la planche du joueur à côté de la relecture sur grille.

  python filmfauche.py relecture [rangée ...]   ../output/faucheastre-relecture.mp4
      chaque rangée jouée à vitesse réelle (deux tours), puis au ralenti (×4) ;
      à gauche la planche d'origine, à droite les pixels relus.
"""
from pathlib import Path
import json, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import faucheastre as F

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'output'
Z = 4                   # agrandissement des pixels relus (2 points de planche = 1 pixel)
MS = {'repos': 160, 'course': 90, 'recul': 110, 'fauchage': 110, 'ascension': 110, 'charge': 100,
      'frappe': 120, 'revers': 100, 'degats': 80, 'desequilibre': 140, 'mort': 150, 'marche': 120}


def frames(rows):
    meta = json.loads((HERE / 'faucheastre.json').read_text())
    sheet = Image.open(HERE / 'faucheastre.png')
    cw, ch, (ax, ay) = meta['w'], meta['h'], meta['anchor']
    cells = F.read_all()
    font = ImageFont.truetype(str(HERE / 'polices' / 'DejaVuSans-Bold.ttf'), 22)
    out = []
    for name in rows:
        rn = F.NAMES.index(name)
        key = next(k for k in F.SHEETS if name in F.SHEETS[k][1])
        a = Image.open(F.REF / F.SHEETS[key][0]).convert('RGB')
        r = F.SHEETS[key][1].index(name)
        seq = []
        for c in range(6):
            if name == 'repos':
                win, m, x0, y0 = F.mask_of(np.asarray(a).astype(float), r, c)
                px = F.feet_mid(m, x0, y0, r)
            else:
                px = F.COLS[c] + F.FEET
            py = F.GROUND[r] + 1
            # Planche d'origine : même cadre que la cellule de jeu (2 points par pixel).
            src = a.crop((int(round(px - ax * F.P)), int(py - ay * F.P), int(round(px - ax * F.P)) + cw * F.P, int(py - ay * F.P) + ch * F.P))
            src = src.resize((cw * Z, ch * Z), Image.NEAREST)
            rec = Image.new('RGBA', (cw, ch), (83, 85, 92, 255))
            rec.alpha_composite(sheet.crop((c * cw, rn * ch, (c + 1) * cw, (rn + 1) * ch)))
            rec = rec.convert('RGB').resize((cw * Z, ch * Z), Image.NEAREST)
            im = Image.new('RGB', (cw * Z * 2 + 24, ch * Z + 92), (30, 31, 34))
            im.paste(src, (0, 50)); im.paste(rec, (cw * Z + 24, 50))
            d = ImageDraw.Draw(im)
            d.text((14, 12), f'{name} {c + 1}/6 · planche', font=font, fill=(235, 235, 235))
            d.text((cw * Z + 38, 12), 'relecture sur grille (2 points = 1 pixel)', font=font, fill=(235, 235, 235))
            seq.append(im)
        out.append((name, seq))
    return out


def film(rows, path):
    tmp = Path(tempfile.mkdtemp())
    n = 0
    fps = 50
    for name, seq in frames(rows):
        for speed, label, loops in ((1, 'vitesse réelle', 3), (4, 'ralenti ×4', 1)):
            for _ in range(loops):
                for im in seq:
                    shown = im.copy()
                    ImageDraw.Draw(shown).text((14, shown.height - 34), label, font=ImageFont.truetype(str(HERE / 'polices' / 'DejaVuSans.ttf'), 20), fill=(255, 200, 120))
                    for _ in range(max(1, round(MS[name] * speed * fps / 1000))):
                        shown.save(tmp / f'{n:05d}.png'); n += 1
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', str(tmp / '%05d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', str(path)], check=True)
    print('écrit', path, n, 'images')


if __name__ == '__main__':
    if sys.argv[1] == 'relecture':
        rows = sys.argv[2:] or ['repos']
        film(rows, OUT / 'faucheastre-relecture.mp4')


# ---- Films en jeu ----------------------------------------------------------------
# Servir output sur le port 3000 (ou SILLAGE_URL).
import base64, io, os
GESTES = [('repos', 'Garde', 1.8), ('course', 'Course', 1.0), ('recul', 'Petit saut d’espacement', .9), ('fauchage', 'Fauchage', 1.6),
          ('frappe', 'Frappe lourde', 2.6), ('ascension', 'Ascension', 2.0), ('charge', 'Charge', 2.4), ('revers', 'Revers', 1.6),
          ('*moisson', 'Enchaînement · Moisson', 2.6), ('*ruee', 'Enchaînement · Ruée', 3.0),
          ('degats', 'Coup reçu', .7), ('desequilibre', 'Déséquilibre', 2.6), ('mort', 'Mort', 3.4)]
GESTE_JS = r"""(name)=>{
 window.requestAnimationFrame=()=>0
 resetRoom();px=4700;py=0;dir=1;ground=true;mode='idle';hearts=5;invuln=99
 fa.x=5010;fa.face=-1;fa.cool={};fa.habits=[]
 if(name==='repos'){fa.state='garde';fa.wait=99;faPlay('repos')}
 else if(name==='course'){fa.state='course';faPlay('course');fa.x=5200;px=4600}
 else if(name==='recul'){fa.state='garde';fa.wait=99;px=4990;faJump('hop')}
 else if(name==='degats'){fa.state='degats';faPlay('degats')}
 else if(name==='desequilibre'){fa.state='desequilibre';faPlay('desequilibre')}
 else if(name==='mort'){fa.state='mort';faPlay('mort');fa.hp=0}
 else if(name[0]==='*'){px=name==='*ruee'?4780:4850;faPattern(name.slice(1))}
 // Revers : en jeu il se retourne vers l'héroïne passée derrière lui ; il fait donc face à elle.
 else if(name==='revers'){px=4930;faStart('revers')}
 else{faStart(name);fa.face=-1;if(name==='charge')px=4800}
 window.shots=(n)=>{const res=[],c=document.querySelector('canvas')
  for(let j=0;j<n;j++){for(let k=0;k<4;k++){tick(1/240);if(fa.state==='garde'&&name!=='repos')fa.wait=99;invuln=99;
   // Charges : la caméra suit le Fauche-Astre pour qu'il reste dans le cadre.
   cam=name==='charge'||name==='*ruee'?clamp(fa.x,4780,5260):4960}
   render();res.push(c.toDataURL('image/png').split(',')[1])}
  return res}
}"""


def _browser(pw):
    br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None, args=['--no-sandbox'])
    p = br.new_page(viewport={'width': 1280, 'height': 720})
    p.goto(os.getenv('SILLAGE_URL', 'http://127.0.0.1:3000') + '/?fauche')
    p.wait_for_function('last>0')
    return br, p


def gestes():
    from playwright.sync_api import sync_playwright
    out = OUT / 'faucheastre-gestes-v65.mp4'
    bold = ImageFont.truetype(str(HERE / 'polices' / 'DejaVuSans-Bold.ttf'), 26)
    font = ImageFont.truetype(str(HERE / 'polices' / 'DejaVuSans.ttf'), 20)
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
    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', '60', '-i', '-',
                             '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    for slow in (1, 4):
        for label, frames in clips:
            for fr in frames:
                im = Image.open(io.BytesIO(base64.b64decode(fr))).convert('RGB')
                # Cadre serré autour du Fauche-Astre (vue 720p : 2 points d'écran par pixel).
                im = im.crop((640 - 330, 150, 640 + 330, 640))
                im = im.resize((im.width * 2 // 2 * 1, im.height), Image.NEAREST)
                d = ImageDraw.Draw(im)
                d.rectangle((0, 0, im.width, 44), fill=(34, 35, 38))
                d.text((14, 8), label, font=bold, fill=(245, 245, 240))
                d.text((im.width - 190, 12), 'vitesse réelle' if slow == 1 else 'ralenti ×4', font=font, fill=(255, 200, 120))
                buf = io.BytesIO(); im.save(buf, 'PNG')
                for _ in range(slow):
                    proc.stdin.write(buf.getvalue())
    proc.stdin.close(); assert proc.wait() == 0
    print('écrit', out)


RENCONTRE_JS = r"""
(()=>{
 window.requestAnimationFrame=()=>0
 resetRoom();px=4660;cam=4760;py=0;dir=1;ground=true;mode='idle'
 let time=0
 const ac=new OfflineAudioContext(1,24000*40,24000),demo=createMix(ac)
 window.acFa=ac
 fx=(kind,gain=1)=>demo.play(kind,gain,time)
 window.filmAudio={ctx:ac,out:demo.out,time:()=>time}
 const role=()=>FA_MOVES[fa.move][Math.min(fa.k,FA_MOVES[fa.move].length-1)][2]||''
 window.film=()=>{
  const res=[],c=document.querySelector('canvas')
  for(let j=0;j<20;j++){
   keys.delete('ArrowRight');keys.delete('ArrowLeft')
   const d=Math.abs(fa.x-px),to=Math.sign(fa.x-px)||1,r=role()
   const cornered=(to>0&&px<FA_L+90)||(to<0&&px>FA_R-90)
   // Dos au mur : elle passe par-dessus lui au lieu de reculer.
   const away=()=>{if(!ground)return;if(cornered){keys.add(to>0?'ArrowRight':'ArrowLeft');if(d<120)jumpPress()}else keys.add(to>0?'ArrowLeft':'ArrowRight')},close=()=>{if(ground)keys.add(to>0?'ArrowRight':'ArrowLeft')}
   const wave=fa.shocks.some(w=>[-1,1].some(s=>Math.abs(w.x+s*(10+w.t*320)-px)<46&&w.t<.5))
   if(hearts<3)hearts=5
   if(fa.state==='gone'||fa.state==='mort'){}
   else if(wave){if(ground)jumpPress()}
   else if(fa.state==='act'&&fa.move==='charge'&&(r==='dash'||r==='tell')){if(r==='dash'&&ground&&d<170)jumpPress()}
   else if(fa.state==='act'&&(r==='tell'||r==='hit')){if(d<175)away()}
   else if(r==='open'||fa.state==='desequilibre'||fa.state==='degats'){
    if(d<64){if(mode!=='attack'&&ground){dir=to;action('attack')}}else close()
   }
   else if(fa.state==='garde'||fa.state==='wait'||fa.state==='course'){
    if(d>165)close();else if(d<120)away()
   }
   for(let n=0;n<4;n++){tick(1/240);time+=1/240}
   render();res.push(c.toDataURL('image/png').split(',')[1])
  }
  return res
 }
})()
"""


def rencontre(seconds=44, slow=(2.0, 9.0)):
    from playwright.sync_api import sync_playwright
    out = OUT / 'faucheastre-v65.mp4'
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
        print(p.evaluate("JSON.stringify({hearts,fa:[fa.state,fa.hp]})"))
        audio = p.evaluate("""async()=>{const a=(await acFa.startRendering()).getChannelData(0);let b='';for(const v of a){const s=Math.max(-32767,Math.min(32767,Math.round(v*32767)));b+=String.fromCharCode(s&255,(s>>8)&255)}return btoa(b)}""")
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


if __name__ == '__main__' and sys.argv[1] in ('gestes', 'rencontre'):
    {'gestes': gestes, 'rencontre': rencontre}[sys.argv[1]]()


# ---- V65 · Saut de survie ---------------------------------------------------------
SAUT_JS = r"""(kind)=>{
 window.requestAnimationFrame=()=>0
 resetRoom();py=0;ground=true;mode='idle';hearts=5;invuln=99;fa.cool={};fa.habits=[]
 if(kind==='chaine'){fa.x=5080;px=5016;dir=1;fa.face=-1;fa.state='desequilibre';faPlay('desequilibre')}
 else{fa.x=4690;px=4745;dir=-1;fa.face=1;fa.state='garde';fa.wait=99;faEscape()}
 window.sauts=0
 window.shots=(n)=>{const res=[],c=document.querySelector('canvas')
  for(let j=0;j<n;j++){
   for(let k=0;k<4;k++){
    // L'héroïne enchaîne tant qu'il est à portée ; il finit par s'arracher en arrière.
    // Elle reste devant lui (ses coups la font avancer) et enchaîne sans relâche.
    keys.delete('ArrowLeft');keys.delete('ArrowRight')
    if(kind==='chaine'&&fa.state!=='saut'&&!window.sauts&&mode!=='attack'&&ground){
     const side=Math.sign(px-fa.x)||1,d=Math.abs(px-fa.x)
     fa.cool.recul=fa.clock
     if(d<62)keys.add(side>0?'ArrowRight':'ArrowLeft')
     else{dir=-side;action('attack')}
    }
    if(fa.state==='saut')window.sauts=1
    tick(1/240);invuln=99
    if(fa.state==='garde')fa.wait=99
    if(fa.state==='act'){fa.state='garde';faPlay('repos');fa.wait=99}
    cam=clamp((fa.x+px)/2,4760,5280)
   }
   render();res.push(c.toDataURL('image/png').split(',')[1])}
  return res}
}"""


def saut():
    from playwright.sync_api import sync_playwright
    out = OUT / 'faucheastre-saut-v65.mp4'
    bold = ImageFont.truetype(str(HERE / 'polices' / 'DejaVuSans-Bold.ttf'), 26)
    font = ImageFont.truetype(str(HERE / 'polices' / 'DejaVuSans.ttf'), 20)
    plans = [('chaine', 'Sept coups enchaînés : il s’arrache en arrière', 3.4), ('mur', 'Dos au mur : il bondit par-dessus l’héroïne', 1.6)]
    with sync_playwright() as pw:
        br, p = _browser(pw)
        clips = []
        for kind, label, secs in plans:
            p.evaluate('(' + SAUT_JS + f")('{kind}')")
            frames = []
            for _ in range(int(secs * 60 / 20) + 1):
                frames += p.evaluate('shots(20)')
            clips.append((label, frames))
        br.close()
    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', '60', '-i', '-',
                             '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    for slow in (1, 4):
        for label, frames in clips:
            for fr in frames:
                im = Image.open(io.BytesIO(base64.b64decode(fr))).convert('RGB').crop((640 - 380, 210, 640 + 380, 650))
                d = ImageDraw.Draw(im)
                d.rectangle((0, 0, im.width, 44), fill=(34, 35, 38))
                d.text((14, 8), label, font=bold, fill=(245, 245, 240))
                d.rectangle((0, im.height - 36, im.width, im.height), fill=(34, 35, 38))
                d.text((14, im.height - 30), 'vitesse réelle' if slow == 1 else 'ralenti ×4', font=font, fill=(255, 200, 120))
                buf = io.BytesIO(); im.save(buf, 'PNG')
                for _ in range(slow):
                    proc.stdin.write(buf.getvalue())
    proc.stdin.close(); assert proc.wait() == 0
    print('écrit', out)


if __name__ == '__main__' and sys.argv[1] == 'saut':
    saut()
