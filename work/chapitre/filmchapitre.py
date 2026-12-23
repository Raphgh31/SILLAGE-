"""Filme le parcours du premier chapitre à vitesse réelle, du village à la station puis au seuil.

    python reconstruire.py && python work/chapitre/filmchapitre.py film.mp4

L'image est celle d'un écran 1080p : 384 × 216 pixels de jeu. Le joueur automatique (joueur.js) tient les commandes. Chaque image correspond à 1/60 de seconde de jeu.
Quatre navigateurs rejouent le même parcours et filment chacun leur quart.
"""
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Thread

from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parent.parent.parent
PARTS = 4
FILMER = '''([a,b,part])=>{
  const c=document.querySelector('canvas');let i=0
  joueur.image=()=>{const n=i++;if(n<a||n>=b)return
    render();const r=new XMLHttpRequest();r.open('POST','/image/'+part,false);r.send(c.toDataURL('image/jpeg',.95).slice(23))}
  const r=joueur.suivre(joueur.route());joueur.image=null
  return {images:i,echec:r.echec||null}}'''


def main(sortie):
    tubes = {}

    class Jeu(SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            import base64
            donnees = self.rfile.read(int(self.headers['Content-Length']))
            tubes[self.path.rsplit('/', 1)[1]].stdin.write(base64.b64decode(donnees))
            self.send_response(204)
            self.end_headers()

    def filmer(port, a, b, part='0'):
        with sync_playwright() as pw:
            n = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'), args=['--no-sandbox'])
            p = n.new_page(viewport={'width': 1920, 'height': 1080})
            p.set_default_timeout(600000)
            p.goto(f'http://127.0.0.1:{port}/?vallee&jeu&capture&chapitre')
            p.wait_for_function('window.vallee&&vallee.pret()')
            p.evaluate('loop=()=>{}')
            p.add_script_tag(path=str(RACINE/'work/chapitre/joueur.js'))
            r = p.evaluate(FILMER, [a, b, part])
            n.close()
        assert not r['echec'], r
        return r['images']

    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Jeu, directory=str(RACINE/'output'))) as s, tempfile.TemporaryDirectory() as t:
        Thread(target=s.serve_forever, daemon=True).start()
        port, total = s.server_port, None
        total = filmer(port, 0, 0)
        bornes = [total*k//PARTS for k in range(PARTS+1)]
        for k in range(PARTS):
            tubes[str(k)] = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', '60', '-i', '-',
                                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', f'{t}/{k}.mp4'], stdin=subprocess.PIPE)
        with ThreadPoolExecutor(PARTS) as e:
            list(e.map(lambda k: filmer(port, bornes[k], bornes[k+1], str(k)), range(PARTS)))
        for f in tubes.values():
            f.stdin.close()
            assert f.wait() == 0
        Path(t, 'liste').write_text(''.join(f"file '{t}/{k}.mp4'\n" for k in range(PARTS)))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{t}/liste', '-c', 'copy', '-movflags', '+faststart', sortie], check=True)
        print(sortie, total, 'images')


if __name__ == '__main__':
    main(sys.argv[1])
