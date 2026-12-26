"""Lance les contrôles de Sillage sur la copie du dépôt qui contient ce script."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import shutil
import subprocess
import sys
from threading import Thread

root = Path(__file__).resolve().parent
browser = os.environ.get("CHROMIUM") or shutil.which("chromium") or shutil.which("chromium-browser") or next((p for p in ["/opt/pw-browsers/chromium"] if Path(p).exists()), None)
if not browser:
    sys.exit("Chromium introuvable. Définir CHROMIUM avec le chemin de son exécutable.")

class LocalGame(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

checks = [
    ["checkdocs.py"],
    ["roomtest.py"],
    ["checksroom.py"],
    ["checkv4.py"],
    ["checkback.py"],
    ["checkclimb.py"],
    ["checkair.py"],
    ["checksprint.py"],
    ["checkfeline.py"],
    ["checkspiral.py"],
    ["checkboss.py"],
    ["checkattack.py"],
    ["checkscarab.py"],
    ["checkfauche.py"],
    ["checkbastion.py"],
    ["checkimpacts.py"],
    ["checksound.py"],
    ["checkvallee.py"],
    ["checkvallee640.py"],
    ["checkvallee320.py"],
    ["checkaccueil.py"],
    ["checkcombat.py"],
    ["checkchapitre.py"],
    ["checkpeint.py"],
    ["checkligne.py"],
    ["checkescalade.py"],
    ["checklien.py"],
    ["checkjump.py", "../versions/salle-validee/index.html", "../versions/salle-validee/atlas.png"],
]
with ThreadingHTTPServer(("127.0.0.1", 0), partial(LocalGame, directory=str(root / "output"))) as server:
    env = dict(os.environ, SILLAGE_URL=f"http://127.0.0.1:{server.server_port}", CHROMIUM=browser)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        for args in checks:
            print(f"\n{args[0]}", flush=True)
            subprocess.run([sys.executable, *args], cwd=root / "work", env=env, check=True)
    finally:
        server.shutdown()
        thread.join()
print("Tous les contrôles ont réussi.")
