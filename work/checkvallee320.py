"""Contrôle de la vue E (320 × 180) : cadre, grain unique, palette fixe, appuis et premier plan.

Servir output (python verifier.py le fait) ou définir SILLAGE_URL.
"""
import json
import os

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

from vallee import lieu
from vallee.parcours import TRAVERSEE
from vallee.trame import TEINTES

# 1. Les plans : aucune couleur hors palette, aucune transparence partielle.
meta = json.loads(open('vallee/plans320/plans.json').read())
plans, rail = meta['plans'], meta['rail']
images = {n: np.array(Image.open(f'vallee/plans320/{n}.png').convert('RGBA')) for n in plans}
permis = {tuple(c) for c in TEINTES.tolist()}
for nom, a in images.items():
    assert set(np.unique(a[..., 3])) <= {0, 255}, nom
    teintes = {tuple(c) for c in np.unique(a[a[..., 3] > 0][:, :3], axis=0).tolist()}
    assert teintes <= permis, (nom, teintes-permis)
print('huit plans dans la palette de', len(permis), 'couleurs, sans demi-transparence')

# 2. Chaque appui est peint à sa vraie hauteur, et rien ne cache les pieds.
def alpha(nom):
    return images[nom][..., 3] > 0


jeu, av = plans['jeu'], plans['avant']
moitie = lambda v: v//2          # un pixel vaut deux unités du moteur
for b in lieu.blocs():
    l, r = moitie(max(b['l'], lieu.CAMERA[0])), moitie(min(b['r'], lieu.CAMERA[1]))
    if r <= l:
        continue
    pile = b['m'] == 'pierre'
    p, y = (av if pile else jeu), moitie(b['t'])
    a = alpha('avant' if pile else 'jeu')[:, l-p['u']:r-p['u']]
    assert a[y-p['v']].all(), ('appui absent', b)
    if pile:
        assert not a[:y-p['v']].any(), ('pile trop haute', b)
for c in lieu.plateformes():
    y = moitie(c['t'])-av['v']
    assert not alpha('avant')[y-20:y, max(0, moitie(c['l'])-av['u']):moitie(c['r'])-av['u']].any(), c
print('appuis peints à leur hauteur, pieds visibles')

# 3. La lisière ne passe jamais devant la bande de course, caméra réelle comprise.
bord, sombre = plans['lisiere'], alpha('lisiere')
for b in lieu.blocs():
    if not 0 <= b['l'] < lieu.FIN_MONDE:
        continue
    x = (b['l']+b['r'])/2
    base = rail[min(len(rail)-1, max(0, round((x+20)/10)))]
    cam = min(max(x, lieu.CAMERA[0]+320), lieu.CAMERA[1]-320)
    u = round((x-cam+cam*bord['fx'])/2)-bord['u']
    v = round((b['t']-base+base*bord['fy'])/2)-bord['v']
    assert not sombre[v-43:v+1, u-10:u+10].any(), ('lisière devant la course', b)

# 3 bis. La pierre se lit au pixel : au moins quatre tons francs par pile et par falaise,
# et aucun aplat d'une seule couleur sur la hauteur d'un bloc près de la surface.
for nom, p, zones in (('avant', av, [(l, r, y) for l, r, y in lieu.PILES]),
                      ('jeu', jeu, [(c['l'], c['r'], c['t']) for c in lieu.plateformes() if c['style'] in ('roc', 'gris') and c['r']-c['l'] > 80])):
    for l, r, y in zones:
        l, r, y = moitie(max(l, 0)), moitie(r), moitie(y)
        z = images[nom][y+6-p['v']:y+22-p['v'], l+4-p['u']:r-4-p['u'], :3].astype(int)
        tons, n = np.unique(z.reshape(-1, 3), axis=0, return_counts=True)
        assert (n > .04*n.sum()).sum() >= 4 and n.max() < .62*n.sum(), ('matière trop unie', nom, l, n)
print('premier plan dégagé, matière lisible')

