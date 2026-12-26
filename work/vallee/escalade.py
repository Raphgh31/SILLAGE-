"""L'escalade de l'héroïne, au pixel : un cycle de vingt images et une attente, pour chaque pente de mur.

Le mouvement vient des vrais grimpeurs, réglé dans `corps` et `pas_de` :
  1. elle pend un instant sur ses bras, bassin bas ;
  2. un pied monte chercher sa prise, le bassin s'écarte pour laisser passer le genou ;
  3. la jambe pousse : c'est elle qui soulève le corps, le bassin revient au mur ;
  4. au sommet de la poussée, la main opposée part et se pose ;
  5. le corps se tasse, la cape et les cheveux finissent leur course.
Puis la même chose de l'autre côté.

Tout est calculé dans le repère du mur : une main ou un pied posé garde exactement la même place, au pixel,
tant qu'il tient. Rien ne glisse. La tête et la chevelure reprennent le dessin que Raph préfère.

    python vallee/escalade.py            # écrit escalade.png et escalade.json
    python vallee/escalade.py planche.png   # et une planche agrandie pour relire
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image

ICI = Path(__file__).resolve().parent
COULEURS = {'A': '#f9f3e5', 'B': '#222839', 'C': '#39455a', 'D': '#16788b', 'E': '#104059', 'F': '#f6d2b5',
            'G': '#171d2d', 'H': '#94a3b8', 'I': '#c88775', 'J': '#e9a763'}
# Demi-foulée le long du mur, en pixels entiers : (avancée, montée). C'est elle qui fixe la pente.
PENTES = [(5, 6), (3, 6), (2, 7), (0, 7)]
DEMI = 10                                   # images par demi-cycle
ATTENTE = 8                                 # images d'attente
L, HT = 64, 84                              # une case ; le point d'ancrage (une prise) est en AX, AY
AX, AY = 34, 58

TETES = {                                   # les deux têtes de la pose de suspension ; la nuque est en (4, 8)
    'droit': """
...AAAAA.
..AAAAAAA
..AAAAAAA
.AAAAAAIA
.AAAAAIIA
.AAAAHIFF
.AAAAAFFF
.HAAHFFF.
""",
    'leve': """
..AAAA...
.AAAAAAA.
.AAAAAAAA
.AAAAAAIA
.AAAAAIIF
.AAAAAIFF
.AAAAHFFF
.HAAHFFF.
""",
}


def lisse(t, a, b):
    t = min(1, max(0, (t-a)/(b-a)))
    return t*t*(3-2*t)


def bosse(t, a, b):
    t = (t-a)/(b-a)
    return math.sin(math.pi*t)**1.0 if 0 < t < 1 else 0


def mel(a, b, k):
    return a+(b-a)*k


class Mur:
    """Repère de la paroi : u monte le long, n s'en écarte."""
    def __init__(self, i):
        self.i, self.pas = i, PENTES[i]
        dx, dy = self.pas
        self.S = math.hypot(dx, dy)
        self.U = (dx/self.S, -dy/self.S)
        self.N = (self.U[1], -self.U[0])
        self.angle = math.degrees(math.atan2(dy, dx))
        self.arete = (3*dx, -3*dy)                            # le bord du haut, vu de la dernière prise
        self.raide = min(1, max(0, (self.angle-50)/40))      # 0 : on y marche presque ; 1 : vertical

    def p(self, u, n):
        return (u*self.U[0]+n*self.N[0], u*self.U[1]+n*self.N[1])


# ---- Le mouvement ----
def corps(m, q):
    """Bassin et épaules pour l'instant q (en demi-cycles, continu). u du corps : 0 au début, S par demi-cycle."""
    k, t = math.floor(q), q-math.floor(q)
    r = m.raide
    pousse = lisse(t, .26, .80)
    tasse = mel(.35, .9, r)*(bosse(t, .84, 1.24)+bosse(t+1, .84, 1.24))
    u = m.S*(k+pousse)-tasse
    ecarte = bosse(t, .04, .60)                               # le genou passe
    colle = bosse(t, .45, 1.0)                                # la poussée ramène le bassin
    hn = mel(8.2, 7.4, r)+1.1*ecarte-mel(.4, 1.1, r)*colle
    # L'épaule du côté qui cherche la prise monte : le buste s'ouvre.
    sn = mel(9.4, 8.2, r)+mel(.2, .9, r)*bosse(t, .0, .42)-.5*colle
    return u, hn, sn, k, t


