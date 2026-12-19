"""Contrôles du Bastion (V66) : planche, apparition, choix des attaques, préavis,
coups uniques, poussée, charge verrouillée, garde, blocage, bris, noyau exposé, mort."""
import json, os
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

meta = json.load(open('bastion.json'))
sheet = np.asarray(Image.open('bastion.png'))
W, H = meta['w'], meta['h']
assert sheet.shape[:2] == (14 * H, 6 * W), 'planche 14 × 6 (12 rangées du joueur, trot et ruée)'
assert len(meta['palette']) <= 12, 'palette courte'
for n in range(84):
    r, c = divmod(n, 6)
    assert (sheet[r * H:(r + 1) * H, c * W:(c + 1) * W, 3] > 0).any(), f'image {r}·{c} vide'
# Taille demandée : environ 76 × 56 pixels au repos, la même sur toutes les poses debout.
sizes = []
for name in ('repos', 'marche', 'garde', 'pilon', 'poussee', 'charge', 'degats', 'bris'):
    r = meta['rows'].index(name)
    cell = sheet[r * H:(r + 1) * H, 0:W, 3] > 0
    ys, xs = np.nonzero(cell)
    sizes.append((name, xs.max() - xs.min() + 1, ys.max() - ys.min() + 1))
    assert cell[meta['anchor'][1] - 1].any() and not cell[meta['anchor'][1]:].any(), f'pieds {name}'
rw, rh = sizes[0][1:]
assert abs(rw - 76) <= 2 and abs(rh - 56) <= 2, f'taille du repos {rw} × {rh}'
for name, w, h in sizes:
    assert abs(h - rh) <= 4, f'hauteur de {name} : {h} contre {rh}'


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


for rn in (0, 1):
    v = [flicker(rn, k, (k + 1) % 6) for k in range(6)]
    assert max(v) < .3 and sum(v) / 6 < .2, f'clignotement rangée {rn} : {v}'
# V68 · Trot de crabe : d'une image à l'autre, les pattes bougent nettement (sous la hanche),
# la carapace reste la même (au rebond d'un pixel près).
ay = meta['anchor'][1]
for name in ('trot', 'ruee'):
    r = meta['rows'].index(name)
    legs, shell = [], []
    for k in range(6):
        A = sheet[r * H:(r + 1) * H, k * W:(k + 1) * W, 3] > 0
        B = sheet[r * H:(r + 1) * H, (k + 1) % 6 * W:((k + 1) % 6 + 1) * W, 3] > 0
        legs.append((A[ay - 9:ay] != B[ay - 9:ay]).sum())
        top = min((A[:ay - 9] != B[:ay - 9]).sum(), (A[:ay - 10] != B[1:ay - 9]).sum(), (A[1:ay - 9] != B[:ay - 10]).sum())
        shell.append(top)
    assert min(legs) >= 25, f'pattes du {name} trop immobiles : {legs}'
    assert max(shell) <= 12, f'carapace du {name} qui bouge : {shell}'
