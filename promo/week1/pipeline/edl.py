"""Montage « Sillage · Week 1 » (v2) — découpage partagé par l'image et le son.
Grille : 120 BPM, 60 i/s → 1 temps = 30 images. Durée : 58 temps = 29,0 s.
Langue : variable d'environnement SILLAGE_LANG = en | fr.
"""
import os
FPS = 60
BPM = 120
BEAT = 30
LANG = os.environ.get('SILLAGE_LANG', 'en')
def b(x): return int(round(x * BEAT))

GOLD = (242, 196, 109)
CORAL = (224, 103, 90)
INK = (33, 21, 34)
WHITE = (255, 250, 242)

# Plans : segments (src_debut_s, vitesse, nb_images) ; zoom 1.0 = hauteur complète de la capture
SHOTS = [
    dict(name='hook', segs=[(34.95, 1.0, 20), (35.2833, 0.5, 90), (36.0333, 1.0, 40)], zoom=1.75, ty=0.66, lead=0.0),
    dict(name='hook2', segs=[(36.70, 1.0, b(3))], zoom=1.45, ty=0.64, lead=0.08),
    dict(name='jumps', segs=[(8.30, 1.0, b(4))], zoom=1.25, ty=0.62, lead=0.08),
    dict(name='runstart', segs=[(1.40, 1.0, b(2))], zoom=1.45, ty=0.66, lead=0.10),
    dict(name='vault', segs=[(2.40, 1.0, b(3))], zoom=1.45, ty=0.66, lead=0.10),
    dict(name='slide', segs=[(5.02, 1.0, b(2))], zoom=1.45, ty=0.66, lead=0.10),
    dict(name='walljump', segs=[(7.00, 1.0, 52), (7.8667, 0.5, 68)], zoom=1.35, ty=0.62, lead=0.0),
    dict(name='wallgrab', segs=[(14.55, 1.0, b(2))], zoom=1.40, ty=0.62, lead=0.0),
    dict(name='combo1', segs=[(54.30, 0.5, b(3))], zoom=1.65, ty=0.64, lead=0.06),
    dict(name='build', segs=[(31.45, 0.85, 120)], zoom=(1.35, 2.3), ty=0.62, lead=0.0),
    dict(name='fury', segs=[(33.20, 0.5, b(3))], zoom=(2.3, 1.55), ty=0.62, lead=0.0),
    dict(name='furyrun', segs=[(34.10, 1.0, b(5))], zoom=1.55, ty=0.68, lead=0.14, sy=8),
    dict(name='grey', segs=[(16.95, 1.0, b(6))], zoom=1.15, ty=0.70, lead=0.12, sy=30),
]
VOTE_START = sum(sum(s[2] for s in sh['segs']) for sh in SHOTS)
VOTE_LEN = b(12)
TOTAL = VOTE_START + VOTE_LEN

TXT = {
    'en': dict(
        big=('WEEK ', '1'), sub=['of making my own', 'video game'], aside='(ok, I started a month ago)',
        weekly=['from now on,', 'a new devlog', '*every week.*'],
        labels=['CAT VAULT', 'SLIDE', 'WALL JUMP', 'LEDGE CLIMB', 'WALL GRAB', 'SWORD COMBO'],
        build=['but my favorite', 'part is...'],
        furysub=['10 seconds where', 'she runs up walls'],
        stat='frames of animation', stat_aside='(the world is still grey boxes. for now.)',
        h1=[('help me pick', 0)], h2=[('her ', 0), ('colors', 1)],
        c1=[('comment ', 0), ('1 to 6', 1)], c2=[('results in ', 0), ('week 2', 1)]),
    'fr': dict(
        big=('SEMAINE ', '1'), sub=['de la création de', 'mon jeu vidéo'], aside="(bon, j'ai commencé il y a un mois)",
        weekly=['désormais,', 'un devlog', '*chaque semaine.*'],
        labels=['SAUT DE CHAT', 'GLISSADE', 'REBOND MURAL', 'RÉTABLISSEMENT', 'PRISE MURALE', "COMBO À L'ÉPÉE"],
        build=['mais ma partie', "préférée, c'est..."],
        furysub=['10 secondes où elle', 'court sur les murs'],
        stat="images d'animation", stat_aside='(oui, le décor est encore tout gris)',
        h1=[('aide-moi à choisir', 0)], h2=[('ses ', 0), ('couleurs', 1)],
        c1=[('commente ', 0), ('de 1 à 6', 1)], c2=[('résultat en ', 0), ('semaine 2', 1)]),
}[LANG]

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
    T.append(dict(a=0, e=b(8), kind='title'))
    T.append(dict(a=b(3), e=b(8), kind='aside', text=TXT['aside']))
    j = st['jumps'][0]
    T.append(dict(a=j, e=st['runstart'][1], kind='cap', lines=TXT['weekly'], stagger=10))
    names = ['vault', 'slide', 'walljump', 'ledge', 'wallgrab', 'combo1']
    ledge = int(out_frame_of_src('walljump', 7.86))
    spans = [st['vault'], st['slide'], (st['walljump'][0], ledge), (ledge, st['walljump'][1]), st['wallgrab'], st['combo1']]
    for i, ((a, e), lab) in enumerate(zip(spans, TXT['labels'])):
        T.append(dict(a=a, e=e, kind='label', num=f'{i + 1:02d}', text=lab))
    bl = st['build'][0]
    T.append(dict(a=bl + 8, e=st['build'][1], kind='cap', lines=TXT['build'], stagger=24))
    f = st['fury'][0]
    T.append(dict(a=f, e=st['furyrun'][1], kind='fury'))
    lift = int(out_frame_of_src('furyrun', 35.36))
    T.append(dict(a=f + 16, e=lift, kind='furysub', lines=TXT['furysub']))
    g = st['grey'][0]
    T.append(dict(a=g, e=st['grey'][1], kind='stat', num='331', text=TXT['stat'], aside=TXT['stat_aside'], aside_at=g + b(1)))
    return T

def sfx_events():
    E = []
    def at(name, src, kind, g=1.0):
        f = out_frame_of_src(name, src)
        if f is not None: E.append((f, kind, g))
    at('hook', 35.30, 'plant', 1.0); at('hook', 36.10, 'plant', 0.55)
    at('vault', 2.68, 'plant', 0.6); at('vault', 3.43, 'plant', 0.55)
    at('slide', 5.18, 'slide', 1.0)
    at('walljump', 7.50, 'plant', 0.7); at('walljump', 7.60, 'swish', 0.6); at('walljump', 7.95, 'plant', 0.6)
    at('wallgrab', 14.80, 'plant', 0.7); at('wallgrab', 15.15, 'swish', 0.6)
    for s in (54.42, 54.55, 54.68, 54.80): at('combo1', s, 'slash', 1.0)
    at('furyrun', 35.30, 'plant', 1.0); at('furyrun', 36.10, 'plant', 0.5)
    at('grey', 18.50, 'swish', 0.4); at('grey', 19.45, 'plant', 0.45)
    return sorted(E)

if __name__ == '__main__':
    for a, e, sh in shot_starts():
        print(f"{sh['name']:10s} {a/BEAT:5.1f}–{e/BEAT:5.1f} temps  src {src_time(sh,0):.2f}→{src_time(sh,e-a-1):.2f}")
    print('vote', VOTE_START / BEAT, 'total', TOTAL / FPS, 's')
    for t in texts():
        print(f"{t['a']/FPS:5.2f}–{t['e']/FPS:5.2f} s ({(t['e']-t['a'])/FPS:.2f} s)", t['kind'], t.get('text') or t.get('lines') or '')
