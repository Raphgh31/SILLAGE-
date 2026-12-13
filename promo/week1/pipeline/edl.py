"""Montage « Sillage · Week 1 » — découpage partagé par l'image et le son.
Grille : 120 BPM, 60 i/s → 1 temps = 30 images, 1 mesure = 120 images.
"""
FPS = 60
BPM = 120
BEAT = 30            # images par temps
def b(x): return int(round(x * BEAT))

# Couleurs prises dans le sprite
GOLD = (242, 196, 109)
CORAL = (224, 103, 90)
INK = (33, 21, 34)       # prune presque noire du contour
WHITE = (255, 250, 242)

# Plans : liste de segments (src_debut_s, vitesse, nb_images) + caméra
# zoom 1.0 = hauteur complète de la capture (708 px) ; ty = position verticale visée du perso (0..1)
SHOTS = [
    # --- ACCROCHE : Fury, course verticale (plan serré)
    dict(name='hook', segs=[(34.95, 1.0, 20), (35.2833, 0.5, 90), (36.0333, 1.0, 40)],
         zoom=1.75, ty=0.66, lead=0.0),
    dict(name='hook2', segs=[(36.70, 1.0, b(3))], zoom=1.45, ty=0.64, lead=0.08),
    # --- CONTEXTE
    dict(name='jumps', segs=[(8.30, 1.0, b(4))], zoom=1.25, ty=0.62, lead=0.08),
    dict(name='runstart', segs=[(1.40, 1.0, b(2))], zoom=1.45, ty=0.66, lead=0.10),
    # --- MÉCANIQUES (le plan précédent enchaîne sans coupe sur la voltige)
    dict(name='vault', segs=[(2.40, 1.0, b(3))], zoom=1.45, ty=0.66, lead=0.10, cont=True),
    dict(name='slide', segs=[(5.02, 1.0, b(2))], zoom=1.45, ty=0.66, lead=0.10),
    dict(name='walljump', segs=[(7.18, 1.0, 50), (7.9133, 0.5, 40)], zoom=1.35, ty=0.62, lead=0.0),
    dict(name='wallgrab', segs=[(14.55, 1.0, b(2))], zoom=1.40, ty=0.62, lead=0.0),
    dict(name='combo1', segs=[(54.30, 0.5, b(3))], zoom=1.65, ty=0.64, lead=0.06),
    dict(name='combo2', segs=[(25.22, 1.0, b(1))], zoom=1.55, ty=0.64, lead=0.04),
    # --- MONTÉE : attente, poussée lente
    dict(name='build', segs=[(31.45, 0.85, 120)], zoom=(1.35, 2.3), ty=0.62, lead=0.0),
    # --- DROP : Fury
    dict(name='fury', segs=[(33.20, 0.5, b(2))], zoom=(2.3, 1.6), ty=0.62, lead=0.0),
    dict(name='furyrun', segs=[(34.25, 1.0, b(4))], zoom=1.55, ty=0.68, lead=0.14, sy=8),
    dict(name='furyair', segs=[(38.55, 1.0, b(3))], zoom=1.25, ty=0.60, lead=0.10),
    dict(name='furycling', segs=[(40.45, 1.0, 50), (41.2833, 0.5, 40)], zoom=1.45, ty=0.60, lead=-0.04),
    # --- RESPIRATION
    dict(name='grey', segs=[(16.95, 1.0, b(4))], zoom=1.15, ty=0.70, lead=0.12, sy=30),
]
VOTE_START = sum(sum(s[2] for s in sh['segs']) for sh in SHOTS)
VOTE_LEN = b(12)
TOTAL = VOTE_START + VOTE_LEN

def shot_starts():
    t = 0; out = []
    for sh in SHOTS:
        n = sum(s[2] for s in sh['segs'])
        out.append((t, t + n, sh)); t += n
    return out

def src_time(sh, k):
    """Temps source (s) pour l'image k du plan."""
    for s0, v, n in sh['segs']:
        if k < n: return s0 + k * v / FPS
        k -= n
    s0, v, n = sh['segs'][-1]
    return s0 + n * v / FPS

def out_frame_of_src(name, src):
    """Image de sortie où le plan `name` montre l'instant source `src` (pour caler les bruitages)."""
    for a, e, sh in shot_starts():
        if sh['name'] != name: continue
        k = 0
        for s0, v, n in sh['segs']:
            s1 = s0 + n * v / FPS
            if s0 - 1e-6 <= src <= s1 + 1e-6:
                return a + k + (src - s0) * FPS / v
            k += n
    return None