with sync_playwright() as pw:
    navigateur = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'),
                                    args=['--no-sandbox'])
    p = navigateur.new_page(viewport={'width': 1280, 'height': 720})
    erreurs = []
    p.on('pageerror', lambda e: erreurs.append(str(e)))
    p.goto(os.environ.get('SILLAGE_URL', 'http://127.0.0.1:3000')+'/?vallee&jeu')
    p.wait_for_function('window.vallee&&vallee.pret()')
    assert p.evaluate('[vue,W.width,W.height,vFacteur]') == ['E', 1280, 720, 4]
    assert p.evaluate('[wide,VIEW,scale]') == [640, 360, .5]
    # 3 ter. L'agrandissement est entier sur tous les écrans courants.
    for w, h, k in ((1280, 720, 4), (1920, 1080, 6), (2560, 1440, 8), (3840, 2160, 12), (1366, 768, 4)):
        p.set_viewport_size({'width': w, 'height': h})
        p.wait_for_function('k=>vFacteur===k&&W.width===320*brutK&&k%brutK===0', arg=k)
    p.set_viewport_size({'width': 1280, 'height': 720})
    p.wait_for_function('vFacteur===4')
    # 3 quater. L'héroïne partage le grain du décor, sans demi-teinte ni couleur inventée.
    assert p.evaluate('''()=>[0,12,30,54,63,70,86].every(i=>{
      const lire=c=>{const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data,s=new Set()
       for(let k=0;k<d.length;k+=4){if(d[k+3]&&d[k+3]<255)return null;if(d[k+3])s.add(d[k]<<16|d[k+1]<<8|d[k+2])}return s}
      const a=brutFigure(i,false),b=lire(a),ok=new Set(everydayPalette.values())
      return a.width===80&&a.height===56&&b&&[...b].every(c=>ok.has(c))})''')
    # 3 quinquies. La réduction ne laisse ni miette détachée ni trou d'un pixel (hors chevelure, gardée telle quelle), et les mains de la course restent visibles.
    restes = p.evaluate('''()=>{const l=[],h=[0xfdced1,0xd38e92,0xfafafa].map(k=>everydayPalette.get(k))
      const cheveu=(d,j)=>[-1,1,-80,80,-81,-79,79,81].some(k=>h.includes(d[(j+k)*4]<<16|d[(j+k)*4+1]<<8|d[(j+k)*4+2]))
      for(let i=0;i<CAT_FIRST+56;i++){
       const d=brutFigure(i,false).getContext('2d').getImageData(0,0,80,56).data,o=j=>d[j*4+3]>0,vus=new Set()
       for(let j=81;j<80*55-1;j++){
        if(!o(j)){if([-1,1,-80,80].every(k=>o(j+k))&&!cheveu(d,j))l.push([i,'trou']);continue}
        if(vus.has(j))continue
        const t=[j];vus.add(j)
        for(let k=0;k<t.length;k++)for(const q of [-1,1,-80,80,-81,-79,79,81]){const n=t[k]+q;if(o(n)&&!vus.has(n)){vus.add(n);t.push(n)}}
        if(t.length<4)l.push([i,'miette'])
       }
      }
      return l}''')
    assert not restes, restes[:20]
    assert p.evaluate('''()=>[[30,44],[31,44],[34,42]].every(([i,x])=>{
      const d=brutFigure(i,false).getContext('2d').getImageData(x,29,8,7).data,peau=[everydayPalette.get(0xfbe4db),everydayPalette.get(0xd5afa1)]
      let n=0;for(let k=0;k<d.length;k+=4)if(d[k+3]&&peau.includes(d[k]<<16|d[k+1]<<8|d[k+2]))n++
      return n>=1})'''), 'une main a disparu'
    # 3 sexies. Couleurs unies : rien ne doit clignoter d'une pose à l'autre (retour de Raph, 25 décembre 2026).
    # En course et en dash, ni fourreau noir, ni tache perdue, et peu de taches de couleur (17 par pose avant, 13 depuis).
    unies = p.evaluate('''()=>{const noir=everydayPalette.get(0x03010a),autour=[-1,1,-80,80,-81,-79,79,81]
      return Object.keys(BRUT_BRAS).map(b=>{brutChoisirBras(b);let taches=0,noirs=0;const poses=[...Array(12).keys()].flatMap(k=>[26+k,AIR_FIRST+k])
       for(const i of poses){
        const d=brutFigure(i,false).getContext('2d').getImageData(0,0,80,56).data,c=j=>d[j*4+3]?(d[j*4]<<16|d[j*4+1]<<8|d[j*4+2])+1:0,vus=new Set()
        for(let j=81;j<80*55-1;j++){
         if(!c(j)||vus.has(j))continue
         if(c(j)-1===noir)noirs++
         const t=[j];vus.add(j);taches++
         for(let k=0;k<t.length;k++)for(const q of autour){const n=t[k]+q;if(!vus.has(n)&&c(n)===c(j)){vus.add(n);t.push(n)}}
        }
       }
       return [b,taches/poses.length,noirs]})}''')
    p.evaluate("brutChoisirBras('manches')")
    assert all(t < 14.5 and not n for _, t, n in unies), unies
    print('zoom entier de 720p à 4K, héroïne au même grain, mains visibles, couleurs unies')
    # 4. Traversée dans les deux sens : corps entier dans le cadre, caméra sans à-coup.
    p.evaluate("""()=>{
      window.cadre={haut:1e9,bas:-1e9,pas:0}
      const pasMoteur=tick;let y=null,x=null
      tick=dt=>{
        pasMoteur(dt)
        const s=202+py-base
        cadre.haut=Math.min(cadre.haut,s);cadre.bas=Math.max(cadre.bas,s)
        if(y!==null&&Math.abs(px-x)<12)cadre.pas=Math.max(cadre.pas,Math.abs(base-y))
        y=base;x=px
      }
    }""")
    for sens in (1, -1):
        r = p.evaluate(TRAVERSEE, sens)
        assert not r['chutes'] and r['t'] < 40 and (r['px'] > 3700 if sens > 0 else r['px'] < 150), r
        print('aller' if sens > 0 else 'retour', r)
    cadre = p.evaluate('cadre')
    assert cadre['haut'] > 76 and cadre['bas'] < 340 and cadre['pas'] < 1.5, cadre
    print('pieds entre', round(cadre['haut']), 'et', round(cadre['bas']), 'px ; pas de caméra max', round(cadre['pas'], 2))
    # 5. Un saut sur place ne déplace pas le cadre.
    r = p.evaluate("""()=>{
      vallee.placer(300,-142,1);const b=base,c=cam;let d=0,h=0
      keys.add('Space');jumpPress()
      for(let i=0;i<240;i++){tick(1/240);d=Math.max(d,Math.abs(base-b)+Math.abs(cam-c));h=Math.max(h,-142-py)}
      keys.clear();return [d,h]
    }""")
    assert r[0] < .5 and r[1] > 100, r
    print('saut de', round(r[1]), 'px, cadre immobile')
    # 5 bis. Stabilité, relevée pendant le vrai rendu, en points d'écran.
    # Course et saut : chaque plan avance d'un pas constant (à un point près), jamais en
    # hauteur, et l'héroïne reste à la même colonne. C'est la règle à ne plus casser.
    p.evaluate('''()=>{
      window.releve=null
      const plan=brutPlan,hero=drawHeroine
      brutPlan=n=>{plan(n);if(releve)(releve[n]??=[]).push([Math.round(brutX*brutK),Math.round(brutY*brutK)])}
      drawHeroine=(ox,oy,...a)=>{hero(ox,oy,...a);if(releve)(releve.hero??=[]).push([Math.round((brutX+(ox+px)/2)*brutK),Math.round((brutY+(oy+py)/2)*brutK)])}
      window.filmer=(x,y,images,saut,cap)=>{
        vallee.placer(x,y,1);axis=cap;releve={}
        for(let f=0;f<images;f++){
          if(saut&&f===12){keys.add('Space');jumpPress()}
          if(f===30)keys.delete('Space')
          for(let i=0;i<4;i++)tick(1/240)
          render()
        }
        axis=0;keys.clear();const r=releve;releve=null;return r
      }
    }''')
    for nom, x, y, saut in (('course', 420, -166, False), ('saut', 420, -166, True), ('marches', 2100, -334, True), ('amont', 2820, -302, True)):
        r = p.evaluate('([x,y,s])=>filmer(x,y,60,s,1)', [x, y, saut])
        for n, suite in r.items():
            a = np.array(suite)
            pas = np.diff(a[13:, 0])
            if n == 'hero':
                assert np.ptp(a[:, 0]) == 0, (nom, 'héroïne décalée', np.unique(a[:, 0]))
                continue
            assert np.ptp(pas) <= 1, (nom, n, 'défilement irrégulier', np.unique(pas))
            assert np.ptp(a[:, 1]) == 0, (nom, n, 'hauteur instable', np.unique(a[:, 1]))
    # Repos : une seule colonne, une montée et une descente par cycle, sans retour en arrière.
    r = p.evaluate('filmer(300,-142,290,false,0)')
    a = np.array(r['hero'][20:])
    sens = np.sign(np.diff(a[:, 1]))
    sens = sens[sens != 0]
    assert np.ptp(a[:, 0]) == 0 and np.abs(np.diff(a[:, 1])).max() <= 1, 'lévitation saccadée'
    assert (np.diff(sens) != 0).sum() <= 5, ('lévitation tremblante', sens.tolist())
    assert p.evaluate('''()=>new Set(meta.clips.repos.map(i=>{
      const d=brutFigure(i,false).getContext('2d').getImageData(0,40,80,16).data;return d.join()})).size''') == 1, 'les jambes bougent au repos'
    print('décor à pas constant, hauteur fixe en saut, lévitation régulière sur', np.ptp(a[:, 1]), 'points')
    # 6. Au gel l'image est stable ; après un pas, le décor vit.
    assert p.evaluate("""()=>{
      vallee.geler(true);vallee.placer(908,-156,1)
      const image=()=>{render();return W.toDataURL()},a=image()
      if(a!==image())return false
      for(let i=0;i<24;i++)tick(1/240)
      return a!==image()
    }""")
    assert not erreurs, erreurs
    navigateur.close()
print('Vue 320 × 180 conforme')
