"""Contrôles du Scarabraise (V61) : planche, patrouille, préavis, charge, coups et mort."""
import json, os
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

meta = json.load(open('scarabraise.json'))
sheet = np.asarray(Image.open('scarabraise.png'))
assert sheet.shape[:2] == (7 * meta['h'], 6 * meta['w']), 'planche 7 × 6'
for n, b in enumerate(meta['boxes']):
    r, c = divmod(n, 6)
    cell = sheet[r * meta['h']:(r + 1) * meta['h'], c * meta['w']:(c + 1) * meta['w'], 3] > 0
    assert cell.any(), f'image {r}·{c} vide'
    # Pieds sur la ligne commune (rangées debout), sauf la mort qui s'effondre.
    if r < 6:
        assert abs(b[3]) <= 1, f'pieds décalés {r}·{c}'
# V62 · Pas de clignotement : d'une image à l'autre du repos et de la marche,
# peu de pixels communs changent de teinte (le vrai mouvement seulement).
def churn(r, a, b):
    A = sheet[r * meta['h']:(r + 1) * meta['h'], a * meta['w']:(a + 1) * meta['w']].astype(int)
    B = sheet[r * meta['h']:(r + 1) * meta['h'], b * meta['w']:(b + 1) * meta['w']].astype(int)
    both = (A[..., 3] > 0) & (B[..., 3] > 0)
    return ((np.abs(A[..., :3] - B[..., :3]).max(-1) > 0) & both).sum() / both.sum()
for r in (0, 1):
    values = [churn(r, k, (k + 1) % 6) for k in range(6)]
    assert max(values) < .3 and sum(values) / 6 < .2, f'clignotement rangée {r} : {values}'
print('Planche : 7 rangées × 6 images, pieds alignés, zones de contact relevées, sans clignotement.')

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None, args=['--no-sandbox'])
    p = br.new_page(viewport={'width': 1280, 'height': 720})
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    url = os.getenv('SILLAGE_URL', 'http://127.0.0.1:3000')
    p.goto(url + '/')
    p.wait_for_function('last>0')
    assert p.evaluate('scarabs.length') == 0, 'pas de Scarabraise dans les autres contrôles automatiques'
    p.goto(url + '/?scarabees')
    p.wait_for_function('last>0')
    res = p.evaluate("""()=>{
     window.requestAnimationFrame=()=>0
     const check=(ok,what)=>{if(!ok)throw new Error(what+' '+JSON.stringify(scarabs.map(s=>[s.state,s.k,s.x,s.dir,s.hp]))+' '+JSON.stringify({px,py,hearts}))}
     const run=s=>{for(let i=0;i<Math.round(s*240);i++)tick(1/240)}
     const until=(f,max=4)=>{let t=0;while(!f()&&t<max){tick(1/240);t+=1/240}return t}
     const place=(x,y,d)=>{px=x;py=y;ground=true;mode='idle';dir=d;vx=vy=0;cam=x;invuln=0;hearts=5}
     // Patrouille : 20 s sans quitter son rebord, héroïne loin.
     resetRoom();place(600,0,1)
     const limits=scarabs.map(s=>[s.l,s.r])
     for(let i=0;i<20*60;i++){run(1/60);scarabs.forEach((s,k)=>check(s.x>=limits[k][0]-.01&&s.x<=limits[k][1]+.01,'patrouille'))}
     const log=[]
     for(const side of [1,-1]){
      resetRoom();const s=scarabs[0]
      s.x=side>0?1100:1480;s.dir=side;s.state='repos';s.wait=99
      place(s.x+side*150,0,-side)
      const seen=until(()=>s.state==='preparation',1)
      check(s.state==='preparation'&&s.dir===side,'repère l héroïne de face')
      const tell=until(()=>s.state==='charge',2)
      check(tell>=.9,'préavis de la charge ('+tell.toFixed(2)+' s)')
      until(()=>hearts<5||s.state!=='charge',2)
      check(hearts===4,'la charge blesse')
      check(s.x>=s.l&&s.x<=s.r,'charge sur son rebord')
      until(()=>s.state==='repos',3)
      check(s.x>=s.l&&s.x<=s.r,'reste sur son rebord')
      // Un saut au bon moment passe par-dessus.
      resetRoom();const t=scarabs[0]
      t.x=side>0?1100:1250;t.dir=side;t.state='repos';t.wait=99
      place(t.x+side*140,0,-side)
      until(()=>t.state==='charge',3)
      until(()=>{if(ground&&Math.abs(t.x-px)<80)jumpPress();return t.state!=='charge'},3)
      check(hearts===5,'sauter la charge')
      // Trois coups au sabre : il se brise, puis disparaît.
      resetRoom();const u=scarabs[0]
      u.x=1300;u.dir=-side;u.state='repos';u.wait=99
      for(let i=0;i<3;i++){place(u.x-side*42,0,side);u.state=u.state==='mort'?'mort':'repos';action('attack');run(.55)}
      check(u.state==='mort'&&u.hp===0,'trois coups')
      run(2.5);check(!scarabs.includes(u),'disparition')
      log.push([side,Math.round(tell*1000)])
     }
     render()
     return log
    }""")
    assert not errors, errors
    for side, tell in res:
        print(f'sens {side:+d} : préavis de charge {tell} ms, charge qui blesse et s arrête au bord, saut, trois coups, mort vérifiés')
    br.close()