# Textes : (début, fin) en images ; kind ; contenu
def texts():
    st = {sh['name']: (a, e) for a, e, sh in shot_starts()}
    T = []
    T.append(dict(a=0, e=b(8), kind='title', big='WEEK 1', sub='of making my own video game'))
    T.append(dict(a=b(4), e=b(8), kind='aside', text='(ok, I started a month ago)'))
    j = st['jumps'][0]
    T.append(dict(a=j, e=j + b(4), kind='cap', lines=['from now on,', 'a new devlog', 'every week.'], stagger=10))
    r = st['runstart'][0]
    T.append(dict(a=r, e=r + b(2) + 6, kind='cap', lines=['what she can', 'do so far:'], stagger=8))
    labels = [('vault', '01', 'CAT VAULT'), ('slide', '02', 'SLIDE'), ('walljump', '03', 'WALL JUMP'),
              ('wallgrab', '04', 'WALL GRAB'), ('combo1', '05', 'SWORD COMBO')]
    for name, n, lab in labels:
        a, e = st[name]
        if name == 'combo1': e = st['combo2'][1]
        T.append(dict(a=a, e=e, kind='label', num=n, text=lab))
    # changement d'étiquette pendant le saut mural : prise du rebord
    a = out_frame_of_src('walljump', 7.86)
    T[-3]['e'] = int(a)
    T.insert(-2, dict(a=int(a), e=st['walljump'][1], kind='label', num='04', text='LEDGE CLIMB'))
    T[-2]['num'] = '05'; T[-1]['num'] = '06'
    bl = st['build'][0]
    T.append(dict(a=bl + 8, e=st['build'][1], kind='cap', lines=['but my favorite', 'part is...'], stagger=24))
    f = st['fury'][0]
    T.append(dict(a=f, e=st['furyrun'][1], kind='fury', big='FURY'))
    fr = st['furyrun'][0]
    lift = int(out_frame_of_src('furyrun', 35.36))
    T.append(dict(a=f + 16, e=lift, kind='furysub', lines=['10 seconds where', 'she runs up walls']))
    fa = st['furyair'][0]
    T.append(dict(a=fa, e=st['furycling'][1], kind='cap', lines=['then 30 seconds', 'to recharge.'], stagger=10))
    g = st['grey'][0]
    T.append(dict(a=g, e=g + b(4), kind='stat', num='331', text='frames of animation',
                  aside='(the world is still grey boxes. for now.)', aside_at=g + b(1.5)))
    return T

# Bruitages synchronisés : (image de sortie, type, gain)
def sfx_events():
    E = []
    def at(name, src, kind, g=1.0):
        f = out_frame_of_src(name, src)
        if f is not None: E.append((f, kind, g))
    at('hook', 35.30, 'plant', 1.0)          # la paume touche le mur
    at('hook', 36.10, 'plant', 0.55)         # prise du rebord
    at('vault', 2.68, 'plant', 0.6); at('vault', 3.43, 'plant', 0.55)
    at('slide', 5.18, 'slide', 1.0)
    at('walljump', 7.50, 'plant', 0.7); at('walljump', 7.60, 'swish', 0.6); at('walljump', 7.95, 'plant', 0.6)
    at('wallgrab', 14.80, 'plant', 0.7); at('wallgrab', 15.15, 'swish', 0.6)
    for s in (54.42, 54.55, 54.68, 54.80): at('combo1', s, 'slash', 1.0)
    for s in (25.28, 25.55): at('combo2', s, 'slash', 0.9)
    at('furyrun', 35.30, 'plant', 1.0); at('furyrun', 36.10, 'plant', 0.5)
    at('furycling', 40.62, 'plant', 0.8)
    at('grey', 18.50, 'swish', 0.4)
    return sorted(E)

if __name__ == '__main__':
    for a, e, sh in shot_starts():
        print(f"{sh['name']:10s} {a/BEAT:5.1f}–{e/BEAT:5.1f} temps  src {src_time(sh,0):.2f}→{src_time(sh,e-a-1):.2f}")
    print('vote', VOTE_START / BEAT, 'total', TOTAL / FPS, 's')
    for t in texts(): print(t['a'], t['e'], t['kind'], t.get('text') or t.get('big') or t.get('lines'))
    print(sfx_events())
