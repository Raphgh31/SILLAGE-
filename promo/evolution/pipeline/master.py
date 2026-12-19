"""Master : musique (+ bruitages) → compresseur de bus → limiteur → -14 LUFS / -1 dBTP.
usage : python3 master.py audio_dir out.wav [--no-music] [--music-only] [--sfx-rel -6]
"""
import sys, argparse
import numpy as np, pyloudnorm as pyln
from scipy.io import wavfile
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d

SR = 48000
meter = pyln.Meter(SR)

def db(x): return 20 * np.log10(np.maximum(x, 1e-9))

def compressor(x, thr_db=-16, ratio=2.2, att=0.012, rel=0.16, knee=6):
    lvl = np.sqrt(np.maximum(uniform_filter1d((x ** 2).mean(1), int(0.01 * SR)), 0))
    L = db(lvl)
    over = L - thr_db
    gr = np.where(over <= -knee / 2, 0, np.where(over >= knee / 2, over * (1 - 1 / ratio),
                  (over + knee / 2) ** 2 / (2 * knee) * (1 - 1 / ratio)))
    # lissage attaque/relâche
    a, r = np.exp(-1 / (att * SR)), np.exp(-1 / (rel * SR))
    g = np.zeros_like(gr); prev = 0.0
    for i in range(len(gr)):
        c = a if gr[i] > prev else r
        prev = c * prev + (1 - c) * gr[i]; g[i] = prev
    return x * (10 ** (-g / 20))[:, None], g.max()

def limiter(x, ceiling_db=-1.2, look=0.003, rel=0.08):
    c = 10 ** (ceiling_db / 20)
    # suréchantillonnage ×4 pour approcher la crête vraie
    up = signal.resample_poly(x, 4, 1, axis=0)
    pk = np.abs(up).max(1).reshape(-1, 4).max(1)[:len(x)]
    need = np.minimum(1.0, c / np.maximum(pk, 1e-9))
    n = int(look * SR)
    need = minimum_filter1d(need, 2 * n + 1, origin=0)
    # relâche
    r = np.exp(-1 / (rel * SR)); g = np.empty_like(need); prev = 1.0
    for i in range(len(need)):
        prev = need[i] if need[i] < prev else r * prev + (1 - r) * need[i]; g[i] = prev
    g = uniform_filter1d(g, n)            # attaque douce
    g = np.minimum(g, need)
    return x * g[:, None]

def true_peak(x):
    return db(np.abs(signal.resample_poly(x, 4, 1, axis=0)).max())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dir'); ap.add_argument('out')
    ap.add_argument('--no-music', action='store_true'); ap.add_argument('--music-only', action='store_true')
    ap.add_argument('--sfx-rel', type=float, default=-4.5)
    ap.add_argument('--ceiling', type=float, default=-1.2)   # avant AAC : -1.7 (mix) et -1.8 (bruitages seuls), l'AAC remonte les crêtes d'environ 0,5 dB
    A = ap.parse_args()
    _, music = wavfile.read(f'{A.dir}/music_ducked.wav' if not A.music_only else f'{A.dir}/music.wav')
    _, sfx = wavfile.read(f'{A.dir}/sfx.wav')
    Lm = meter.integrated_loudness(music); Ls = meter.integrated_loudness(sfx)
    sfx = sfx * 10 ** ((Lm + A.sfx_rel - Ls) / 20)
    if A.no_music: mix = sfx
    elif A.music_only: mix = music
    else: mix = music + sfx
    mix = mix * 10 ** ((-14.5 - meter.integrated_loudness(mix)) / 20)
    mix, grmax = compressor(mix)
    for _ in range(3):
        mix = mix * 10 ** ((-14.0 - meter.integrated_loudness(mix)) / 20)
        mix = limiter(mix, A.ceiling)
    L = meter.integrated_loudness(mix); tp = true_peak(mix)
    # fondu d'entrée de 3 ms seulement (l'accroche doit taper dès la 1re image), sortie 20 ms
    f = int(0.003 * SR); mix[:f] *= np.linspace(0, 1, f)[:, None]
    f = int(0.02 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
    wavfile.write(A.out, SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
    print(f'{A.out}: {L:.2f} LUFS, crête vraie {tp:.2f} dBTP, compression max {grmax:.1f} dB')

if __name__ == '__main__':
    main()
