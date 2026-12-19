"""Musique et bruitages du Reel « Sillage · Évolution ».
La mineur, 120 BPM, une levée de 2 temps puis 10 mesures (21 s), sans aucun échantillon : tout est synthétisé ici.
Drop sur l'allumage de Fury (V67, temps 26 = 13,0 s). La fin (accord de mi) retombe sur le la
du début : la vidéo boucle. Les instruments viennent de promo/week2/pipeline/music2.py.
usage : python3 music.py evenements.json dossier_sortie
Sorties : music.wav, sfx.wav, music_ducked.wav (puis master.py).
"""
import sys, os, math
import numpy as np
from scipy import signal
from scipy.io import wavfile
sys.path.insert(0, os.path.dirname(__file__))
import edl

SR = 48000
BPM = 120.0
BT = 60.0 / BPM                 # 0,5 s
DUR = edl.TOTAL / edl.FPS       # 22 s
N = int(round(DUR * SR))
rng = np.random.default_rng(7)

def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
def nm(s):  # 'A4' -> midi
    name, octv = s[:-1], int(s[-1]); return 12 * (octv + 1) + NOTE[name]

def buf(): return np.zeros((N, 2), np.float32)
def add(bus, x, t, gain=1.0, pan=0.0):
    """ajoute un son mono ou stéréo à l'instant t (s)."""
    i = int(round(t * SR))
    if i >= N: return
    if x.ndim == 1:
        l = math.cos((pan + 1) * math.pi / 4); r = math.sin((pan + 1) * math.pi / 4)
        x = np.stack([x * l * 1.4142, x * r * 1.4142], 1)
    fl = min(len(x), int(0.004 * SR))
    if fl > 1:
        x = x.copy(); ramp = np.linspace(1, 0, fl, dtype=np.float32)
        x[-fl:] *= ramp if x.ndim == 1 else ramp[:, None]
    j0 = max(0, -i); i = max(0, i)
    n = min(len(x) - j0, N - i)
    if n > 0: bus[i:i + n] += x[j0:j0 + n] * gain

def tt(d): return np.arange(int(d * SR)) / SR
def sos(kind, f, order=2):
    f = np.clip(f, 20, SR / 2 * 0.95)
    return signal.butter(order, f, kind, fs=SR, output='sos')
def filt(x, kind, f, order=2): return signal.sosfilt(sos(kind, f, order), x, axis=0)

def sweep_bp(x, f0, f1, q=1.2, block=256):
    """passe-bande à fréquence centrale glissante (exponentielle), comme les fx du jeu."""
    out = np.zeros_like(x); n = len(x); zi = None
    for s in range(0, n, block):
        u = s / max(1, n - 1); f = f0 * (f1 / f0) ** u
        lo, hi = f / (1 + 0.5 / q), f * (1 + 0.5 / q)
        sp = signal.butter(1, [max(20, lo), min(SR / 2 * 0.9, hi)], 'bandpass', fs=SR, output='sos')
        if zi is None: zi = signal.sosfilt_zi(sp) * 0
        out[s:s + block], zi = signal.sosfilt(sp, x[s:s + block], zi=zi)
    return out

def sweep_lp(x, f0, f1, block=256, curve=None):
    out = np.zeros_like(x); n = len(x); zi = None
    for s in range(0, n, block):
        u = s / max(1, n - 1)
        if curve is not None: u = curve(u)
        f = f0 * (f1 / f0) ** u
        sp = signal.butter(2, min(SR / 2 * 0.9, f), 'low', fs=SR, output='sos')
        if zi is None: zi = np.zeros((sp.shape[0], 2) + x.shape[1:])
        out[s:s + block], zi = signal.sosfilt(sp, x[s:s + block], axis=0, zi=zi)
    return out

# ---------- oscillateurs (suréchantillonnés ×4 contre le repliement)
OS = 4
def osc(kind, f, d, duty=0.5, detune_c=0.0, phase=None):
    n = int(d * SR) * OS
    fr = f * 2 ** (detune_c / 1200)
    ph = (phase if phase is not None else rng.random()) + np.cumsum(np.full(n, fr / (SR * OS)))
    ph = ph % 1.0
    if kind == 'saw': y = 2 * ph - 1
    elif kind == 'pulse': y = np.where(ph < duty, 1.0, -1.0) - (2 * duty - 1)
    elif kind == 'tri': y = 4 * np.abs(ph - 0.5) - 1
    else: y = np.sin(2 * np.pi * ph)
    return signal.resample_poly(y, 1, OS).astype(np.float32)

