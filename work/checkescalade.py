"""L'escalade (?escalade) : inerte sans son mot, relief raide avec dévers, prises immobiles, gestes, cape d'aplomb, montée, pause, descente, saut."""
import os

from playwright.sync_api import sync_playwright

url = os.environ.get('SILLAGE_URL', 'http://127.0.0.1:3000')
with sync_playwright() as pw:
    nav = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'), args=['--no-sandbox'])
    p = nav.new_page(viewport={'width': 1152, 'height': 648}); erreurs = []
    p.on('pageerror', lambda e: erreurs.append(str(e)))

    def ouvrir(q):
        p.goto(url+q); p.wait_for_function('window.vallee&&vallee.pret()'); p.evaluate('loop=()=>{}')
    ouvrir('/?vallee&jeu&chapitre')
    assert p.evaluate('[ESCALADE,esc.parois.length,!!window.escalade]') == [False, 0, False]
    ouvrir('/?vallee&jeu&chapitre&escalade&graine=12')

    # 1. Quarante montagnes : jamais de mur couché, toujours de vrais dévers, des membres à leur longueur, des appuis immobiles.
    r = p.evaluate('''()=>{let elans=0,delies=0,mini=180,devers=180,bras=0,jambe=0,bouge=0,appuis=4,roche=0
      for(let g=1;g<=40;g++){const m=escMontagne(g);let max=0
        for(const w of m.parois){
          for(let s=8;s<w.L-8;s+=2){const a=w.repere(s,12).angle;mini=Math.min(mini,a);max=Math.max(max,a)}
          let avant=null;for(const k in w.gestes)w.gestes[k]==='elan'?elans++:delies++
          for(let i=0;i<=w.n*10;i++){const q=i/10,v=escPhase(w,q).q,o=escPose(w,q),tenus=[];let libre=false
            ;['pres','fond'].forEach((c,k)=>{const j=o[c]
              if(!j.lache)bras=Math.max(bras,escLoin(j.epaule,j.main));if(!j.pend)jambe=Math.max(jambe,escLoin(j.hanche,j.cheville));libre=libre||j.pend
              for(const v of [j.coude,j.genou])if(v[1]>w.haut)roche=Math.max(roche,v[0]-w.bord(v[1]))
              tenus.push(!j.lache&&escAppui(w,v,k,true).tenu&&j.main,!j.pend&&escAppui(w,v,k,false).tenu&&j.cheville)})
            appuis=Math.min(appuis,tenus.filter(Boolean).length)
            if(avant)tenus.forEach((t,k)=>{if(t&&avant[k])bouge=Math.max(bouge,escLoin(t,avant[k]))})
            avant=tenus}}
        devers=Math.min(devers,max)}
      return {elans,delies,mini,devers,bras,jambe,bouge,appuis,roche}}''')
    print(r)
    assert r['mini'] > 68 and r['devers'] > 100, r
    assert r['bras'] < 13.6 and r['jambe'] < 15.2 and r['bouge'] < 1e-6 and r['appuis'] >= 2 and r['roche'] <= 0, r
    assert r['elans'] > 100 and r['delies'] > 40, r      # le geste où le dévers commence, et celui où il finit
    assert p.evaluate('[70,80,90,100,110,120].map(escDuree).every((v,i,a)=>!i||v>a[i-1])')

    # 2. L'énergie mise de côté, en poussant seulement vers la droite, elle gravit toute la montagne, sans à-coup.
    for g in (12, 5, 77):
        p.evaluate('g=>escNouvelle(g)', g); p.keyboard.down('ArrowRight')
        r = p.evaluate('''()=>{let saut=0,t=0;const f=esc.parois[esc.parois.length-1]
          for(;t<150*240&&!(!esc.p&&ground&&py===2*f.haut);t++){const a=[px,py],la=esc.p;en.e=en.plafond=100;tick(1/240)
            if(la)saut=Math.max(saut,Math.hypot(px-a[0],py-a[1]))}
          return {saut,t:t/240,p:esc.parois.indexOf(esc.p),q:esc.q,px,py,mode}}''')
        p.keyboard.up('ArrowRight')
        print(g, r)
        assert r['t'] < 149 and r['saut'] < 5, (g, r)

    # 3. En plein dévers, immobile : la cape et les cheveux tombent d'aplomb, dans le vide.
    r = p.evaluate('''()=>{escNouvelle(12);let m=[0]
      esc.parois.forEach(w=>{for(let q=0;q<=w.n;q++){const a=w.repere(ESC_BAS+w.S*q+4,12).angle;if(a>m[0])m=[a,w,q]}})
      const [x,y]=escSuivre(m[2],m[1]);px=x;py=y;escSaisir(m[1],'cycle',m[2]);return m[0]}''')
    c = p.evaluate('''()=>{const pire={cape:0,meche:0};for(let i=0;i<240*6;i++){tick(1/240);if(i>240*3)for(const n of ['cape','meche']){const e=esc.etoffes[n],d=e[4]
      pire[n]=Math.max(pire[n],Math.abs(Math.atan2(d[0]-e[0][0],d[1]-e[0][1])*180/Math.PI))}}return pire}''')
    print('dévers', r, 'écart de la cape', c)
    assert r > 105 and c['cape'] < 8 and c['meche'] < 12, (r, c)   # les cheveux frôlent l'épaule

    # 4. Touche relâchée : elle finit son geste puis tient. Bas : elle redescend jusqu'au sol. Espace et gauche : elle quitte le mur.
    p.evaluate('resetRoom()'); p.keyboard.down('ArrowRight')
    p.evaluate('()=>{for(let i=0;i<240*9&&!(esc.p&&esc.q>2.4);i++)tick(1/240)}'); p.keyboard.up('ArrowRight')
    assert p.evaluate('()=>{for(let i=0;i<240;i++)tick(1/240);const y=py;for(let i=0;i<240;i++)tick(1/240);return [esc.q,y===py,!!esc.p]}') == [3, True, True]
    p.keyboard.down('ArrowDown')
    assert p.evaluate('()=>{for(let i=0;i<720;i++)tick(1/240);return [!!esc.p,ground,py]}') == [False, True, 0]
    p.keyboard.up('ArrowDown'); p.keyboard.down('ArrowUp'); p.keyboard.down('ArrowRight')
    p.evaluate('()=>{for(let i=0;i<240*4&&!(esc.p&&esc.q>3);i++)tick(1/240)}'); p.keyboard.up('ArrowUp'); p.keyboard.up('ArrowRight')
    x = p.evaluate('px'); p.keyboard.down('ArrowLeft'); p.keyboard.down('Space')
    r = p.evaluate('()=>{tick(1/240);const a=[!!esc.p,vy<-500,vx<-200];for(let i=0;i<30;i++)tick(1/240);return [...a,px]}')
    assert r[:3] == [False, True, True] and r[3] < x-20, r
    p.keyboard.up('Space'); p.keyboard.up('ArrowLeft')

    # 5. Depuis le haut, bas la fait repasser le rebord, dévers compris.
    for i in (0, 1, 3):
        p.evaluate('i=>{resetRoom();const w=esc.parois[i];esc.p=null;valleePlace(2*w.point(w.L)[0]+16,2*w.haut,1,false)}', i); p.keyboard.down('ArrowDown')
        r = p.evaluate('()=>{for(let i=0;i<360;i++)tick(1/240);return [!!esc.p,esc.clip,esc.q]}')
        p.keyboard.up('ArrowDown')
        assert r[0] and r[1] == 'cycle', (i, r)
    # 6. Le saut : depuis chaque moment de la montée, des membres à leur longueur, un corps qui ne saute pas d'une image à l'autre.
    r = p.evaluate('''()=>{let bras=0,jambe=0,pas=0,raccord=0,n=0,loin=[99,0]
      for(let g=1;g<=6;g++)for(const w of escMontagne(g).parois)for(let i=0;i<w.n*4;i+=3){const q=i/4
        for(const d of [6,9]){const but=Math.min(w.n,Math.floor(q)+d);if(!(but%2)||but-q<1.8)continue
          const e=escElan(w,q,but);let av=null;n++
          for(let T=0;T<=ESC_SAUTE+1e-9;T+=1/60){const o=escSaut(w,e,T)
            for(const c of ['pres','fond']){if(!o[c].lache)bras=Math.max(bras,escLoin(o[c].epaule,o[c].main));jambe=Math.max(jambe,escLoin(o[c].hanche,o[c].cheville))}
            if(av)pas=Math.max(pas,escLoin(o.S,av.S));else raccord=Math.max(raccord,escLoin(o.S,e.A.S),escLoin(o.H,e.A.H))
            av=o}
          av=escSaut(w,e,ESC_SAUTE);raccord=Math.max(raccord,escLoin(av.S,e.B.S),escLoin(av.H,e.B.H),escLoin(av.fond.main,e.B.fond.main))}}
      return {n,bras,jambe,pas,raccord}}''')
    print('saut', r)
    assert r['n'] > 300 and r['bras'] < 14.5 and r['jambe'] < 15.6 and r['pas'] < 13 and r['raccord'] < .8, r
    # Une détente qui ne fait que ralentir : jamais de vitesse constante, et les trois quarts du trajet dans le premier tiers.
    r = p.evaluate('''()=>{const w=escParoi([[0,0],[0,-200]]);w.gestes={};const e=escElan(w,6,15),V=[];let av=escSaut(w,e,ESC_ELAN)
      const de=av.H[1];for(let T=ESC_ELAN+1/60;T<=ESC_SAUTE;T+=1/60){const o=escSaut(w,e,T);V.push(av.H[1]-o.H[1]);av=o}
      return {V:V.map(v=>+v.toFixed(2)),part:(de-escSaut(w,e,ESC_ELAN+ESC_POSE/3).H[1])/(de-av.H[1])}}''')
    print('détente', r)
    assert r['part'] > .75 and all(b < a+.02 for a, b in zip(r['V'][:18], r['V'][1:18])), r
    # Raph : une fois et demie plus loin partout, un peu plus en dévers, et un écart plus petit entre les deux (avant : 6, 5 et 4).
    assert p.evaluate('[90,105,120].map(a=>ESC_PORTEE.find(([m])=>a<=m)[1])') == [9, 8, 7]
    # En jeu : la portée diminue quand le mur se couche sur elle, et sauter sans cesse mène au sommet plus vite que grimper.
    p.evaluate('escNouvelle(4)'); p.keyboard.down('ArrowRight')
    r = p.evaluate('''()=>{const f=esc.parois[esc.parois.length-1];let t=0,sauts=0,avant='',grand=0
      for(;t<60*240&&!(!esc.p&&ground&&py===2*f.haut);t++){en.e=en.plafond=100;if(esc.p&&esc.clip==='cycle')jumpRequest=.1
        const a=[px,py],la=esc.p;tick(1/240);if(la)grand=Math.max(grand,Math.hypot(px-a[0],py-a[1]))
        if(esc.clip==='saut'&&avant!=='saut')sauts++;avant=esc.p?esc.clip:''}
      return {t:t/240,sauts,grand}}''')
    p.keyboard.up('ArrowRight')
    print('en sautant', r)
    assert r['t'] < 40 and r['sauts'] > 10 and r['grand'] < 6.5, r

    # 7. L'énergie, d'après les consignes de Raph : 45 s de course, vingt sauts, un mur de onze fois sa taille tout juste, pas s'il se fait en sautant.
    r = p.evaluate('''()=>{const R={};enPlein();let n=0;while(!en.vide){ground=true;mode='run';enTic(1/240);n++}R.course=n/240
      enPlein();n=0;while(!en.vide){startJump(0,0);n++}R.sauts=n
      // Un saut coûte plus que la même distance grimpée.
      R.rapport=[70,90,105,120].map(a=>escTable(EN.bond,a)/enPente((ESC_PORTEE.find(([m])=>a<=m)[1]-.5)*ESC_PRISE,a))
      R.murs=[];for(let g=1;g<=40;g++){const w=escMontagne(g).parois.at(-1);R.murs.push([(w.pied-w.haut)/31,escEffort(w)])};resetRoom();return R}''')
    print('énergie', {**r, 'murs': r['murs'][:6]})
    assert 43 < r['course'] < 47 and r['sauts'] == 20 and min(r['rapport']) > 1.35, r
    assert all(10 < h < 12 and 88 < c < 99 for h, c in r['murs']), r['murs']
    # En jeu, sur ce grand mur, jauge pleine au pied : en grimpant elle arrive tout juste en haut ; en sautant elle est à bout avant.
    for g in (12, 5, 77, 4):
        r = p.evaluate('''g=>[0,1].map(saute=>{escNouvelle(g);const w=esc.parois.at(-1);valleePlace(2*w.point(0)[0]-60,2*w.pied,1,false);keys.add('ArrowRight')
          let t=0;for(;t<240*60&&!en.vide&&!(!esc.p&&ground&&py===2*w.haut);t++){if(saute&&esc.p&&esc.clip==='cycle')jumpRequest=.1;tick(1/240)}
          keys.delete('ArrowRight');return [!en.vide,Math.round(en.e),+((w.pied-py/2)/31).toFixed(1)]})''', g)
        print('grand mur', g, r)
        assert r[0][0] and r[0][1] < 20 and not r[1][0], (g, r)
    # Toute la montagne, sans jamais s'arrêter : elle finit par se trouver à bout, mais pas avant plusieurs murs.
    for m in ('souffle', 'rebord', 'glissade'):
        p.evaluate('m=>{escNouvelle(5);en.mode=m;enPlein()}', m); p.keyboard.down('ArrowRight')
        r = p.evaluate('''()=>{const f=esc.parois[esc.parois.length-1];let t=0,vide=0,premier=0,suite=[]
          for(;t<150*240&&!(!esc.p&&ground&&py===2*f.haut);t++){tick(1/240);vide+=en.vide;if(en.vide&&!premier)premier=t/240;if(t%1200===0)suite.push(Math.round(en.e))}
          return {t:t/240,vide:vide/240,premier,suite}}''')
        p.keyboard.up('ArrowRight'); print(m, r)
        assert r['t'] < 149 and (not r['premier'] or r['premier'] > 20), (m, r)
    # À bout, le bras droit pend : l'autre reste tendu, rien ne s'allonge, le raccord avec la grimpe et la glissade est exact, même interrompu.
    r = p.evaluate('''()=>{const R={bras:0,tendu:99,pas:0,impair:0,reprise:0};for(const g of [12,5,77,4])for(const part of [.3,.6,.9]){escNouvelle(g);const w=esc.parois.at(-1),q0=2*Math.round(w.n*part/2)-1,[x,y]=escSuivre(q0,w)
        px=x;py=y;escSaisir(w,'cycle',q0);enDepense(200,true);let av=null
        for(let i=0;i<240*3.6;i++){tick(1/240);if(i%4)continue;const o=esc.pose;for(const c of ['pres','fond'])if(!o[c].lache)R.bras=Math.max(R.bras,escLoin(o[c].epaule,o[c].main))
          if(esc.mort===1&&esc.mortT<2.4&&esc.clip==='cycle')R.tendu=Math.min(R.tendu,escLoin(o.fond.epaule,o.fond.main));if(av&&esc.clip==='cycle')R.pas=Math.max(R.pas,escLoin(o.S,av.S),escLoin(o.H,av.H));av=o}
        // Elle redescend au milieu du geste.
        escSaisir(w,'cycle',q0+1);en.vide=true;en.libre=false;en.e=en.plafond=0;for(let i=0;i<240*1.2;i++)tick(1/240);R.impair+=esc.q%2;esc.bas=true;av=esc.pose
        for(let i=0;i<120;i++){tick(1/240);if(i%4===3){R.reprise=Math.max(R.reprise,escLoin(esc.pose.S,av.S));av=esc.pose}}esc.bas=false}return R}''')
    print('bras qui pend', r)
    assert r['bras'] < 13.9 and r['tendu'] > 10.8 and r['pas'] < 1.6 and r['impair'] == 0 and r['reprise'] < 2.2, r
    # Raph : à bout sur un mur, trois secondes sans bouger et elle dévale de trois à quatre fois sa taille, sans à-coup, puis reprend haleine. Au sol, l'arrêt la remplit en 4 s.
    r = p.evaluate('''()=>{const R=[];for(const mode_ of ['souffle','rebord'])for(const g of [12,5,77])for(const part of [.05,.5,.8]){escNouvelle(g);en.mode=mode_
        const w=esc.parois.at(-1),q=2*Math.round(w.n*part/2),[x,y]=escSuivre(q,w);px=x;py=y;escSaisir(w,'cycle',q);enDepense(200,true)
        let t=0,pas=0,bras=0,vmax=0,tard=0;for(;t<240*2.9;t++)tick(1/240)
        const tient=esc.q===q&&en.e===0;for(;t<240*3.3&&esc.clip!=='derape';t++)tick(1/240)
        const d=esc.clip==='derape',but=esc.elan?.but
        while(esc.clip==='derape'){const a=[px,py];tick(1/240);const v=Math.hypot(px-a[0],py-a[1]);pas=Math.max(pas,v);if(esc.t<ESC_DERAPE*.4)vmax=Math.max(vmax,v);if(esc.t>ESC_DERAPE*.8)tard=Math.max(tard,v)}
        for(let i=0;i<240*2;i++)tick(1/240)
        R.push({tient,d,sol:!esc.p&&ground,tailles:+((q-but)*w.S/31).toFixed(2),but,pas:+pas.toFixed(2),rendu:Math.round(en.e),frein:tard<vmax*.25})}
      resetRoom();en.e=en.plafond=0;en.vide=true;for(let i=0;i<240*4;i++)tick(1/240);R.push(en.e);return R}''')
    print(*r, sep='\n')
    assert r.pop() == 100
    for d in r:
        assert d['tient'] and d['d'] and d['frein'] and d['pas'] < 4 and d['rendu'] > 5, d
        assert d['sol'] if not d['but'] else 2.8 < d['tailles'] < 4.2, d
    assert not erreurs, erreurs
    nav.close()
print('Escalade : relief raide et dévers, prises tenues, cape d\'aplomb, montée, pause, descente, sauts, énergie, dévale à bout.')
