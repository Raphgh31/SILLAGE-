"""Carte annotée du premier chapitre, tirée des mêmes données et du même dessin que le jeu.

    python chapitre/carte.py          # depuis work/, écrit ../docs/chapitre-1-carte.png
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import base64
import io
import os
from pathlib import Path
from threading import Thread

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parent.parent.parent
FIL = RACINE/'work/vallee/aube/fil.ttf'
G, H, D, B = -1560, -5560, 14780, 620        # bord gauche, haut, droite et bas, en unités


class Muet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def relever():
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Muet, directory=str(RACINE/'output'))) as s, sync_playwright() as pw:
        Thread(target=s.serve_forever, daemon=True).start()
        n = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'), args=['--no-sandbox'])
        p = n.new_page()
        p.goto(f'http://127.0.0.1:{s.server_port}/?vallee&jeu&capture&chapitre')
        p.wait_for_function('window.vallee&&vallee.pret()')
        r = p.evaluate('''([x,y,w,h])=>{loop=()=>{};brutK=1
          W.width=w;W.height=h;g.imageSmoothingEnabled=false
          g.setTransform(1,0,0,1,0,0);g.fillStyle='#d6dbe0';g.fillRect(0,0,w,h)
          brutPoser(-x,-y);const vu=brutVu;brutVu=()=>true
          ch.vus.clear();chMonde();brutVu=vu
          const M=(l,p)=>[p[0]+l.origine[0],p[1]+l.origine[1]]
          return {image:W.toDataURL().split(',')[1],
           lieux:ch.lieux.map(l=>({id:l.id,nom:l.nom,idee:l.idee,l:l.l,r:l.r,t:l.t,b:l.b,raccourci:!!l.raccourci,
            aller:l.aller.map(p=>M(l,p)),gaine:l.gaine?.map(p=>M(l,p)),detours:l.detours.map(d=>({nom:d.nom,pas:[d.depuis,...d.pas].map(p=>M(l,p))}))})),
           elements:ch.elements.map(e=>({type:e.type,nom:e.nom,x:e.x,y:e.y})),
           ennemis:ch.ennemis.map(e=>({x:(e.l+e.r)/2,y:e.y,rang:e.rang})),
           portes:ch.portes.map(e=>({id:e.id,x:(e.l+e.r)/2,y:(e.t+e.b)/2}))}}''', [G//2, H//2, (D-G)//2, (B-H)//2])
        n.close()
        s.shutdown()
    return r


ENCRE, ORANGE, SARCELLE, BLANC, ROUGE = '#1c222b', '#c4541a', '#1f6f7c', '#ffffff', '#a02c2c'
# Où poser le titre de chaque lieu : (x, y) en unités, largeur du texte en pixels.
TITRES = {'village': (-1300, -1000, 360), 'arche': (6580, -1130, 330), 'lagon': (9560, -1000, 330), 'pont': (11650, -1160, 330),
          'puits': (12560, -2830, 330), 'balcon': (11280, -3300, 330), 'atelier': (9800, -3300, 330), 'conduit': (9220, -1560, 240),
          'col': (6880, -3210, 330), 'tour': (1210, -3420, 330), 'station': (3520, -4720, 330), 'seuil': (5020, -5040, 330)}


def carte():
    r = relever()
    im = Image.open(io.BytesIO(base64.b64decode(r['image']))).convert('RGB')
    k = 4                                   # unités par pixel de la carte
    im = im.resize((im.width//2, im.height//2), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    X = lambda x: (x-G)/k
    Y = lambda y: (y-H)/k
    fil = lambda t: ImageFont.truetype(str(FIL), t)
    sans = lambda t, g='': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{g}.ttf', t)

    def ligne(pts, c, e, tirets=None):
        pts = [(X(x), Y(y)-8) for x, y in pts]
        for (a, b), (u, v) in zip(pts, pts[1:]):
            n = max(1, int(((u-a)**2+(v-b)**2)**.5))
            for i in range(0, n, tirets or 1):
                x, y = a+(u-a)*i/n, b+(v-b)*i/n
                d.ellipse((x-e, y-e, x+e, y+e), fill=c)

    def paves(texte, police, large):
        lignes, l = [], ''
        for m in texte.split():
            if d.textlength((l+' '+m).strip(), police) > large:
                lignes.append(l)
                l = m
            else:
                l = (l+' '+m).strip()
        return lignes+[l]

    fin = None
    for l in r['lieux']:
        if not l['raccourci']:
            if fin:
                l['aller'].insert(0, fin)
            fin = l['aller'][-1]
        if l['raccourci']:
            ligne(l['aller'], SARCELLE, 1.6, 7)
        else:
            ligne(l['aller'], ORANGE, 2)
        if l['gaine']:
            ligne(l['gaine'], SARCELLE, 1.6, 7)
        for q in l['detours']:
            ligne(q['pas'], '#7a4fa0', 1.4, 6)
    for e in r['ennemis']:
        x, y = X(e['x']), Y(e['y'])-26
        d.polygon([(x-8, y-8), (x+8, y-8), (x, y+6)], fill=ROUGE)
        d.text((x, y-19), 'I'*e['rang'], font=sans(12, '-Bold'), fill=ROUGE, anchor='mm')
    for e in r['elements']:
        x, y = X(e['x']), Y(e['y'])-14
        if e['type'] == 'butin':
            d.polygon([(x, y-8), (x+7, y), (x, y+8), (x-7, y)], fill='#7a4fa0', outline=BLANC)
        elif e['type'] == 'station':
            d.ellipse((x-13, y-15, x+13, y+11), fill='#ffe9b8', outline=ORANGE, width=4)
        elif e['type'] == 'levier':
            d.ellipse((x-7, y-9, x+7, y+5), fill=SARCELLE, outline=BLANC, width=2)
        elif e['type'] == 'scelle':
            d.rectangle((x-7, y-10, x+7, y+10), fill=ENCRE, outline=BLANC, width=2)
        elif e['type'] == 'repere':
            d.ellipse((x-4, y-6, x+4, y+2), fill=BLANC, outline=ENCRE, width=2)
    n = 0
    for l in r['lieux']:
        x, y, large = TITRES[l['id']]
        x, y = X(x), Y(y)
        if l['raccourci']:
            titre, c = l['nom'], SARCELLE
        else:
            n += 1
            titre, c = f"{n} · {l['nom']}", ENCRE
        lignes = paves(l['idee'], sans(14), large)
        haut = 40+19*len(lignes)
        fond = Image.new('RGB', (large+24, haut+14), '#eef1f3')
        im.paste(fond, (int(x)-12, int(y)-8), Image.new('L', fond.size, 225))
        d.text((x, y), titre, font=sans(21, '-Bold'), fill=c)
        for i, t in enumerate(lignes):
            d.text((x, y+38+19*i), t, font=sans(14), fill='#39424e')
    x, y = 40, 34
    d.text((x, y), 'S1LLAGE · Premier chapitre en blocs gris', font=fil(46), fill=ENCRE)
    d.text((x, y+66), 'Carte tirée des données du jeu. Noms provisoires. Un écran fait 192 × 108 sur cette carte.', font=sans(16), fill='#39424e')
    y += 118
    for forme, texte in (('o', 'chemin principal'), ('s', 'raccourcis, ouverts depuis le haut'), ('v', 'détours'), ('b', 'butin'), ('r', 'reprise'),
                         ('l', 'levier'), ('p', 'passage fermé, pour plus tard'), ('e', 'machine prévue, avec son rang'), ('g', 'station')):
        a, b = x+16, y+9
        if forme in 'osv':
            c = {'o': ORANGE, 's': SARCELLE, 'v': '#7a4fa0'}[forme]
            for i in range(0, 33, 1 if forme == 'o' else 7):
                d.ellipse((x+i-2, b-2, x+i+2, b+2), fill=c)
        elif forme == 'b':
            d.polygon([(a, b-8), (a+7, b), (a, b+8), (a-7, b)], fill='#7a4fa0', outline=BLANC)
        elif forme == 'r':
            d.ellipse((a-4, b-4, a+4, b+4), fill=BLANC, outline=ENCRE, width=2)
        elif forme == 'l':
            d.ellipse((a-7, b-7, a+7, b+7), fill=SARCELLE, outline=BLANC, width=2)
        elif forme == 'p':
            d.rectangle((a-6, b-9, a+6, b+9), fill=ENCRE, outline=BLANC, width=2)
        elif forme == 'e':
            d.polygon([(a-8, b-6), (a+8, b-6), (a, b+8)], fill=ROUGE)
        else:
            d.ellipse((a-9, b-9, a+9, b+9), fill='#ffe9b8', outline=ORANGE, width=3)
        d.text((x+46, y), texte, font=sans(15), fill=ENCRE)
        y += 26
    f = RACINE/'docs/chapitre-1-carte.png'
    im.save(f)
    print(f, im.size)


if __name__ == '__main__':
    carte()
