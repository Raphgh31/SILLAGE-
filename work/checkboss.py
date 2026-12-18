"""Contrôles du boss (V57) : copie du GIF, déclenchement, vagues, coups et dégâts."""
import json, os
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
import boss as source

# 1. Les 77 images, posées sur le gris du GIF (avec le voile des flashs),
#    reproduisent l'original réduit à ses pixels natifs.
meta = json.load(open('boss.json'))
sheet = np.asarray(Image.open('boss.png')).astype(float)
N = source.native_frames()
_, _, (l, t, r, b), _, _ = source.extract()
assert (r - l, b - t) == (meta['w'], meta['h']), 'cadre'
worst = 0
for i in range(meta['frames']):
    x, y = i % meta['cols'] * meta['w'], i // meta['cols'] * meta['h']
    s = sheet[y:y + meta['h'], x:x + meta['w']]
    v = meta['grey'] + meta['veil'].get(str(i), 0) * (meta['veil_rgb'] - meta['grey'])
    a = s[..., 3:] / 255
    out = np.full(s[..., :3].shape, v) * (1 - a) + s[..., :3] * a
    rows = source.BAND - t
    err = np.abs(out[:rows] - N[i, t:t + rows, l:r]).max()
    worst = max(worst, err)
assert worst <= 6, f'écart {worst}'
print(f'77 images conformes au GIF (écart maximal {worst:.1f}/255).')

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None, args=['--no-sandbox'])
    p = br.new_page(viewport={'width': 1280, 'height': 720})
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.goto(os.getenv('SILLAGE_URL', 'http://127.0.0.1:3000') + '/?boss')
    p.wait_for_function('last>0')
    res = p.evaluate("""()=>{
     window.requestAnimationFrame=()=>0
     const check=(ok,what)=>{if(!ok)throw new Error(what+' '+JSON.stringify({st:boss.state,f:boss.frame,hp:boss.hp,hearts,px,py}))}
     const run=s=>{for(let i=0;i<Math.round(s*240);i++){tick(1/240)}}
     const place=(x,y,d)=>{px=x;py=y;ground=true;mode='idle';dir=d;vx=vy=0;cam=x;base=y}
     resetRoom()
     // Hors de vue : le boss attend, bras croisés.
     place(1500,0,1);run(3)
     check(boss.state==='dormant'&&boss.frame===0,'repos hors champ')
     // Dans le champ : deux secondes puis l'animation, à 60 ms par image.
     place(2420,0,1)
     let seen=0
     while(boss.state==='dormant'&&seen<5){tick(1/240);if(bossVisible())seen+=1/240}
     check(boss.state==='cast'&&Math.abs(seen-2)<.01,'déclenchement 2 s après l apparition ('+seen.toFixed(3)+' s)')
     run(.17);check(boss.frame===2&&!meteors.length&&!events.length,'mains croisées')
     run(.03);check(boss.frame===3&&meteors.length+events.length>0,'pierres à l ouverture des mains')
     check(meteors.every(m=>m.d>=14&&m.T>=.7),'taille et préavis')
     while(boss.frame<30)run(1/240)
     check(Math.abs(veil-.526)<.01,'voile du flash')
     run(.07);check(boss.frame===31,'rythme du GIF')
     let lastFrame=boss.frame;while(boss.state==='cast')run(1/240)
     check(boss.state==='rest'&&boss.cycle===1,'fin de l animation')
     // Coups au sabre : depuis la corniche haute vers la droite, la centrale vers la gauche.
     meteors=[];events=[]
     const hp=boss.hp
     place(2745,-170,1);action('attack');run(.15)
     check(boss.hp===hp-1&&boss.hurt>=0,'coup vers la droite, 65 ms après l appui');run(.5)
     place(2895,-112,-1);action('attack');run(.62)
     check(boss.hp===hp-2,'coup vers la gauche')
     place(2895,-112,-1);action('attack');run(.62)
     check(boss.hp===hp-3,'un seul dégât par coup')
     // Une pierre sur le joueur : un cœur en moins, recul, invulnérabilité.
     place(2400,0,1);meteors=[];events=[];invuln=0
     const h=hearts
     rain(2400,20,'magma',0,1);run(1.3)
     check(hearts===h-1&&invuln>0,'dégât reçu')
     const left=hearts;rain(2400,20,'magma',0,.9);run(.8)
     check(hearts===left,'invulnérabilité')
     // Plus de cœur : retour à l'entrée de l'arène, combat remis à zéro.
     hearts=1;invuln=0;hurtPlayer(px+5);run(1.3)
     check(hearts===5&&boss.hp===BOSS_HP&&boss.state==='dormant'&&Math.abs(px-2370)<1,'reprise')
     // Défaite.
     boss.hp=1;boss.seen=1;place(2745,-170,1);action('attack');run(.62)
     check(boss.state==='dying','défaite');run(2)
     check(boss.state==='gone','disparition')
     render()
     return 'ok'
    }""")
    assert res == 'ok' and not errors, errors
    print('Boss : attente de 2 s, pierres à l ouverture des mains, flash, coups dans les deux sens, dégâts et reprise vérifiés.')
    br.close()
