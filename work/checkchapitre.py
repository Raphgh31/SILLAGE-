"""Contrôle du premier chapitre en blocs gris : parcours, marges, issues, supports, noms, caméra.

Le joueur automatique (chapitre/joueur.js) n'agit que par de vrais événements de clavier.
"""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

url = os.environ.get('SILLAGE_URL', 'http://127.0.0.1:3000')
JOUEUR = str(Path(__file__).resolve().parent/'chapitre'/'joueur.js')


def pret(p, q):
    p.goto(url+q)
    p.wait_for_function('window.vallee&&vallee.pret()')
    p.evaluate('loop=()=>{}')
    p.wait_for_timeout(100)


def portee(monte, dash):
    """Plus long saut mesuré dans le moteur, de centre à centre, selon la hauteur à gagner."""
    pts = [(-100, 508), (0, 475), (80, 436), (180, 300)] if dash else [(-100, 305), (0, 261), (80, 213), (132, 165), (180, 130)]
    if monte <= pts[0][0]:
        return pts[0][1]
    for (a, u), (b, v) in zip(pts, pts[1:]):
        if monte <= b:
            return u+(v-u)*(monte-a)/(b-a)
    return 0


with sync_playwright() as pw:
    n = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'), args=['--no-sandbox'])
    p = n.new_page(viewport={'width': 1280, 'height': 720})
    erreurs = []
    p.on('pageerror', lambda e: erreurs.append(str(e)))
    # 1. Inerte sans son mot.
    pret(p, '/?vallee&jeu')
    assert p.evaluate('[CHAPITRE,ch.sols.length,render===valleeRender,VDATA.lieu.vides.length>0]') == [False, 0, True, True]
    pret(p, '/?vallee&jeu&chapitre')
    p.add_script_tag(path=JOUEUR)

    # 2. Tout a un nom et une raison ; rien ne se chevauche ; rien ne flotte.
    r = p.evaluate('''()=>{
      const pb=[],tout=[...ch.sols,...ch.portes,...ch.decors,...ch.elements,...ch.ennemis]
      for(const e of tout)if(!e.nom||!e.pour)pb.push(['sans nom ou sans raison',e.lieu,e.nom])
      for(const l of ch.lieux)for(const k of ['idee','gestes','danger','recompense','prepare'])if(!l[k])pb.push(['lieu incomplet',l.id,k])
      const s=[...ch.sols,...ch.portes]
      for(let i=0;i<s.length;i++)for(let j=0;j<i;j++){const a=s[i],b=s[j]
       if(Math.min(a.r,b.r)-Math.max(a.l,b.l)>1&&Math.min(a.b,b.b)-Math.max(a.t,b.t)>1)pb.push(['chevauchement',a.lieu,a.nom,b.nom])}
      // Appuis : de proche en proche jusqu'à la terre du bas.
      const c=[...s,...ch.decors.filter(d=>!['banniere'].includes(d.forme))],m=5
      const touche=(a,b)=>a.l<=b.r+m&&b.l<=a.r+m&&a.t<=b.b+m&&b.t<=a.b+m
      const tenu=new Set(c.filter(o=>!o.forme&&o.b>=200)),file=[...tenu]
      while(file.length){const a=file.pop();for(const b of c)if(!tenu.has(b)&&touche(a,b)){tenu.add(b);file.push(b)}}
      for(const o of c)if(!tenu.has(o))pb.push(['flotte',o.lieu,o.nom])
      // Tout élément et toute machine reposent sur un sol.
      const pose=(x,y)=>s.some(b=>x>=b.l&&x<=b.r&&Math.abs(b.t-y)<1)
      for(const e of ch.elements)if(!pose(e.x,e.y))pb.push(['dans le vide',e.lieu,e.nom])
      for(const e of ch.ennemis)for(let x=e.l;x<=e.r;x+=40)if(!pose(x,e.y))pb.push(['ronde dans le vide',e.lieu,e.nom,x])
      return pb}''')
    assert not r, r
    print(p.evaluate('`${ch.lieux.length} lieux, ${new Set(ch.sols.map(s=>s.lieu+s.nom)).size} appuis, ${ch.decors.length} décors, ${ch.elements.length} éléments : nommés, motivés, tenus`'))

    # 3. Du village à la station et au seuil, puis retour à pied, d'une traite et sans téléportation.
    p.evaluate('chRecommencer()')
    aller = p.evaluate('()=>joueur.suivre(joueur.route())')
    assert 'echec' not in aller, aller
    assert p.evaluate('[ch.station,ch.ouvertes.size]') == [True, 0]
    retour = p.evaluate('''()=>joueur.suivre(ch.lieux.filter(l=>!l.raccourci).reverse().flatMap(l=>
      (l.retour||[...l.aller].reverse().map(q=>q.slice(0,2))).map(q=>({l:l.id,p:joueur.monde(l,q)}))))''')
    assert 'echec' not in retour, retour
    assert p.evaluate("[...ch.ouvertes]") == ['gaine']
    print(f"aller {aller['t']:.0f} s, retour {retour['t']:.0f} s, sans chute")

    # 4. Marges et vue : chaque saut du chemin principal, dans les deux sens.
    bornes = p.evaluate('''q=>q.map(s=>{
      const sous=(x,y)=>{let k=ch.sols.filter(b=>x+6>b.l&&x-6<b.r&&Math.abs(b.t-y)<=9)
        if(!k.length)return null
        let l=Math.min(...k.map(b=>b.l)),r=Math.max(...k.map(b=>b.r))
        for(let i=0;i<20;i++)for(const b of ch.sols)if(Math.abs(b.t-y)<=9&&b.l<=r+1&&b.r>=l-1){l=Math.min(l,b.l);r=Math.max(r,b.r)}
        return [l,r,k[0].t]}
      return {...s,A:sous(...s.de),B:sous(...s.a)}})''', aller['sauts']+retour['sauts'])
    pire, n_sauts, trop = 0, 0, []
    for s in bornes:
        if s['g'] == 'mur' or not s['A'] or not s['B']:
            continue
        a, b = s['A'], s['B']
        vide, monte = max(b[0]-a[1], a[0]-b[1], 0), a[2]-b[2]
        # Le Puits se redescend par grandes chutes sans danger : là, on regarde en bas avec ↓.
        # L'arrivée est dans l'image, cadre posé ; sans marquer d'arrêt, il lui manque au plus 60 unités.
        assert s['ex'] > -200 and s['ex'] < 840 and 0 <= s['ey'] and s['vif'] > -60 and (s['ey'] <= 360 or s['l'] == 'puits'), ('arrivée invisible', s)
        assert vide <= 320, s
        if monte < -120 or not vide:
            assert monte <= 168, ('trop haut', s)
            continue
        k = (vide+12)/portee(monte, s['g'] == 'dash')
        limite = .75 if s['l'] in ('village', 'arche', 'lagon') else .86
        trop += [(s['l'], round(k, 2), limite, s['g'], a, b)] if k > limite else []
        pire, n_sauts = max(pire, k), n_sauts+1
    assert not trop, ('sauts sans marge', trop)
    print(f'{n_sauts} sauts du chemin principal, le plus exigeant à {pire:.0%} de la portée')

    # 5. Chaque détour, chaque butin, et l'on en repart vers le chemin.
    r = p.evaluate('''()=>{const f=[];for(const l of ch.lieux)for(const d of l.detours){
      chRecommencer();const q=joueur.monde(l,d.depuis);vallee.placer(q[0],q[1])
      const s=joueur.suivre(d.pas.map(q=>({l:l.id,p:joueur.monde(l,q)})))
      const pris=ch.vus.has(l.id+'/'+d.butin)
      if(s.echec||!pris)f.push([d.nom,pris,s.echec,s.but])}
      const sans=ch.elements.filter(e=>e.type==='butin'&&!ch.lieux.some(l=>l.detours.some(d=>l.id+'/'+d.butin===e.id))).map(e=>e.id)
      return {f,sans,n:ch.elements.filter(e=>e.type==='butin').length}}''')
    assert not r['f'] and not r['sans'], r
    print(r['n'], 'butins atteints, chacun suivi du retour au chemin')

    # 6. Mécanismes : grilles fermées d'en bas, leviers, raccourcis, station, reprise, chute.
    r = p.evaluate('''()=>{const M=joueur.monde,L=joueur.lieu,o={}
      const jouer=(l,pts)=>joueur.suivre(pts.map(q=>({l:l.id,p:M(l,q)}))).echec||'ok'
      const c=L('conduit'),t=L('tour'),a=L('atelier'),s=L('station')
      chRecommencer();let q=M(c,c.aller[0]);vallee.placer(...q);o.ferme=jouer(c,c.aller.slice(0,2))!=='ok'
      chRecommencer();q=M(a,[-2230,-144]);vallee.placer(...q,-1);o.levier=jouer(a,[[-2320,-144],[-2320,-144,'agir']]);o.ouvert=ch.ouvertes.has('conduit')
      o.descendre=jouer(c,c.retour);o.monter=jouer(c,c.aller)
      ch.ouvertes.add('gaine');chBlocs();q=M(t,t.gaine[0]);vallee.placer(...q);o.gaine=jouer(t,t.gaine)
      chRecommencer();q=M(s,[640,0]);vallee.placer(...q);jouer(s,[[640,0,'agir']]);o.allumee=ch.station
      jouer(s,[[640,0,'agir']]);for(let i=0;i<300;i++)joueur.pas();o.village=chLieu().id
      jouer(L('village'),[[2760,-112,'agir']]);for(let i=0;i<300;i++)joueur.pas();o.revenue=chLieu().id
      const e=L('lagon');q=M(e,[1340,0]);vallee.placer(...q);jouer(e,[[1310,0],[1600,0]]);resetRoom();o.reprise=Math.round(px-e.origine[0])
      q=M(e,[300,0]);vallee.placer(...q);px=e.origine[0]+420;ground=false;mode='air';for(let i=0;i<600;i++)joueur.pas();o.chute=[chLieu().id,ground]
      return o}''')
    assert r == dict(ferme=True, levier='ok', ouvert=True, descendre='ok', monter='ok', gaine='ok', allumee=True, village='village', revenue='station', reprise=1310, chute=['lagon', True]), r
    print('grilles, leviers, raccourcis, station, reprise et chute conformes')

    # 7. Aucun piège : depuis tout appui où l'on peut arriver, on peut revenir au départ.
    r = p.evaluate('''()=>{
      const explorer=ouvert=>{
       chRecommencer();if(ouvert){for(const i of ['conduit','gaine'])ch.ouvertes.add(i);chBlocs()}
       const cle=()=>{const b=blocks.filter(b=>px+6>b.l&&px-6<b.r&&Math.abs(b.t-py)<1)[0];return b?[b.lieu??'',b.l,b.t].join():null}
       const tops=new Map(vTous.map(b=>[[b.l,b.t].join(),b]))
       const ici=()=>{const b=blocks.find(b=>px+6>b.l&&px-6<b.r&&Math.abs(b.t-py)<1);return b&&[b.l,b.t].join()}
       const gestes=[];for(const s of [1,-1])for(const g of ['court','saut','retenu','dash','glisse','mur'])gestes.push([g,s])
       const jouer=(g,s)=>{
        axis=0;keys.clear();const vus=[];let u=0
        if(g==='saut'||g==='retenu'||g==='mur'||g==='dash'){keys.add('Space');jumpPress()}
        if(g==='glisse'){axis=s;keys.add('KeyK');action('slide')}
        let c=-s,x0=px,sol=0
        for(let i=0;i<(g==='mur'?2400:700);i++){
         if(g==='court'||g==='saut'||g==='glisse')axis=s
         if(g==='retenu')axis=i>70?s:0
         if(g==='dash'){axis=s;if(i===90)action('dodge')}
         if(g==='mur'){axis=launchLock>.02?-lastWall:c;if(wall&&wallTime>.05){c=-wall;jumpPress()}}
         const ax=px,ay=py;tick(1/240)
         if(Math.abs(px-ax)>30||Math.abs(py-ay)>30)break
         if(ground&&mode!=='vault'){const k=ici();if(k&&!vus.includes(k))vus.push(k);if(++sol>220&&g!=='glisse')break;if(g==='mur'&&i>60)break}
        }
        axis=0;keys.clear();return vus}
       const suite=new Map(),depart=ici(),file=[depart]
       suite.set(depart,new Set())
       while(file.length){
        const k=file.pop(),b=tops.get(k),w=b.r-b.l
        const xs=w<60?[(b.l+b.r)/2]:[b.l+10,b.l+w/2,b.r-10];if(w>500)xs.push(b.l+w/4,b.l+3*w/4)
        for(const x of xs)for(const [g,s] of gestes){
         valleePlace(x,b.t,s,false);if(Math.abs(py-b.t)>1||overhead())continue
         for(const q of jouer(g,s)){suite.get(k).add(q);if(!suite.has(q)){suite.set(q,new Set());file.push(q)}}
        }
       }
       // Remonter les liens depuis le départ.
       const bons=new Set([depart]);let n=-1
       while(n!==bons.size){n=bons.size;for(const [k,v] of suite)if(!bons.has(k)&&[...v].some(q=>bons.has(q)))bons.add(k)}
       const nom=k=>{const b=tops.get(k);return ch.sols.find(s=>s.l===b.l&&s.t===b.t)?.nom??k}
       return {vus:suite.size,pieges:[...suite.keys()].filter(k=>!bons.has(k)).map(nom),
        jamais:ch.sols.filter(s=>!suite.has([s.l,s.t].join())).map(s=>s.lieu+'/'+s.nom)}
      }
      return [explorer(false),explorer(true)]}''')
    for etat, e in zip(('fermées', 'ouvertes'), r):
        assert not e['pieges'], (etat, e)
        print('grilles', etat, ':', e['vus'], 'appuis explorés, aucun sans retour')
    hors = set(r[1]['jamais'])
    assert {'seuil/Troisième gradin', 'seuil/Quatrième gradin'} <= hors, 'on entre dans la Ville'
    if os.environ.get('DETAIL'):
        print(sorted(hors))

    # 8. Caméra : immobile en hauteur pendant un saut à plat, régulière partout ailleurs.
    r = p.evaluate('''()=>{
      const o=[];chRecommencer()
      for(const [id,x,y] of [['village',1500,-56],['arche',1300,-56],['pont',1300,-168],['balcon',-2100,24],['atelier',-1900,0],['station',900,0]]){
       const l=joueur.lieu(id),q=joueur.monde(l,[x,y]);vallee.placer(q[0],q[1])
       for(const s of [1,-1]){const b=base;let d=0,h=0;keys.add('Space');jumpPress();axis=s*.5
        for(let i=0;i<200;i++){tick(1/240);d=Math.max(d,Math.abs(base-b));h=Math.max(h,q[1]-py)}
        axis=0;keys.clear();for(let i=0;i<240;i++)tick(1/240)
        o.push([id,Math.round(d*100)/100,Math.round(h)])}}
      return o}''')
    assert all(d < .01 and h > 60 for _, d, h in r), r
    r = p.evaluate('''()=>{
      chRecommencer();let b=base,x=cam,v=0;const m={haut:1e9,bas:-1e9,acc:0,vit:0,x:0}
      const t=tick;let ay=null
      tick=dt=>{t(dt);const w=base-b,sy=202+py-base
       if(ay!==null&&Math.abs(px-ax)<20&&Math.abs(py-ay)<20){m.acc=Math.max(m.acc,Math.abs(w-v));m.vit=Math.max(m.vit,Math.abs(w));m.x=Math.max(m.x,Math.abs(cam-clamp(px,CH_OUEST+brutL,CH_EST-brutL)))}
       m.haut=Math.min(m.haut,sy);m.bas=Math.max(m.bas,sy);v=w;b=base;ay=py;ax=px}
      let ax=px
      const r=joueur.suivre(joueur.route());tick=t;return {...m,echec:r.echec}}''')
    assert not r.get('echec') and r['x'] == 0 and r['haut'] > 78 and r['bas'] < 345 and r['vit'] < 4.5 and r['acc'] < 1.2, r
    print('caméra : fixe en saut à plat, pieds entre', round(r['haut']), 'et', round(r['bas']), 'sur 360')
    # Format : pixels entiers et écran rempli, jamais moins de décor que prévu, sur chaque écran courant.
    for (l, h), attendu in {(1920, 1080): [5, 384, 216], (3840, 2160): [10, 384, 216], (2560, 1440): [7, 366, 206],
                            (1280, 720): [3, 427, 240], (1366, 768): [4, 342, 192], (1280, 800): [4, 320, 200]}.items():
        f = p.evaluate('([l,h])=>{const f=chTailler(l,h);return [f.zoom,f.l,f.h]}', [l, h])
        assert f == attendu and f[0]*f[1] >= l and f[0]*f[2] >= h, (l, h, f)
    p.set_viewport_size({'width': 1920, 'height': 1080})
    p.wait_for_function('brutL===384&&brutH===216')
    assert p.evaluate('[W.width,W.height,W.getBoundingClientRect().width]') == [1920, 1080, 1920]
    p.set_viewport_size({'width': 1280, 'height': 720})
    p.wait_for_function('brutL===427')
    # Tout ce qui se pose par rapport au décor y reste, quelle que soit la taille de l'image.
    r = p.evaluate('''()=>{const o=[];for(const e of ch.ennemis){
      vallee.placer((e.l+e.r)/2,e.y-4);brutCadre(B().plans.jeu);const y0=brutY,f=brutRect;let d=null
      brutRect=()=>{d??=brutY-y0-e.y/2};chMachine(e);brutRect=f;o.push(d)}
      brutCadre(B().plans.jeu);const [x0,y0]=[brutX,brutY];brutHeroine()
      return {machines:o,cadre:[x0+cam/2-brutL/2,y0+base/2-101-brutDY]}}''')
    assert r['machines'] and all(d is not None and abs(d) < .5 for d in r['machines']) and all(abs(d) < .5 for d in r['cadre']), r
    print('image : 384 x 216 en 1080p et 4K, écran rempli en pixels entiers ailleurs')
    # Les plans glissent d'un seul tenant : même pas pour les blocs et pour l'héroïne.
    r = p.evaluate('''()=>{
      const q=joueur.monde(joueur.lieu('village'),[1100,-56]);vallee.placer(q[0],q[1]);axis=1;const xs=[]
      const f=brutHeroine;brutHeroine=()=>{f();brutCadre(B().plans.jeu);xs.push([Math.round(brutX*brutK),Math.round(brutY*brutK)])}
      for(let i=0;i<50;i++){for(let k=0;k<4;k++)tick(1/240);render()}
      axis=0;brutHeroine=f;const d=xs.slice(12).map((a,i,t)=>i?a[0]-t[i-1][0]:null).slice(1)
      return [Math.max(...d)-Math.min(...d),new Set(xs.map(a=>a[1])).size]}''')
    assert r[0] <= 1 and r[1] == 1, r
    assert not erreurs, erreurs
    n.close()
print('Premier chapitre conforme')
