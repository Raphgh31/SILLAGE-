"""Capture pas à pas (240 Hz, une image sur 2 gardée = 120 i/s) du jeu autonome.
usage : python3 capture.py fichier_html dossier"""
from playwright.sync_api import sync_playwright
import base64, io, os, sys, json
from PIL import Image
url, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
SCENES = {
    'dash': ("resetRoom();blocks.splice(1);px=-200;cam=px;dir=1;gp.axes[0]=0;l2(0);run(60)", [("", 70), ("l2(.7)", 110), ("l2(0)", 60)]),
    'fury': ("resetRoom();blocks.splice(1);px=-200;cam=px;dir=1;gp.axes[0]=0;l2(0);run(60)", [("", 16), ("activateFury()", 300), ("", 60), ("l2(.7)", 110), ("l2(0)", 60)]),
}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'), args=['--no-sandbox'])
    p = br.new_page(viewport={'width': 1200, 'height': 928})
    p.add_init_script("""window.gp={connected:true,mapping:'standard',id:'DualSense',axes:[0],buttons:[]}
    Object.defineProperty(navigator,'getGamepads',{value:()=>[window.gp]})""")
    p.goto(url); p.wait_for_function('last>0')
    p.evaluate("()=>{window.requestAnimationFrame=()=>0}"); p.wait_for_timeout(200)   # arrête la boucle temps réel
    p.evaluate("""()=>{window.run=(n,dt=1/240)=>{for(let j=0;j<n;j++)tick(dt)}
      window.l2=v=>{gp.buttons[6]={value:v};gamepad()}
      document.querySelectorAll('header,footer,.hint').forEach(e=>e.style.display='none')}""")
    for name, (prep, steps) in SCENES.items():
        p.evaluate("()=>{" + prep + "}")
        meta = []; k = 0
        for act, n in steps:
            if act: p.evaluate("()=>{" + act + "}")
            for i in range(0, n, 8):
                shots = p.evaluate("""m=>{const out=[];const c=document.querySelector('canvas')
                  for(let i=0;i<m;i++){tick(1/240);if(i%2==1){render()
                    const s=scale,ox=wide/2-cam,oy=VIEW*.75-base
                    out.push([c.toDataURL('image/png'),(ox+px)*s,(oy+py)*s,s])}}
                  return out}""", min(8, n - i))
                for data, x, y, s in shots:
                    Image.open(io.BytesIO(base64.b64decode(data.split(',')[1]))).convert('RGB').save(f'{out}/{name}_{k:04d}.png')
                    meta.append([x, y, s]); k += 1
        json.dump(meta, open(f'{out}/{name}.json', 'w'))
        print(name, k, meta[0])
    br.close()