def adsr(n, a, d, s, r, hold):
    t = np.arange(n) / SR
    e = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)))
    rel = t > hold
    e[rel] *= np.exp(-(t[rel] - hold) / max(r, 1e-4))
    return e.astype(np.float32)

# ---------- batterie
def kick(g=1.0):
    t = tt(0.5)
    f = 52 + 120 * np.exp(-t / 0.025)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.17)
    click = filt(rng.standard_normal(len(t)), 'high', 2500) * np.exp(-t / 0.003) * np.minimum(1, t / 0.0006) * 0.3
    return np.tanh((body + click) * 1.6).astype(np.float32) * 0.9 * g

def clap(g=1.0):
    t = tt(0.45); nz = rng.standard_normal(len(t))
    env = np.zeros(len(t))
    for k, o in enumerate([0, 0.009, 0.019]):
        m = t >= o; env[m] += np.exp(-(t[m] - o) / 0.0055) * (0.8 if k < 2 else 1.0)
    m = t >= 0.019; env[m] += 0.55 * np.exp(-(t[m] - 0.019) / 0.11)
    x = filt(nz, 'bandpass', [900, 4200]) * env * np.minimum(1, t / 0.0005)
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05) * 0.35
    return ((x + body) * 0.8 * g).astype(np.float32)

def hat(g=1.0, open_=False):
    d = 0.32 if open_ else 0.06
    t = tt(d); x = filt(filt(rng.standard_normal(len(t)), 'high', 7000), 'low', 13000)
    x *= np.exp(-t / (0.16 if open_ else 0.022))
    return (x * 0.34 * g).astype(np.float32)

def crash(g=1.0):
    t = tt(2.6)
    l = filt(rng.standard_normal(len(t)), 'high', 3800) * np.exp(-t / 0.75)
    r = filt(rng.standard_normal(len(t)), 'high', 3800) * np.exp(-t / 0.75)
    return (np.stack([l, r], 1) * 0.32 * g).astype(np.float32)

def boom(g=1.0):
    t = tt(1.6)
    f = 32 + 60 * np.exp(-t / 0.09)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.5)
    nz = filt(rng.standard_normal(len(t)), 'low', 900) * np.exp(-t / 0.08) * 0.4
    return (np.tanh((x + nz) * 1.3) * 0.8 * g).astype(np.float32)

# ---------- instruments mélodiques
def bass_note(m, d, bright=0.0):
    f = mtof(m)
    sub = osc('sine', f, d, phase=0.0)
    saw = osc('saw', f, d)
    n = len(sub)
    env = adsr(n, 0.004, 0.18, 0.75, 0.03, d - 0.03)
    fenv = 260 + (500 + 900 * bright) * np.exp(-np.arange(n) / SR / 0.07)
    # filtre à enveloppe par blocs
    y = np.zeros(n); zi = None
    for s in range(0, n, 128):
        sp = signal.butter(2, fenv[s], 'low', fs=SR, output='sos')
        if zi is None: zi = np.zeros((sp.shape[0], 2))
        y[s:s + 128], zi = signal.sosfilt(sp, saw[s:s + 128], zi=zi)
    y = np.tanh(y * 2.2) / 1.4            # harmoniques audibles sur un téléphone
    return ((sub * 0.5 + y * 0.8) * env).astype(np.float32)

def pad_chord(ms, d, cutoff=1800):
    n = int(d * SR); out = np.zeros((n, 2), np.float32)
    for m in ms:
        for k, dc in enumerate([-14, -6, 0, 7, 13]):
            v = osc('saw', mtof(m), d, detune_c=dc)[:n]
            pan = (k - 2) / 2.2
            out[:, 0] += v * math.cos((pan + 1) * math.pi / 4); out[:, 1] += v * math.sin((pan + 1) * math.pi / 4)
    out = filt(out, 'low', cutoff)
    env = adsr(n, 0.12, 0.6, 0.85, 0.25, d - 0.25)[:, None]
    return (out * env / (len(ms) * 3.2)).astype(np.float32)

def pluck(m, g=1.0, d=0.32, cutoff=3800):
    x = osc('pulse', mtof(m), d, duty=0.32) * 0.38 + osc('tri', mtof(m), d) * 0.62
    n = len(x); e = np.exp(-np.arange(n) / SR / 0.085) * np.minimum(1, np.arange(n) / (0.002 * SR))
    return (filt(x * e, 'low', cutoff) * g).astype(np.float32)

