"""Contrôle du lien fixe : l'adresse du site ouvre le jeu, sans autre fichier, et se joue."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright

racine = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(racine))
from lien import page


class Muet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


PRET = 'window.vallee && vallee.pret() && document.querySelector("#titreJeu canvas")?.width===960'
with TemporaryDirectory() as d:
    # Même dossier que sur le site : /SILLAGE-/
    f = Path(d)/'SILLAGE-'/'index.html'
    f.parent.mkdir(parents=True)
    f.write_text(page((racine/'output/index.html').read_text(encoding='utf-8')), encoding='utf-8')
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Muet, directory=d)) as serveur, sync_playwright() as pw:
        Thread(target=serveur.serve_forever, daemon=True).start()
        base = f'http://127.0.0.1:{serveur.server_port}/SILLAGE-/'
        nav = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/usr/bin/chromium'))
        captures = os.environ.get('CAPTURES')
        for nom, taille, tactile in (('ordinateur', (1280, 720), False), ('telephone', (844, 390), True), ('portrait', (390, 844), True)):
            p = nav.new_page(viewport=dict(width=taille[0], height=taille[1]), has_touch=tactile)
            erreurs, demandes = [], []
            p.on('pageerror', lambda e: erreurs.append(str(e)))
            p.on('request', lambda r: demandes.append(r.url) if r.url.startswith('http') else None)
            p.goto(base)
            p.wait_for_function(PRET)
            assert p.locator('#titreJeu').is_visible(), nom
            if captures:
                p.screenshot(path=f'{captures}/{nom}-menu.png')
            p.keyboard.press('Enter')
            p.wait_for_function("!document.querySelector('#titreJeu')?.checkVisibility()")
            depart = p.evaluate('px')
            p.keyboard.down('ArrowRight')
            p.wait_for_function(f'px>{depart}+150')
            p.keyboard.up('ArrowRight')
            if captures:
                p.screenshot(path=f'{captures}/{nom}-jeu.png')
            assert p.evaluate("VALLEE&&vue==='E'"), nom
            assert demandes == [base], (nom, demandes)
            assert not erreurs, (nom, erreurs)
            p.close()
        # Les options d'essai restent possibles derrière le lien court.
        p = nav.new_page()
        p.goto(base+'?jeu')
        p.wait_for_function('window.vallee && vallee.pret()')
        assert not p.locator('#titreJeu').is_visible()
        p.goto(base+'?salle')
        p.wait_for_function('!VALLEE&&blocks.length>0')
        assert not p.locator('#titreJeu').is_visible()
        nav.close()
        serveur.shutdown()
print('lien fixe : jeu ouvert et jouable, ordinateur et téléphone, une seule requête, salle grise par ?salle')
