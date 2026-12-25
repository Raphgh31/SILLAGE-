"""Contrôle du Village et de l'Arche peints (?peint) : inerte sans son mot, trait clair exactement sur chaque appui, promenade sans erreur."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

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

# La chaussée des anciens reste épaisse d'un bout à l'autre : pas de dalle mince qui flotte entre deux piles.
u, v = arche['a_sol'][:2]; im = Image.open(ICI/'peint'/'a_sol.webp').convert('RGBA'); minces = []
for s in json.loads((ICI/'lieux'/'02-arche.json').read_text())['sols']:
    if s['nom'] in ('Pont des anciens', 'Première marche', "Rive de l'Arche", 'Terrasse', "Sol de l'Arche"):
        for x in range(max(s['x'][0]//2+3260, 2122)-u+2, s['x'][1]//2+3260-u-2):
            if any(im.getpixel((x, s['y'][0]//2-56-v+e))[3] == 0 for e in range(2, 14)):
                minces.append((s['nom'], x+u))
assert not minces, ('chaussée trop mince', minces[:5], len(minces))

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
      const l=ch.lieux[0],m=ch.lieux[1],D=m.detours[0],M=q=>({l:l.id,p:joueur.monde(l,q)}),N=q=>({l:m.id,p:joueur.monde(m,q)}),R={}
      R.a=joueur.suivre([...l.aller.slice(0,-3),[1160,-56],...l.detours[0].pas,[3260,-56],[3440,-112],[4100,-112]].map(M)).echec||'ok'
      const pont=ch.sols.find(s=>s.nom==='Pont des anciens');let t=0
      for(joueur.tenir('ArrowRight',true);px<pont.r-20;joueur.pas())if(!t&&px>=pont.l)t=joueur.t
      R.pont=joueur.t-t;joueur.tenir('ArrowRight',false)
      R.e=joueur.suivre([[300,0],m.aller[3]].map(N)).echec||'ok'
      R.e2=joueur.suivre([D.depuis,...D.pas,...m.aller.slice(5,-1),[2600,-112]].map(N)).echec||'ok'
      R.bout=[brutL,cam/2+brutL/2]
      R.b=joueur.suivre([...m.retour.map(N),...[[3960,-112],...l.retour.slice(1)].map(M)]).echec||'ok'
      R.c=l.detours.slice(1).map(d=>{vallee.placer(...M(d.depuis).p);return joueur.suivre(d.pas.map(M)).echec||'ok'})
      joueur.image=null;R.butins=[l,m].flatMap(q=>q.detours.map(d=>q.id+'/'+d.butin)).filter(k=>ch.vus.has(k)).length
      // La brèche est un vrai vide : rien n'y rattrape, on tombe et l'on reprend au bord.
      const [x,y]=joueur.monde(m,[830,-56]);vallee.placer(...joueur.monde(m,[700,-56]));px=x;py=y;ground=false;mode='air';vx=vy=0;let bas=0
      for(let k=0;k<720;k++){joueur.pas();bas=Math.max(bas,py-m.origine[1])}
      R.breche=[bas>200,ground,Math.abs(px-m.origine[0]-700)<80];return R}''')
    assert r['a'] == r['b'] == r['e'] == r['e2'] == 'ok' and r['c'] == ['ok', 'ok'] and r['butins'] == 4 and r['bout'][1] <= bord, r
    assert 8 <= r['pont'] <= 10, ('le pont se traverse en 8 à 10 s', r['pont'])
    assert r['breche'] == [True, True, True], r['breche']
    # 3. L'artefact : la même promenade, seule, bord à bord quelle que soit la fenêtre.
    sys.path.insert(0, str(ICI.parent.parent))
    from artefact import page
    with TemporaryDirectory() as d:
        f = Path(d)/'index.html'; f.write_text(page((ICI.parent.parent/'output'/'index.html').read_text(encoding='utf-8')), encoding='utf-8')
        assert f.stat().st_size < 4e6, 'artefact trop lourd'
        for l, h in ((1280, 720), (720, 800), (2560, 1080)):
            p.set_viewport_size({'width': l, 'height': h}); p.goto('about:blank'); p.goto(f.as_uri()+'#pont'); p.wait_for_function('window.peint&&vallee.pret()')
            q = p.evaluate('''()=>{const r=W.getBoundingClientRect();return [r.left<=0&&r.top<=0&&r.right>=innerWidth&&r.bottom>=innerHeight,[...document.querySelectorAll('header,footer')].every(e=>!e.offsetParent&&getComputedStyle(e).display==='none'),chLieu().id]}''')
            assert q == [True, True, 'arche'], (l, h, q)
    assert not erreurs, erreurs
    n.close()
print('appuis tracés au pixel, contours adoucis, promenade aller et retour, inerte sans son mot')
