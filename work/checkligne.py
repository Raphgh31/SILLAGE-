"""Le Bastion « Tôle de la ligne » (monde peint) : absent des blocs gris, barème de Raph, préavis, câbles attachés et calmes au repos."""
import os
from playwright.sync_api import sync_playwright

url = os.environ.get('SILLAGE_URL', 'http://127.0.0.1:3000')
with sync_playwright() as pw:
    n = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'), args=['--no-sandbox'])
    p = n.new_page(viewport={'width': 1152, 'height': 648}); erreurs = []
    p.on('pageerror', lambda e: erreurs.append(str(e)))

    def ouvrir(q):
        p.goto(url+q); p.wait_for_function('window.vallee&&vallee.pret()'); p.evaluate('loop=()=>{}')
    ouvrir('/?vallee&jeu&chapitre')
    assert p.evaluate('[LIGNE,li.etat,liCables.length,!!window.ligne]') == [False, 'non', 0, False]
    ouvrir('/?vallee&jeu&chapitre&peint&lieu=rive')
    # 1. Barème : ce que chaque geste retire vraiment, et le temps qu'il laisse pour réagir (0,45 s au moins, voir docs/bestiaire.md).
    r = p.evaluate('''()=>{tick(1/240);const R={pv:[hearts,li.vie]}
      for(const nom of ['pilon','poussee','balayage','revers','charge']){
        resetRoom();for(let i=0;i<60;i++)tick(1/240)
        px=li.x-(nom==='charge'?200:nom==='poussee'||nom==='revers'?60:90);li.face=-1;li.etat='observe';liAttaquer(nom)
        let t=0,agit=null;const avant=hearts
        for(let i=0;i<240*3&&hearts===avant;i++){tick(1/240);t+=1/240;if(agit===null&&(liRole()==='hit'||li.geste==='ruee'))agit=t}
        R[nom]=[avant-hearts,agit>=.45]}
      return R}''')
    assert r == {'pv': [7, 13], 'pilon': [1, True], 'poussee': [1, True], 'balayage': [1, True], 'revers': [1, True], 'charge': [2, True]}, r
    # 2. Elle retire un point par coup, rien sur la garde ; deux coups sur la garde déclenchent le revers ; le treizième coup l'abat.
    r = p.evaluate('''()=>{const R=[],essai=(prepare)=>{resetRoom();for(let i=0;i<60;i++)tick(1/240);px=li.x-70;dir=1;li.face=-1;prepare();const v=li.vie
        action('attack');for(let i=0;i<60;i++){invuln=9;tick(1/240)}return v-li.vie}
      R.push(essai(()=>liObserver(9)),essai(()=>{liObserver(9);liPose;li.etat='garde';liJouer('gardeTiens');li.gardeFin=1e9}))
      R.push(essai(()=>{li.etat='garde';liJouer('gardeTiens');li.gardeFin=1e9;li.blocs=1}),li.dernier)
      R.push(essai(()=>{liObserver(9);li.vie=1}),li.etat);return R}''')
    assert r == [1, 0, 0, 'revers', 1, 'mort'], r
    # 2 bis. Défauts vus par Raph : la charge doit sortir même face à une joueuse collée à lui, et on ne l'enchaîne pas :
    # deux coups, il se protège, deux coups encore, et son bouclier la soulève.
    r = p.evaluate('''()=>{resetRoom();let t=0,at=0,charges=0,revers=0,haut=0,av='',suite=0,pire=0,v=li.vie
      const ev=(t,k,on)=>window.dispatchEvent(new KeyboardEvent(on?'keydown':'keyup',{code:k,bubbles:true}))
      for(;t<20;t+=1/240){hearts=7;if(li.vie<5)li.vie=v=13;tick(1/240);at-=1/240;const d=Math.abs(px-li.x),s=Math.sign(li.x-px)||1
        ev(0,'ArrowRight',d>78&&s>0);ev(0,'ArrowLeft',d>78&&s<0);if(d<=78&&at<0&&mode!=='attack'&&ground){dir=s;action('attack');at=.32}
        if(li.geste!==av){if(li.geste==='ruee')charges++;if(li.geste==='revers')revers++;av=li.geste}
        if(li.geste==='revers')haut=Math.max(haut,LI.sol-py)
        if(liGarde())suite=0;if(li.vie<v)pire=Math.max(pire,++suite);v=li.vie}
      ev(0,'ArrowRight',false);ev(0,'ArrowLeft',false);return {charges,revers,haut,pire}}''')
    print('collée à lui, 20 s', r)
    assert r['charges'] >= 3 and r['revers'] >= 2 and r['haut'] > 45 and r['pire'] <= 4, r
    # 2 ter. Raph : la charge part dès qu'on prend trop ses distances, à un peu moins des trois quarts de la zone, plusieurs fois par combat.
    r = p.evaluate('''()=>{const essai=part=>{resetRoom();for(let i=0;i<240*2;i++)tick(1/240);li.x=LI.zone.r-60;li.face=-1;px=li.x-(LI.zone.r-LI.zone.l)*part;li.recharge={charge:li.horloge-2};li.rappel=99;liObserver(5)
        for(let i=0;i<24;i++)tick(1/240);return li.geste}
      const pres=essai(.5),loin=essai(.7);resetRoom();li.alerte=1;let n=0,av='';for(let t=0;t<40;t+=1/240){invuln=9;px=li.x>7792?LI.zone.l+10:LI.zone.r-10;py=LI.sol;vx=vy=0;tick(1/240);if(li.geste==='ruee'&&av!=='ruee')n++;av=li.geste}
      return {pres,loin,n}}''')
    print('à distance', r)
    assert r['pres'] != 'charge' and r['loin'] == 'charge' and r['n'] >= 5, r
    # Un coup reçu arrête l'image, plus longtemps pour la charge, et la coloration ne laisse aucune trace ensuite.
    r = p.evaluate('''()=>{const R=[];for(const nom of ['poussee','charge']){resetRoom();for(let i=0;i<60;i++)tick(1/240);px=li.x-(nom==='charge'?200:60);li.face=-1;li.etat='observe';liAttaquer(nom)
        for(let i=0;i<700&&!li.mal;i++)tick(1/240);render();R.push(li.mal?.n,+hits.stop.toFixed(2));for(let i=0;i<240;i++)tick(1/240);render();R.push(liMal(.45))}return R}''')
    assert r == [1, .13, 0, 2, .2, 0], r
    # 3. Vaincue, elle reprend sur la rive avec toute sa vie, et lui aussi.
    r = p.evaluate('''()=>{resetRoom();hearts=1;li.vie=4;hurtPlayer(li.x,'Bastion','blessure');for(let i=0;i<240*1.3;i++)tick(1/240);return [hearts,li.vie,downTime<=0]}''')
    assert r == [7, 13, True], r
    # 4. Câbles : tenus à leur attache, jamais étirés ni sous la neige, même en pleine charge ; au repos, ceux du sol ne bougent plus d'un pixel.
    r = p.evaluate('''()=>{resetRoom();invuln=1e9;px=li.x-320;li.etat='observe';liAttaquer('charge');let trou=0,etire=0,sous=0
      const voir=()=>{for(const c of liCables){trou=Math.max(trou,Math.hypot(c.p[0].x-c.a[0],c.p[0].y-c.a[1]));let L=0;c.p.forEach((a,i)=>{sous=Math.max(sous,a.y-LI.sol/2);if(i)L+=Math.hypot(a.x-c.p[i-1].x,a.y-c.p[i-1].y)});etire=Math.max(etire,L/((c.n-1)*c.seg))}}
      for(let i=0;i<240*3;i++){tick(1/240);voir()}
      li.vie=13;li.etat='observe';liJouer('repos');li.attente=1e9;px=li.x+li.face*200
      for(let i=0;i<240*6;i++){li.gardeA=li.horloge;li.loin=0;tick(1/240)}
      let bouge=0,avant=''
      for(let i=0;i<120;i++){for(let k=0;k<4;k++){li.loin=0;tick(1/240)};for(const c of liCables)c.fixer();const s=liCables.slice(0,2).map(c=>c.p.slice(c.n>>1).map(a=>[a.rx,a.ry]).join()).join('/');if(avant&&s!==avant)bouge++;avant=s}
      return {trou,etire,sous,bouge}}''')
    print('câbles', r)
    assert r['trou'] < .01 and r['etire'] < 1.25 and r['sous'] <= .1 and r['bouge'] <= 3, r
    # 5. Dans le jeu complet : il est là en partant du Village, garde sa défaite, et rentrer au Village rend ses forces à l'héroïne.
    ouvrir('/?vallee&jeu&chapitre&peint')
    r = p.evaluate('''()=>{const R=[LIGNE,hearts,li.etat,px<3000];const aller=x=>{valleePlace(x,LI.sol,1,false);chCamera()}
      aller(li.x-250);for(let i=0;i<240;i++){invuln=9;tick(1/240)}R.push(li.alerte>0)
      li.vie=1;liObserver(9);px=li.x-70;dir=1;li.face=-1;action('attack');for(let i=0;i<240;i++){invuln=9;tick(1/240)}R.push(li.etat)
      hearts=2;aller(5200);for(let i=0;i<30;i++)tick(1/240);R.push(hearts);valleePlace(3700,-112,-1,false);for(let i=0;i<30;i++)tick(1/240);R.push(hearts);aller(LI.zone.l+70);for(let i=0;i<240;i++)tick(1/240);R.push(li.etat);return R}''')
    assert r == [True, 7, 'ronde', True, True, 'mort', 2, 7, 'mort'], r
    assert not erreurs, erreurs
    n.close()
print('absent des blocs gris, barème, préavis, garde, reprise et câbles')
