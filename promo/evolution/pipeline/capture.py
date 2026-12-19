"""Capture image par image d'une prise du Reel « Évolution ».
Le jeu autonome de chaque version (versions/<v>/index.html, output/index.html pour la V67) est
ouvert en fichier local ; la boucle temps réel est coupée (requestAnimationFrame) et le jeu est
avancé par tick(1/240), quatre pas par image à 60 i/s. Le sol est prolongé, les obstacles retirés,
la caméra suit l'héroïne au pixel près (cam = px, base = 0). Fenêtre 1200×928 : scale = 2 dans
toutes les versions, donc un pixel de l'héroïne = 2 points du canvas, partout.
usage : python3 capture.py depot sortie [nom_de_prise ...]
"""
from playwright.sync_api import sync_playwright
import base64, io, os, sys, json
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edl
REPO, OUT = sys.argv[1], sys.argv[2]
want = sys.argv[3:]
EXPLORE = int(os.environ.get('EXPLORE', '0'))   # > 0 : filme les images locales 0 à EXPLORE d'une prise d'ennemi (repérage)
CW, CH, FOOT = 360, 640, 0.80       # 180 × 320 pixels de l'héroïne, sol à 80 % de la hauteur
HX = 20                              # héroïne décalée de 10 pixels vers la droite : la colonne de gauche reste aux textes
PRE = 78                             # élan avant G = 0 (raccord de boucle : même foulée en fin et en début)
CHROME = os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium')
INIT = """(()=>{let a=0x5111a6e;Math.random=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}})()
window.gp={connected:true,mapping:'standard',id:'DualSense',axes:[0],buttons:[]}
Object.defineProperty(navigator,'getGamepads',{value:()=>[window.gp]})"""
SETUP = """([CW,CH,FOOT,HX])=>{
  document.querySelectorAll('header,footer,.hint,nav,aside').forEach(e=>e.style.display='none')
  window.CROP=document.createElement('canvas');CROP.width=CW;CROP.height=CH
  const src=render.toString(); window.ROUNDED=src.includes('Math.round(wide/2-cam)')
  window.FX=[]; if(typeof fx==='function'){const f0=fx; fx=function(k,...r){FX.push(String(k));try{return f0(k,...r)}catch(e){}}}
  window.SALTO=false; if(typeof chooseSalto==='function')chooseSalto=()=>SALTO
  window.snap=()=>{cam=px;base=0;if(typeof look!=='undefined')look=0;render()
    const c=document.querySelector('canvas'),s=scale
    const ox=ROUNDED?Math.round(wide/2-cam):wide/2-cam
    const sx=Math.round((ox+px)*s-CW/2-HX),sy=Math.round((VIEW*.75)*s-CH*FOOT)
    const k=CROP.getContext('2d');k.imageSmoothingEnabled=false;k.clearRect(0,0,CW,CH)
    k.drawImage(c,sx,sy,CW,CH,0,0,CW,CH);return CROP.toDataURL('image/png')}
  window.run=n=>{for(let j=0;j<n;j++)tick(1/240)}
  resetRoom();blocks.splice(1);blocks[0].l=-1e7;blocks[0].r=1e7
  px=-40000;cam=px;dir=1;gp.axes[0]=0;run(240)
  keys.add('ArrowRight')
}"""
def capture_enemy(br, sh):
    """prise d'ennemi : mode de l'arène, l'héroïne court `run` images puis s'arrête ;
    la prise commence à l'image locale `at`, elle saute à `jump` ; caméra fixe centrée sur `cam`."""
    p = br.new_page(viewport={'width': 1200, 'height': 928}, device_scale_factor=1)
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)[:160]))
    p.add_init_script(INIT); p.goto(url_of(sh['v']) + '?' + sh['q']); p.wait_for_function('last>0')
    p.evaluate("()=>{window.requestAnimationFrame=()=>0}"); p.wait_for_timeout(200)
    p.evaluate(SETUP_EN, [CW, CH, FOOT])
    if sh.get('setup'): p.evaluate("()=>{" + sh['setup'] + "}")
    d = f"{OUT}/{sh['name']}"; os.makedirs(d, exist_ok=True)
    meta = []; n = sh['e'] - sh['a']
    if EXPLORE: sh = dict(sh, at=0, a=0, e=EXPLORE); n = EXPLORE
    for k in range(sh['at'] + n):
        if k == 0 and sh['run']: p.evaluate("()=>keys.add('ArrowRight')")
        if k == sh['run']: p.evaluate("()=>keys.delete('ArrowRight')")
        if k == sh['jump']: p.evaluate("()=>{keys.add('Space');jumpPress()}")
        shot = k >= sh['at']
        r = p.evaluate("""([s,c])=>{FX.length=0;run(4);const out=[px,py,ground,mode,pose,FX.slice()];if(s)out.push(snapAt(c));return out}""", [shot, sh['cam']])
        if k > sh['jump'] + 6 and r[2]: p.evaluate("()=>keys.delete('Space')")
        if shot:
            g = sh['a'] + k - sh['at']
            Image.open(io.BytesIO(base64.b64decode(r[6].split(',')[1]))).convert('RGB').save(f'{d}/{g:04d}.png')
            meta.append(dict(g=g, px=r[0], py=r[1], ground=r[2], mode=r[3], pose=r[4], fx=r[5]))
    json.dump(meta, open(f'{d}/meta.json', 'w'))
    print(sh['name'], sh['v'], sh['q'], len(meta), 'héroïne x', round(meta[0]['px']), '→', round(meta[-1]['px']), 'fx', sorted({k for m in meta for k in m['fx']}), errs[:1], flush=True)
    p.close()

