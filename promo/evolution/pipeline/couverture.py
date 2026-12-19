"""Couverture du Reel (1080×1920) : la V1 et la V67 côte à côte, au sommet du même saut.
usage : python3 couverture.py captures sortie.png"""
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
root, out = sys.argv[1], sys.argv[2]
f = 990                                            # sommet du saut, côte à côte
im = R.game_image(root, f)
arr = np.asarray(im, np.float32) * R.vignette()
canvas = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert('RGBA')
canvas.alpha_composite(R.S_DAY1, (40, 232)); canvas.alpha_composite(R.S_NOW, (580, 232))
t1 = R.text_layer('67 versions', R.BLACK(118), fill=R.GOLD, off=(0, 10))
t2 = R.text_layer('of my game', R.BOLD(84), off=(0, 9))
canvas.alpha_composite(t1, (R.LX - 24, R.MID + 40)); canvas.alpha_composite(t2, (R.LX - 20, R.MID + 175))
canvas.convert('RGB').save(out); print(out)