def lead_note(m, d, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    vib = 1 + 0.0045 * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - 0.14) / 0.12, 0, 1)
    f = mtof(m) * vib
    ph = np.cumsum(np.repeat(f, OS) / (SR * OS)) + rng.random()
    saw = signal.resample_poly(2 * (ph % 1) - 1, 1, OS)[:n]
    ph2 = np.cumsum(np.repeat(f * 1.004, OS) / (SR * OS)) + rng.random()
    sq = signal.resample_poly(np.where(ph2 % 1 < 0.5, 1.0, -1.0), 1, OS)[:n]
    x = saw * 0.55 + sq * 0.35
    env = adsr(n, 0.008, 0.25, 0.7, 0.06, d - 0.06)
    x = filt(x * env, 'low', 3400)
    return (x * g).astype(np.float32)

def blip(m, g=1.0):
    x = osc('pulse', mtof(m), 0.16, duty=0.5) * np.exp(-tt(0.16) / 0.045)[: int(0.16 * SR)]
    return (filt(x, 'low', 5000) * g).astype(np.float32)

# ---------- bruitages du jeu (mêmes recettes que fx() dans index.html)
NOISE = rng.standard_normal(SR).astype(np.float32)
def game_fx(kind, speed=1.0):
    dur, f0, f1, vol = {'plant': (.115, 560, 76, .32), 'step': (.068, 380, 100, .18),
                        'slide': (.33, 1500, 240, .12), 'swish': (.185, 4600, 370, .16)}[kind]
    dur /= speed; p = speed ** 0.5
    n = int(dur * SR); x = rng.standard_normal(n).astype(np.float32)
    y = sweep_bp(x, f0 * p, f1 * p, q=1.0)
    t = np.arange(n) / SR
    a = 0.1 * dur
    env = np.where(t < a, 0.0001 * (vol / 0.0001) ** (t / a), vol * (0.0001 / vol) ** ((t - a) / (dur - a)))
    y = y * env / vol
    return y.astype(np.float32)

def sfx(kind, speed=1.0, g=1.0):
    if kind == 'plant':
        y = game_fx('plant', speed) * 1.0
        t = tt(0.16 / speed); th = np.sin(2 * np.pi * np.cumsum(70 * speed ** .5 + 60 * np.exp(-t / 0.02)) / SR) * np.exp(-t / (0.05 / speed))
        n = max(len(y), len(th)); out = np.zeros(n, np.float32); out[:len(y)] += y; out[:len(th)] += th * 0.5
        return out * g
    if kind == 'slash':
        y = game_fx('swish', speed)
        t = tt(0.09); sh = filt(rng.standard_normal(len(t)), 'bandpass', [6500, 11000]) * np.exp(-t / 0.018) * 0.35
        out = np.zeros(max(len(y), len(sh)), np.float32); out[:len(y)] += y; out[:len(sh)] += sh
        return out * g
    if kind == 'swish':
        return game_fx(kind, speed) * g * 1.6
    if kind in ('swoosh', 'dash'):
        return game_fx('swish', speed * 0.7) * g * 1.8
    if kind == 'crack':
        t = tt(0.25); x = filt(rng.standard_normal(len(t)), 'bandpass', [1200, 6000]) * np.exp(-t / 0.04)
        th = np.sin(2 * np.pi * np.cumsum(90 + 120 * np.exp(-t / 0.02)) / SR) * np.exp(-t / 0.08)
        return ((x * 0.6 + th * 0.5) * g).astype(np.float32)
    if kind in ('impact', 'boom'):
        y = boom(1.0)[:int(0.9 * SR)] * (0.9 if kind == 'impact' else 0.6)
        t = tt(0.4); n = filt(rng.standard_normal(len(t)), 'bandpass', [300, 3000]) * np.exp(-t / 0.09) * 0.5
        y = y.copy(); y[:len(n)] += n
        return (y * g).astype(np.float32)
    if kind == 'zap':
        t = tt(0.3); f = 1800 * np.exp(-t / 0.08) + 300
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t / 0.07) * 0.25
        x = x + filt(rng.standard_normal(len(t)), 'high', 4000) * np.exp(-t / 0.05) * 0.2
        return (filt(x, 'low', 7000) * g).astype(np.float32)
    if kind == 'shine':
        out = np.zeros(int(0.6 * SR), np.float32)
        for j, m in enumerate(['E6', 'A6', 'E7']):
            v = blip(nm(m), 0.35); i0 = int(j * 0.06 * SR); out[i0:i0 + len(v)] += v[:len(out) - i0]
        return out * g
    return game_fx(kind, speed) * g

