"""Deux séries de captures A, B, C sans interface : même instant figé, même point du monde.

Servir output sur le port 3000 (python -m http.server 3000 -d output), puis, depuis work :
    python vallee/captures.py
Écrit vallee/captures/<serie>-<vue>.png (fenêtre 1920 × 1080, même taille d'affichage),
<serie>-<vue>-grille.png (canvas interne : 2 points par pixel de l'héroïne) et <serie>.png (planche).
"""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ICI = Path(__file__).resolve().parent / 'captures'
URL = os.environ.get('SILLAGE_URL', 'http://127.0.0.1:3000') + '/?vallee&capture'
SERIES = {
    # En plein saut entre deux fûts, la réception suivante en vue.
    'deplacement': '''()=>{vallee.placer(1890,-212,1);axis=1
      for(let i=0;i<14;i++)tick(1/240)
      keys.add('Space');jumpPress()
      for(let i=0;i<70;i++)tick(1/240)
      keys.clear();axis=0;vallee.geler(true)}''',
    # Le belvédère : la main entière, le soleil derrière l'index.
    'main': '''()=>{vallee.placer(2950,-224,1);vallee.geler(true)}''',
}
VUES = {'A': (640, 360), 'B': (720, 405), 'C': (960, 540)}

ICI.mkdir(exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'), args=['--no-sandbox'])
    p = b.new_page(viewport={'width': 1920, 'height': 1080})
    p.goto(URL)
    p.wait_for_function('window.vallee&&vallee.pret()')
    for serie, prep in SERIES.items():
        p.evaluate('vallee.geler(false)')
        p.evaluate(prep)
        etat = None
        for v in VUES:
            p.evaluate(f'vallee.vue("{v}")')
            p.wait_for_timeout(200)
            e = p.evaluate('vallee.etat()')
            if etat:
                assert all(e[k] == etat[k] for k in ('px', 'py', 'pose', 'mode')), (etat, e)
            etat = e
            p.locator('#world').screenshot(path=str(ICI / f'{serie}-{v}.png'))
            data = p.evaluate('W.toDataURL("image/png")')
            import base64
            (ICI / f'{serie}-{v}-grille.png').write_bytes(base64.b64decode(data.split(',')[1]))
        print(serie, etat)
        # Planche : les trois vues l'une sous l'autre, à la même taille d'affichage.
        ims = [Image.open(ICI / f'{serie}-{v}.png').convert('RGB') for v in VUES]
        w = ims[0].width
        bande = 34
        planche = Image.new('RGB', (w, sum(i.height for i in ims) + bande * 3), (20, 22, 38))
        d = ImageDraw.Draw(planche)
        police = ImageFont.truetype(str(Path(__file__).resolve().parent.parent / 'polices' / 'DejaVuSans.ttf'), 20)
        y = 0
        for (v, (vw, vh)), im in zip(VUES.items(), ims):
            d.text((14, y + 6), f'{v}  ·  monde visible {vw} × {vh}  ·  écran 1920 × 1080 (×{1920 / vw:.3g} par pixel de l\'héroïne)',
                   fill=(240, 236, 250), font=police)
            planche.paste(im, (0, y + bande))
            y += im.height + bande
        planche.save(ICI / f'{serie}.png')
    b.close()
