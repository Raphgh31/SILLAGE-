"""V67 : contrôle de la boucle publique et du laboratoire dans Chromium."""
import os
from playwright.sync_api import sync_playwright

url = os.getenv('SILLAGE_URL','http://127.0.0.1:3000')
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'), args=['--no-sandbox'])
    p = browser.new_page(viewport={'width':960,'height':640})
    errors = []
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.goto(url+'/?impacts=debug')
    p.wait_for_function('last>0')
    print(p.evaluate("""()=>{
     window.requestAnimationFrame=()=>0
     const check=(v,m)=>{if(!v)throw Error(m+' '+JSON.stringify(hits.last))}
     const [foe,scene,speed]=document.querySelectorAll('#atelier select')
     const run=(n,f=60)=>{for(let i=0;i<n;i++)impactFrame(1/f)}
     const setup=(i,s='Simple')=>{
       foe.selectedIndex=i;foe.onchange();scene.value=s;scene.onchange()
       check(Math.abs(cam-px)<120,'cadrage initial')
     }
     for(const hz of [30,60,120,144]){
      for(let i=0;i<5;i++){
       setup(i);run(Math.round(.19*hz),hz);render()
       check(hits.last?.damage===1&&hits.events.length===1,'coup unique '+i+' '+hz)
       check(Math.abs(cam-px)<wide/2,'hors champ')
       setup(i,'Fatal');run(Math.round(.21*hz),hz);render()
       check(hits.last?.fatal&&hits.last.damage===1,'mort '+i)
       check(!fa.arcs.length&&!ba.arcs.length&&!fa.shocks.length&&!meteors.length&&!stars.length,'dangers résiduels')
      }
     }
     setup(0,'Bris');ba.hp=.25;run(12)
     check(ba.hp===0&&ba.state==='mort'&&!ba.guardHits&&hits.last.fatal,'blocage fatal')
     setup(0,'Bris');run(10);check(ba.state==='bris'&&hits.last.broken,'bris')
     setup(0,'Noyau');run(12);check(ba.hp===BA_HP-2&&hits.last.weak,'noyau')
     setup(0,'Blocage');run(12);check(ba.hp===BA_HP-.25&&ba.guardHits===1,'bloc')
     setup(0,'Blocage');px=ba.x+48;dir=-1;run(12);check(ba.hp===BA_HP-1,'dos')
     setup(0);for(const n of Object.keys(BA_COOL))ba.cool[n]=ba.clock
     baDecide();check(ba.state==='observe'&&ba.wait>0,'attaques indisponibles')
     setup(1);run(4);check(hits.stop>0,'début gel')
     const a=[pose,px,fa.clock,atk.t].join()
     action('attack');impactFrame(.008);check([pose,px,fa.clock,atk.t].join()===a,'pose gelée')
     run(23);check(fa.hp===FA_HP-2&&hits.last.type==='revers','commande pendant gel')
     setup(0);px-=220;run(15);check(!hits.last&&!hits.stop,'vide')
     for(const d of [1,-1]){
      setup(0);dir=d;px=ba.x-d*55;pose=12
      const s=slashBox(),edge=d===1?s.r:s.l
      const body={l:edge-1,r:edge+1,t:-50,b:-20}
      check(contact(s,body),'portée')
      blocks.push({l:px+25*d-3,r:px+25*d+3,t:-120,b:0})
      check(!contact(s,body),'obstacle');blocks.pop()
      furyLeft=2;run(10);check(hits.last.fury&&hits.last.side===d,'Fury')
     }
     setup(2);scarabs.push({...scarabs[0],struck:new Set()});run(10)
     check(scarabs.every(s=>s.hp===SCAR_HP-1)&&hits.events.length===2,'plusieurs cibles')
     setup(0);hurtPlayer(px+30);hurtPlayer(px-30)
     check(hearts===4&&vx<0&&hits.last.state==='attack','invulnérabilité')
     setup(0,'Libre');jumpPress();run(6);hurtPlayer(px-5);check(vx>0&&hearts===4,'en vol')
     setup(0,'Pilon');run(70);check(hearts===4,'pilon')
     setup(1,'Déséquilibre');run(12)
     check(fa.state==='desequilibre'&&hits.last.type==='rupture','appuis')
     setup(1,'Survie');run(12);check(fa.state==='saut','survie')
     setup(0);keys.add('ArrowRight');run(9);check(hits.last.moving,'en mouvement')
     setup(0);run(4);action('attack');Object.defineProperty(document,'hidden',{value:true,configurable:true})
     document.dispatchEvent(new Event('visibilitychange'));delete document.hidden
     document.dispatchEvent(new Event('visibilitychange'))
     check(!hits.inputs.length&&last===0,'retour onglet sans rattrapage')
     setup(0,'Libre');px=BA_L+55;hurtPlayer(px+6);run(18)
     check(Number.isFinite(px)&&hearts===4&&px>=BA_L,'recul près de la porte')
     setup(2);const u=scarabs[0]
     px=u.x-10;pose=12;hearts=u.hp=1;u.state='charge';scarAnim(u,'charge');u.speed=SCAR_SPEED
     scarabTick(1/240)
     check(u.state==='mort'&&hearts===0&&downTime>0&&hits.events.length===2,'mort simultanée')
     check(Math.abs(hits.stop-.055)<1e-8,'durées non additionnées')
     run(90);check(hearts===HEARTS&&downTime===0,'retour après double mort')
     setup(0,'Libre')
     for(let i=0;i<80;i++)feedback('léger',px+i,py-40,1,'test','test',0,'repos','bois')
     check(hits.events.length===12,'plafond des effets');run(30)
     check(!hits.events.length,'expiration des effets')
     setup(0);const pulses=[]
     Object.defineProperty(navigator,'getGamepads',{configurable:true,value:()=>[{vibrationActuator:{playEffect:(k,v)=>pulses.push(v)}}]})
     padMode=true;hits.pulse=-1;muted=true;run(12);check(pulses.length===1&&pulses[0].duration<=110,'vibration simulée')
     hits.vibration=hits.camera=hits.particles=hits.flash=hits.freeze=0
     setup(0);run(5);render();check(!hits.stop&&kick(true)===0&&pulses.length===1&&ba.hp===21,'effets coupés')
     hits.speed=0;const clock=ba.clock;run(3);check(ba.clock===clock,'pause')
     hits.step=true;run(1);check(Math.abs(ba.clock-clock-1/60)<1e-6,'pas')
     hits.speed=1;hits.infinite=true
     for(let i=0;i<10800;i++){
      if(i%42===0)action('attack')
      impactFrame(1/60)
      check(hits.events.length<=12&&Number.isFinite(px+py+ba.x),'stabilité')
     }
     return 'Impacts : 5 ennemis, 30–144 Hz, garde, commandes, confort, 180 s simulées.'
    }"""))
    p.goto(url+'/?bastion')
    p.wait_for_function('last>0')
    assert p.locator('#atelier').count()==0 and not errors,errors
    browser.close()