HANCHE, BUSTE = 0, 9.0


def pas_de(m, q, cote, membre):
    """Une main ou un pied : (u, n, tenu). cote 0 : proche, 1 : au fond. La main proche va avec le pied du fond."""
    S = m.S
    r = m.raide
    if membre == 'main':
        a, b, haut = mel(.50, .46, r), mel(.88, .92, r), mel(2.6, 3.0, r)
        base = BUSTE+mel(1.4, 3.1, r)
        actif = cote
    else:
        a, b, haut = .08, .50, 2.6
        base = HANCHE-mel(12.2, 13.0, r)
        actif = 1-cote
    k = math.floor(q)
    # Ce membre bouge pendant les demi-cycles k où k % 2 == actif.
    if k % 2 == actif:
        t = q-k
        u0 = base+S*k
        if t <= a:
            return u0, 0, True
        if t >= b:
            return u0+2*S, 0, True
        z = lisse(t, a, b)
        z = z**.9
        return u0+2*S*z, haut*math.sin(math.pi*z**.8), False
    return base+S*(k+1), 0, True


def plier(a, b, l1, l2, m, vers, mini):
    """Coude ou genou, plié du côté `vers`. Sous l'arête, il ne traverse jamais la paroi."""
    d = math.dist(a, b)
    if d >= l1+l2-.01:
        k = l1/(l1+l2)
        j = (mel(a[0], b[0], k), mel(a[1], b[1], k))
    else:
        x = (l1*l1-l2*l2+d*d)/(2*d)
        h = math.sqrt(max(0, l1*l1-x*x))
        ux, uy = (b[0]-a[0])/d, (b[1]-a[1])/d
        j = max(((a[0]+ux*x-uy*h*s, a[1]+uy*x+ux*h*s) for s in (1, -1)), key=lambda p: p[0]*vers[0]+p[1]*vers[1])
    n = j[0]*m.N[0]+j[1]*m.N[1]
    if n < mini and j[1] > m.arete[1]:
        j = (j[0]+(mini-n)*m.N[0], j[1]+(mini-n)*m.N[1])
    return j


def articuler(m, o):
    """Épaules, hanches, coudes et genoux, à partir du bassin, des épaules et des quatre appuis."""
    (hx, hy), (sx, sy) = o['H'], o['S']
    d = math.dist(o['H'], o['S'])
    a = ((sx-hx)/d, (sy-hy)/d)                       # l'axe du dos
    o['axe'], o['dehors'] = a, (a[1], -a[0])
    for nom in ('pres', 'fond'):
        j, e = o[nom], o[nom]['ouvre']
        j['epaule'] = (sx+a[0]*(e-.6)-o['dehors'][0]*.35*e, sy+a[1]*(e-.6)-o['dehors'][1]*.35*e)
        j['hanche'] = (hx-a[0]*.4*e, hy-a[1]*.4*e)
        j['coude'] = plier(j['epaule'], j['main'], 6.1, 6.5, m, (.4, 1), 1.6)
        j['genou'] = plier(j['hanche'], j['cheville'], 7, 7, m, (1, -1), 2.4)
        j['tend'], j['jambe'] = math.dist(j['epaule'], j['main']), math.dist(j['hanche'], j['cheville'])
    o['nuque'] = (sx+o['penche'], sy-1.4)
    return o


def pose(m, q, souffle=0.):
    """La pose de grimpe à l'instant q, en pixels du monde."""
    u, hn, sn, k, t = corps(m, q)
    u -= souffle
    hn += .35*souffle
    o = dict(H=m.p(u, hn), S=m.p(u+math.sqrt(BUSTE**2-(sn-hn)**2), sn), penche=mel(1.6, -.6, m.raide))
    actif = k % 2
    for c, nom in ((0, 'pres'), (1, 'fond')):
        va = 1 if c == actif else -1
        mu, mn, _ = pas_de(m, q, c, 'main')
        pu, pn, _ = pas_de(m, q, c, 'pied')
        o[nom] = dict(ouvre=1.3*va*(lisse(t, .3, .85)*2-1)*mel(.6, 1, m.raide), main=m.p(mu, mn+.9),
                      cheville=m.p(pu+.6, pn+2.2), bout=m.p(pu, pn+.6))
    # La tête suit la main qui part.
    o['regard'] = 'leve' if .30 < t < .95 and m.raide > .15 else 'droit'
    return articuler(m, o)


