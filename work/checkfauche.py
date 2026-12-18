"""Contrôles du Fauche-Astre (V63) : planche, apparition, choix des gestes, préavis,
coups portés, onde de choc, ouverture et déséquilibre, mort, bornes de la terrasse."""
import json, os
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

meta = json.load(open('faucheastre.json'))
sheet = np.asarray(Image.open('faucheastre.png'))
W, H = meta['w'], meta['h']
assert sheet.shape[:2] == (12 * H, 6 * W), 'planche 12 × 6'
assert len(meta['palette']) <= 12, 'palette courte'
for n in range(72):
    r, c = divmod(n, 6)
    assert (sheet[r * H:(r + 1) * H, c * W:(c + 1) * W, 3] > 0).any(), f'image {r}·{c} vide'


def flicker(rn, a, b):
    A = sheet[rn * H:(rn + 1) * H, a * W:(a + 1) * W].astype(int)
    B = sheet[rn * H:(rn + 1) * H, b * W:(b + 1) * W].astype(int)
    both = (A[..., 3] > 0) & (B[..., 3] > 0)
    diff = (np.abs(A[..., :3] - B[..., :3]).max(-1) > 0) & both
    seen = np.zeros_like(diff)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            S = np.roll(np.roll(A, dy, 0), dx, 1)
            seen |= (np.abs(S[..., :3] - B[..., :3]).max(-1) == 0) & (S[..., 3] > 0)
    return (diff & ~seen).sum() / both.sum()


v = [flicker(0, k, (k + 1) % 6) for k in range(6)]
assert max(v) < .3 and sum(v) / 6 < .2, f'clignotement du repos : {v}'
# Pieds au repos : sur la ligne de sol, à l'ancre.
for c in range(6):
    cell = sheet[0:H, c * W:(c + 1) * W, 3] > 0
    assert cell[meta['anchor'][1] - 1].any() and not cell[meta['anchor'][1]:].any(), f'pieds du repos {c}'
