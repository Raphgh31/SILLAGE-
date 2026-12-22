"""La ligne muette. Métal bleui, émail de signalisation et givre, à l'échelle du jeu."""
from math import cos, sin, pi
from random import Random

import lieu

NUIT = '#0e192c'
OMBRE = '#182941'
FER = '#304762'
ACIER = '#516b85'
REFLET = '#90a9bc'
GIVRE = '#e0edfa'
ROUILLE = '#743d37'
EMAIL = '#b95238'
OR = '#ffbd74'


def disque(p,x,y,r,c):
    p.d.ellipse(p.points([(x-r,y-r),(x+r,y+r)]),c)


def moyeu(p,x,y,r):
    """Roulements concentriques. La clavette reprend la clef de l'arche."""
    for fraction,c in [(1,NUIT),(.94,ACIER),(.91,FER),(.8,NUIT),(.68,ROUILLE),(.58,NUIT),
                       (.47,ACIER),(.43,FER),(.33,OMBRE),(.24,NUIT),(.19,EMAIL)]:
        disque(p,x,y,round(r*fraction),c)
    for i in range(12):
        t=i*pi/6
        u,v=x+round(.86*r*cos(t)),y+round(.86*r*sin(t))
        disque(p,u,v,1,NUIT)
        p.boite(REFLET,u,v-1,1,1)
    for rayon,deb,fin,c in [(1,193,327,GIVRE),(.8,32,161,REFLET),(.65,113,238,EMAIL),
                             (.48,178,283,REFLET),(.2,213,322,OR)]:
        p.trait(c,[(x+r*rayon*cos(t*pi/180),y+r*rayon*sin(t*pi/180)) for t in range(deb,fin)])
    w=round(r*.21)
    p.forme(NUIT,[(x-w,y-r),(x+w,y-r),(x+2,y-r*.49),(x-2,y-r*.49)])
    p.boite(OR,x-1,y-r+3,2,w)


def fil(p,a,b,creux,c=NUIT,w=1):
    x,y=a
    u,v=b
    p.trait(c,[(x+(u-x)*i/80,y+(v-y)*i/80+creux*i*(80-i)/1600) for i in range(81)],w)


def givre(p,style):
    """Le dernier liseré blanc est exactement au contact des pieds."""
    rng=Random(708)
    pts=lieu.PROFILS[style]
    for x in range(pts[0][0],pts[-1][0]):
        y=lieu.neige(style,x-x%2)
        h=round(6+1.6*sin(x*.085)+1.4*cos(x*.23))
        p.boite(ACIER,x,y,1,h+1)
        p.boite('#9cb8d1',x,y,1,h)
        p.boite(GIVRE,x,y,1,h-2)
        p.boite('#fcfeff',x,y,1,rng.choice([1,2,2,3]))
        if rng.random()<.055:
            p.forme('#b1c8df',[(x-3,y+3),(x+1,y+3),(x-1,y+rng.randint(6,15))])


