"""Filme les capes de capes.js côte à côte, à vitesse exacte. Le jeu n'est pas modifié.

    python vallee/capes.py dossier debut fin        (depuis work/, après reconstruire.py) : images numérotées, 30 par seconde,
    de près jusqu'à la 270e, puis à la taille du menu
"""
import functools
import http.server
import os
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ICI = Path(__file__).resolve().parent
NOMS = {'actuelle': '1 · Actuelle, plus rapide', 'propre': '2 · Même forme, unie', 'evasee': '3 · Évasée au bout',
        'rectangle': '4 · Rectangulaire', 'ample': '5 · Ample et longue', 'lourde': '6 · Lourde, retombante'}


def source():
    s = (ICI.parent / 'aube.js').read_text()
    for a, b in ((' function voyageuse(t){\n', " function voyageuse(t){\n  if(window.CAPE!=='actuelle')dessinerCape(CAPE,t,rafale(t),c,(x,y,l,h)=>px(105+x,113+y,l,h))\n"),
                 ('  for(const p of corps){\n', "  for(const p of corps){\n   if(p.cape&&CAPE!=='actuelle')continue\n   if(CAPE!=='actuelle'&&p.x===18&&p.y>13&&p.y<16){c.fillStyle='#104059';px(105+p.x,113+p.y);continue}\n"),
                 ('*.4-t*3.1)', '*.4-t*4)')):
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    return (ICI / 'capes.js').read_text() + s.replace('function aubeMenu(', 'function aubeCapes(') + '\nwindow.aubeCapes=aubeCapes'


def main(dossier, debut, fin):
    class Muet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    serveur = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Muet, directory=ICI.parents[1] / 'output'))
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    Path(dossier).mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'))
        p = b.new_page(viewport={'width': 1920, 'height': 1080})
        p.goto(f'http://127.0.0.1:{serveur.server_port}/?vallee')
        p.wait_for_function('window.vallee&&vallee.pret()')
        p.evaluate('document.fonts.load("40px Fil")')
        p.evaluate('s=>(0,eval)(s)', source())
        p.evaluate("""noms=>{
            const s=document.createElement('canvas'),d=aubeCapes(s,false),v=document.createElement('canvas')
            v.width=1920;v.height=1080;v.style.cssText='position:fixed;inset:0;z-index:99';document.body.append(v)
            const g=v.getContext('2d')
            window.planche=(t,pres)=>{
                g.fillStyle='#0d1020';g.fillRect(0,0,1920,1080);g.imageSmoothingEnabled=false
                noms.forEach(([n,texte],i)=>{
                    window.CAPE=n;d(t)
                    const x=i%3*640,y=(i/3|0)*540
                    pres?g.drawImage(s,92*6,104*6,320,240,x+4,y+4,632,474):g.drawImage(s,330,370,632,474,x+4,y+4,632,474)
                    g.fillStyle='#ffe9bd';g.font='30px Fil';g.textAlign='center';g.fillText(texte,x+320,y+518)
                })
            }}""", list(NOMS.items()))
        for n in range(debut, fin):
            p.evaluate('([t,pres])=>planche(t,pres)', [n / 30, n < 270])
            p.screenshot(path=Path(dossier) / f'{n:05}.jpg', type='jpeg', quality=93)
        b.close()


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
