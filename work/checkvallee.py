"""Contrôle du prototype ?vallee : traversée, chutes, cadrages A/B/C, gel, fenêtres.

Servir output (python verifier.py le fait) ou définir SILLAGE_URL.
"""
import os
from playwright.sync_api import sync_playwright

URL = os.environ.get('SILLAGE_URL', 'http://127.0.0.1:3000') + '/?vallee'

TRAVERSEE = r'''(sens)=>{
 vallee.geler(true)
 // Un joueur simple : course tenue, saut maintenu aux bords, direction réglée en vol.
 const plan=sens>0
  ?[[726,910],[952,1060],[1110,1205],[1222,1380],[1556,1650]]
  :[[1628,1540],[1352,1208],[1184,1070],[1024,910],[864,680],[206,110]]
 if(sens>0)vallee.placer(110,-210,1)
 else vallee.placer(2000,-310,-1)
 let t=0,i=0,cible=null,chutes=0
 axis=sens
 while(t<60*240){
  if(ground&&cible!==null&&mode!=='air'){cible=null;keys.delete('Space')}
  if(ground&&i<plan.length&&(sens>0?px>=plan[i][0]:px<=plan[i][0])){
   cible=plan[i++][1];keys.add('Space');jumpPress()
  }else if(ground&&cible===null&&blocks.some(b=>{
    const x=sens>0?b.l-px:px-b.r
    return x>=HALF-2&&x<HALF+10&&b.t<py-V_PAS&&b.t>py-70})){
   // Une marche de neige trop haute pour la monter en marchant : on la saute.
   cible=px+sens*48;keys.add('Space');jumpPress()
  }
  if(cible!==null&&!ground)axis=Math.abs(cible-px)>10?Math.sign(cible-px):0
  else axis=sens
  const x0=px
  tick(1/240);t++
  if((px-x0)*sens<-40)chutes++
  if(sens>0&&px>2045)break
  if(sens<0&&px<150)break
 }
 axis=0;keys.clear()
 return {px,py,t:t/240,mode,chutes}
}'''

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'),
                                 args=['--no-sandbox'])
    p = browser.new_page(viewport={'width': 1920, 'height': 1080})
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.goto(URL)
    p.wait_for_function('window.vallee&&vallee.pret()')
    # 1. Traversée complète dans les deux sens, sur la physique du moteur.
    aller = p.evaluate(TRAVERSEE, 1)
    assert aller['px'] > 2045 and aller['t'] < 30 and not aller['chutes'], aller
    print('aller', aller)
    retour = p.evaluate(TRAVERSEE, -1)
    assert retour['px'] < 150 and retour['t'] < 30 and not retour['chutes'], retour
    print('retour', retour)
    # 2. Chute dans le lagon : reprise immédiate sur le dernier appui sûr (la plaque de glace).
    r = p.evaluate('''()=>{
     vallee.placer(910,-128,1);axis=1
     let tomb=false,prev=px
     for(let i=0;i<240*3;i++){tick(1/240);if(px<prev-5){tomb=true;axis=0};prev=px}
     return {px,py,ground,mode,tomb}
    }''')
    assert r['tomb'] and 860 < r['px'] < 966 and r['py'] < -118 and r['ground'], r
    print('chute et reprise', r)
    # 2 bis. Corniches plates : le dessus de chaque corniche est d'un seul niveau, et les pieds de
    # l'héroïne restent visibles (aucun relief du premier plan ne dépasse le bord où l'on marche).
    from vallee import lieu
    prof = lieu.profil()
    for c in lieu.plateformes():
        devant = [prof[x][0] for x in range(c['l'], c['r'], 2) if x in prof and prof[x][2] != 'glace']
        assert min(devant) >= c['t'] + 2, (c, min(devant))
        haut = {b['t'] for b in p.evaluate('VDATA.lieu.blocs') if c['l'] <= b['l'] < c['r']}
        assert haut == {c['t']}, (c, haut)
    print('corniches plates, pieds visibles :', len(lieu.plateformes()))
    # 2 ter. Sortie : en haut de l'avant-bras, au bord du Pont, fondu puis retour au départ.
    r = p.evaluate('''()=>{
     vallee.placer(2000,-310,1);axis=1
     for(let i=0;i<240*1.5;i++)tick(1/240)
     axis=0
     return {px,py}
    }''')
    assert abs(r['px'] - 110) < 30, r
    print('sortie', r)
    # 3. Cadrages : même monde, même état, ancrage relatif conservé, en plein saut.
    r = p.evaluate('''()=>{
     vallee.placer(1420,-200,1);axis=1
     for(let i=0;i<60;i++)tick(1/240)
     keys.add('Space');jumpPress()
     for(let i=0;i<50;i++)tick(1/240)
     const out=[]
     for(const v of ['A','C','B','A','B']){
      const before={px,py,vx,vy,pose,age,mode,rel:(cam-px)/wide,relY:base}
      vallee.vue(v)
      const after={px,py,vx,vy,pose,age,mode,rel:(cam-px)/wide,relY:base}
      for(const k of ['px','py','vx','vy','pose','age','mode'])if(before[k]!==after[k])throw Error(v+' '+k)
      if(Math.abs(before.rel-after.rel)>1e-9||Math.abs(before.relY-after.relY)>1e-9)throw Error('ancrage '+v)
      if(W.width!==wide*2||W.height!==VIEW*2)throw Error('grille '+v)
      out.push([v,wide,VIEW,W.width,W.height])
      for(let i=0;i<12;i++)tick(1/240)
     }
     keys.clear();axis=0
     return out
    }''')
    print('cadrages', r)
    # 4. Gel : la simulation s'arrête, la pose reste strictement identique entre les vues.
    r = p.evaluate('''async()=>{
     vallee.geler(false);vallee.placer(600,-156,1);axis=0
     vallee.geler(true)
     const a=JSON.stringify(vallee.etat())
     await new Promise(r=>setTimeout(r,300))
     const b=JSON.stringify(vallee.etat())
     return a===b
    }''')
    assert r
    print('gel stable')
    # 4 bis. Redémarrage (R) : retour au départ, cadrage gardé.
    r = p.evaluate('''()=>{vallee.geler(false);vallee.vue('C');resetRoom();return vallee.etat()}''')
    assert r['vue'] == 'C' and r['px'] == 110 and r['wide'] == 960, r
    # 4 ter. Manette : croix haut et bas changent de vue, sans toucher au mouvement.
    r = p.evaluate('''()=>{
     const seq=[]
     const pad=b=>({connected:true,mapping:'standard',id:'DualSense',axes:[0,0],buttons:Array.from({length:18},(_,i)=>({pressed:i===b,value:i===b?1:0}))})
     const real=navigator.getGamepads
     let cur=pad(-1)
     Object.defineProperty(navigator,'getGamepads',{value:()=>[cur],configurable:true})
     for(const b of [12,-1,12,-1,13,-1]){cur=pad(b);gamepad();seq.push(vallee.etat().vue)}
     cur=null
     return {seq,mode,px}
    }''')
    assert r['seq'] == ['A', 'A', 'B', 'B', 'A', 'A'] and r['mode'] == 'idle', r
    print('manette', r['seq'])
    # 4 quater. Parallaxe en course : chaque plan avance dans un seul sens, sans aller-retour.
    r = p.evaluate('''()=>{
     vallee.geler(true);vallee.vue('B');vallee.placer(0,-212,1);axis=1
     const names=Object.keys(VDATA.plans),last={},dir={},bad=[]
     // De la falaise du départ au pied de la marche aux stalactites (chute, fond du vallon).
     for(let f=0;f<70;f++){
      for(let i=0;i<4;i++)tick(1/240)
      for(const n of names){
       const [x]=planeOrigin(VDATA.plans[n])
       if(n in last&&x!==last[n]){
        const d=Math.sign(x-last[n])
        if(dir[n]&&d!==dir[n])bad.push([n,f])
        dir[n]=d
       }
       last[n]=x
      }
     }
     axis=0
     return bad
    }''')
    assert not r, r
    print('parallaxe sans tremblement')
    # 5. Fenêtres : la quantité de monde visible ne dépend que de la vue.
    for (w, h) in [(1280, 720), (1920, 1080), (1366, 768), (1000, 1000), (390, 844)]:
        p.set_viewport_size({'width': w, 'height': h})
        p.wait_for_timeout(80)
        for v, (vw, vh) in {'A': (640, 360), 'B': (720, 405), 'C': (960, 540)}.items():
            e = p.evaluate(f'vallee.vue("{v}"),vallee.etat()')
            assert (e['wide'], e['VIEW']) == (vw, vh), e
            box = p.locator('#world').bounding_box()
            ratio = box['width'] / box['height']
            assert abs(ratio - 16 / 9) < .01, (w, h, v, box)
            assert box['width'] <= w + .5 and box['height'] <= h + .5, (w, h, v, box)
        print('fenêtre', w, h, 'facteur B', round(p.evaluate('vallee.etat().facteur'), 3))
    assert not errors, errors
    browser.close()
print('Vallée : tous les contrôles ont réussi.')
