"""Contrôle de la vue D (640 × 360) : cadre, caméra, palette fixe, appuis et premier plan.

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
meta = json.loads(open('vallee/plans640/plans.json').read())
plans, rail = meta['plans'], meta['rail']
images = {n: np.array(Image.open(f'vallee/plans640/{n}.png').convert('RGBA')) for n in plans}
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
for b in lieu.blocs():
    l, r = max(b['l'], lieu.CAMERA[0]), min(b['r'], lieu.CAMERA[1])
    if r <= l:
        continue
    p = av if b['m'] == 'pierre' else jeu
    a = alpha('avant' if b['m'] == 'pierre' else 'jeu')[:, l-p['u']:r-p['u']]
    assert a[b['t']-p['v']].all(), ('appui absent', b)
    if b['m'] == 'pierre':
        assert not a[:b['t']-p['v']].any(), ('pile trop haute', b)
for c in lieu.plateformes():
    y = c['t']-av['v']
    assert not alpha('avant')[y-40:y, max(0, c['l']-av['u']):c['r']-av['u']].any(), c
print('appuis peints à leur hauteur, pieds visibles')

# 3. La lisière ne passe jamais devant la bande de course, caméra réelle comprise.
bord, sombre = plans['lisiere'], alpha('lisiere')
for b in lieu.blocs():
    if not 0 <= b['l'] < lieu.FIN_MONDE:
        continue
    x = (b['l']+b['r'])/2
    i = min(len(rail)-1, max(0, round((x+20)/10)))
    cam = min(max(x, lieu.CAMERA[0]+320), lieu.CAMERA[1]-320)
    u = round(x-cam+cam*bord['fx'])-bord['u']
    v = round(b['t']-rail[i]+rail[i]*bord['fy'])-bord['v']
    assert not sombre[v-86:v+2, u-20:u+20].any(), ('lisière devant la course', b)
print('premier plan dégagé')

with sync_playwright() as pw:
    navigateur = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'),
                                    args=['--no-sandbox'])
    p = navigateur.new_page(viewport={'width': 1280, 'height': 720})
    erreurs = []
    p.on('pageerror', lambda e: erreurs.append(str(e)))
    p.goto(os.environ.get('SILLAGE_URL', 'http://127.0.0.1:3000')+'/?vallee&jeu&vue=D')
    p.wait_for_function('window.vallee&&vallee.pret()')
    assert p.evaluate('[vue,W.width,W.height,vFacteur]') == ['D', 640, 360, 2]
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
    # 6. Au gel l'image est stable ; après un pas, le décor vit.
    assert p.evaluate("""()=>{
      vallee.geler(true);vallee.placer(908,-156,1)
      const image=()=>{valleeRender();return W.toDataURL()},a=image()
      if(a!==image())return false
      for(let i=0;i<24;i++)tick(1/240)
      return a!==image()
    }""")
    assert not erreurs, erreurs
    navigateur.close()
print('Vue 640 × 360 conforme')