# ---- Entrée et sortie : quelques poses choisies, reliées en douceur ----
def debout(x, y):
    """Droite sur un sol, le regard vers la paroi. (x, y) : sous le bassin."""
    return dict(H=(x, y-14.8), S=(x, y-23.4), penche=-.2,
                pres=dict(ouvre=0, main=(x+2.2, y-12.6), cheville=(x+1, y-2.2), bout=(x+2.6, y-.9)),
                fond=dict(ouvre=0, main=(x+3.4, y-13), cheville=(x-2, y-2.2), bout=(x-.4, y-.9)))


def relier(m, clefs, t):
    """clefs : (instant, pose). Le corps suit une courbe continue ; mains et pieds vont d'un appui à l'autre."""
    i = max(j for j in range(len(clefs)-1) if t >= clefs[j][0])
    (ta, a), (tb, b) = clefs[i], clefs[i+1]
    k = (t-ta)/(tb-ta)
    e = k*k*(3-2*k)

    def courbe(nom):
        def tan(j):
            if j in (0, len(clefs)-1):
                return (0, 0)
            (u, p), (v, q) = clefs[j-1], clefs[j+1]
            return tuple((q[nom][n]-p[nom][n])/(v-u) for n in (0, 1))
        A, B, d = tan(i), tan(i+1), tb-ta
        return tuple((2*k**3-3*k*k+1)*a[nom][n]+(k**3-2*k*k+k)*d*A[n]+(3*k*k-2*k**3)*b[nom][n]+(k**3-k*k)*d*B[n] for n in (0, 1))
    o = dict(H=courbe('H'), S=courbe('S'), penche=mel(a['penche'], b['penche'], e), regard='leve' if t < .4 else 'droit')
    for nom in ('pres', 'fond'):
        o[nom] = {'ouvre': mel(a[nom]['ouvre'], b[nom]['ouvre'], e)}
        for bout in ('main', 'cheville', 'bout'):
            p, q = a[nom][bout], b[nom][bout]
            leve = min(2.6, .35*math.dist(p, q))*math.sin(math.pi*e)      # le geste passe un peu au large
            o[nom][bout] = (mel(p[0], q[0], e)-.7*leve, mel(p[1], q[1], e)-.7*leve)
    return articuler(m, o)


def clefs_entree(m):
    x, y = -2*m.pas[0], 2*m.pas[1]                                       # le pied de la paroi
    a, b, z = debout(x-8.5, y), debout(x-8.2, y), pose(m, 0)
    b['H'], b['S'] = (x-8.6, y-12.8), (x-8.4, y-21.8)                    # elle se tasse avant de tendre les bras
    b['fond']['main'] = (mel(b['S'][0], z['fond']['main'][0], .7), y-26)
    return [(0, a), (.45, b), (1, z)]


def clefs_sortie(m):
    ex, ey = m.arete
    a = pose(m, 0)
    P = lambda u, n: tuple(q+w for q, w in zip(m.arete, m.p(u, n)))
    pied = lambda u: dict(cheville=P(u+.6, 2.2), bout=P(u, .6))
    sol = lambda x: dict(cheville=(ex+x-1, ey-2.2), bout=(ex+x+.6, ey-.9))
    main = lambda x: (ex+x, ey-.8)
    r = m.raide
    tire = dict(H=P(-12.5, mel(7.6, 6.6, r)), S=P(-3.6, mel(8.6, 7.4, r)), penche=a['penche'],
                pres=dict(ouvre=.8, main=main(1), **pied(-19)), fond=dict(ouvre=-.4, main=main(1.6), **pied(-24)))
    appuie = dict(H=P(-3.5, mel(7.2, 6.4, r)), S=(P(0, 4.6)[0], ey-mel(12, 9.6, r)), penche=.6,
                  pres=dict(ouvre=-.5, main=main(1), **pied(-15)), fond=dict(ouvre=.4, main=main(3), **pied(-11)))
    genou = dict(H=(ex-.6, ey-8.6), S=(ex+5, ey-15.6), penche=1.4,
                 pres=dict(ouvre=0, main=main(9), **pied(-10)), fond=dict(ouvre=0, main=main(10.5), **sol(5)))
    monte = dict(H=(ex+5.4, ey-11.2), S=(ex+8.6, ey-19.6), penche=.6,
                 pres=dict(ouvre=0, main=(ex+11.5, ey-9.5), **sol(9.5)), fond=dict(ouvre=0, main=(ex+12, ey-9.5), **sol(5)))
    fin = debout(ex+7.5, ey)
    fin['fond'].update(sol(5.4))
    fin['pres'].update(sol(9.5))
    return [(0, a), (.24, tire), (.50, appuie), (.70, genou), (.86, monte), (1, fin)]


