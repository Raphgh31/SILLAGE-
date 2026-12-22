"""Contrôle du prototype ?vallee : traversée, chutes, cadrages A/B/C, gel, fenêtres.

Servir output (python verifier.py le fait) ou définir SILLAGE_URL.
"""
import os
from playwright.sync_api import sync_playwright

URL = os.environ.get('SILLAGE_URL', 'http://127.0.0.1:3000') + '/?vallee&jeu'

TRAVERSEE = r'''(sens)=>{
 vallee.geler(true)
 // Un joueur simple : course tenue, saut maintenu aux bords, direction réglée en vol.
 const plan=sens>0
  ?[[726,910],[952,1060],[1110,1205],[1222,1380],[1556,1650],[2290,2380],[2594,2690],[2750,2830],[3186,3280],[3390,3480]]
  :[[3466,3380],[3266,3180],[2822,2740],[2676,2590],[2364,2280],[1628,1540],[1352,1208],[1184,1070],[1024,910],[864,680],[206,110]]
 if(sens>0)vallee.placer(110,-210,1)
 else vallee.placer(3640,-334,-1)
 let t=0,i=0,cible=null,chutes=0
 axis=sens
 while(t<60*240){
  if(ground&&cible!==null&&mode!=='air'){cible=null;keys.delete('Space')}
  if(ground&&i<plan.length&&(sens>0?px>=plan[i][0]:px<=plan[i][0])){
   cible=plan[i++][1];keys.add('Space');jumpPress()
  }else if(ground&&cible===null&&blocks.some(b=>{
    const x=sens>0?b.l-px:px-b.r
    if(x<HALF-2||x>=HALF+10||b.t>=py-V_PAS||b.t<=py-70)return false
    // Sur une pente, mesurer la marche par rapport au tronçon adjacent.
    return !blocks.some(a=>(sens>0?a.r===b.l:a.l===b.r)&&Math.abs(b.t-a.t)<=V_PAS)})){
   // Une marche de neige trop haute pour la monter en marchant : on la saute.
   cible=px+sens*48;keys.add('Space');jumpPress()
  }
  if(cible!==null&&!ground)axis=Math.abs(cible-px)>10?Math.sign(cible-px):0
  else axis=sens
  const x0=px
  tick(1/240);t++
  if((px-x0)*sens<-40)chutes++
  if(sens>0&&px>VDATA.lieu.sortie+5)break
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
    assert aller['px'] > 3700 and aller['t'] < 40 and not aller['chutes'], aller
    print('aller', aller)
    relais = p.evaluate('[...vEveils]')
    assert [x for x,t in relais] == [259,905,1070,1217,1782,1975,2712,3656], relais
    retour = p.evaluate(TRAVERSEE, -1)
    assert p.evaluate('[...vEveils]') == relais, 'un relais a sonné deux fois'
    p.evaluate('valleeReset()')
    assert p.evaluate('vEveils.size') == 0
    print('huit relais, un seul éveil par traversée')
    assert retour['px'] < 150 and retour['t'] < 40 and not retour['chutes'], retour
    print('retour', retour)
    # 2. Chute dans le lagon : reprise immédiate sur le dernier appui sûr (la première pile).
    r = p.evaluate('''()=>{
     vallee.placer(910,-156,1);axis=1
     let tomb=false,prev=px
     for(let i=0;i<240*3;i++){tick(1/240);if(px<prev-5){tomb=true;axis=0};prev=px}
     return {px,py,ground,mode,tomb}
    }''')
    assert r['tomb'] and 860 < r['px'] < 966 and r['py'] < -118 and r['ground'], r
    print('chute et reprise', r)
    # 2 bis. Corniches plates : le dessus de chaque corniche est d'un seul niveau, et les pieds de
    # l'héroïne restent visibles (aucun relief du premier plan ne dépasse le bord où l'on marche).
    import json
    import numpy as np
    from PIL import Image
    from vallee import lieu
    plans = json.loads(open('vallee/plans/plans.json').read())
    av = plans['avant']
    alpha = np.array(Image.open('vallee/plans/avant.png'))[..., 3] > 0
    monde = p.evaluate('VDATA.lieu.blocs')
    for c in lieu.plateformes():
        for x in range(c['l'], c['r']):
            col = alpha[:, x - av['u']]
            ys = np.nonzero(col)[0]
            # Rien du premier plan au-dessus du bord où l'on marche (la neige peut en être le bord).
            haut = ys[ys + av['v'] >= c['t'] - 40]
            assert not len(haut) or haut[0] + av['v'] >= c['t'], (c, x, haut[0] + av['v'])
        hauts = {b['t'] for b in monde if b['r'] > c['l'] and b['l'] < c['r']}
        assert hauts == {c['t']}, (c, hauts)
    print('tronçons vérifiés, pieds visibles :', len(lieu.plateformes()))
    # Les appuis sont peints au bon plan, jusqu'aux deux bords des piles.
    jeu = plans['jeu']
    solide = np.array(Image.open('vallee/plans/jeu.png'))[..., 3]
    assert [(b['l'],b['r'],b['t']) for b in monde if b['m']=='pierre']==lieu.PILES
    assert not any(b['m']=='glace' for b in monde)
    for b in lieu.blocs():
        l, r = max(b['l'], lieu.CAMERA[0]), min(b['r'], lieu.CAMERA[1])
        if b['m']=='pierre':
            haut = b['t']-av['v']
            colonnes = alpha[:, l-av['u']:r-av['u']]
            assert not colonnes[:haut].any() and colonnes[haut].all(),b
            assert colonnes[haut:lieu.EAU-av['v'],5:-5].all(),b
            assert lieu.EAU-b['t']>=32 and r-l>=88,b
        elif r > l:
            assert (solide[b['t']-jeu['v'], l-jeu['u']:r-jeu['u']] == 255).all(), b
    assert lieu.EAU == -114 == p.evaluate("VDATA.lieu.eau")
    assert (solide[-192-jeu["v"]:-56-jeu["v"],1640-jeu["u"]:1670-jeu["u"]] == 255).all()
    # Toute la neige des ouvrages porte sur une épaisseur pleine, sans jour.
    assert set(lieu.PROFILS) == {'tablier', 'cabine'}
    for style,profil in lieu.PROFILS.items():
        for x in range(profil[0][0],profil[-1][0]):
            y = lieu.neige(style,x-x%2) - jeu['v']
            assert (solide[y:y+20,x-jeu['u']] == 255).all(), (style,x)
    # La végétation et les suspentes laissent libre la bande des appuis.
    bord = plans['lisiere']
    bord_alpha = np.array(Image.open('vallee/plans/lisiere.png'))[...,3]
    decalage = round((1-bord['fy'])*296)
    for b in monde:
        if b['l'] < 0 or b['l'] > lieu.FIN_MONDE:
            continue
        x = round(b['l']*bord['fx'])-bord['u']
        droite = round(b['r']*bord['fx'])-bord['u']
        y = b['t']+decalage-bord['v']
        assert not bord_alpha[y-86:y+2,x-40:droite+40].any(), b
    print('tablier et cabine pleins, premier plan dégagé')
    # L'anneau porteur doit rester plein entre les tours, clef comprise.
    import math
    meta = plans['vestiges']
    arc = np.array(Image.open('vallee/plans/vestiges.png'))[:,:,3]
    for degre in range(180,361):
        a = math.radians(degre)
        for rayon in range(135,161):
            x = round(259+rayon*math.cos(a))-meta['u']
            y = round(-126+rayon*math.sin(a))-meta['v']
            assert arc[y,x]>0,(degre,rayon)
    print("Voûte continue et trois piles de pierre au premier plan")
    # Même image si le temps est arrêté. Les reflets reprennent après un pas.
    p.evaluate('''()=>{
      vallee.geler(true)
      vallee.placer(908,-156,1)
      for(const v of ['A','C','B']){
        vallee.vue(v)
        const image=()=>{valleeRender();return W.toDataURL()}
        const a=image()
        if(vLagon.width!==wide||vLagon.height!==VIEW)throw Error('reflet mal cadré '+v)
        if(a!==image())throw Error('décor instable au gel '+v)
        for(let i=0;i<24;i++)tick(1/240)
        if(a===image())throw Error('décor immobile '+v)
      }
    }''')
    print('appuis peints et décor animé dans les trois cadrages')
    # Le pont et la cabine se parcourent en continu, sans saut dans un sens ou
    # dans l'autre. Le cadre suit x sans dériver en hauteur ni après l'arrêt.
    passage = p.evaluate('''()=>{
      const out=[]
      for(const [x,y,fin] of [[1623,-220,2120],[2120,-334,1623],[2671,-330,2751],[2751,-332,2671]]){
        const sens=Math.sign(fin-x)
        vallee.placer(x,y,sens)
        axis=sens
        const hauteur=base
        let n=0,pas=0
        while((fin-px)*sens>0&&n++<600){
          const avant=py
          tick(1/240)
          pas=Math.max(pas,Math.abs(py-avant))
          if(!ground||cam!==px||base!==hauteur||look!==0)throw Error('rupture à '+px)
        }
        axis=0
        if(n>=600||pas>2)throw Error('pente '+x+' à '+px+' pas '+pas)
        out.push([x,fin,pas])
      }
      return out
    }''')
    print('métal sans saut, caméra fixe en hauteur',passage)
    # Départ immobile, stick neutre. Le freinage et la glisse font partie
    # de la portée. Mesure sur la pente pour contrôler aussi les contacts.
    portees = p.evaluate('''()=>{
      const out=[]
      for(const air of [false,true])for(const fury of [0,5]){
        vallee.placer(2160,-334,-1)
        if(air){keys.add('Space');jumpPress();for(let i=0;i<80;i++)tick(1/240)}
        const x=px
        furyLeft=fury
        pressAir()
        for(let i=0;i<72;i++)tick(1/240)
        keys.clear()
        if(ground===air)throw Error('appui après dash')
        out.push(x-px)
      }
      furyLeft=0
      return out
    }''')
    assert all(abs(d-cible)<.01 for d,cible in zip(portees,[287.6,327.6,209.875,246.1])), portees
    print('dash sol et air, normal et Fury', [round(d,2) for d in portees])
    # 2 ter. Sortie : à la dernière station, fondu puis retour au départ.
    r = p.evaluate('''()=>{
     vallee.placer(VDATA.lieu.sortie-40,-334,1);axis=1
     for(let i=0;i<240*1.5;i++)tick(1/240)
     axis=0
     return {px,py}
    }''')
    assert abs(r['px'] - 110) < 30, r
    print('sortie', r)
    # 2 quater. Caméra posée : un saut sur place ne bouge pas le cadre ; un demi-tour ne le fait pas
    # balancer (vitesse du cadre bornée, sans à-coup).
    r = p.evaluate('''()=>{
     vallee.vue('B');vallee.placer(300,-142,1)
     for(let i=0;i<240;i++)tick(1/240)
     const c0=cam,b0=base
     keys.add('Space');jumpPress()
     let dc=0,db=0
     for(let i=0;i<240;i++){tick(1/240);if(i==40)keys.delete('Space');dc=Math.max(dc,Math.abs(cam-c0));db=Math.max(db,Math.abs(base-b0))}
     axis=1;for(let i=0;i<120;i++)tick(1/240)
     let v=0,a=0,prev=cam,pv=0
     axis=-1
     for(let i=0;i<480;i++){tick(1/240);const vi=(cam-prev)*240;a=Math.max(a,Math.abs(vi-pv)*240);v=Math.max(v,Math.abs(vi));pv=vi;prev=cam}
     axis=0
     return {saut_cam:dc,saut_haut:db,vitesse:v,acc:a}
    }''')
    assert r['saut_cam'] < .5 and r['saut_haut'] < .5 and r['vitesse'] < 320, r
    print('caméra posée', {k: round(v, 1) for k, v in r.items()})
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
      if(W.width!==wide||W.height!==VIEW)throw Error('grille '+v)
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
    assert r['vue'] == 'C' and r['px'] == 110 and r['wide'] == 1088, r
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
        for v, (vw, vh) in {'A': (896, 504), 'B': (960, 540), 'C': (1088, 612)}.items():
            e = p.evaluate(f'vallee.vue("{v}"),vallee.etat()')
            assert (e['wide'], e['VIEW']) == (vw, vh), e
            box = p.locator('#world').bounding_box()
            if w>=vw and h>=vh:
                assert e['facteur']==int(e['facteur']) and e['facteur']>=1,e
                assert box['width']==vw*e['facteur'] and box['height']==vh*e['facteur'],box
            ratio = box['width'] / box['height']
            assert abs(ratio - 16 / 9) < .01, (w, h, v, box)
            assert box['width'] <= w + .5 and box['height'] <= h + .5, (w, h, v, box)
        print('fenêtre', w, h, 'facteur C', round(p.evaluate('vallee.etat().facteur'), 3))
    # Cas où la largeur CSS est fractionnaire, mais chaque pixel du jeu
    # doit quand même occuper exactement deux lignes et deux colonnes.
    import io
    dpr = browser.new_page(viewport={'width': 1280, 'height': 720}, device_scale_factor=1.5)
    dpr.goto(URL + '&capture&vue=A')
    dpr.wait_for_function('window.vallee&&vallee.pret()')
    dpr.evaluate("vallee.geler(true);vallee.placer(1770,-274,1);valleeRender()")
    capture = np.asarray(Image.open(io.BytesIO(dpr.screenshot())))
    pixels = capture[36:1044,64:1856]
    assert pixels.shape[:2] == (1008,1792)
    assert np.array_equal(pixels,pixels[::2,::2].repeat(2,0).repeat(2,1))
    print("Grille à 150 % : chaque pixel occupe 2 × 2 points physiques.")
    # Une cloche utilise quatre partiels. Ni le mode muet ni le pas à
    # pas ne doivent lancer de voix. Les autres sons partagent la sortie.
    dpr.mouse.click(640, 360)
    dpr.wait_for_function("typeof ctx!=='undefined' && ctx.state==='running'")
    voix = dpr.evaluate('''()=>{
      const creer=ctx.createOscillator.bind(ctx),resultat=[]
      let n=0
      ctx.createOscillator=()=>{n++;return creer()}
      for(const [gel,silence] of [[true,false],[false,true],[false,false]]){
        vallee.geler(gel);muted=silence
        valleeCloche(220)
        resultat.push(n)
      }
      return resultat
    }''')
    assert voix == [0,0,4], voix
    print('cloche active en jeu, silencieuse au gel et en mode muet')
    dpr.close()
    assert not errors, errors
    browser.close()
print('Vallée : tous les contrôles ont réussi.')
