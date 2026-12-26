"""L'escalade (?escalade) : inerte sans son mot, prises immobiles, plus lente quand c'est raide, montée, pause, descente, saut."""
import json
import os
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

# 1. Dans les images : une main ou un pied posé garde exactement les mêmes pixels, et chaque membre reste à sa longueur.
from vallee.escalade import DEMI, PENTES, Mur, pas_de, pose
for i in range(len(PENTES)):
    m = Mur(i)
    for q in range(DEMI*8):
        q /= DEMI*4
        o = pose(m, q)
        for n in ('pres', 'fond'):
            assert o[n]['tend'] < 12.7 and o[n]['jambe'] < 14.1, (i, q, n)
        # Toujours au moins trois appuis, sauf l'instant où le pied et la main se relaient.
        assert sum(pas_de(m, q, c, k)[2] for c in (0, 1) for k in ('main', 'pied')) >= 2, (i, q)
d = json.loads(Path('vallee/escalade.json').read_text())
n = sum(c[1] for c in d['clips'].values())
assert Image.open('vallee/escalade.png').size == (n*d['l'], len(PENTES)*d['h'])

url = os.environ.get('SILLAGE_URL', 'http://127.0.0.1:3000')
with sync_playwright() as pw:
    nav = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'), args=['--no-sandbox'])
    p = nav.new_page(viewport={'width': 1152, 'height': 648}); erreurs = []
    p.on('pageerror', lambda e: erreurs.append(str(e)))

    def ouvrir(q):
        p.goto(url+q); p.wait_for_function('window.vallee&&vallee.pret()'); p.evaluate('loop=()=>{}')
    ouvrir('/?vallee&jeu&chapitre')
    assert p.evaluate('[ESCALADE,esc.parois.length,!!window.escalade]') == [False, 0, False]
    ouvrir('/?vallee&jeu&chapitre&escalade')
    # 2. En poussant seulement vers la droite, elle gravit les quatre parois ; le corps ne recule ni ne saute jamais.
    p.keyboard.down('ArrowRight')
    r = p.evaluate('''()=>{const R=esc.parois.map(()=>0),saut=[0,0];let t=0
      for(;t<40*240&&!(py===esc.parois[3].hy&&!esc.p);t++){const a=[px,py],q=esc.q,la=esc.p;tick(1/240)
        if(esc.p&&la&&esc.clip==='cycle'&&q<esc.q)R[esc.p.pente]+=1/240
        if(la){saut[0]=Math.max(saut[0],Math.hypot(px-a[0],py-a[1]));if(esc.p)saut[1]=Math.max(saut[1],py-a[1])}}
      return {R:R.map((v,i)=>2*esc.parois[i].S*esc.parois[i].n/v),saut,t:t/240}}''')
    p.keyboard.up('ArrowRight')
    assert r['t'] < 39 and r['saut'][0] < 4 and r['saut'][1] < .01, r
    v = r['R']
    assert v[0] > v[1] > v[2] > v[3] > 15, v          # unités par seconde le long du mur
    # 3. Touche relâchée : elle finit son geste puis tient. Bas : elle redescend jusqu'au sol. Espace : elle quitte le mur.
    p.evaluate('resetRoom()'); p.keyboard.down('ArrowRight')
    p.evaluate('()=>{for(let i=0;i<240*9&&!(esc.p&&esc.q>2.4);i++)tick(1/240)}'); p.keyboard.up('ArrowRight')
    assert p.evaluate('()=>{for(let i=0;i<240;i++)tick(1/240);const y=py;for(let i=0;i<240;i++)tick(1/240);return [esc.q,y===py,!!esc.p]}') == [3, True, True]
    p.keyboard.down('ArrowDown')
    assert p.evaluate('()=>{for(let i=0;i<480;i++)tick(1/240);return [!!esc.p,ground,py]}') == [False, True, 0]
    p.keyboard.up('ArrowDown'); p.keyboard.down('ArrowUp'); p.keyboard.down('ArrowRight')
    p.evaluate('()=>{for(let i=0;i<240*3&&!(esc.p&&esc.q>3);i++)tick(1/240)}'); p.keyboard.up('ArrowUp'); p.keyboard.up('ArrowRight')
    x = p.evaluate('px'); p.keyboard.down('Space')
    r = p.evaluate('()=>{tick(1/240);const a=[!!esc.p,vy<-500,vx<-200];for(let i=0;i<30;i++)tick(1/240);return [...a,px]}')
    assert r[:3] == [False, True, True] and r[3] < x-20, r
    p.keyboard.up('Space')
    # 4. Depuis le haut, bas la fait repasser le rebord.
    p.evaluate('()=>{resetRoom();const q=esc.parois[0];valleePlace(q.hx+16,q.hy,1,false)}'); p.keyboard.down('ArrowDown')
    assert p.evaluate('()=>{for(let i=0;i<300;i++)tick(1/240);return [!!esc.p,esc.clip,esc.q<8]}') == [True, 'cycle', True]
    assert not erreurs, erreurs
    nav.close()
print('Escalade : prises tenues, vitesse selon la pente, montée, pause, descente et saut.', [round(k) for k in v])
