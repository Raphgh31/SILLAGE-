"""Suivi du personnage et repérage de la bulle du téléphone, image par image (60 i/s).
usage : python3 track.py capture.mp4 track.json
Chaque entrée : [cx, cy, x0, x1, y0, y1, n, bulle] en pixels de capture.
bulle = None, ou [x_max, y_min] de la zone couverte (coin inférieur gauche), ou [W, 0] si l'écran est voilé."""
import numpy as np, subprocess, json, sys
src = sys.argv[1]
W, H = [int(v) for v in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height',
        '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().split(',')]
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', 'fps=60', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
Y0, X1 = int(H * 0.72), int(W * 0.53)
out = []
while True:
    raw = p.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    a = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.int16)
    sat = a.max(2) - a.min(2)
    m = sat > 45
    ys, xs = np.nonzero(m)
    rec = [None] * 7
    if len(xs) >= 20:
        rec = [float(np.median(xs)), float(np.median(ys)), int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max()), int(len(xs))]
    # la bulle : verre teinté de bleu, clair ou sombre, dans le coin inférieur gauche ;
    # le décor y est d'un gris neutre. On ignore la zone du personnage (chevelure, cape).
    reg = a[Y0:, :X1]
    light = ((reg[..., 2] - reg[..., 0]) > 18) & (reg[..., 1] > 150)      # bulle claire, bien visible
    blue = (reg[..., 2] - reg[..., 0]) > 14
    glass = blue & ((sat[Y0:, :X1] < 60) | ((reg[..., 2] - reg[..., 0] > 18) & (reg[..., 1] > 150)))
    if rec[0] is not None:
        gx0, gx1 = max(0, rec[2] - 60), rec[3] + 60
        gy0, gy1 = max(0, rec[4] - 110 - Y0), rec[5] + 100 - Y0
        if gy1 > 0: glass[max(0, gy0):gy1, gx0:gx1] = False
    tint = float(a[::8, ::8, 2].mean() - a[::8, ::8, 0].mean())
    bubble = None
    if tint > 8:
        bubble = [W, 0]
    elif glass.sum() > 250 or light.sum() > 5000:
        gy, gx = np.nonzero(glass | (light if light.sum() > 5000 else False))
        bubble = [int(np.percentile(gx, 99.5)) + 6, int(np.percentile(gy, 0.5)) + Y0 - 6]
    out.append(rec + [bubble])
json.dump(dict(size=[W, H], frames=out), open(sys.argv[2], 'w'))
print(len(out), 'images,', sum(o[7] is not None for o in out), 'avec la bulle')