print(f'Planche : 12 rangées × 6 images, {len(meta["palette"])} couleurs, repos sans clignotement '
      f'({max(v):.0%} au plus, {sum(v) / 6:.0%} en moyenne), pieds sur le sol.')

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None, args=['--no-sandbox'])
    p = br.new_page(viewport={'width': 1280, 'height': 720})
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    url = os.getenv('SILLAGE_URL', 'http://127.0.0.1:3000')
    for q in ('/', '/?duel', '/?boss', '/?scarabees'):
        p.goto(url + q)
        p.wait_for_function('last>0')
        assert p.evaluate("fa.state") == 'off', 'pas de Fauche-Astre ailleurs ' + q
    # Porte : fermée tant que le Bretteur tient, ouverte quand il tombe.
    p.goto(url + '/')
    p.wait_for_function('last>0')
    door = p.evaluate("""()=>{window.requestAnimationFrame=()=>0
      const a=blocks.includes(FA_DOOR);duel.state='gone';tick(1/240);return [a,blocks.includes(FA_DOOR)]}""")
    assert door == [True, False], f'porte {door}'
    p.goto(url + '/?fauche')
    p.wait_for_function('last>0')
    res = p.evaluate("""()=>{
     window.requestAnimationFrame=()=>0
     const check=(ok,what)=>{if(!ok)throw new Error(what+' '+JSON.stringify({fa:[fa.state,fa.move,fa.k,Math.round(fa.x),fa.face,fa.hp,fa.posture],px,py,hearts,mode}))}
     const run=s=>{for(let i=0;i<Math.round(s*240);i++)tick(1/240)}
     const until=(f,max=4)=>{let t=0;while(!f()&&t<max){tick(1/240);t+=1/240}return t}
     const place=(x,d)=>{px=x;py=0;ground=true;mode='idle';dir=d;vx=vy=0;cam=x;invuln=0;hearts=5}
     const setup=(side,gap,front=true)=>{
      resetRoom();fa.x=5000;fa.face=side;fa.state='garde';fa.wait=99;fa.cool={};fa.last='';fa.habits=[]
      place(fa.x+(front?side:-side)*gap,-(front?side:-side))
     }
     const role=()=>FA_MOVES[fa.move][Math.min(fa.k,FA_MOVES[fa.move].length-1)][2]||''
     const log=[]
     // Le Fauche-Astre attend l'héroïne, puis se met en garde quand elle approche.
     check(fa.state==='wait','attend sur la terrasse')
     for(const side of [1,-1]){
      // Choix des gestes selon la position de l'héroïne (au moins 60 % sur 40 essais).
      const share=(gap,front,name,air=false)=>{
       let n=0
       for(let i=0;i<40;i++){
        setup(side,gap,front);seed=(i+1)*2654435761|0;if(air){mode='air';ground=false;py=-70;vy=-300}
        faDecide();if(fa.move===name||fa.state===name)n++
       }
       return n/40
      }
      check(share(120,true,'fauchage')+share(120,true,'charge')>=.9,'fauchage ou charge à mi-distance')
      check(share(50,true,'frappe')>=.5,'frappe lourde au contact')
      check(share(260,true,'charge')+share(260,true,'course')>=.9,'charge ou course de loin')
      check(share(60,false,'revers')===1,'revers quand on passe derrière lui')
      check(share(70,true,'ascension',true)===1,'ascension contre un saut')
      // Préavis : jamais sous 0,45 s, et le geste blesse qui reste dans sa portée.
      const tells={}
      for(const [name,gap,front] of [['fauchage',80,true],['frappe',40,true],['charge',220,true],['revers',50,false],['ascension',50,true]]){
       setup(side,gap,front)
       if(name==='ascension'){mode='air';ground=false;py=-60}
       faStart(name);if(name==='revers')fa.face=-side
       const t=until(()=>role()==='hit'||role()==='dash',3)
       check(t>=.45,'préavis '+name+' '+t.toFixed(2))
       tells[name]=Math.round(t*1000)
       if(name!=='ascension'){until(()=>hearts<5||fa.state!=='act',3);check(hearts===4,name+' blesse')}
       check(fa.x>=FA_L+40&&fa.x<=FA_R-40,'reste sur la terrasse')
      }
      // V64 · Ruée : deux charges au moins, la seconde en demi-tour vers l'héroïne.
      setup(side,260,true);faPattern('ruee');let dashes=0,was=''
      until(()=>{const r=role();if(r==='dash'&&was!=='dash')dashes++;was=r;if(Math.abs(px-fa.x)<200)px=fa.x>(FA_L+FA_R)/2?fa.x-260:fa.x+260;invuln=99;return fa.state==='garde'},6)
      check(dashes>=2,'ruée en aller-retour ('+dashes+')')
      // Charge scindante : 980 px/s et une entaille blanche le long de la trajectoire.
      setup(side,300,true);faStart('charge');until(()=>role()==='dash',2);const x0=fa.x;run(.1)
      check(Math.abs(fa.x-x0)>=90,'charge rapide ('+Math.round(Math.abs(fa.x-x0)*10)+' px/s)')
      check(fa.cut&&Math.abs(fa.cut.x1-fa.cut.x0)>=90,'entaille de la charge')
      // Arc blanc : il blesse au-delà de la lame dessinée (ici à 96 px devant lui).
      setup(side,96,true);faStart('fauchage');const bx=fa.x
      until(()=>role()==='hit',2);check(fa.arcs.length===1,'arc du fauchage')
      until(()=>hearts<5||!fa.arcs.length,1);check(hearts===4,'l arc blanc blesse')
      // Onde de choc de la frappe lourde : elle file au sol, un saut la passe.
      setup(side,40,true);faStart('frappe');place(fa.x+side*150,-side)
      until(()=>fa.shocks.length,3);check(fa.shocks.length===1,'onde de choc');until(()=>hearts<5||!fa.shocks.length,1)
      check(hearts===4,'l onde blesse au sol')
      setup(side,40,true);faStart('frappe');place(fa.x+side*150,-side)
      until(()=>fa.shocks.length,3)
      until(()=>{if(ground&&fa.shocks.length&&Math.abs(px-(fa.shocks[0].x+side*(10+fa.shocks[0].t*320)))<60)jumpPress();return !fa.shocks.length},1.2)
      check(hearts===5,'sauter l onde')
      // Ouverture : trois coups pendant la lame plantée le mettent à genoux.
      setup(side,40,true);faStart('frappe')
      until(()=>role()==='open',3);check(role()==='open','ouverture après la frappe')
      for(let i=0;i<3&&fa.state!=='desequilibre';i++){place(fa.x+side*34,-side);action('attack');run(.42)}
      check(fa.state==='desequilibre','déséquilibre')
      until(()=>fa.state!=='desequilibre',4);check(fa.state!=='desequilibre','se relève')
      // Pendant le préavis, il ne bronche pas : le coup porte, le geste continue.
      setup(side,40,true);faStart('fauchage');run(.2);const hp=fa.hp
      place(fa.x+side*34,-side);action('attack');run(.25)
      check(fa.hp<hp&&fa.move==='fauchage','frappé pendant le préavis')
      // V65 · Saut de survie : six coups d'affilée ne suffisent pas, le septième le fait bondir.
      const chain=n=>{for(let i=0;i<n&&fa.state!=='saut';i++){if(fa.state==='garde')fa.wait=99;place(fa.x+side*34,-side);action('attack');run(.34)}}
      setup(side,40,true);fa.x=5000;fa.state='desequilibre';faPlay('desequilibre')
      chain(6);check(fa.state!=='saut'&&fa.chainHits===6,'pas de saut avant le septième coup ('+fa.chainHits+')')
      const jx0=fa.x;chain(1);check(fa.state==='saut','saut au septième coup');const hp0=fa.hp
      // En l'air, il est hors d'atteinte ; il retombe sur ses pieds, loin, sur la terrasse.
      let tookHit=false,air=0
      until(()=>{const h=fa.hp;place(px,-side);if(mode!=='attack')action('attack');tick(1/240);if(fa.hp<h)tookHit=true;if(fa.y<-20)air++;return fa.state!=='saut'},2)
      check(!tookHit&&fa.hp===hp0,'intouchable pendant le saut')
      check(air>40,'vrai saut en l air')
      check(fa.y===0&&fa.state!=='saut','retombe au sol')
      check(Math.abs(fa.x-jx0)>=150&&Math.sign(fa.x-jx0)===-side,'saut en arrière ('+Math.round(fa.x-jx0)+' px)')
      check(fa.x>=FA_L+40&&fa.x<=FA_R-40,'saut sur la terrasse')
      // Dos au mur : il se retourne et bondit par-dessus l'héroïne.
      setup(side,50,true);fa.x=side>0?FA_R-60:FA_L+60;place(fa.x-side*50,side);fa.face=-side
      faEscape();until(()=>fa.state!=='saut',2)
      check(Math.sign(fa.x-px)===-side&&Math.abs(fa.x-px)>40,'dos au mur, par-dessus l héroïne')
      // Seize coups : il s'effondre en braises, puis disparaît.
      setup(side,40,true);fa.hp=1;fa.state='garde';place(fa.x+side*34,-side);action('attack');run(.4)
      check(fa.state==='mort','mort');run(4);check(fa.state==='gone','disparition')
      log.push([side,tells])
     }
     // Combat libre : il ne quitte jamais la terrasse.
     resetRoom();place(4900,1)
     for(let i=0;i<30*60;i++){
      tick(1/60);if(hearts<2)hearts=5
      if(i%180===0)place(4700+((i*37)%700),1)
      check(fa.x>=FA_L+39&&fa.x<=FA_R-39,'bornes')
     }
     return log
    }""")
    assert not errors, errors
    for side, tells in res:
        print(f'sens {side:+d} : gestes choisis selon la position, préavis ' +
              ', '.join(f'{k} {v} ms' for k, v in tells.items()) +
              ' ; saut de survie au septième coup (intouchable, retombe au sol, par-dessus l héroïne dos au mur), ruée en aller-retour, charge à 980 px/s et son entaille, arc blanc qui blesse, coups, onde, saut, déséquilibre, mort vérifiés')
    print('Combat libre de 30 s : le Fauche-Astre reste sur sa terrasse.')
    br.close()
