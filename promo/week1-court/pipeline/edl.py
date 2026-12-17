"""Montage « Sillage · Week 1 » (version courte, anglais) — découpage partagé par l'image et le son.
Grille : 120 BPM, 60 i/s → 1 temps = 30 images. Durée : 39 temps = 19,5 s.
Source : un seul enregistrement d'écran (788 × 1216, 60 i/s), sans restauration.
Les plans évitent la bulle du téléphone, repérée par track.py et vérifiée par render.py
(11,1-11,7 s, 21,4-22,4 s, 25,8-26,4 s, 29,9-31,1 s, 33,8-34,0 s, 35,8-38,7 s dont l'écran
voilé de bleu, 40,4-43,5 s et 47,75-48,0 s de la source).
"""
FPS = 60
BPM = 120
BEAT = 30
def b(x): return int(round(x * BEAT))

GOLD = (242, 196, 109)
CORAL = (224, 103, 90)
INK = (33, 21, 34)
WHITE = (255, 250, 242)

# Plans : segments (src_debut_s, vitesse, nb_images).
# zoom = pixels de sortie par pixel de jeu (7,13 = hauteur complète de la capture).
# La caméra reste fixe pendant chaque plan ; seul le dernier plan se rapproche lentement.
Z = 7.5
SHOTS = [
    # deux sauts de chat, ralenti sur chaque main posée ; fin avant la descente du bloc
    # (à 54,5 s la caméra du jeu laisse le personnage sortir par le bas de la capture)
    dict(name='hook', segs=[(51.95, 1.0, 55), (52.8667, 0.4, 50), (53.20, 1.0, 24), (53.60, 0.4, 50), (53.9333, 1.0, 31)], zoom=Z),
    dict(name='weekly', segs=[(17.60, 1.0, 75)], zoom=Z),
    dict(name='weekly2', segs=[(49.55, 1.0, 75)], zoom=Z),
    dict(name='slide', segs=[(0.10, 1.0, b(4))], zoom=Z),
    # arrivée contre le mur, puis bond par-dessus : l'attente au pied du mur est coupée
    dict(name='wall', segs=[(47.10, 1.0, 43), (48.45, 1.0, 62)], zoom=Z,
         avoid=[(47.70, 48.05, 140, 1170)]),   # bulle sombre tout en bas à gauche : hors du cadre
    dict(name='ledge', segs=[(15.10, 1.0, b(4))], zoom=Z),
    dict(name='combo', segs=[(8.30, 0.5, b(4.5))], zoom=Z),
    dict(name='stat', segs=[(22.95, 0.5, b(6))], zoom=Z),
    dict(name='cta', segs=[(2.30, 0.75, b(5))], zoom=(Z, 8.1)),
]
# Alertes de track.py vérifiées à l'œil : la cape ou les bottes, pas la bulle.
NOT_BUBBLE = [(4.75, 4.87), (17.30, 17.37), (45.55, 45.62)]
TOTAL = sum(sum(s[2] for s in sh['segs']) for sh in SHOTS)

TXT = dict(
    big=('WEEK ', '1'), sub=['of making my own', 'video game'], aside='(ok, I started a month ago)',
    weekly=['from now on,', 'a new devlog', '*every week.*'],
    labels=['SLIDE', 'WALL JUMP', 'LEDGE CLIMB', 'SWORD COMBO'],
    stat='frames of animation', stat_num='595', stat_aside='(the world is still grey boxes. for now.)',
    q1=[('what should she', 0)], q2=[('learn ', 0), ('next?', 1)], c1=[('comment ', 0), ('below', 1)],
)

def shot_starts():
    t = 0; out = []
    for sh in SHOTS:
        n = sum(s[2] for s in sh['segs'])
        out.append((t, t + n, sh)); t += n
    return out

def src_time(sh, k):
    for s0, v, n in sh['segs']:
        if k < n: return s0 + k * v / FPS
        k -= n
    s0, v, n = sh['segs'][-1]
    return s0 + n * v / FPS

def out_frame_of_src(name, src):
    for a, e, sh in shot_starts():
        if sh['name'] != name: continue
        k = 0
        for s0, v, n in sh['segs']:
            s1 = s0 + n * v / FPS
            if s0 - 1e-6 <= src <= s1 + 1e-6:
                return a + k + (src - s0) * FPS / v
            k += n
    return None

def texts():
    st = {sh['name']: (a, e) for a, e, sh in shot_starts()}
    T = []
    T.append(dict(a=0, e=st['weekly'][0], kind='title'))
    T.append(dict(a=b(1.5), e=st['weekly'][0], kind='aside', text=TXT['aside']))
    T.append(dict(a=st['weekly'][0], e=st['weekly2'][1], kind='cap', lines=TXT['weekly'], stagger=10))
    spans = [st['slide'], st['wall'], st['ledge'], st['combo']]
    for i, ((a, e), lab) in enumerate(zip(spans, TXT['labels'])):
        T.append(dict(a=a, e=e, kind='label', num=f'{i + 1:02d}', text=lab))
    s = st['stat']
    T.append(dict(a=s[0], e=s[1], kind='stat', num=TXT['stat_num'], text=TXT['stat'], aside=TXT['stat_aside'], aside_at=s[0] + b(2)))
    c = st['cta']
    T.append(dict(a=c[0], e=c[1], kind='cta'))
    return T

def sfx_events():
    E = []
    def at(name, src, kind, g=1.0):
        f = out_frame_of_src(name, src)
        if f is not None: E.append((f, kind, g))
    at('hook', 52.867, 'plant', 1.0); at('hook', 53.20, 'step', 0.8)
    at('hook', 53.60, 'plant', 0.8); at('hook', 53.93, 'step', 0.7)
    at('weekly', 18.12, 'step', 0.6); at('weekly2', 49.62, 'step', 0.6); at('weekly2', 50.18, 'step', 0.5)
    at('slide', 0.47, 'slide', 1.0)
    at('wall', 47.79, 'plant', 0.8); at('wall', 48.47, 'swish', 0.7); at('wall', 49.02, 'step', 0.7)
    at('ledge', 15.33, 'plant', 0.8); at('ledge', 15.60, 'swish', 0.4); at('ledge', 16.37, 'plant', 0.6)
    for s in (8.633, 8.90): at('combo', s, 'slash', 1.0)
    at('stat', 23.30, 'step', 0.6)
    return sorted(E)

if __name__ == '__main__':
    for a, e, sh in shot_starts():
        print(f"{sh['name']:8s} {a/BEAT:5.1f}–{e/BEAT:5.1f} temps ({a/FPS:5.2f}–{e/FPS:5.2f} s)  src {src_time(sh,0):.2f}→{src_time(sh,e-a-1):.2f}")
    print('total', TOTAL / FPS, 's')
    for t in texts():
        print(f"{t['a']/FPS:5.2f}–{t['e']/FPS:5.2f} s ({(t['e']-t['a'])/FPS:.2f} s)", t['kind'], t.get('text') or t.get('lines') or '')
    for f, k, g in sfx_events(): print(f'{f/FPS:6.2f} {k} {g}')