def tole(p,a,b,v,w,h,rouge):
    """Tôle inclinée en coordonnées locales, ourlets, émail écaillé, rivets et raidisseurs."""
    rng=Random(a)
    n=b-a
    def point(u,d):
        return a+u+round(d*(v-w)/n*.65),v+(w-v)*u/n+d
    def plaque(c,*pts):
        p.forme(c,[point(*q) for q in pts])
    def ligne(c,*pts):
        p.trait(c,[point(*q) for q in pts])
    plaque(NUIT,(0,0),(n,0),(n,h-8),(n-8,h),(4,h),(0,h-4))
    plaque(FER,(2,1),(n-3,1),(n-3,h-10),(n-10,h-4),(2,h-4))
    plaque(ACIER,(4,2),(n-4,2),(n-4,10),(4,10))
    plaque(OMBRE,(5,h-10),(n-23,h-10),(n-7,18),(n-7,h-10),(n-12,h-5),(5,h-5))
    plaque(EMAIL if rouge else ROUILLE,(3,15),(n-3,15),(n-3,25),(3,25))
    ligne('#e69769' if rouge else '#b87654',(3,15),(n-4,15))
    ligne(NUIT,(1,10),(n-2,10))
    ligne(REFLET,(2,11),(n-4,11))
    ligne(ACIER,(6,h-4),(n-10,h-4),(n-3,h-11))
    for j in range(n//4):
        u,d=rng.randrange(5,n-13),rng.randint(13,h-8)
        ligne(rng.choice([FER,OMBRE,ACIER,ROUILLE]),(u,d),(u+rng.randint(1,7),d))
    for u in [4,*range(54,n-25,58),n-11]:
        plaque(NUIT,(u,7),(u+8,7),(u+8,h-4),(u,h-4))
        plaque(FER,(u,7),(u+5,7),(u+5,h-7),(u,h-4))
        ligne(REFLET,(u,7),(u,h-6))
        for d in (11,20,h-9):
            x,y=point(u+3,d)
            p.boite(NUIT,x-1,y-1,3,3)
            p.boite(REFLET,x-1,y-1,2,1)
    for u in range(16,n-11,13):
        x,y=point(u,7)
        p.boite(OMBRE,x,y,3,2)
        p.boite('#a1b7c8',x,y,2,1)
    for u in (23,31,39):
        plaque('#d9c9ad',(u,15),(u+4,15),(u-2,24),(u-6,24))


def pont(p):
    support(p,'tablier')
    # Le treillis scellé dans la rive haute s'est plié à la jointure.
    fil(p,(1672,-193),(1830,-244),86,NUIT,3)
    fil(p,(1672,-195),(1830,-246),86,ACIER)
    fil(p,(1692,-201),(1799,-224),74,OMBRE)
    fil(p,(1797,-239),(1991,-253),94,NUIT,2)
    fil(p,(1841,-253),(1972,-235),52,FER)
    fil(p,(1995,-215),(2091,-239),64,NUIT,3)
    fil(p,(1995,-215),(2091,-239),71,FER)
    for a,b in [((1970,-246),(2108,-184)),((1960,-235),(2094,-280)),
                ((1810,-234),(1966,-257)),((1652,-191),(1829,-243))]:
        for c,d in [(NUIT,15),(FER,9),(ACIER,2)]:
            p.trait(c,[a,b],d)
    for x in range(1690,1960,40):
        y=-204-(min(x,1810)-1690)*.32-max(x-1810,0)*.14
        p.trait(NUIT,[(x,y-1),(x+13,y-36),(x+40,y-8)],7)
    # Panneau descellé et fils rompus. La cassure laisse passer le ciel.
    for i in (0,5,17):
        p.trait(OMBRE,[(1835+i,-257),(1835+i,-217),(1832+i,-188+i),(1837+i,-168+i)],2)
    p.forme(NUIT,[(1824,-269),(1859,-268),(1841,-190),(1825,-186),(1811,-203)])
    p.forme(ROUILLE,[(1827,-265),(1856,-265),(1839,-193),(1825,-189),(1814,-202)])
    p.forme(FER,[(1828,-264),(1853,-262),(1838,-207),(1816,-211)])
    p.trait(REFLET,[(1828,-262),(1815,-203),(1824,-192)])
    p.trait('#d78554',[(1817,-208),(1838,-204)],2)
    tole(p,1651,1789,-208,-272,44,False)
    tole(p,1860,2002,-294,-306,45,False)
    tole(p,1968,2097,-296,-334,60,True)
    tole(p,1750,1860,-256,-298,53,True)
    # Plaque d'appui du pivot et languettes de givre.
    p.forme(OMBRE,[(1922,-285),(2021,-294),(2016,-242),(1996,-212),(1968,-208),(1940,-228)])
    moyeu(p,1975,-254,45)
    moyeu(p,1782,-244,16)
    for x,y,h in [(1926,-262,22),(1918,-258,14),(1921,-260,38),(2039,-258,16),
                  (1876,-250,12),(1743,-212,14),(1748,-214,8),(2028,-255,23)]:
        p.forme('#8aa7c2',[(x-2,y),(x+3,y),(x,y+h)])
        p.boite(GIVRE,x,y,1,h//2)
    givre(p,'tablier')


def cabine(p):
    """Ascenseur bloqué sur son guide. Le toit reste la seule surface claire."""
    support(p,'cabine')
    # Profilés en profondeur. Le câble remonte du côté du contrepoids.
    for x in (2679,2733):
        p.boite(NUIT,x,-241,13,326)
        p.boite(FER,x+1,-241,7,326)
        p.boite(ACIER,x+1,-241,2,326)
        p.boite(ACIER,x+10,-241,1,326)
    for y in range(-183,65,57):
        p.trait(OMBRE,[(2687,y),(2734,y+44),(2687,y+57)],6)
        p.trait(ACIER,[(2687,y-3),(2734,y+41)])
        p.boite(NUIT,2676,y-5,73,9)
        p.boite(FER,2677,y-4,70,4)
        p.boite(REFLET,2678,y-5,58,1)
    fil(p,(2595,-333),(2677,-243),53,OMBRE,2)
    fil(p,(2595,-333),(2677,-243),68,FER)
    fil(p,(2743,-243),(2823,-273),89,NUIT,3)
    fil(p,(2743,-243),(2823,-273),95,ACIER)
    moyeu(p,2586,-323,15)
    moyeu(p,2825,-266,13)
    # Tôle arrondie, baies verticales, vitres dépolies et banquette.
    p.forme(NUIT,[(2664,-324),(2759,-324),(2759,-239),(2749,-220),(2675,-220),(2664,-236)])
    p.forme(FER,[(2667,-318),(2756,-318),(2756,-238),(2746,-224),(2678,-224),(2667,-239)])
    p.boite(OMBRE,2672,-311,79,77)
    for i,x in enumerate((2674,2694,2714,2734)):
        p.boite(NUIT,x-1,-307,19,45)
        for k,c in enumerate(('#865446','#b66c43','#e79253','#ffbf70','#ffdf98')):
            p.boite(c,x,-302+7*k,16,8)
        p.boite(NUIT,x,-296,16,2)
        p.boite(ROUILLE,x+2,-292,1,20)
        p.forme(OMBRE,[(x,-303),(x+7,-303),(x,-296)])
        p.forme('#a0a9ae',[(x+15,-298),(x+15,-279-i%2*4),(x+11,-285),(x+13,-288),(x+8,-289)])
        p.boite(ROUILLE,x,-269,16,4)
        p.boite(ACIER,x,-264,16,1)
        if i in (0,3):
            p.boite(OMBRE,x,-274,11,8)
            p.boite(OMBRE,x+10,-277,2,11)
        p.boite(REFLET,x-2,-307,1,44)
    p.boite(ROUILLE,2666,-259,92,16)
    p.boite(EMAIL,2667,-258,88,10)
    p.boite('#eda166',2668,-258,87,1)
    p.boite('#cb9366',2668,-245,88,1)
    for x in (2666,2691,2731,2754):
        p.boite(NUIT,x,-314,4,73)
        p.boite(ACIER,x,-313,1,67)
        for y in (-310,-262,-246):
            p.boite(REFLET,x+1,y,2,1)
    for x in (2664,2751):
        p.boite(NUIT,x,-325,9,20)
        p.boite(ACIER,x+1,-322,2,16)
    for x in range(2683,2743,6):
        p.boite(NUIT,x,-235,3,8)
    p.boite(NUIT,2664,-326,96,12)
    p.boite(ACIER,2665,-324,94,5)
    p.boite(REFLET,2666,-324,92,1)
    p.boite(EMAIL,2666,-317,92,2)
    for x in range(2672,2757,11):
        p.boite(NUIT,x,-322,2,2)
    moyeu(p,2712,-251,15)
    for x,h in [(2668,13),(2676,6),(2754,24),(2750,13),(2747,8)]:
        p.forme('#adc4d9',[(x-2,-316),(x+2,-316),(x,-316+h)])
    givre(p,'cabine')


def support(p,style):
    # La semelle suit le profil sur toute la portée, même aux déchirures.
    pts=lieu.PROFILS[style]
    for x in range(pts[0][0],pts[-1][0]):
        y=lieu.neige(style,x-x%2)
        p.boite(OMBRE,x,y,1,20)
        p.boite(ACIER,x,y,1,10)


def seuil(p):
    """Dernière station. Deux piliers à contre-jour encadrent la sortie."""
    x,y=3656,-425
    for r,c in [(84,OMBRE),(82,ACIER),(79,FER),(70,NUIT),(65,ACIER),(63,OMBRE)]:
        disque(p,x,y,r,c)
        p.boite(c,x-r,y,2*r+1,-334-y)
    for i in range(13):
        t=i*pi/12
        p.trait(NUIT,[(x+r*cos(t),y-r*sin(t)) for r in (67,82)],2)
        disque(p,x+76*cos(t),y-76*sin(t),2,REFLET)
    # Fond d'or, strié par les montants de la grande verrière.
    for j in range(-58,59):
        h=round((58**2-j*j)**.5)
        for k,c in enumerate(('#795453','#b47052','#df9861','#f5bd7b','#ffe19d','#fff3c9')):
            p.boite(c,x+j,y-h+round((h+90)*(k/6)**1.35),1,h+91-round((h+90)*(k/6)**1.35))
        if j%16==0:
            p.boite('#b17757',x+j,y-h,1,h+23)
    for s in (-1,1):
        a=x+70*s
        p.boite(NUIT,a-16,y-3,33,94)
        p.boite(FER,a-13,y,26,89)
        p.boite(ACIER,a-12,y,5,80)
        p.boite(REFLET,a-12,y+7,1,58)
        p.boite(NUIT,a-4,y+11,8,47)
        p.boite(EMAIL,a-2,y+14,4,36)
        p.boite(OR,a-1,y+15,2,24)
        for h in (0,69,80):
            p.boite(NUIT,a-19,y+h,38,10)
            p.boite(ACIER,a-18,y+h,36,4)
            p.boite(GIVRE,a-18,y+h,31,1)
        p.trait(GIVRE,[(x+s*r*cos(i*.01),y-r*sin(i*.01)) for i in range(22,157) for r in (84,85)])
        p.trait('#fff4d6',[(x+s*61*cos(i*.01),y-61*sin(i*.01)) for i in range(0,157)])
    p.forme(NUIT,[(x-19,y-91),(x+19,y-91),(x+9,y-46),(x-9,y-46)])
    p.forme(FER,[(x-13,y-88),(x+13,y-88),(x+6,y-51),(x-6,y-51)])
    p.boite(OR,x-2,y-83,5,25)
    p.boite('#fff5cc',x-1,y-83,2,19)
    p.boite(NUIT,x-92,-345,36,11)
    p.boite(NUIT,x+56,-345,36,11)
    for a in (x-92,x+56):
        p.boite(ACIER,a,-345,36,3)
        p.boite(GIVRE,a,-346,33,1)
    for i in (-1,1):
        p.boite(OMBRE,x+10*i,y-112,2,22)
        p.boite(EMAIL,x+10*i,y-114,2,3)
    p.boite(GIVRE,x-20,y-93,40,2)


def lisiere(p):
    """Les grandes tiges alourdies de capsules rouillées penchent sous le vent."""
    rng=Random(469)
    for x,y,w in [(0,-40,164),(654,-11,119),(1767,-30,127),(2208,-41,145),
                  (2936,-20,125),(3640,-64,192),(4206,-51,201)]:
        for i in range(28):
            u=x+rng.randrange(-w,w)
            a=abs(u-x)/w
            h=round(13+(1-a)*rng.randrange(31,108))
            v=y+round(69*a*a)+rng.randint(-7,7)
            c=rng.choice(['#0b1425','#101c2d','#111f32'])
            p.forme(c,[(u-55,35),(u-15,v+12),(u,v),(u+8,v+8),(u+17,v+12),(u+44,35)])
            for j in range(2):
                k=rng.random()*.55
                p.forme(c,[(u-5,v+6),(u+k*24,v-12),(u+(k-.22)*h*1.5,v-h*.46),(u+3,v+5)])
            if i%5: continue
            t=rng.uniform(.27,.75)
            b=u+h*t
            a=v-h
            p.trait(c,[(u,v+8),(u+3,a+h*.6),(u+h*t*.48,a+h*.14),(b-6,a),(b-2,a),(b,a+4)],3)
            p.forme(c,[(b-2,a+2),(b+4,a+4),(b+7,a+12),(b+11,a+15),(b-1,a+19),(b,a+12)])
            p.trait('#45516a',[(b-6,a-1),(b-2,a-1),(b+1,a+2)])
            p.trait('#c16248',[(b+2,a+8),(b+5,a+16)],2)
            p.boite('#f2ad71',b+6,a+18,2,2)


def portiques(p):
    # Des suspentes au bord du cadre, à hauteur des anciens câbles aériens.
    for u,v in [(35,-508),(3020,-590)]:
        for dy,sag,w in [(0,99,5),(21,110,2),(22,183,2)]:
            fil(p,(u-250,v-58+dy),(u+428,v-287+dy),sag,'#18273a',w)
        for dx in (-84,58,136,208):
            k=(dx+250)/678
            x=u+dx
            y=round(v-58-229*k+396*k*(1-k))
            p.boite(NUIT,x-2,y-2,5,11)
            p.boite(ACIER,x-1,y,1,7)
            p.trait(NUIT,[(x,y+8),(x+3,y+46)],2)
            p.forme(NUIT,[(x-4,y+41),(x+11,y+40),(x+9,y+68),(x+5,y+76),(x,y+71)])
            p.trait('#974637',[(x+3,y+46),(x+5,y+64)],3)
            p.trait('#e48c58',[(x+3,y+47),(x+4,y+55)])
            p.trait('#728094',[(x-3,y+42),(x-2,y+60)])
            p.boite('#adb7c7',x-4,y+41,9,1)


def bannieres(p):
    # Les couleurs de la ligne sur des lés usés au pied des deux tours.
    for x,y,h in [(105,-144,65),(400,-144,48),(1352,-267,84),(1369,-267,53)]:
        p.boite('#475974',x-3,y-2,19,4)
        p.boite('#d9e7f6',x-3,y-3,19,1)
        p.forme('#865358',[(x,y),(x+12,y),(x+12,y+h-14),(x+18,y+h-6),
                            (x+11,y+h-10),(x+13,y+h),(x+6,y+h-13),(x+4,y+h-8),(x,y+h-17)])
        p.forme('#b06c64',[(x+1,y+1),(x+7,y+1),(x+9,y+h-14),(x+3,y+h-22)])
        p.boite('#e1b395',x+5,y+9,2,13)


def culee(p):
    """Le pivot bas repose sur un pilier maçonné, fretté dans le rocher."""
    for i,y in enumerate(range(-177,80,14)):
        x=1628-min(i,9)
        w=53+min(i,9)*2
        p.boite(NUIT,x,y,w,14)
        p.boite(FER,x+1,y,w-3,13)
        p.boite(ACIER,x+2,y,7,12)
        p.boite(OMBRE,x+w-18,y,16,13)
        p.boite(NUIT,x+14+i%2*18,y,2,13)
        p.boite(ACIER,x+9,y,w-12,1)
    for y in (-181,-147,-86):
        p.boite(NUIT,1621,y,68,10)
        p.boite(ACIER,1623,y+1,64,3)
        p.boite(REFLET,1623,y+1,48,1)
        for x in range(1626,1688,11):
            p.boite(REFLET,x,y+5,2,1)
    p.forme(NUIT,[(1625,-207),(1671,-212),(1690,-190),(1682,-175),(1636,-175)])
    p.forme(FER,[(1628,-205),(1669,-210),(1685,-190),(1680,-182),(1639,-182)])
    moyeu(p,1663,-192,17)
    p.trait(GIVRE,[(1625,-207),(1640,-209),(1652,-208)],2)