# ---- Cape et cheveux : deux chaînes qui pendent, balancées par le mouvement ----
def etoffes(poses, boucle=None, vent=None):
    """Une position de chaque chaîne par pose. `boucle` : le chemin fait en un cycle ; on tourne alors
    plusieurs fois avant de garder, et la fin se raccorde d'elle-même au début."""
    n, tours = len(poses), 6 if boucle else 1
    suite = [(i, t) for t in range(tours) for i in range(n)]
    if not boucle:
        suite = [(0, 0)]*30+suite
    sortie = [dict() for _ in range(n)]
    for nom, long, frein in (('cape', 3.9, .90), ('meche', 2.7, .87)):
        pts = vieux = None
        for i, t in suite:
            o, (bx, by) = poses[i], (boucle or (0, 0))
            dec = (bx*t, by*t)
            w, a = o['dehors'], o['axe']
            H, S = ((o[c][0]+dec[0], o[c][1]+dec[1]) for c in 'HS')
            if nom == 'cape':
                tete = (S[0]+w[0]*1.2, S[1]+w[1]*1.2)
            else:
                tete = (o['nuque'][0]+dec[0]-2.6, o['nuque'][1]+dec[1]-1)
            if pts is None:
                pts = [[tete[0]-.3*j, tete[1]+long*j] for j in range(5)]
                vieux = [p[:] for p in pts]
            for _ in range(3):
                for j in range(1, 5):
                    x, y = pts[j]
                    v = (x-vieux[j][0])*frein, (y-vieux[j][1])*frein
                    vieux[j] = [x, y]
                    pts[j] = [x+v[0]-.012+(vent[i]*j*.012 if vent else 0), y+v[1]+.13]
                pts[0] = list(tete)
                for _ in range(8):
                    for j in range(1, 5):
                        dx, dy = pts[j][0]-pts[j-1][0], pts[j][1]-pts[j-1][1]
                        d = math.hypot(dx, dy) or 1
                        e = (d-long)/d*(1 if j == 1 else .5)
                        pts[j][0] -= dx*e
                        pts[j][1] -= dy*e
                        if j > 1:
                            pts[j-1][0] += dx*e
                            pts[j-1][1] += dy*e
                    # L'étoffe repose sur le dos, puis tombe droit derrière les hanches.
                    for j in range(1, 5):
                        x, y = pts[j]
                        k = (x-H[0])*a[0]+(y-H[1])*a[1]
                        ecart = (x-H[0])*w[0]+(y-H[1])*w[1]
                        dos = (2.0 if nom == 'cape' else 2.9)+min(0, k)*.25
                        if ecart < dos:
                            pts[j] = [x+(dos-ecart)*w[0], y+(dos-ecart)*w[1]]
            sortie[i][nom] = [(x-dec[0], y-dec[1]) for x, y in pts]
    return sortie