# ---------- réverbération et écho
def reverb_ir(rt=1.7, pre=0.018):
    n = int(rt * SR); t = np.arange(n) / SR
    env = np.exp(-t * 6.9 / rt)
    ir = np.stack([rng.standard_normal(n) * env, rng.standard_normal(n) * env], 1)
    ir = sweep_lp(ir, 9000, 1800)
    ir = np.concatenate([np.zeros((int(pre * SR), 2)), ir])
    return (ir / np.sqrt((ir ** 2).sum() / 2)).astype(np.float32)
IR = reverb_ir()
def reverb(x, wet):
    l = signal.fftconvolve(x[:, 0], IR[:, 0])[:N]; r = signal.fftconvolve(x[:, 1], IR[:, 1])[:N]
    return np.stack([l, r], 1).astype(np.float32) * wet

def pingpong(x, delay=0.375, fb=0.38, wet=0.3, lp=4000):
    d = int(delay * SR); y = np.zeros_like(x); src = x.mean(1)
    tap = src.copy(); ch = 0
    for k in range(1, 6):
        tap = np.concatenate([np.zeros(d, np.float32), tap[:-d]]) * fb
        tap = filt(tap, 'low', lp)
        y[:, ch] += tap; ch ^= 1
    return x + y * wet / fb

# ---------- arrangement (par temps)
# Les mesures commencent au temps 2 : le drop (allumage de Fury, temps 26) tombe sur un premier temps.
# Les temps 0-1 sont une levée sur mi ; la dernière mesure (mi) y retombe à la boucle, puis la.
CH = {'Am': (['A3', 'C4', 'E4', 'A4'], 'A2'), 'F': (['F3', 'A3', 'C4', 'E4'], 'F2'),
      'C': (['E3', 'G3', 'C4', 'G4'], 'C2'), 'G': (['D3', 'G3', 'B3', 'D4'], 'G2'),
      'E': (['E3', 'G#3', 'B3', 'E4'], 'E2')}
BARS = ['Am', 'F', 'C', 'G', 'Am', 'E', 'Am', 'F', 'C', 'E']           # mesures des temps 2 à 42
NB = 42
assert NB * 30 == edl.TOTAL
def bar_of(beat): return (beat - 2) // 4                               # -1 : levée
def chord_at(beat): return 'E' if beat < 2 else BARS[bar_of(beat)]
def section(beat):
    if beat < 6: return 'intro'        # V1 · day 1
    if beat < 16: return 'groove'      # les versions défilent
    if beat < 22: return 'groove'      # les ennemis
    if beat < 26: return 'build'       # Fauche-Astre, Bastion : montée
    if beat < 32: return 'drop'        # V67 · Fury
    if beat < 37: return 'break'       # côte à côte
    return 'outro'                     # follow · logo
DROP = 26 * BT