print(f'Planche : 14 rangées × 6 images, {len(meta["palette"])} couleurs, repos {rw} × {rh} pixels, '
      'poses debout de même hauteur, pieds sur le sol, repos et marche sans clignotement.')

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None, args=['--no-sandbox'])
    p = br.new_page(viewport={'width': 1280, 'height': 720})
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    url = os.getenv('SILLAGE_URL', 'http://127.0.0.1:3000')
    for q in ('/', '/?boss', '/?fauche', '/?scarabees'):
        p.goto(url + q)
        p.wait_for_function('last>0')
        assert p.evaluate('ba.state') == 'off', 'pas de Bastion ailleurs ' + q
    p.goto(url + '/')
    p.wait_for_function('last>0')
    door = p.evaluate("""()=>{window.requestAnimationFrame=()=>0
      const a=blocks.includes(BA_DOOR);fa.state='gone';tick(1/240);return [a,blocks.includes(BA_DOOR)]}""")
    assert door == [True, False], f'porte du passage {door}'
    p.goto(url + '/?bastion')
    p.wait_for_function('last>0')
    res = p.evaluate("""()=>{
     window.requestAnimationFrame=()=>0
     const check=(ok,what)=>{if(!ok)throw new Error(what+' '+JSON.stringify({ba:[ba.state,ba.move,ba.k,Math.round(ba.x),ba.face,ba.hp],px,py,hearts,mode}))}
     const run=s=>{for(let i=0;i<Math.round(s*240);i++)tick(1/240)}
     const until=(f,max=4)=>{let t=0;while(!f()&&t<max){tick(1/240);t+=1/240}return t}
     const place=(x,d)=>{px=x;py=0;ground=true;mode='idle';dir=d;vx=vy=0;cam=x;invuln=0;hearts=5}
     const setup=(side,gap,front=true)=>{
      resetRoom();ba.x=5860;ba.face=side;ba.state='observe';ba.wait=99;ba.cool={};ba.last='';ba.pressure=[];ba.hitsTaken=[];ba.guardCool=-99
      place(ba.x+(front?side:-side)*gap,-(front?side:-side))
     }
     const role=()=>baRole()
     const log=[]
     check(ba.state==='wait','attend dans le passage')
     for(const side of [1,-1]){
      const share=(gap,names)=>{let n=0
       for(let i=0;i<40;i++){setup(side,gap);seed=(i+1)*2654435761|0;baDecide();if(names.includes(ba.move)||names.includes(ba.state))n++}
       return n/40}
      check(share(50,['poussee','balayage'])>=.8,'poussée ou balayage de près')
      check(share(140,['pilon'])>=.5&&share(140,['pilon','marche','charge','balayage'])===1,'pilon à mi-distance')
      check(share(320,['charge','marche'])===1,'charge ou rapprochement de loin')
      // Préavis : le pilon s'annonce longuement ; aucun dégât pendant les préparations.
      const tells={}
      for(const [name,gap] of [['pilon',60],['poussee',30],['balayage',50],['charge',220]]){
       setup(side,gap);baStart(name)
       let early=false
       const t=until(()=>{invuln=0;if(hearts<5&&role()!=='hit'&&role()!=='dash')early=true;return role()==='hit'||role()==='dash'},3)
       check(!early,'pas de dégât pendant le préavis de '+name)
       check(t>=.45,'préavis '+name+' '+t.toFixed(2));tells[name]=Math.round(t*1000)
       // L'attaque ne blesse qu'une fois, même si la zone reste active plusieurs images.
       let hits=5-hearts,h=hearts
       until(()=>{invuln=0;if(hearts<h){hits++;h=hearts;px=clamp(px,BA_L+60,BA_R-60);py=0;ground=true;vy=0;mode='idle'}return ba.state!=='act'},4)
       check(hits===1,name+' blesse une seule fois ('+hits+')')
       check(ba.x>=BA_L+44&&ba.x<=BA_R-44,'reste dans le passage')
      }
      check(tells.pilon>=500,'anticipation lisible du pilon')
      // Charge plus rapide (au moins 400 px/s en pleine course).
      setup(side,300);baStart('charge');until(()=>baRole()==='dash',2);run(.35);const cx0=ba.x;run(.1)
      check(Math.abs(ba.x-cx0)>=40||ba.state!=='act','charge rapide ('+Math.round(Math.abs(ba.x-cx0)*10)+' px/s)')
      // Créature de passage : pas de jauge de boss, les cœurs de l'héroïne s'affichent.
      check(!foes.some(f=>f.max===BA_HP),'pas de jauge de boss')
      setup(side,120);ba.state='observe';run(.1);check(heartsShown()>0,'cœurs affichés pendant la rencontre')
      // Balayage : bas, il se saute.
      setup(side,50);baStart('balayage');until(()=>role()==='hit',2);py=-50;ground=false;mode='air';vy=0
      until(()=>{py=-50;vy=0;return ba.state!=='act'},2);check(hearts===5,'sauter le balayage')
      // Poussée : l'héroïne est projetée.
      setup(side,30);baStart('poussee');let pushed=0
      until(()=>{if(hearts<5&&!pushed)pushed=Math.abs(vx);return ba.state!=='act'},3);check(pushed>=300,'poussée qui projette ('+pushed+')')
      // Charge : direction verrouillée dès la préparation.
      setup(side,220);baStart('charge');const face=ba.face;run(.2);place(ba.x-side*200,side)
      until(()=>role()==='dash',2);const x0=ba.x;run(.3)
      check(ba.face===face&&Math.sign(ba.x-x0)===face,'charge verrouillée')
      // Pression : face à des attaques répétées, il finit par se mettre en garde.
      setup(side,46);let guarded=false
      for(let i=0;i<6&&!guarded;i++){if(ba.state==='observe')ba.wait=99;place(ba.x+side*46,-side);action('attack');for(let k=0;k<96;k++){tick(1/240);if(baGuarding())guarded=true}}
      check(guarded,'garde sous la pression')
      // Garde : de face, la pince bloque ; quatre blocages la brisent ; le noyau prend double dégât.
      setup(side,40);baGuard();until(()=>ba.move==='gardeTiens',2)
      const hp0=ba.hp
      let blocks=0
      for(let i=0;i<8&&ba.state!=='bris';i++){ba.guardUntil=ba.clock+9;if(ba.state!=='garde'&&ba.state!=='blocage'){baGuard();ba.guardHits=blocks;until(()=>ba.move==='gardeTiens',2)}seed=i*7919+3;const g=ba.guardHits;place(ba.x+side*40,-side);action('attack');run(.4);if(ba.guardHits>g||ba.state==='bris')blocks++}
      check(ba.state==='bris','bris de garde après cinq blocages')
      check(Math.abs(hp0-ba.hp-1.25)<.01,'coups bloqués réduits au quart ('+(hp0-ba.hp)+')')
      until(()=>baRole()==='down',1);const hp1=ba.hp;place(ba.x+side*40,-side);action('attack');run(.4)
      check(Math.abs(hp1-ba.hp-2)<.01,'noyau exposé : double dégât')
      // Contourné : de dos, la garde ne protège pas.
      setup(side,40,false);baGuard();until(()=>ba.move==='gardeTiens',2);const hp2=ba.hp
      ba.guardUntil=ba.clock+9;place(ba.x-side*40,side);action('attack');run(.4)
      check(Math.abs(hp2-ba.hp-1)<.01&&ba.state==='degats','contourné, frappé de dos')
      // Après le pilon, le noyau reste exposé.
      setup(side,60);baStart('pilon');until(()=>role()==='open',3);const hp3=ba.hp
      place(ba.x+side*40,-side);invuln=99;action('attack');run(.35)
      check(Math.abs(hp3-ba.hp-2)<.01,'ouverture du pilon : double dégât')
      // Mort : la carapace se désagrège et reste un moment avant de s'effacer.
      setup(side,40);ba.hp=1;place(ba.x+side*40,-side);action('attack');run(.4)
      check(ba.state==='mort','mort');run(3);check(ba.state==='mort','débris encore visibles après 3 s')
      run(5);check(ba.state==='gone','disparition')
      log.push([side,tells])
     }
     // Combat libre : il ne quitte jamais le passage et ne reste pas en garde.
     resetRoom();place(5700,1);let guard=0,total=0
     for(let i=0;i<30*60;i++){
      tick(1/60);if(hearts<2)hearts=5;total++
      if(baGuarding())guard++
      if(i%120===0)place(5560+((i*53)%640),1)
      if(i%30===0&&Math.abs(px-ba.x)<110&&mode!=='attack'){dir=Math.sign(ba.x-px)||1;action('attack')}
      check(ba.x>=BA_L+43&&ba.x<=BA_R-43,'bornes')
     }
     log.push(['garde',Math.round(100*guard/total)])
     return log
    }""")
    assert not errors, errors
    for side, tells in res[:-1]:
        print(f'sens {side:+d} : attaques choisies selon la distance, préavis ' +
              ', '.join(f'{k} {v} ms' for k, v in tells.items()) +
              ' ; garde sous la pression, aucun dégât en préparation, un seul coup par attaque, balayage sauté, poussée qui projette, '
              'charge verrouillée, blocage, bris de garde, noyau exposé, coup de dos, mort et débris vérifiés')
    print(f'Combat libre de 30 s : le Bastion reste dans le passage, en garde {res[-1][1]} % du temps.')
    assert res[-1][1] < 40, 'garde trop présente'
    br.close()