SETUP_EN = """([CW,CH,FOOT])=>{
  document.querySelectorAll('header,footer,.hint,nav,aside').forEach(e=>e.style.display='none')
  window.CROP=document.createElement('canvas');CROP.width=CW;CROP.height=CH
  window.FX=[]; if(typeof fx==='function'){const f0=fx; fx=function(k,...r){FX.push(String(k));try{return f0(k,...r)}catch(e){}}}
  if(typeof chooseSalto==='function')chooseSalto=()=>false
  window.snapAt=c=>{cam=c;base=0;if(typeof look!=='undefined')look=0;render()
    const cv=document.querySelector('canvas'),s=scale
    const sx=Math.round((wide/2)*s-CW/2),sy=Math.round((VIEW*.75)*s-CH*FOOT)
    const k=CROP.getContext('2d');k.imageSmoothingEnabled=false;k.clearRect(0,0,CW,CH)
    k.drawImage(cv,sx,sy,CW,CH,0,0,CW,CH);return CROP.toDataURL('image/png')}
  window.run=n=>{for(let j=0;j<n;j++)tick(1/240)}
}"""

def url_of(v):
    return f'file://{REPO}/output/index.html' if v == 'v67' else f'file://{REPO}/versions/{v}/index.html'
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    for sh in edl.SHOTS:
        if want and sh['name'] not in want: continue
        if 'q' in sh:
            capture_enemy(br, sh); continue
        p = br.new_page(viewport={'width': 1200, 'height': 928}, device_scale_factor=1)
        errs = []; p.on('pageerror', lambda e: errs.append(str(e)[:160]))
        p.add_init_script(INIT); p.goto(url_of(sh['v'])); p.wait_for_function('last>0')
        p.evaluate("()=>{window.requestAnimationFrame=()=>0}"); p.wait_for_timeout(200)
        p.evaluate(SETUP, [CW, CH, FOOT, HX])
        pre = sh.get('pre', PRE)
        p.evaluate(f"()=>run({4 * pre})")
        if 'px0' in sh: p.evaluate(f"()=>{{px={sh['px0']}}}")
        d = f"{OUT}/{sh['name']}"; os.makedirs(d, exist_ok=True)
        meta = []; held = False; land_wait = False
        for g in range(sh['e']):
            js = []
            if g in edl.JUMPS:
                js.append("SALTO=%s;keys.add('Space');jumpPress()" % ('true' if sh.get('salto') == g else 'false'))
                held = True
            if sh.get('fury') == g: js.append("activateFury()")
            dd = sh.get('dash'); dd = dd if isinstance(dd, tuple) else (dd,)
            if g in dd: js.append("pressAir()")
            if sh.get('spin') == g: js.append("startSpin()")
            if sh.get('px_at', (None,))[0] == g: js.append(f"px={sh['px_at'][1]}")
            if g == sh['a'] and sh.get('px_shift'): js.append(f"px+={sh['px_shift']}")   # recale le fond sur la prise précédente
            if js: p.evaluate("()=>{" + ";".join(js) + "}")
            shot = g >= sh['a']
            r = p.evaluate("""s=>{FX.length=0;run(4);const out=[px,py,ground,mode,pose,typeof age!=='undefined'?age:0,
                 typeof furyLeft!=='undefined'?furyLeft:0,vx,vy,FX.slice()];if(s)out.push(snap());return out}""", shot)
            if held and r[2] and g > max(j for j in edl.JUMPS if j <= g) + 6:
                p.evaluate("()=>keys.delete('Space')"); held = False
            if shot:
                Image.open(io.BytesIO(base64.b64decode(r[10].split(',')[1]))).convert('RGB').save(f'{d}/{g:04d}.png')
                meta.append(dict(g=g, px=r[0], py=r[1], ground=r[2], mode=r[3], pose=r[4], age=r[5], fury=r[6], vx=r[7], vy=r[8], fx=r[9]))
        json.dump(meta, open(f'{d}/meta.json', 'w'))
        lands = [m['g'] for i, m in enumerate(meta) if i and m['ground'] and not meta[i - 1]['ground']]
        print(sh['name'], sh['v'], len(meta), 'atterrissages', lands, 'sommet', round(min(m['py'] for m in meta), 1),
              'fx', sorted({k for m in meta for k in m['fx']}), errs[:1], flush=True)
        p.close()
    br.close()
