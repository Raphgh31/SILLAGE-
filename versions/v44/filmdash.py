"""Filme le dash d'une version du jeu, pas à pas (240 Hz), recadré sur le personnage.
usage : python3 filmdash.py URL dossier
Écrit dossier/<scène>_<n>.png : une image par pas de 1/240 s (le ralenti ×4 se lit à 60 i/s,
la vitesse réelle garde une image sur quatre)."""
from playwright.sync_api import sync_playwright
import base64, io, os, sys
from PIL import Image

url, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
SCENES = {
    # nom : (préparation JS, nombre de pas filmés)
    'sol_droite': ("resetRoom();dir=1;gp.axes[0]=0;l2(0);run(30);l2(.7)", 150),
    'sol_gauche': ("resetRoom();dir=-1;gp.axes[0]=0;l2(0);run(30);l2(.7)", 150),
    'vol_droite': ("resetRoom();dir=1;gp.axes[0]=0;l2(0);keys.add('Space');jumpPress();run(50);keys.delete('Space');pressAir()", 200),
    'fury_sol': ("resetRoom();activateFury();run(30);dir=1;gp.axes[0]=0;l2(0);l2(.7)", 150),
}
W, H, CW, CH = 1200, 928, 560, 300
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'), args=['--no-sandbox'])
    p = br.new_page(viewport={'width': W, 'height': H})
    p.add_init_script("""window.gp={connected:true,mapping:'standard',id:'DualSense',axes:[0],buttons:[]}
    Object.defineProperty(navigator,'getGamepads',{value:()=>[window.gp]})""")
    p.goto(url)
    p.wait_for_function('last>0')
    p.evaluate("""()=>{window.run=(n,dt=1/240)=>{for(let j=0;j<n;j++)tick(dt)}
      window.l2=v=>{gp.buttons[6]={value:v};gamepad()}
      document.querySelectorAll('header,footer,.hint').forEach(e=>e.style.display='none')}""")
    for name, (prep, n) in SCENES.items():
        p.evaluate("()=>{" + prep + "}")
        shots = p.evaluate("""n=>{const out=[];const c=document.querySelector('canvas')
          for(let i=0;i<n;i++){tick(1/240);render()
            const s=scale,ox=wide/2-cam,oy=VIEW*.75-base
            out.push([c.toDataURL('image/png'),Math.round((ox+px)*s),Math.round((oy+py)*s)])}
          return out}""", n)
        # cadrage fixe : centré sur la position moyenne du personnage pendant la scène
        cx = sum(s[1] for s in shots) // len(shots); cy = min(s[2] for s in shots) - 40
        for i, (data, x, y) in enumerate(shots):
            im = Image.open(io.BytesIO(base64.b64decode(data.split(',')[1]))).convert('RGB')
            x0 = max(0, min(im.width - CW, cx - CW // 2)); y0 = max(0, min(im.height - CH, cy - CH // 2 - 20))
            im.crop((x0, y0, x0 + CW, y0 + CH)).save(f'{out}/{name}_{i:03d}.png')
        print(name, len(shots))
    br.close()
