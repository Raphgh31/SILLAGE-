"""Deux séries de captures A, B, C sans interface : même instant figé, même point du monde.

Servir output sur le port 3000 (python -m http.server 3000 -d output), puis, depuis work :
    python vallee/captures.py
Écrit vallee/captures/<serie>-<vue>.png (fenêtre 1920 × 1080, même taille d'affichage),
<serie>-<vue>-grille.png (canvas interne : 2 points par pixel de l'héroïne), <serie>.png (planche A, B, C)
et, pour les trois tableaux, <serie>-comparaison.png (l'image de référence au-dessus de la vue B).
"""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ICI = Path(__file__).resolve().parent / 'captures'
URL = os.environ.get('SILLAGE_URL', 'http://127.0.0.1:3000') + '/?vallee&capture'
SERIES = {
    # Les trois tableaux, d'après les images de Raph : l'héroïne à sa place dans l'image, la caméra
    # centrée sur l'image (vue B = l'image entière), même instant figé dans A, B et C.
    'arche': '''()=>{vallee.placer(126,-204,1);vallee.geler(true);cam=340}''',
    'lagon': '''()=>{vallee.placer(622,-152,1);vallee.geler(true);cam=850}''',
    'pont': '''()=>{vallee.placer(1800,-278,1);vallee.geler(true);cam=1720}''',
    # En plein saut d'une plaque de glace à l'autre : la réception suivante reste en vue.
    'deplacement': '''()=>{vallee.placer(900,-128,1);axis=1
      for(let i=0;i<20;i++)tick(1/240)
      keys.add('Space');jumpPress()
      for(let i=0;i<70;i++)tick(1/240)
      keys.clear();axis=0;vallee.geler(true)}''',
}
# Image de référence comparée à la vue B (même taille d'affichage).
REFERENCES = {'arche': 'Arche', 'lagon': 'Lagon', 'pont': 'Pont'}
VUES = {'A': (640, 360), 'B': (720, 405), 'C': (960, 540)}

ICI.mkdir(exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'), args=['--no-sandbox'])
    p = b.new_page(viewport={'width': 1920, 'height': 1080})
    p.goto(URL)
    p.wait_for_function('window.vallee&&vallee.pret()')
    for serie, prep in SERIES.items():
        p.evaluate('vallee.geler(false)')
        p.evaluate('resetRoom()')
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
        if serie in REFERENCES:
            ref = Image.open(ICI.parents[2] / 'references' / 'vallee' / f'{REFERENCES[serie]}.png').convert('RGB')
            ref = ref.resize((w, round(ref.height * w / ref.width)), Image.NEAREST)
            jeu = Image.open(ICI / f'{serie}-B.png').convert('RGB')
            comp = Image.new('RGB', (w, ref.height + jeu.height + bande * 2), (20, 22, 38))
            d = ImageDraw.Draw(comp)
            d.text((14, 6), f'Référence · {REFERENCES[serie]}.png', fill=(240, 236, 250), font=police)
            comp.paste(ref, (0, bande))
            d.text((14, ref.height + bande + 6), 'Jeu · vue B (720 × 405), même taille d\'affichage', fill=(240, 236, 250), font=police)
            comp.paste(jeu, (0, ref.height + bande * 2))
            comp.save(ICI / f'{serie}-comparaison.png')
    b.close()
