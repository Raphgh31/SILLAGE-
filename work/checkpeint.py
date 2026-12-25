"""Contrôle du Village et de l'Arche peints (?peint) : inerte sans son mot, trait clair exactement sur chaque appui, promenade sans erreur."""
import json
import os
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ICI = Path(__file__).resolve().parent/'chapitre'
url = os.environ.get('SILLAGE_URL', 'http://127.0.0.1:3000')

# 1. Ce qui porte se voit : un trait clair, au pixel, sur toute la longueur des appuis.
def appuis_nus(places, noms, fichier, debut, fin):
    plans = [(places[n], Image.open(ICI/'peint'/f'{n}.webp').convert('RGBA')) for n in noms]
    lieu = json.loads((ICI/'lieux'/fichier).read_text()); ox, oy = (q//2 for q in lieu.get('origine', (0, 0))); faux = []
    for s in lieu['sols'][debut:]:
        (l, r), t = s['x'], s['y'][0]//2+oy
        for x in range(l//2+ox, r//2+ox):
            vus = [im.getpixel((x-u, t-v)) for (u, v, *_), im in plans if 0 <= x-u < im.width and 0 <= t-v < im.height]
            if x < fin and not any(p[3] == 255 and min(p[:3]) > 140 for p in vus):
                faux.append((s['nom'], x))
    return faux


village = json.loads((ICI/'peint'/'peint.json').read_text())['plans']; arche = json.loads((ICI/'peint'/'arche.json').read_text())['plans']
faux = appuis_nus(village, ('village', 'sol'), '01-village.json', 1, 1e9)+appuis_nus({**village, **arche}, ('village', 'sol', 'a_ruine', 'a_sol'), '02-arche.json', 0, 1e9)
assert not faux, ('appui sans trait clair', faux[:5], len(faux))

# Les contours ne sont pas noirs : ils prennent la teinte de ce qu'ils bordent (76 % de noir avant la correction).
for nom in ('village', 'bourg'):
    im = Image.open(ICI/'peint'/f'{nom}.webp').convert('RGBA'); px = im.load(); bord = noirs = 0
    for y in range(1, im.height-1):
        for x in range(1, im.width-1):
            if px[x, y][3] and not (px[x-1, y][3] and px[x+1, y][3] and px[x, y-1][3] and px[x, y+1][3]):
                q = px[x, y]; bord += 1; noirs += .3*q[0]+.59*q[1]+.11*q[2] < 48
    assert noirs/bord < .15, ('contours trop noirs', nom, noirs/bord)

bord = arche['a_sol'][0]+Image.open(ICI/'peint'/'a_sol.webp').width             # la caméra ne voit jamais plus loin que la peinture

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
    # 2. La rue, les toits, les bains et le retour se parcourent, image par image, et l'on s'arrête à la fin de la peinture.
    ouvrir('/?vallee&jeu&chapitre&peint&capture')
    p.add_script_tag(path=str(ICI/'joueur.js'))
    r = p.evaluate('''()=>{let i=0;joueur.image=()=>{if(i++%30===0)render()}
      const l=ch.lieux[0],M=q=>({l:l.id,p:joueur.monde(l,q)}),d=l.detours[0]
      const a=joueur.suivre([...l.aller.slice(0,-3),[1160,-56],...l.detours[0].pas,[3260,-56],[3440,-112],[4460,-112]].map(M)).echec||'ok'
      const m=ch.lieux[1],D=m.detours[0],e=joueur.suivre([...m.aller.slice(0,1),D.depuis,...D.pas,...m.aller.slice(3,-1),[2600,-112]].map(p=>({l:m.id,p:joueur.monde(m,p)}))).echec||'ok'
      const bout=[brutL,cam/2+brutL/2]
      const b=joueur.suivre([...m.retour.map(([x,y])=>[x+4160,y-112]),[3960,-112],...l.retour.slice(1)].map(M)).echec||'ok'
      const c=l.detours.slice(1).map(d=>{vallee.placer(...M(d.depuis).p);return joueur.suivre(d.pas.map(M)).echec||'ok'})
      joueur.image=null;return {a,b,c,e,bout,butins:[l,m].flatMap(q=>q.detours.map(d=>q.id+'/'+d.butin)).filter(k=>ch.vus.has(k)).length}}''')
    assert r['a'] == r['b'] == r['e'] == 'ok' and r['c'] == ['ok', 'ok'] and r['butins'] == 4 and r['bout'][1] <= bord, r
    assert not erreurs, erreurs
    n.close()
print('appuis tracés au pixel, contours adoucis, promenade aller et retour, inerte sans son mot')