# ---- Le dessin ----
class Case:
    def __init__(self, ox, oy):
        self.a, self.ox, self.oy = {}, ox, oy

    def pt(self, x, y, c):
        self.a[(x, y)] = c

    def gelule(self, a, b, ra, rb, ton):
        """Un membre : tous les pixels dont le centre est assez près de l'os. ton(k) donne la couleur le long de l'os."""
        a, b = (a[0]+self.ox, a[1]+self.oy), (b[0]+self.ox, b[1]+self.oy)
        dx, dy = b[0]-a[0], b[1]-a[1]
        q = dx*dx+dy*dy or 1e-9
        r = max(ra, rb)+1
        for y in range(math.floor(min(a[1], b[1])-r), math.ceil(max(a[1], b[1])+r)):
            for x in range(math.floor(min(a[0], b[0])-r), math.ceil(max(a[0], b[0])+r)):
                k = min(1, max(0, ((x+.5-a[0])*dx+(y+.5-a[1])*dy)/q))
                if math.hypot(x+.5-a[0]-k*dx, y+.5-a[1]-k*dy) <= mel(ra, rb, k):
                    c = ton(k, x, y) if callable(ton) else ton
                    if c:
                        self.pt(x, y, c)

    def carre(self, x, y, w, h, c):
        X, Y = round(x+self.ox-w/2), round(y+self.oy-h/2)
        for j in range(h):
            for i in range(w):
                self.pt(X+i, Y+j, c)

    def tampon(self, nom, x, y):
        X, Y = round(x+self.ox)-4, round(y+self.oy)-7
        for j, l in enumerate(TETES[nom].split()):
            for i, c in enumerate(l):
                if c != '.':
                    self.pt(X+i, Y+j, c)


def nettoyer(c):
    """Un éclat d'étoffe noyé dans la masse prend la couleur qui l'entoure. Le visage et les mains ne bougent pas."""
    for x, y in {(x+1, y) for x, y in c.a}-set(c.a):                     # un jour d'un seul point se ferme
        v = [c.a.get(p) for p in ((x, y+1), (x-1, y), (x+1, y), (x, y-1))]
        if all(v):
            c.a[(x, y)] = max(v, key=lambda t: (t not in 'IF', v.count(t)))
    a = dict(c.a)
    for (x, y), t in a.items():
        if t not in 'DEHJBCG':
            continue
        autour = [a.get((x+i, y+j)) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))]
        if t in autour[:4] or sum(v is not None for v in autour[:4]) < 3:
            continue
        v = [v for v in autour if v and v not in 'IF']
        if v:
            c.a[(x, y)] = max(sorted(set(v)), key=v.count)
    return c


def jambe(c, j, peau, botte):
    c.gelule(j['hanche'], j['genou'], 1.75, 1.45, lambda k, x, y: peau if k < .5 else botte)
    c.gelule(j['genou'], j['cheville'], 1.45, 1.05, botte)
    c.gelule(j['cheville'], j['bout'], 1.05, .9, botte)


def bras(c, j, peau, gant, main):
    c.gelule(j['epaule'], j['coude'], 1.2, 1.05, lambda k, x, y: peau if k < .45 else gant)
    c.gelule(j['coude'], j['main'], 1.05, .95, gant)
    c.carre(*j['main'], 2, 2, main)


def dessiner(o, et):
    c = Case(AX, AY)
    bras(c, o['fond'], 'I', 'G', 'I')
    jambe(c, o['fond'], 'I', 'B')
    H, S = o['H'], o['S']
    # Buste : la peau du flanc côté mur, le haut sarcelle, la culotte.
    c.gelule(S, H, 2.3, 1.9, lambda k, x, y: 'F' if k < .14 else 'D' if k < .62 else 'J')
    c.gelule(H, H, 1.8, 1.8, 'J')
    jambe(c, o['pres'], 'F', 'C')
    # Cape.
    p = et['cape']
    larg = [1.7, 2.1, 2.2, 1.9, 1.0]
    for j in range(4):
        c.gelule(p[j], p[j+1], larg[j], larg[j+1], 'D')
        w = o['dehors']
        a, b = ((p[j+i][0]-w[0]*1.6, p[j+i][1]-w[1]*1.6) for i in (0, 1))
        if j:
            c.gelule(a, b, .6, .6, 'E')
    # Chevelure puis tête.
    p = et['meche']
    larg = [2.3, 1.9, 1.7, 1.3, .7]
    for j in range(4):
        c.gelule(p[j], p[j+1], larg[j], larg[j+1], 'A')
    c.gelule((p[1][0]+1.4, p[1][1]), (p[3][0]+1.2, p[3][1]), .6, .6, 'H')
    c.tampon(o['regard'], *o['nuque'])
    bras(c, o['pres'], 'F', 'C', 'F')
    return nettoyer(c)