def main(evfile, outdir):
    drums, bass, pad, arp, lead, fx, ui = buf(), buf(), buf(), buf(), buf(), buf(), buf()
    kicks = []
    for beat in range(NB):
        tb = beat * BT; sec = section(beat); notes, root = CH[chord_at(beat)]
        # batterie
        if sec in ('intro', 'groove', 'drop') or (sec == 'outro') or (sec == 'build' and beat < 24):
            add(drums, kick(1.0 if sec != 'outro' else 0.85), tb); kicks.append(tb)
        if sec == 'break' and beat % 2 == 0:
            add(drums, kick(0.7), tb); kicks.append(tb)
        if beat % 2 == 1 and sec in ('intro', 'groove', 'drop', 'outro'):
            add(drums, clap(0.9), tb + 0.004, pan=0.05)
        if sec == 'break' and beat % 4 == 3: add(drums, clap(0.55), tb)
        sub = {'intro': 2, 'groove': 4, 'build': 4, 'drop': 4, 'break': 2, 'outro': 4}[sec]
        for s in range(sub):
            ts = tb + s * BT / sub + (0.009 if s % 2 else 0)
            vel = (0.9 if s % 2 == 0 else 0.55) * (0.85 + 0.15 * rng.random())
            add(drums, hat(vel * (0.55 if sec == 'break' else 1.0), open_=(sec == 'drop' and s == 2 and beat % 2 == 1)), ts, pan=0.25)
        # basse en croches
        m = nm(root)
        for e8 in range(2):
            ts = tb + e8 * BT / 2
            if sec == 'break':
                if e8 == 0 and beat % 2 == 0: add(bass, bass_note(m, BT * 1.9, bright=0.0) * 0.75, ts)
            elif sec == 'build':
                u = (beat - 22 + e8 / 2) / 4
                add(bass, bass_note(m + (12 if e8 else 0), BT / 2 * 0.9, bright=u) * (0.6 + 0.4 * u), ts)
            else:
                mm = m + (12 if e8 == 1 and beat % 2 == 1 and sec in ('groove', 'drop') else 0)
                add(bass, bass_note(mm, BT / 2 * 0.92, bright=1.0 if sec == 'drop' else 0.4), ts)
        # arpège en double-croches
        ms = [nm(n) + 12 for n in notes]
        pat = [0, 1, 2, 3, 2, 1, 2, 3] if sec != 'drop' else [0, 2, 1, 3, 0, 2, 3, 1]
        for s in range(4):
            k = beat * 4 + s; ts = tb + s * BT / 4
            if sec == 'build':
                u = (k - 88) / 15; c = 900 * (8000 / 900) ** min(1, u); g = 0.6 + 0.6 * min(1, u)
            else:
                c = {'intro': 2600, 'groove': 3000, 'drop': 3300, 'break': 2000, 'outro': 2700}[sec]
                g = {'intro': 0.95, 'groove': 1.0, 'drop': 0.8, 'break': 0.7, 'outro': 0.85}[sec]
            add(arp, pluck(ms[pat[k % 8]], g * (1.0 if s == 0 else 0.72), cutoff=c), ts, pan=(-0.3 if s % 2 else 0.3))
    # nappe par mesure (la levée reprend l'accord de la dernière mesure)
    add(pad, pad_chord([nm(n) for n in CH['E'][0]], 2 * BT + 0.3, cutoff=1500) * 0.9, 0.0)
    for bar, ch in enumerate(BARS):
        sec = section(2 + bar * 4)
        cut = {'intro': 1500, 'groove': 1700, 'build': 1400, 'drop': 3200, 'break': 1300, 'outro': 1600}[sec]
        pg = {'intro': 0.9, 'groove': 0.9, 'build': 1.0, 'drop': 1.25, 'break': 1.1, 'outro': 0.9}[sec]
        add(pad, pad_chord([nm(n) for n in CH[ch][0]], 4 * BT + 0.3, cutoff=cut) * pg, (2 + bar * 4) * BT)
    # montée (temps 22 à 26) : roulement + souffle, puis silence d'un huitième de temps
    t7 = 22 * BT
    for a, e, per in [(0, 2, 2), (2, 3, 4), (3, 3.75, 8)]:
        t = t7 + a * BT
        while t < t7 + e * BT - 1e-6:
            add(drums, clap(0.25 + 0.6 * (t - t7) / (4 * BT)), t); t += BT / per
    rd = 4 * BT - BT * 0.25
    x = rng.standard_normal(int(rd * SR)).astype(np.float32)
    rz = sweep_bp(x, 350, 7000, q=0.8) * np.linspace(0, 1, len(x)) ** 2.2
    ts_ = tt(rd); sw = np.sin(2 * np.pi * np.cumsum(180 * (6.0 ** (ts_ / rd))) / SR) * np.linspace(0, 1, len(ts_)) ** 3 * 0.25
    add(fx, (rz * 0.55 + sw).astype(np.float32), t7)
    g0, g1 = int((DROP - BT * 0.25) * SR), int(DROP * SR)
    for bus in (drums, bass, pad, arp):
        bus[g0:g1] *= np.linspace(0.15, 0.0, g1 - g0)[:, None]
    add(drums, crash(1.0), DROP); add(drums, boom(1.0), DROP)
    add(drums, crash(0.55), 0.0); add(drums, boom(0.6), 0.0)            # accroche (et retour de boucle)
    add(drums, crash(0.4), 6 * BT)                                       # premières versions
    add(drums, crash(0.5), 16 * BT); add(drums, boom(0.5), 16 * BT)      # arrivée des ennemis
    add(drums, crash(0.45), 37 * BT)                                     # appel final
    # mélodie : drop (mesures 6-7), reprise douce sur le côte à côte (mesures 8-9)
    MEL = [(6, [(0, 'A4', 2), (2, 'C5', 2), (4, 'E5', 3), (7, 'D5', 1), (8, 'E5', 2), (10, 'G5', 2), (12, 'A5', 4)], 0.9),
           (7, [(0, 'A5', 2), (2, 'G5', 2), (4, 'F5', 3), (7, 'E5', 1), (8, 'F5', 2), (10, 'E5', 2), (12, 'C5', 4)], 0.9),
           (8, [(0, 'E5', 6), (8, 'G5', 4), (12, 'E5', 4)], 0.55),
           (9, [(0, 'B4', 4), (4, 'E5', 4), (8, 'G#5', 8)], 0.5)]
    for bar, notes, g in MEL:
        for st, n_, ln in notes:
            add(lead, lead_note(nm(n_), ln * BT / 4 * 0.96, g), (2 + bar * 4) * BT + st * BT / 4)
    # bruitages calés sur l'image (relevés pendant la capture)
    import json
    for f, kind, g in json.load(open(evfile)):
        t = f / edl.FPS
        if kind == 'jump': add(fx, sfx('swish', 1.0, 0.55), t)
        elif kind == 'land': add(fx, sfx('plant', 1.0, 0.8), t)
        elif kind == 'step': add(fx, sfx('step', 1.0, 0.5 * g), t, pan=0.05)
        elif kind == 'swish': add(fx, sfx('swish', 0.8, 0.9), t)
        elif kind == 'slash': add(fx, sfx('slash', 1.0, 1.0), t)
        elif kind == 'dash': add(fx, sfx('dash', 1.0, 1.0), t); add(fx, sfx('zap', 1.0, 0.35), t)
        elif kind == 'fury': add(fx, sfx('shine', 1.0, 0.9), t); add(fx, sfx('impact', 1.0, 0.5), t)
        elif kind == 'tick': add(ui, blip(nm('E6') + (7 if int(f) % 2 else 0), 0.25 * g), t, pan=-0.2)
        elif kind in ('boom', 'impact', 'crack', 'swoosh'): add(fx, sfx(kind, 1.0, g), t)
    # coups de compteur sur chaque nouvelle version montrée (temps forts du montage)
    for s in edl.SHOTS:
        if s['name'][0] in 'BN': add(ui, blip(nm('A6'), 0.35), s['a'] / edl.FPS, pan=-0.25)
    # Fury : souffle inversé vers le drop + braises
    d = 0.42; x = rng.standard_normal(int(d * SR)).astype(np.float32)
    add(fx, sweep_bp(x, 300, 6000, q=0.9) * np.linspace(0, 1, len(x)) ** 3 * 0.6, DROP - d)
    for k in range(22):
        add(fx, filt(rng.standard_normal(int(0.012 * SR)), 'high', 5000) * np.exp(-tt(0.012) / 0.003) * (0.16 * rng.random()),
            DROP + 0.05 + rng.random() * 1.1, pan=rng.uniform(-0.6, 0.6))

    sc = np.ones(N, np.float32)
    for tk in kicks:
        i = int(tk * SR); n = min(int(0.3 * SR), N - i)
        if n > 0: sc[i:i + n] = np.minimum(sc[i:i + n], 1 - 0.75 * np.exp(-np.arange(n) / SR / 0.075))
    sc = sc[:, None]; bass *= sc; pad *= sc ** 1.2; arp *= sc ** 0.5
    arp = pingpong(arp, wet=0.32); lead = pingpong(lead, delay=0.375, fb=0.3, wet=0.22)
    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    def to(x, target): return x * 10 ** ((target - meter.integrated_loudness(x)) / 20)
    drums = to(drums, -14.0); bass = to(bass, -16.5); pad = to(pad, -19.5); arp = to(arp, -21.5); lead = to(lead, -16.5)
    music = drums + bass + pad + arp + lead
    wet = reverb(pad * 0.5 + arp * 0.35 + lead * 0.5 + drums * 0.06, 0.32)
    music += wet
    music = filt(music, 'high', 32, order=4)
    music = music + filt(music, 'high', 2800) * 0.12
    sfxbus = fx + ui * 0.6
    sfxbus = sfxbus + reverb(sfxbus, 0.12)
    env = np.abs(sfxbus).max(1); env = signal.sosfilt(sos('low', 12), env)
    music_d = music * (1 - np.clip(env * 1.2, 0, 0.3))[:, None]
    for name, x in [('music', music), ('sfx', sfxbus), ('music_ducked', music_d)]:
        wavfile.write(f'{outdir}/{name}.wav', SR, x.astype(np.float32))
    print('ok', N / SR, 's')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
