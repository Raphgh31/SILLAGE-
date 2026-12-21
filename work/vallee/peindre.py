"""Vallée des Dormeurs · V8. Peinture hors ligne à la résolution de jeu.

Les coordonnées de chaque plan sont celles de la caméra multipliées par sa
parallaxe. Les tracés restent entiers, même sur les volumes éclairés en 3D.
"""
import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageColor

import lieu
import statues

DOSSIER = Path(__file__).parent / 'plans'
PLANS = {}
R = random.Random(37)


def rgb(c):
    return np.array(ImageColor.getrgb(c) if isinstance(c, str) else c, dtype=float)


def teinte(a, b, t):
    return tuple(np.rint(rgb(a) * (1-t) + rgb(b) * t).astype(int))


def melange(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    return a * (1-t) + b * t


def bruit(x, y, seed):
    """Bruit de valeur continu, échantillonné sur une grille périodique."""
    table = np.random.default_rng(seed).uniform(-1, 1, (256, 256))
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    a, b = x-i, y-j
    a, b = a*a*(3-2*a), b*b*(3-2*b)

    def rang(d):
        return table[(j+d)%256, i%256]*(1-a) + table[(j+d)%256, (i+1)%256]*a
    return rang(0)*(1-b) + rang(1)*b


class Plan:
    def __init__(self, nom, l, t, r, b):
        self.nom, self.l, self.t = nom, l, t
        self.im = Image.new('RGBA', (r-l, b-t))
        self.d = ImageDraw.Draw(self.im)

    def points(self, pts):
        return [(round(x-self.l), round(y-self.t)) for x, y in pts]

    def trait(self, c, pts, w=1):
        self.d.line(self.points(pts), c, w)

    def forme(self, c, pts):
        self.d.polygon(self.points(pts), c)

    def boite(self, c, x, y, w, h):
        self.d.rectangle(self.points([(x, y), (x+w-1, y+h-1)]), c)

    def coller(self, im, x, y):
        self.im.alpha_composite(im, (round(x-self.l), round(y-self.t)))

    def sauver(self, **meta):
        fx, fy, grain = lieu.PLANS[self.nom]
        PLANS[self.nom] = dict(fx=fx, fy=fy, grain=grain, u=self.l, v=self.t,
                               w=self.im.width, h=self.im.height, **meta)
        self.im.save(DOSSIER / (self.nom+'.png'))


def ciel():
    p = Plan('ciel', -560, -430, 680, 270)
    y, x = np.mgrid[-430:270, -560:680]
    n = bruit(x/120, y/72, 1) + .36*bruit(x/40, y/26, 2)
    nuages = bruit((x+.4*y)/128, y/16, 3) + .4*bruit(x/36, y/6, 4)
    lumiere = np.exp(-((x-130)/211)**2-((y+154)/190)**2)
    air = melange(rgb('#8ba5c1'), rgb('#e8eff6'), (y+420)/320 + n*.08)
    air = melange(air, rgb('#fffdf6'), lumiere*.85 + np.maximum(0, nuages-.2)*.22)
    p.im.paste(Image.fromarray((air/2).round().astype('uint8')*2))
    p.sauver(haut='#91aac3')


def chaine(nom, sommets, base, distance, seed):
    """Crête et versants. Chaque rangée descend la pente, les ravines divergent.
    L'orientation des facettes décide où le givre tient."""
    p = Plan(nom, -520, -450, sommets[-1][0], 275)
    y, x = np.mgrid[p.t:275, p.l:sommets[-1][0]]
    u = x + .24*y + 19*bruit(x/86, y/130, seed)
    relief = np.zeros_like(u)
    for i, pas in enumerate((74, 32, 15, 7, 3)):
        relief += pas*.43*bruit(u/pas, y/(pas*2.7), seed+2+i)
    haut = np.interp(x, *zip(*sommets)) + relief
    pente = np.gradient(haut, axis=1)
    clair = np.clip(.46-.29*pente+.18*bruit(x/15, y/38, 6), 0, 1)
    neige = (pente < -.9) | ((y-haut < 4) & (pente < .6))
    ton = (clair*5).round()/5*.78 + neige*.22
    a = melange(rgb('#4a6384'), rgb('#bacde1'), ton)
    voile = distance + (1-distance)*np.clip((y+242)/235, 0, 1)**1.35
    voile += .065*bruit(x/80, y/10, 4) + .07*bruit(x/96, y/65, 31)
    a = melange(a, rgb('#ecf3fa'), voile)
    a = np.round(a/3)*3
    im = Image.fromarray(a.astype('uint8'))
    im.putalpha(Image.fromarray(((y>=haut) & (y<base)).astype('uint8')*255))
    p.im.paste(im)
    p.sauver()


def cable(p, c, a, b, creux):
    x, y = a
    u, v = b
    p.trait(c, [(x+(u-x)*t, y+(v-y)*t+4*creux*t*(1-t)) for t in np.linspace(0, 1, 60)])


def cercle(p, x, y, r, couleur, segments, w=1):
    for a, b in segments:
        ts = np.radians(np.arange(a, b+.5, .5))
        p.trait(couleur, list(zip(x+r*np.cos(ts), y+r*np.sin(ts))), w)


def couronne(p, x, y, r):
    cercle(p, x, y, r, '#ffffff', [(4, 76), (81, 212), (218, 312), (318, 357)], 3)
    cercle(p, x, y, r+5, '#f9fcff', [(23, 134), (166, 197), (228, 277), (284, 340)])
    for i in range(12):
        t = i*math.pi/6
        p.trait('#ffffff', [(x+k*math.cos(t), y+k*math.sin(t)) for k in (r-3, r+8 if i%3==0 else r+2)])


def tour(p, x, y, w, h, fond, phare=True):
    """Contreforts, coursives, nervures de métal et antennes d'une usine enfouie."""
    noir, ombre, bleu, jour, blanc = [teinte(c, '#e4effa', fond) for c in
        ('#1c2a43', '#304662', '#566f91', '#8ca5c3', '#edf5ff')]
    t = y-h
    p.forme(ombre, [(x-w,y),(x-w*.72,t+.61*h),(x-w*.48,t+.53*h),(x-w*.41,t+18),
                     (x-w*.22,t),(x+w*.43,t+3),(x+w*.55,t+.7*h),(x+w,y)])
    p.forme(bleu, [(x-w*.2,t),(x+w*.44,t+4),(x+w*.56,y),(x-w*.32,y)])
    for _ in range(round(w*.5)):
        u = x+R.randint(-int(w*.42), int(w*.43))
        b = R.randint(t+8, y)
        p.boite(R.choice([jour, bleu, ombre]), u, b, R.choice([1,1,2,4,6]), R.randint(3, h//3))
    for k in (.04,.39,.68,.78,.9):
        v = round(t+k*h)
        r = w*(.45+.35*k)
        p.boite(noir, x-r-4, v, r*2+9, 3)
        p.boite(jour, x-r-6, v-1, r*2+10, 1)
        p.boite(blanc, x-r-6, v-2, r*.8, 1)
        for j in range(R.randint(2, 6)):
            u = x+R.randint(-int(r), int(r))
            p.boite(noir, u, v-R.randint(3, 10), 2, 10)
            p.boite(jour, u+2, v+4, 1, R.randint(3, 20))
        if k>.5:
            p.trait(noir, [(x-r-4,v+3),(x-r+15,v+17),(x-r+15,v)])
    for j in (-1, 1):
        u = x+j*int(w*.5)
        p.trait(noir, [(u,t+h*.22),(u+j*6,t+h*.22+6),(u+j*6,t+h*.62),(u,t+h*.62+6)], 2)
        p.boite(noir, u-3,t-18,2,round(h*.42))
        p.boite('#c04337', u-3,t-20,2,2)
    if phare:
        p.boite(noir,x-4,t-24,8,26)
        p.boite(blanc,x-2,t-21,4,14)
        p.boite(noir,x,t-40,1,17)
        p.boite('#d33926',x-1,t-40,3,3)


def dormeur(p):
    """Profil couché, paupière close. Les coursives s'accrochent à la tempe."""
    x,y = 950,-204
    couronne(p,x-19,y-32,105)
    def face(c, *pts):
        p.forme(c, [(x+i,y+j) for i,j in pts])
    # Front, nez, lèvres, menton
    face('#728aa9', (-177,148),(-166,14),(-150,-47),(-112,-90),(-49,-104),(-6,-94),
         (31,-72),(56,-46),(70,-45),(115,-65),(122,-62),(124,-53),(117,-28),
         (124,-21),(140,-28),(145,-22),(144,-12),(154,-16),(159,-6),(156,1),
         (170,7),(193,4),(207,10),(207,30),(181,75),(106,99),(87,159))
    face('#a7bbcf', (-154,-19),(-109,-82),(-74,-98),(-48,-104),(-6,-94),(31,-72),
         (57,-45),(25,-49),(-17,-31),(-40,-18),(-96,-12))
    face('#c9d9e7', (-112,-81),(-49,-104),(-7,-94),(31,-72),(49,-52),(6,-75),(-52,-90))
    face('#566e91', (53,-44),(28,-17),(-18,3),(15,6),(72,-14),(90,-37))
    face('#90a7c0', (28,-17),(53,-40),(73,-43),(114,-65),(122,-62),(116,-54),(86,-38),(73,-21))
    face('#4c6484', (72,-19),(99,-37),(122,-60),(117,-28),(111,-18),(98,-24),(100,-11))
    face('#a9bed3', (136,-23),(145,-19),(129,-9),(104,-9))
    face('#4b607f', (144,-12),(119,1),(102,2),(117,-3))
    face('#94acc6', (155,2),(188,5),(206,10),(188,21),(159,25),(128,12))
    face('#879fba', (3,17),(68,-3),(92,0),(117,26),(168,39),(85,75),(-15,59))
    face('#435979', (-14,-10),(5,-24),(31,-30),(47,-27),(21,-24),(4,-19))
    face('#dbe6f2', (-16,-10),(-1,-26),(22,-33),(43,-30),(17,-30),(0,-24))
    face('#506887', (-114,98),(-45,20),(-39,27),(-63,85),(33,50),(-13,110))
    face('#455f81', (23,11),(15,28),(22,49),(-5,77),(18,48),(11,27))
    face('#eef4fb', (6,34),(20,44),(15,30),(21,20),(18,31),(26,48))
    for i,c in [(41,'#506886'),(35,'#9bafc7'),(32,'#6984a6'),(18,'#546d8c'),(14,'#b7c8da')]:
        cercle(p,x-85,y+14,i,c,[(0,360)], 5)
    tour(p, x-141, y+117, 41, 237,.31)
    cable(p,'#607896',(x-158,y-140),(x-85,y+14),55)


def aretes(p, x, y, w, h, graine):
    """Congères étirées sur les failles basses, loin du bord de collision."""
    rng = random.Random(graine)
    for i in range(3):
        a = rng.uniform(.24,.62)
        b = rng.uniform(.4,.98)
        u,v = x+w*a,y+h*b
        dx,dy = rng.uniform(.1,.32)*w, rng.uniform(.32,.68)*h
        for j,c in enumerate(('#495873','#7586a0','#bcc9db','#edf4fc')):
            n = 12-j*2
            s = [(u+dx*k/12+rng.uniform(-1,1),v-dy*(k/12)**1.85+j) for k in range(n)]
            p.forme(c,s+[(u+dx*.33,v+3+j),(u-10+j*3,v+4+j)])


def viaduc(p,x,y,n):
    """Ligne de fret suspendue à flanc de montagne."""
    for j in range(n):
        u = x+j*42
        p.trait('#849bb5',[(u,y),(u+21,y+12),(u+42,y)],2)
        p.trait('#91aac2',[(u,y-6),(u,y+10),(u+42,y+10)])
        p.boite('#718ba8',u,y,42,4)
        p.boite('#dae6f3',u,y-1,42,1)
        p.boite('#839bb3',u+8,y-4,17,3)
        if j%3==0:
            p.forme('#8299b2',[(u-12,y+4),(u+12,y+4),(u+4,y+24),(u+9,y+130),
                                (u-7,y+130),(u-4,y+24)])
            p.boite('#a1b5ca',u-4,y+15,3,111)
            p.boite('#627e9d',u-4,y-22,2,22)
            p.boite('#ab5653',u-4,y-23,2,2)


def corniche(p, l, r, y):
    """Les pierres et les crêtes sous le vent cassent les lignes de neige."""
    for i in range((r-l)//35):
        x = R.randint(l+5,r-12)
        w = min(r-x,R.randint(7,28))
        h = R.randint(2,7)
        p.forme('#a1b4cc',[(x,y),(x+w*.31,y-h),(x+w*.65,y-h+1),(x+w,y)])
        p.forme('#e5eff9',[(x-5,y),(x+w*.31,y-h),(x+w*.54,y-h),(x+w*.27,y)])
        if i%2==0:
            p.forme('#39485e',[(x,y),(x+3,y-h-1),(x+6,y-h),(x+9,y)])
            p.trait('#e0ecf7',[(x-1,y),(x+2,y-h-2),(x+7,y-h-1)])
    for _ in range((r-l)//6):
        x = R.randrange(l,r)
        p.boite(R.choice(['#617690','#a3b6cd','#d8e6f4']),x,y+R.randint(1,4),R.randint(1,3),1)


def voute(p, x, y):
    """Arc en plein cintre. Les joints rayonnent jusqu'à la clef centrale."""
    def point(r, angle):
        a = math.radians(angle)
        return x+r*math.cos(a), y+r*math.sin(a)

    def voussoir(a, b, interieur, exterieur, c):
        angles = np.linspace(a,b,13)
        p.forme(c, [point(interieur,t) for t in angles] +
                   [point(exterieur,t) for t in reversed(angles)])

    # Les deux naissances portent directement sur les tours.
    voussoir(177,363,126,167,'#536b89')
    for i in range(21):
        a,b = 180+i*180/21,180+(i+1)*180/21
        voussoir(a+.34,b-.34,131,165,('#839cba','#90a7c2','#8199b6')[i%3])
        voussoir(a+.34,b-.34,134,137,'#c0d0e0')
        voussoir(a+.34,b-.34,146,159,'#6a84a3')
        voussoir(a+1,b-1,147,156,'#7790ae')
    cercle(p,x,y,163,'#afc2d5',[(181,359)],2)
    cercle(p,x,y,167,'#ecf6ff',[(197,264),(276,343)],3)
    # Clef évasée, engagée entre les deux derniers claveaux.
    for r,s,c in [(115,180,'#415b7a'),(119,177,'#89a2bd'),(124,172,'#5d7695')]:
        voussoir(264+(r-115)*.22,276-(r-115)*.22,r,s,c)
    p.boite('#475f7c',x-21,y-180,43,6)
    p.boite('#eef5fa',x-21,y-182,43,3)
    p.boite('#c1d3e4',x-2,y-166,5,28)
    p.boite('#c95340',x-1,y-163,3,7)
    for dx in (-15,15):
        p.boite('#587392',x+dx,y-191,2,11)
        p.boite('#c15342',x+dx,y-192,2,2)


def pile(p, b, index):
    """Pile de l'ancienne chaussée. Le tablier se lit de profil, sans perspective."""
    x,y = b['l'],b['t']
    w = b['r']-x
    centre = x+w//2
    pied = lieu.EAU+9
    rng = random.Random(351+index)
    # Socle sombre et assises à joints décalés.
    p.boite('#172133',x+4,y+12,w-8,pied-y-11)
    for j,v in enumerate(range(y+16,pied,13)):
        haut = min(12,pied-v)
        u = x+5
        while u<x+w-5:
            larg = min(w-5+x-u, rng.randrange(17,33))
            if 0<w-5+x-u-larg<8:
                larg=w-5+x-u
            ton = rng.choice(['#2c3b52','#243349','#34445c','#29394e'])
            p.boite(ton,u,v,larg-1,haut)
            p.boite('#465972',u,v,larg-2,1)
            p.boite('#405169',u,v,1,haut)
            if haut>=6:
                p.boite('#1d2b41',u+1,v+haut-2,larg-2,2)
            u+=larg
    # Chaînages d'angle d'une même carrière que les deux tours.
    for u in (x+5,x+w-15):
        p.boite('#182337',u,y+15,10,pied-y-13)
        p.boite('#455873',u+1,y+15,6,pied-y-14)
        p.boite('#73869b',u+1,y+15,1,pied-y-17)
        p.boite('#233248',u+4,y+15,2,pied-y-14)
    # Pierre de couronnement et liseré de neige. Aucun pixel au-dessus du contact.
    p.boite('#111d2e',x+2,y+3,w-4,14)
    p.boite('#1a293e',x,y+1,w,11)
    p.boite('#536681',x+1,y+3,w-2,6)
    p.boite('#33435a',x+1,y+6,w-2,4)
    p.boite('#75869c',x+2,y+10,w-4,1)
    p.boite('#b1c6dc',x,y,w,4)
    p.boite('#f6fcff',x,y,w,2)
    for i in range(3,w-8,8):
        p.boite('#d8e6f4',x+i,y+2,rng.randint(2,7),rng.randint(1,3))
    for u in (x+9,x+w-10):
        p.boite('#162238',u-4,y+5,9,10)
        p.boite('#8698ae',u-3,y+5,6,2)
        p.boite('#9a5949',u-2,y+8,4,4)
        p.boite('#ffc188',u-2,y+8,4,2)
    p.forme('#192638',[(centre-10,y+11),(centre+10,y+11),(centre+6,y+23),
                        (centre,y+27),(centre-6,y+23)])
    p.trait('#73859b',[(centre-9,y+12),(centre-5,y+22),(centre,y+25),(centre+5,y+22),(centre+9,y+12)])
    for i in range(index+1):
        p.boite('#d2b297',centre+4*i-index*2-1,y+15,2,5)
    # La ligne d'eau traverse le socle, jamais le dessus jouable.
    for j in range(9):
        u = rng.randrange(3,w-7)
        p.boite('#627e99',x+u,pied-j,min(w-u-3,rng.randrange(2,17)),1)
    p.boite('#a1b9cc',x+4,pied,w-8,1)
    # Reflet court sous la ligne d'eau, brisé par les rides.
    for j in range(1,19):
        u = rng.randint(-4,4)
        teinte_eau = (39,56,79,max(12,169-8*j))
        p.boite(teinte_eau,x+4+u,pied+j,w-8+rng.randint(-6,4),1)
        if j%3==0:
            p.boite('#a9c5df',x+u+rng.randint(0,w-32),pied+j,rng.randint(5,27),1)


def vestiges():
    p = Plan('vestiges', -520,-500,2580,210)
    x,y = 259,-126
    couronne(p,x,y-94,41)
    voute(p,x,y)
    for u in (-1,1):
        tour(p,x+u*147,-21,49,136,.31)
    cable(p,'#587491',(113,-191),(203,-266),51)
    cable(p,'#7990a9',(113,-189),(203,-266),62)
    cable(p,'#69829d',(393,-190),(574,-308),63)
    # Pendeloques ancrées dans l'intrados.
    for a,h in [(211,34),(224,15),(239,49),(290,23),(301,43),(327,16)]:
        u,v = x+127*math.cos(math.radians(a)),y+127*math.sin(math.radians(a))
        p.trait('#657c99',[(u,v),(u,v+h)])
        p.boite('#59738f',u-1,v+h,3,6)
        p.boite('#e9f4fd',u,v+h,1,4)
    # Le carillon noyé
    tour(p,630,-40,32,144,.49)
    couronne(p,569,-260,58)
    tour(p,571,-63,60,221,.25)
    tour(p,527,-61,24,108,.32)
    dormeur(p)
    viaduc(p,1371,-155,16)
    # Usine du col, conduites d'alimentation tendues jusqu'au dernier phare
    for a,b,h in [((1240,-204),(1375,-343),94),((1390,-314),(1535,-229),48),
                  ((1535,-230),(1811,-203),73),((1804,-195),(2030,-289),91)]:
        for i in (0,7):
            cable(p,'#7087a3',a,b,h+i)
    for args in [(1220,-54,49,141,.45),(1300,-76,54,211,.4),(1378,-51,93,371,.29),
                 (1430,-55,46,204,.42),(1538,-72,32,150,.4),(1811,-57,32,140,.48)]:
        tour(p,*args)

    tour(p,2026,-45,42,228,.32)
    # Canalisations et étais du grand puits du col.
    for i in range(4):
        x = 1326+i*7
        p.trait('#506986',[(x,-415),(x,-242+i*7),(x-25,-217+i*7),(x-25,-107)],4)
        p.trait('#98afc4',[(x-2,-415),(x-2,-242+i*7),(x-27,-217+i*7),(x-27,-107)])
    for x,y in [(1363,-282),(1380,-219),(1270,-153),(553,-167),(569,-209),(807,-145)]:
        for i in range(4):
            p.trait('#56718e',[(x-38+i*18,y),(x-28+i*18,y+12),(x-20+i*18,y)])
        p.boite('#4d6987',x-41,y,83,3)
        p.boite('#b4c6d9',x-41,y-1,75,1)
        p.boite('#68819e',x-38,y+12,68,1)
    # Voiles bas qui dissolvent les fondations.
    a = np.array(p.im)
    v,u = np.mgrid[p.t:210,p.l:2580]
    k = (v+220)/172 + bruit(u/85,v/18,27)*.11 + bruit(u/32,v/5,9)*.035
    # Patine verticale des parois exposées. La couronne garde sa lumière.
    patine = bruit(u/14,v/48,17)*.09 + bruit(u/4,v/11,18)*.04
    a[:,:,:3] = melange(a[:,:,:3],rgb('#dae7f6'),np.maximum(0,patine+.06))
    a[:,:,3] = a[:,:,3]*(1-np.clip(k,0,1)**1.4)
    a[a[:,:,3]==0] = 0
    p.im.paste(Image.fromarray(a))
    p.sauver()


def mineral(p, l, r, t, h, graine, brume=0, neige=True, avant=False):
    """Éperon composé de dalles bombées. La pente de la paroi dévie les
    veines, les plaques de neige et l'éclairage rasant dans le même sens."""
    rng = random.Random(graine)
    w = r-l
    y,x = np.mgrid[:h,:w]
    z = y/h
    def vent(v):
        return 12*np.sin(v*4+graine) - 53*v*v
    dev = vent(z)-vent(0)
    faille = bruit(x/23,y/32,graine)*5 + bruit(x/6,y/12,graine+1)*1.6
    grain = bruit(x/3,y/4,graine+2)
    bord = dev*.48 + faille
    retrait = np.minimum(y*.6, 8+z*13)
    # En pied de falaise, garder de la place pour les deux arêtes au lieu
    # de couper une paroi exactement à la limite du rectangle du plan.
    bord = bord*.44 if neige else 7*np.sin(z*7+graine)+faille
    retrait = np.minimum(w*.26,retrait)
    zone = (x>=retrait+bord) & (x<w-retrait+bord)
    if neige:
        zone |= y<3
        zone |= ((x>=y*y/28)&(x<w-y*y/28)) & (y<14)
        if l in (168,412,2080,2520,3050):
            zone |= x<w*.3
        if r in (168,412,2520,3050):
            zone |= x>w*.7
    else:
        zone &= y>13+9*np.sin(x/31)+faille
    if not neige:
        # Les sommets non jouables s'effondrent latéralement en talus.
        pente = (x/w if graine%2 else 1-x/w)
        zone &= y>10+(.23 if avant else .52)*w*pente**2+faille
        if not avant:
            zone &= y>8+38*(1-pente)**5+faille
    lumiere = np.full((h,w), .13)
    givre = np.zeros_like(lumiere)
    # Chaque dalle a une lèvre courbe puis un long pan dans l'ombre.
    for j in range(2):
        u = -20
        while u<w+20:
            a = rng.randint(27,66)
            b = rng.randint(38,88)
            top = rng.randint(-7,24) if j==0 else rng.randint(58,125)
            dx = (x-u-dev-faille*.62 + (y-top)*(.25+.32*math.sin(u)))/a
            dy = (y-top-faille*.66-grain*.75)/b
            v = dx+.62*np.maximum(0,1-dy)**2
            d = np.hypot(v,np.minimum(0,dy-1))
            face = (d<1) & (dy<2.8)
            flux = np.clip(-v*.72+np.maximum(0,1-dy)*.76,0,1)
            k = .1+.64*flux**2 + .08*np.cos(v*5+dy)
            lumiere[face] = k[face]
            croute = .026+.07*grain+.064*np.sin(y/11+graine+u)
            depot = (1-d < croute) & (v<.35) & (dy<1.04) & (flux>.72)
            givre[face] = np.where(depot,.48+.4*flux,0)[face]
            u += rng.randint(36,85)
    # Stries de schiste et ombre portée de la corniche
    f = bruit((x-dev)/12, y/32, graine+4)
    lumiere += .09*f + .024*grain
    if neige:
        ep = 6+bruit(x/37,0,graine+30)*3+bruit(x/8,0,graine+31)*1.6
        lumiere *= np.clip((y-ep)/12,.24,1)
        givre = np.where(y<ep, .57+.23*(y<ep*.53)+.17*(y<2),givre)
    sombre = '#101b2c' if avant else '#172134'
    a = melange(rgb(sombre),rgb('#677c9a'),np.round(lumiere*11)/11)
    a = melange(a, rgb('#fcfdff'), np.round(givre*8)/8)
    if brume:
        a = melange(a,rgb('#dce9f5'),brume+(1-brume)*np.minimum(1,z*1.35)**1.5)
    elif not avant:
        # Le fond des ravins se fond dans l'air du col.
        a = melange(a,rgb('#c6d6e5'),np.maximum(0,(y-144)/205)**1.6*.59)
    im = Image.fromarray(a.astype('uint8'))
    im.putalpha(Image.fromarray(zone.astype('uint8')*255))
    if brume:
        im.putalpha(Image.fromarray((zone*255*np.clip((.97-z)*3,0,1)).astype('uint8')))
    p.coller(im,l,t)
    if not neige:
        return
    for _ in range(w//4):
        i = rng.randrange(w)
        v = t+int(ep[0,i])
        longueur = min(w-i,rng.randrange(1,20))
        p.trait(rng.choice(['#f8fbff','#adbed5','#839bb9']),[(l+i,v-2),(l+i+longueur,v-2+rng.randint(-1,1))])
        if rng.random()<.22:
            p.forme('#b3c2d7',[(l+i,v-1),(l+i+1,v+rng.randint(2,9)),(l+i+3,v-1)])


def coteau():
    p = Plan('coteau',-520,-620,3520,190)
    for i,(l,r,t) in enumerate([(-145,48,-351),(33,158,-142),(327,492,-136),
            (399,469,-113),(1075,1226,-199),(1160,1343,-164),(1579,1742,-165),
            (1704,1899,-290),(1856,1979,-202),(2010,2200,-168),(2240,2470,-216),
            (2320,2480,-249),(2547,2680,-196),(2693,2800,-237),(2970,3200,-372)]):
        mineral(p,l,r,t,75-t,70+i,.34+.06*(i%3),False)
    p.sauver()


def arbre(p,x,y,h,sens):
    """Mélèze mort couché par le vent, petits fragments de givre côté ciel."""
    def branche(x,y,angle,n,w,k):
        for j in range(6):
            angle += R.uniform(-.42,.42)
            u = x+math.sin(angle)*n/6
            v = y-math.cos(angle)*n/6
            largeur = max(1,round(w*(1-j/8)))
            p.trait('#1d2b42',[(x,y),(u,v)],largeur)
            if largeur>1:
                p.trait('#70849d',[(x-1,y-largeur//2),(u-1,v-largeur//2)])
            if abs(u-x)>4 and R.random()<.58:
                p.trait('#f2f8ff',[(x,y-largeur//2-1),(u,v-largeur//2-2)],2)
            if k and j in (1,3,4):
                branche(u,v,angle+(-1 if j==3 else 1)*R.uniform(.6,1.35),n*R.uniform(.32,.54),w*.48,k-1)
            x,y = u,v
    branche(x,y,sens*.26,h,10,3)


def balise(p,x,y,h,grand=False):
    """Bornes de l'ancien chemin. Le tissu et la lampe sont animés en jeu."""
    p.forme('#233148',[(x-9,y),(x-4,y-8),(x-2,y-h),(x+2,y-h),(x+4,y-5),(x+10,y)])
    p.boite('#75889f',x-2,y-h,1,h-3)
    p.boite('#19253a',x-5,y-h+5,10,3)
    p.boite('#edf5ff',x-6,y-h+4,10,1)
    if grand:
        p.trait('#24344c',[(x-12,y),(x,y-h+9),(x+25,y)])
        p.boite('#19253a',x-1,y-h-23,2,23)
        p.boite('#d8452c',x-1,y-h-24,3,3)
    BALISES.append([x,y-h,grand])


BALISES = []


def jeu():
    p = Plan('jeu', -80,-760,3900,100)
    roches = [b for b in lieu.plateformes() if b['style'] in ('roc','gris')]
    for i,c in enumerate(roches):
        # Un éperon sous les doigts prolonge la rive jusqu'au contact.
        r = 1686 if c['r']==1660 else c['r']
        mineral(p,c['l'],r,c['t'],361,311+i)
    for c in roches:
        corniche(p,c['l'],c['r'],c['t'])
    mains(p)
    R.seed(86)
    for x,y,h,d in [(43,-212,103,-1),(338,-142,54,1),(1410,-216,96,1),(2888,-302,52,-1)]:
        arbre(p,x,y,h,d)
    for x,y,h,g in [(151,-212,44,0),(444,-166,48,1),(704,-166,35,0),
                     (1378,-216,34,0),(1542,-216,54,1),(2266,-334,42,0),
                     (2424,-302,46,1),(3135,-346,36,0),(3575,-334,48,1)]:
        balise(p,x,y,h,g)
    # Rive oblique en retrait de la surface jouable du lagon.
    p.forme('#8598b1',[(630,-166),(650,-174),(677,-179),(685,-186),
                         (691,-182),(704,-178),(741,-166)])
    p.forme('#c2d1e4',[(625,-165),(666,-179),(686,-187),(673,-176)])
    # Bancs de neige à la base des bornes.
    for x,y,h,g in [(435,-166,9,0),(1526,-216,7,0),(3560,-334,14,0)]:
        p.forme('#a3b7cd',[(x-25,y),(x,y-h),(x+16,y-4),(x+55,y)])
        p.trait('#edf6ff',[(x-25,y),(x,y-h),(x+15,y-4),(x+55,y)],2)
    # Le dernier seuil, dressé dans l'axe du carillon.
    couronne(p,3654,-423,53)
    for x,h in [(3587,24),(3660,103),(3682,49),(3724,31)]:
        p.forme('#1d293b',[(x-10,-334),(x-6,-330-h),(x+2,-334-h),(x+7,-334-h),(x+11,-334)])
        p.forme('#425169',[(x-9,-334),(x-6,-330-h),(x,-334-h),(x-4,-347)])
        p.trait('#bacadd',[(x-6,-330-h),(x+2,-334-h),(x+7,-334-h)],2)
    p.sauver(miroir='#344863',ombre='#677c9b',balises=BALISES)


def avant():
    p = Plan('avant', -80,-760,3900,100)
    for i,(l,r,t) in enumerate([(-40,149,-167),(209,399,-82),(381,650,-93),
                                (1391,1547,-151),(2066,2282,-248),(2824,3100,-236),
                                (3058,3188,-274),(3470,3800,-261)]):
        mineral(p,l,r,t,220,425+i,0,False,True)
        masque = p.im.getchannel('A')
        aretes(p,l,t+32,r-l,87,560+i)
        p.im.putalpha(masque)
    # Les dernières rangées entrent dans la brume au lieu d'une coupe droite.
    a = np.array(p.im)
    y = np.arange(p.t,100)[:,None]
    voile = np.clip((y+166)/114,0,1)
    a[:,:,3] = a[:,:,3]*(1-voile**2)
    p.im.paste(Image.fromarray(a))
    for i,(l,r,t) in enumerate(lieu.PILES):
        pile(p,dict(l=l,r=r,t=t),i)
    p.sauver()


def manteau(p,style):
    """Une seule congère par main, sans découpe verticale entre les appuis."""
    debut,fin = lieu.PROFILS[style][0][0],lieu.PROFILS[style][-1][0]
    for x in range(debut,fin):
        y = lieu.neige(style,x-x%2)
        ep = 8+2.6*math.sin(x/16)+1.4*math.cos(x/6)+.6*math.sin(x*.77)
        bord = min(x-debut,fin-1-x)
        if style=='main':
            bord=x-debut
        h = max(1,min(round(ep),2+bord))
        joint=0
        while joint<42 and not p.im.getpixel((x-p.l,y+joint-p.t))[3]:
            joint+=1
        assert joint<42,(x,y)
        p.boite('#7187a6',x,y,1,max(h+1,joint+1))
        p.boite('#b7c9df',x,y,1,h)
        p.boite('#e0ecf7',x,y,1,round(.65*h))
        p.boite('#f9fdff',x,y,1,max(1,round(.38*h)))


def mains(p):
    # Dos de la main. Le petit doigt s'enroule sous les autres. Le pouce
    # opposé s'écarte au premier plan, sous la masse du métacarpe.
    rive = p.im.crop((2080-p.l,-335-p.t,2170-p.l,-205-p.t))
    statues.pont(p)
    manteau(p,'main')
    # Le bras disparaît sous les strates de la rive droite. Leur découpe
    # existante évite une ligne verticale au raccord.
    y,x = np.mgrid[:rive.height,:rive.width]
    seuil = 32-19*np.sin(y/36)+bruit(x/7,y/11,19)*3
    cache = np.asarray(rive)[:,:,3].copy()
    cache[x<seuil] = 0
    p.im.paste(rive,(2080-p.l,-335-p.t),Image.fromarray(cache))
    p.forme('#c1d0e3',[(2067,-329),(2080,-334),(2136,-334),(2110,-327),(2097,-321)])
    p.trait('#f6fcff',[(2069,-332),(2077,-334),(2136,-334)],2)

    statues.paume(p)
    manteau(p,'paume')


def construire():
    R.seed(37)
    BALISES.clear()
    ciel()
    chaine('loin',[(-520,-124),(-150,-196),(-72,-253),(20,-148),(106,-202),
                   (161,-110),(265,-242),(319,-150),(426,-205),(510,-125),
                   (560,-258),(710,-123),(995,-185)],275,.65,71)
    chaine('chaine',[(-520,-150),(-154,-197),(-44,-95),(45,-160),(134,-76),
                     (235,-161),(302,-108),(377,-132),(445,-118),(594,-243),
                     (742,-112),(799,-188),(872,-125),(976,-144),(1105,-119),
                     (1192,-191),(1318,-122),(1540,-211)],275,.50,26)
    vestiges()
    coteau()
    jeu()
    avant()
    (DOSSIER/'plans.json').write_text(json.dumps(PLANS,separators=(',',':')))


if __name__ == '__main__':
    construire()
