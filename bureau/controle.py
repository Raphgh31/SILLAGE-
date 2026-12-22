"""Contrôle d'une instance Electron de test sur le port local 9337."""
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

racine = Path(__file__).resolve().parents[1]
trajet = (racine/'work/checkvallee.py').read_text(encoding='utf-8').split("TRAVERSEE = r'''")[1].split("'''")[0]
with sync_playwright() as pw:
    app = pw.chromium.connect_over_cdp('http://127.0.0.1:9337')
    p = app.contexts[0].pages[0]
    p.wait_for_function('window.vallee && vallee.pret() && document.querySelector("#titreJeu canvas")?.width===960')
    p.get_by_role('button',name='Jouer',exact=True).click()
    p.wait_for_selector('#titreJeu',state='hidden')
    assert p.evaluate("typeof require==='undefined' && typeof process==='undefined'")
    p.evaluate('valleeReset();vallee.geler(false)')
    print(p.evaluate('[innerWidth,innerHeight,vallee.etat()]'))
    p.keyboard.down('ArrowRight')
    p.wait_for_function('px>140', timeout=5000)
    p.keyboard.up('ArrowRight')
    p.keyboard.press('Space')
    p.wait_for_function('!ground',timeout=2000)
    print(p.evaluate('ctx.state'))
    p.evaluate('vallee.geler(true)')
    for sens in (1,-1):
        etat = p.evaluate(trajet,sens)
        print(etat)
        assert not etat['chutes'] and etat['t']<40
    web = pw.chromium.launch(executable_path='/usr/bin/chromium')
    q = web.new_page()
    q.route('http://localhost/jeu?vallee',lambda r:r.fulfill(path=racine/'output/index.html'))
    q.goto('http://localhost/jeu?vallee')
    q.wait_for_function('window.vallee && vallee.pret()')
    for nom,x,y in [('Lagon',1067,-178),('Pont',1930,-304),('Cabine',2700,-332)]:
        script = """([x,y])=>{
          vallee.geler(true);valleeReset();vallee.vue('B');vTemps=0
          vallee.placer(x,y,1);valleeRender();return W.toDataURL()
        }"""
        a,b = [page.evaluate(script,[x,y]) for page in [p,q]]
        Path(nom+'-V11.png').write_bytes(base64.b64decode(a.split(',')[1]))
        print(nom,'identique',a==b)
        assert a==b, nom
    p.evaluate('valleeReset();vallee.geler(false)')
    web.close()
