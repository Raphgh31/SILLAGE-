"""Contrôle du Village peint (?peint) : inerte sans son mot, neige dessinée exactement sur chaque appui, promenade sans erreur."""
import json
import os
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ICI = Path(__file__).resolve().parent/'chapitre'
url = os.environ.get('SILLAGE_URL', 'http://127.0.0.1:3000')

# 1. Ce qui porte se voit : un trait clair, au pixel, sur toute la longueur des appuis.
places = json.loads((ICI/'peint'/'peint.json').read_text())['plans']
plans = [(places[n], Image.open(ICI/'peint'/f'{n}.webp').convert('RGBA')) for n in ('village', 'sol')]
lieu = json.loads((ICI/'lieux'/'01-village.json').read_text())
faux = []
for s in lieu['sols'][1:]:
    (l, r), t = s['x'], s['y'][0]//2
    for x in range(l//2, r//2):
        vus = [im.getpixel((x-u, t-v)) for (u, v, *_), im in plans if 0 <= x-u < im.width and 0 <= t-v < im.height]
        if not any(p[3] == 255 and min(p[:3]) > 140 for p in vus):
            faux.append((s['nom'], x))
assert not faux, ('appui sans neige', faux[:5], len(faux))

with sync_playwright() as pw:
    n = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'), args=['--no-sandbox'])
    p = n.new_page(viewport={'width': 1280, 'height': 720})
    erreurs = []
    p.on('pageerror', lambda e: erreurs.append(str(e)))

    def ouvrir(q):
        p.goto(url+q)
        p.wait_for_function('window.vallee&&vallee.pret()')
        p.evaluate('loop=()=>{}')
    ouvrir('/?vallee&jeu&chapitre')
    assert p.evaluate('[PEINT,render===chRender,!!window.peint]') == [False, True, False]
    # 2. La rue, les toits et le retour se parcourent, image par image, et l'on s'arrête à la fin de la peinture.
    ouvrir('/?vallee&jeu&chapitre&peint&capture')
    p.add_script_tag(path=str(ICI/'joueur.js'))
    r = p.evaluate('''()=>{let i=0;joueur.image=()=>{if(i++%30===0)render()}
      const l=ch.lieux[0],M=q=>({l:l.id,p:joueur.monde(l,q)}),d=l.detours[0]
      const a=joueur.suivre([[640,0],[1000,0],[1160,-56],...d.pas,[2300,-56],[2480,-112],[3500,-112]].map(M)).echec||'ok'
      const bout=[brutL,cam/2+brutL/2]
      const b=joueur.suivre([[2400,-112],[2300,-56],[1100,-56],[1000,0],[300,0]].map(M)).echec||'ok'
      joueur.image=null;return {a,b,bout,butin:ch.vus.has('village/Boulon oublié')}}''')
    assert r['a'] == r['b'] == 'ok' and r['butin'] and r['bout'][1] <= 2000, r
    assert not erreurs, erreurs
    n.close()
print('appuis enneigés au pixel, promenade aller et retour, inerte sans son mot')
