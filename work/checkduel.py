"""Contrôles du Bretteur (V59) : copie du GIF, préavis, ruée, parade, coups, enchaînement."""
import json, os
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
import duel as source

# 1. Les 79 images, posées sur le fond du GIF, reproduisent l'original.
meta = json.load(open('duel.json'))
sheet = np.asarray(Image.open('duel.png')).astype(float)
N, bg, _, _, _, _ = source.extract()
ax, ay = meta['anchor']
l, t = source.ANCHOR_X - ax, source.FEET - ay
worst = 0
for i in range(meta['frames']):
    if str(i) in meta['veil']:
        continue
    x, y = i % meta['cols'] * meta['w'], i // meta['cols'] * meta['h']
    s = sheet[y:y + meta['h'], x:x + meta['w']]
    a = s[..., 3:] / 255
    back = np.repeat(bg[i, t:t + meta['h'], None, :], meta['w'], axis=1)
    out = back * (1 - a) + s[..., :3] * a
    rows = source.MIRROR - t
    err = np.abs(out[:rows] - N[i, t:t + rows, l:l + meta['w']]).max()
    worst = max(worst, err)
assert worst <= 6, f'écart {worst}'
print(f'79 images conformes au GIF (écart maximal {worst:.1f}/255).')

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None, args=['--no-sandbox'])
    p = br.new_page(viewport={'width': 1280, 'height': 720})
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.goto(os.getenv('SILLAGE_URL', 'http://127.0.0.1:3000') + '/?duel')
    p.wait_for_function('last>0')
    res = p.evaluate("""()=>{
     window.requestAnimationFrame=()=>0
     const check=(ok,what)=>{if(!ok)throw new Error(what+' '+JSON.stringify({st:duel.state,mv:duel.move,f:duel.frame,x:duel.x,hp:duel.hp,hearts,px,py}))}
     const run=s=>{for(let i=0;i<Math.round(s*240);i++)tick(1/240)}
     const until=(f,max=4)=>{let t=0;while(!f()&&t<max){tick(1/240);t+=1/240}return t}
     const place=(x,d=1)=>{px=x;py=0;ground=true;mode='idle';dir=d;vx=vy=0;cam=x}
     const fresh=(x,d,dx)=>{resetRoom();place(x,d);duel.x=dx;duel.state='guard';duel.seen=1;duel.wait=99;hearts=5;invuln=0}
     const log=[]
     // Engagement une seconde après l'apparition à l'écran.
     resetRoom();place(3700,1)
     const seen=until(()=>duel.state!=='idle')
     check(duel.move==='back'&&seen>.9&&seen<1.3,'engagement et salut')
     for(const side of [1,-1]){
      const hx=side>0?3700:4300, dx=side>0?3800:4200
      // Préavis d'au moins 0,45 s avant la coupe, puis la coupe touche de près.
      fresh(hx,side,dx);plan([['arc',.5],['back']])
      const tell=until(()=>duel.state==='act')
      check(tell>=.45,'préavis de la coupe')
      check(duel.face===-side,'face à l héroïne')
      const h0=hearts;until(()=>duel.move==='back');check(hearts<h0,'la coupe touche')
      // Ruée : traverse vite, touche au sol, s'esquive d'un saut au bon moment.
      fresh(hx,side,dx+side*260);plan([['focus'],['dash'],['brake']])
      until(()=>duel.move==='dash'&&duel.frame===38)
      const x0=duel.x,t0=until(()=>duel.move!=='dash')
      check(Math.abs(duel.x-x0)>=200&&t0<.75,'ruée rapide ('+Math.round(Math.abs(duel.x-x0))+' px)')
      fresh(hx,side,dx+side*260);plan([['focus'],['dash'],['brake']])
      until(()=>duel.move==='dash')
      until(()=>{if(ground&&Math.abs(duel.x-px)<120&&duel.frame>=37)jumpPress();return duel.move!=='dash'})
      check(hearts===5,'sauter par-dessus la ruée')
      // Parade en garde, riposte après deux parades.
      fresh(dx-side*40,side,dx);duel.wait=99
      action('attack');run(.3);check(duel.hp===28&&duel.parries.length===1,'parade')
      run(.4);action('attack');run(.3)
      check(duel.state==='tell'&&duel.pending==='sweep','riposte après deux parades')
      // Coup porté pendant le retour en garde.
      fresh(dx-side*45,side,dx);plan([['back']]);place(dx-side*45,side)
      action('attack');run(.2);check(duel.hp===27&&duel.hurt>=0,'coup pendant le retour')
      // Quatre coups rapides : il chancelle.
      fresh(dx-side*50,side,dx);duel.state='act';startMove('focus')
      for(let i=0;i<2;i++){place(dx-side*50,side);action('attack');run(.1);action('attack');run(.38)}
      check(duel.move==='stagger'||(duel.state==='tell'&&duel.pending==='sweep'),'chancellement après quatre coups')
      // Salto : retombe là où se trouvait l'héroïne ; l'onde blesse au sol.
      fresh(hx,side,dx+side*150);plan([['salto',.5],['slam'],['back']])
      const target=px
      until(()=>duel.move==='slam')
      check(Math.abs(duel.x-target)<12,'atterrissage du salto')
      check(hearts<5,'frappe et onde au sol')
      log.push([side,Math.round(tell*1000),Math.round(Math.abs(duel.x-x0))])
     }
     // Seconde phase : l'animation entière, dans l'ordre du GIF.
     fresh(3700,1,3830);duel.hp=12;invuln=99
     plan([['arc',.5],['sweep',.45],['focus'],['dash'],['salto',.15],['slam'],['back']])
     const seq=[]
     until(()=>{if(duel.move&&seq[seq.length-1]!==duel.move)seq.push(duel.move);return duel.state==='guard'},12)
     check(seq.join()==='arc,sweep,focus,dash,salto,slam,back','enchaînement complet '+seq.join())
     // Défaite.
     fresh(3700,1,3800);duel.hp=1;plan([['back']]);place(3755,1)
     action('attack');run(.2);check(duel.state==='dying','défaite');run(2);check(duel.state==='gone','disparition')
     render()
     return log
    }""")
    assert not errors, errors
    for side, tell, dash in res:
        print(f"sens {side:+d} : préavis {tell} ms, ruée {dash} px, parade, riposte, coups, chancellement, salto et onde vérifiés")
    print('Enchaînement complet de la seconde phase et défaite vérifiés.')
    br.close()