ENTREE, SORTIE = 7, 18


def clips(m):
    """Toutes les images d'une pente, dans l'ordre de la planche."""
    fois = lambda poses, **k: [dessiner(o, e) for o, e in zip(poses, etoffes(poses, **k))]
    d = 2*m.pas[0], -2*m.pas[1]
    souffle = [.5-.5*math.cos(2*math.pi*i/ATTENTE) for i in range(ATTENTE)]
    vent = [math.sin(2*math.pi*i/ATTENTE) for i in range(ATTENTE)]
    attente = lambda q: fois([pose(m, q, .9*s) for s in souffle], boucle=(1e-9, 0), vent=vent)
    suivre = lambda clefs, n: fois([relier(m, clefs, i/(n-1)) for i in range(n)])
    return {'cycle': fois([pose(m, i/DEMI) for i in range(2*DEMI)], boucle=d),
            'attente': attente(0)+attente(1),
            'entree': suivre(clefs_entree(m), ENTREE), 'sortie': suivre(clefs_sortie(m), SORTIE)}


def image(c):
    im = Image.new('RGBA', (L, HT))
    for (x, y), t in c.a.items():
        if 0 <= x < L and 0 <= y < HT:
            im.putpixel((x, y), tuple(int(COULEURS[t][i:i+2], 16) for i in (1, 3, 5))+(255,))
    return im


def verifier(m):
    for i in range(2*DEMI*4):
        o = pose(m, i/DEMI/4)
        for n in ('pres', 'fond'):
            j = o[n]
            if j['tend'] > 12.7 or j['jambe'] > 14.1:
                print(f"pente {m.angle:.0f} q={i/DEMI/4:.2f} {n} bras {j['tend']:.1f} jambe {j['jambe']:.1f}")


def planche(cases, chemin, k=5, parligne=10):
    lignes = (len(cases)+parligne-1)//parligne
    im = Image.new('RGB', (parligne*L*k, lignes*HT*k), '#c9ced6')
    for i, (m, a) in enumerate(cases):
        v = Image.new('RGBA', (L, HT), '#c9ced6')
        for y in range(HT):
            for x in range(L):
                if (x+.5-AX)*m.N[0]+(y+.5-AY)*m.N[1] < 0 and y-AY >= m.arete[1] or y-AY >= 2*m.pas[1]:
                    v.putpixel((x, y), (134, 144, 160, 255))
        v.alpha_composite(a)
        im.paste(v.convert('RGB').resize((L*k, HT*k), 0), (i % parligne*L*k, i//parligne*HT*k))
    im.save(chemin)


def ecrire():
    lots = [clips(Mur(i)) for i in range(len(PENTES))]
    n = sum(map(len, lots[0].values()))
    im = Image.new('RGBA', (n*L, len(lots)*HT))
    for j, lot in enumerate(lots):
        for i, c in enumerate(c for clip in lot.values() for c in clip):
            im.paste(image(c), (i*L, j*HT))
    im.save(ICI/'escalade.png', optimize=True)
    debut, rang = {}, 0
    for nom, clip in lots[0].items():
        debut[nom] = [rang, len(clip)]
        rang += len(clip)
    m = [Mur(i) for i in range(len(PENTES))]
    # Le chemin des pieds pendant un demi-cycle : la caméra et le corps du moteur le suivent.
    json.dump(dict(l=L, h=HT, ancre=[AX, AY], pas=PENTES, angles=[round(w.angle) for w in m], demi=DEMI, clips=debut,
                   avance=[round(lisse(i/20, .26, .80), 4) for i in range(21)]), open(ICI/'escalade.json', 'w'))


if __name__ == '__main__':
    for i in range(len(PENTES)):
        verifier(Mur(i))
    ecrire()
    if len(sys.argv) > 1:
        for i in range(len(PENTES)):
            m = Mur(i)
            for nom, clip in clips(m).items():
                planche([(m, image(c)) for c in clip], sys.argv[1].replace('.png', f'-{i}-{nom}.png'), 4, 6 if nom == 'sortie' else 10)
