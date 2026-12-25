"""Le Bastion « Tôle de la ligne » (?ligne) : inerte sans son mot, barème de Raph, préavis, câbles attachés et calmes au repos."""
import os
from playwright.sync_api import sync_playwright

url = os.environ.get('SILLAGE_URL', 'http://127.0.0.1:3000')
with sync_playwright() as pw:
    n = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'), args=['--no-sandbox'])
    p = n.new_page(viewport={'width': 1152, 'height': 648}); erreurs = []
    p.on('pageerror', lambda e: erreurs.append(str(e)))

    def ouvrir(q):
        p.goto(url+q); p.wait_for_function('window.vallee&&vallee.pret()'); p.evaluate('loop=()=>{}')
    ouvrir('/?vallee&jeu&chapitre&peint')
    assert p.evaluate('[LIGNE,li.etat,liCables.length,!!window.ligne]') == [False, 'non', 0, False]
    ouvrir('/?vallee&jeu&chapitre&peint&ligne&lieu=rive')
    # 1. Barème : ce que chaque geste retire vraiment, et le temps qu'il laisse pour réagir (0,45 s au moins, voir docs/bestiaire.md).
    r = p.evaluate('''()=>{tick(1/240);const R={pv:[hearts,li.vie]}
      for(const nom of ['pilon','poussee','balayage','charge']){
        resetRoom();for(let i=0;i<60;i++)tick(1/240)
        px=li.x-(nom==='charge'?200:nom==='poussee'?60:90);li.face=-1;li.etat='observe';liAttaquer(nom)
        let t=0,agit=null;const avant=hearts
        for(let i=0;i<240*3&&hearts===avant;i++){tick(1/240);t+=1/240;if(agit===null&&(liRole()==='hit'||li.geste==='ruee'))agit=t}
        R[nom]=[avant-hearts,agit>=.45]}
      return R}''')
    assert r == {'pv': [7, 13], 'pilon': [1, True], 'poussee': [1, True], 'balayage': [1, True], 'charge': [2, True]}, r
    # 2. Elle retire un point par coup, rien sur la garde ; cinq blocages brisent la garde ; le treizième coup l'abat.
    r = p.evaluate('''()=>{const R=[],essai=(prepare)=>{resetRoom();for(let i=0;i<60;i++)tick(1/240);px=li.x-70;dir=1;li.face=-1;prepare();const v=li.vie
        action('attack');for(let i=0;i<60;i++){invuln=9;tick(1/240)}return v-li.vie}
      R.push(essai(()=>liObserver(9)),essai(()=>{liObserver(9);liPose;li.etat='garde';liJouer('gardeTiens');li.gardeFin=1e9}))
      R.push(essai(()=>{li.etat='garde';liJouer('gardeTiens');li.gardeFin=1e9;li.blocs=4}),li.etat)
      R.push(essai(()=>{liObserver(9);li.vie=1}),li.etat);return R}''')
    assert r == [1, 0, 0, 'bris', 1, 'mort'], r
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
    assert not erreurs, erreurs
    n.close()
print('inerte sans son mot, barème, préavis, garde, reprise et câbles')
