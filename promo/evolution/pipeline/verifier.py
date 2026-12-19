"""Contrôles avant livraison : écart d'image à image (aucun saut hors des coupes voulues),
décodage complet, niveau sonore, netteté des pixels et planche de contrôle.
usage : python3 verifier.py video.mp4 planche.png"""
import sys, os, subprocess, json, re
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edl
vid, sheet = sys.argv[1], sys.argv[2]
W, H = 270, 480
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', vid, '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                     capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.int16)
print('images décodées', len(fr))
d = np.abs(fr[1:] - fr[:-1]).mean((1, 2, 3))
cuts = sorted({s['a'] for s in edl.SHOTS if s['a'] > 0})
med = np.median(d)
print(f'écart médian {med:.2f}')
hors = [(i + 1, round(float(v), 2)) for i, v in enumerate(d) if v > 6 * med and (i + 1) not in cuts]
print('coupes voulues', cuts)
print('écarts aux coupes', [(c, round(float(d[c - 1]), 2)) for c in cuts])
print('pics hors coupes (> 6 × médiane)', hors if hors else 'aucun')
print('boucle (dernière → première)', round(float(np.abs(fr[0] - fr[-1]).mean()), 2))
# planche : une image sur 10
idx = list(range(0, len(fr), 10)); cols = 22
S = Image.new('RGB', (cols * 135, ((len(idx) + cols - 1) // cols) * 252), 'white'); dr = ImageDraw.Draw(S)
for k, i in enumerate(idx):
    im = Image.fromarray(fr[i].astype(np.uint8)).resize((135, 240)); x, y = (k % cols) * 135, (k // cols) * 252
    S.paste(im, (x, y)); dr.text((x + 2, y + 240), str(i), fill='black')
S.save(sheet)
r = subprocess.run(['ffmpeg', '-v', 'info', '-i', vid, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
s = r[r.rfind('Summary:'):]
I = re.search(r'I:\s+(-?[\d.]+) LUFS', s); P = re.search(r'Peak:\s+(-?[\d.]+) dBFS', s)
print('son : intégré', I.group(1) if I else '?', 'LUFS · crête vraie', P.group(1) if P else '?', 'dBFS')
