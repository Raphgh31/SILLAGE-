"""Trois études d'architecture indépendantes du jeu.

Après la peinture des plans, lancer python work/vallee/etudes.py planche.png.
"""
import math
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from peindre import Plan, DOSSIER, R, cable, cercle, couronne, tour, viaduc, bruit

N = '#293c58'
O = '#435a78'
M = '#627f9e'
J = '#9db6cb'
B = '#e9f4f9'
RUBIS = '#ca5942'


def galerie(p,x,y,w):
    p.boite(N,x,y,w,6)
    p.boite(J,x,y+1,w,1)
    p.boite(B,x-1,y-2,w+2,2)
    for u in range(x+2,x+w-5,8):
        p.trait(O,[(u,y),(u,y-8),(u+8,y-8)])
        p.trait(O,[(u,y+6),(u+7,y+13),(u+8,y+13)])


def aiguilles(p,x,y,n):
    for i in range(n):
        u=x+(i-n//2)*11
        h=R.randint(14,32)
        p.boite(N,u,y-h,2,h)
        p.boite(J,u+1,y-h+6,1,h-8)
        p.boite(RUBIS,u,y-h-1,2,2)


def funiculaire(p):
    # Gare à mâchoires sur la falaise, cabine accrochée aux deux porteurs.
    tour(p,373,409,63,247,.47)
    for i in (0,5,10):
        cable(p,M,(65,115+i),(384,172+i),24)
    tour(p,78,402,76,254,.09)
    p.forme(O,[(33,190),(36,122),(73,88),(154,88),(176,117),(176,164),(103,204)])
    p.forme(M,[(68,96),(150,96),(166,114),(78,114),(78,165),(54,188),(44,167),(44,119)])
    p.boite(N,81,118,95,33)
    for i in range(10):
        p.boite(J if i<6 else M,83+9*i,122,6,25)
        p.boite(B,83+9*i,122,1,25)
    for i in range(3):
        p.trait(N,[(60+i*13,211),(168+i*8,148)],5)
    galerie(p,23,151,172)
    galerie(p,55,89,101)
    aiguilles(p,99,87,4)
    for r,c,w in [(28,N,6),(26,J,2),(21,O,3),(7,N,7)]:
        cercle(p,53,128,r,c,[(0,360)],w)
    for t in range(0,360,45):
        p.trait(N,[(53,128),(53+24*math.cos(math.radians(t)),128+24*math.sin(math.radians(t)))],2)
    # Suspente et bogies
    p.trait(N,[(240,172),(250,204),(267,177)],4)
    p.boite(N,231,169,17,5)
    p.boite(N,259,173,16,5)
    p.boite(O,250,184,4,22)
    p.forme(N,[(220,202),(284,202),(280,239),(272,246),(229,246),(222,240)])
    p.boite(M,224,208,55,23)
    for i in range(5):
        p.boite('#d8e6e9',226+i*11,210,8,17)
        p.boite(J,227+i*11,220,7,7)
    p.boite(RUBIS,224,233,54,4)
    p.boite(B,218,200,69,3)
    p.boite(J,226,242,48,1)
    for i in range(2):
        cable(p,O,(-50,269+i*5),(78,197+i*5),32)


def observatoire(p):
    # Deux berceaux supportent la monture de l'astrolabe.
    tour(p,81,407,46,184,.42)
    tour(p,316,417,44,206,.36)
    couronne(p,193,137,109)
    tour(p,193,436,97,209,.17)
    for d in (-1,1):
        x=193+d*95
        p.forme(O,[(x-24,282),(x-10,134),(x+9,134),(x+24,282)])
        p.boite(J,x-6,138,4,111)
        galerie(p,x-23,209,46)
        for i in range(3):
            cable(p,O,(x,151),(x+121*d,215+i*7),44)
    for r,c,w in [(96,N,8),(98,J,2),(90,O,3),(71,M,4),(67,J,1),(57,O,1)]:
        cercle(p,193,137,r,c,[(0,360)],w)
    for i in range(60):
        a,b = math.cos(i*math.pi/30),math.sin(i*math.pi/30)
        p.trait(O,[(193+a*r,137+b*r) for r in (90,76 if i%5==0 else 85)],2 if i%5==0 else 1)
    for i in (-1,1):
        p.trait(N,[(193+65*i,72),(193-65*i,202)],4)
        p.trait(J,[(193+65*i,72),(193-65*i,202)])
    p.trait(O,[(101,137),(285,137)],4)
    for r,c,w in [(31,N,9),(28,J,3),(21,M,11),(12,B,2),(8,RUBIS,8)]:
        cercle(p,193,137,r,c,[(0,360)],w)
    for u in (98,288):
        p.boite(N,u-8,127,17,21)
        p.boite(J,u-6,128,12,2)
        p.boite(RUBIS,u-2,136,4,4)
    galerie(p,74,249,238)
    viaduc(p,-30,308,12)


def orgue(p):
    # Un transept, un chœur ouvert et des tubes de trois hauteurs.
    viaduc(p,-20,281,11)
    for x,h in [(32,189),(338,224),(127,273),(262,306)]:
        tour(p,x,424,30,h,.42)
    for i,x in enumerate((73,115,157,199,241,283,325)):
        t=[174,131,84,66,100,148,185][i]
        p.forme(O,[(x-30,414),(x-14,t+41),(x-10,t),(x+11,t),(x+20,t+88),(x+24,414)])
        p.boite(M,x-8,t,14,271)
        p.boite(J,x-8,t,3,242)
        p.boite(N,x+5,t+8,4,220)
        p.boite(B,x-11,t-2,24,2)
        p.boite(N,x-12,t,25,5)
        p.boite(O,x-5,t-14,11,14)
        p.boite(B,x-5,t-16,11,2)
        p.boite(RUBIS,x-2,t-10,4,6)
        for v in range(t+31,340,43):
            p.boite(N,x-13,v,28,4)
            p.boite(J,x-13,v-1,28,1)
        if i not in (0,6):
            cable(p,N,(x,t+15),(x-42,t+54),21)
    for x in (94,136,178,220,262,304):
        for r,c,w in [(21,N,7),(23,J,2),(16,O,3)]:
            cercle(p,x,225,r,c,[(180,360)],w)
        p.trait(N,[(x,212),(x,245)])
        p.boite(O,x-3,241,7,15)
        p.boite(RUBIS,x-1,255,3,3)
    galerie(p,51,268,298)
    galerie(p,113,179,174)
    aiguilles(p,199,52,1)
    for x in (39,363):
        for d in (0,5):
            p.trait(O,[(x+d,374),(x+d,251),(x+(34 if x<200 else -34)+d,218)],3)


def vignette(fn,i):
    p=Plan('étude',0,0,390,382)
    for nom,x,y in [('ciel',376,116),('loin',95+340*i,155),('chaine',192+408*i,166)]:
        p.im.alpha_composite(Image.open(DOSSIER/(nom+'.png')),(-x,-y))
    fn(p)
    y,x=np.mgrid[:382,:390]
    a=np.asarray(p.im).copy()
    voile=np.clip((y-224)/149+.07*bruit(x/66,y/9,30+i),0,1)**1.5
    a[:,:,:3]=a[:,:,:3]*(1-voile[:,:,None])+np.array([223,234,244])*voile[:,:,None]
    p.im.paste(Image.fromarray(a))
    for j in range(265):
        u,v=R.randrange(390),R.randrange(382)
        p.boite(B,u,v,1+(j%5==0),1+(j%5==0))
    return p.im.resize((780,764),Image.Resampling.NEAREST)


def planche(chemin):
    R.seed(441)
    base=Image.new('RGB',(2520,1100),'#101d2e')
    d=ImageDraw.Draw(base)
    def police(n,fonte='DejaVuSans'):
        return ImageFont.truetype(str(DOSSIER.parents[1]/'polices'/(fonte+'.ttf')),n)
    d.text((62,38),'S I L L A G E     /     V A L L É E   D E S   D O R M E U R S',font=police(20),fill=J)
    d.text((60,76),'Études d’architecture',font=police(54,'DejaVuSans-Bold'),fill=B)
    d.text((2454,113),'V 8     •     É T U D E S   H O R S   J E U',anchor='ra',font=police(20),fill=J)
    for i,(fn,nom) in enumerate([(funiculaire,'La gare du vide'),(observatoire,'L’astrolabe'),(orgue,'L’orgue des vents')]):
        x=60+i*810
        base.paste(vignette(fn,i),(x,184))
        d.text((x,992),f'0{i+1}',font=police(26,'DejaVuSansMono'),fill='#ed9674')
        d.text((x+64,984),nom,font=police(36),fill=B)
    base.save(chemin)


if __name__=='__main__':
    planche(sys.argv[1])
