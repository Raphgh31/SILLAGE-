"""Saut sur place. Découpes de l'atlas d'origine, sans rotation ni lissage."""
import numpy as np
from hover import src

FLIGHT = 18
Y,X = np.indices(src[0].shape)

def shift(a,x=0,y=0):
    return np.roll(a,(y,x),(0,1))

def over(a,b):
    return np.where(b,b,a)

def torso(i):
    f=src[i].copy()
    if i==57:
        f[(X>=74)&(Y>=70)&~np.isin(f,[4,5])]=0
        f=shift(f,-3,-14)
        f[(Y>=62)&(X>=61)&np.isin(f,[4,5])]=0
        f[(Y>=66)&(X>=58)&np.isin(f,[4,5])]=0
        return f
    if i in (0,1,2,3,4,58):
        f[(Y>=59)&~np.isin(f,[4,5,10])]=0
        f[(Y>=61)&(X>=55)]=0
        return shift(f,1)
    if i in (9,10):
        f[(Y>=58)&~np.isin(f,[4,5,1])]=0
        f[58:60,64:70]=10
    f[Y>=60]=0
    return f

def legs(i):
    if i==6:
        # Raccord du short sous le vêtement.
        return np.where(Y>=58,src[6],0)
    return np.where(Y>=60,src[i],0)

def tuck(i,dx,dy,knee=0,back_pose=5,rise=0):
    # La jambe arrière vient de la pose 5 ou 6. Le genou avant suit son propre arc.
    back=np.where((Y>=60)&(X<68)&~((Y>=72)&(src[5]==2)),src[5],0)
    if back_pose==6:
        back=np.where((Y>=60)&(X<np.where(Y<71,71,65))&(Y<=82),src[6],0)
    back=shift(back,knee,rise)
    front=src[i]
    if i==30:
        mask=(Y>=61)&(X>=np.where(Y<73,67,59))&~((Y<=66)&(X>=79))
    elif i==36:
        mask=(Y>=61)&(X>=np.where(Y<74,63,59))
    elif i==25:
        mask=(Y>=65)&(X>=np.where(Y<73,70,64))
    front=shift(np.where(mask,front,0),dx,dy)
    if i==36:
        # Le mollet de la pose 36 passe dans le plan ombré.
        front[(front==3)&(Y>=69+dy)&(X<76+dx)]=2
    # Short de la pose 36 pour refermer la couture, par-dessus la hanche.
    waist=np.where((Y>=60)&(src[36]==10),src[36],0)
    waist[59:62,65:74]=10
    if i==25:waist[59:62,71:76]=10
    return over(over(waist,front),back)

def original(i,x=0,y=0):
    return shift(src[i],x,y)

def pair(i,j,x=0,y=0):
    bottom=legs(j) if isinstance(j,int) else j
    top=torso(i)
    if i==57:
        return shift(over(top,bottom),x,y)
    return shift(over(bottom,top),x,y)

def plant(f,deep=False):
    # Le pied éclairé et le genou se plient, la pointe reste au même pixel.
    foot=original(8,-1,1)
    if deep:
        f[79:86,65:]=0
        f[79:86,69:75]=foot[79:86,69:75]
        f[78:80,69:75]=2
        f[74,69]=0
    f[82:,67:]=foot[82:,67:]
    f[86:]=foot[86:]
    return f

def vertical_jump():
    # Talon sous le bassin, repli progressif, puis genou haut au sommet.
    a=tuck(30,3,1,-1,6)
    b=tuck(36,3,-1,3)
    c=tuck(25,3,-5,5,5,-1)
    d=tuck(25,3,-7,-2,6,-2)
    return [
        original(9),original(10),
        pair(57,6,0,-1),pair(57,a,0,-1),
        pair(58,tuck(30,2,-1,4),-2,-1),pair(0,b,-3),
        pair(1,c,-4),pair(2,d,-4),pair(3,tuck(25,3,-8,-1,6,-3),-4),
        pair(4,d,-3),pair(4,c,-3,1),pair(5,b,-2,1),
        pair(5,tuck(30,2,-1,4),-2,1),pair(6,a,-2,1),original(6,-2,1),
        original(7,-2,1),pair(7,8,-2,1),original(8,-1,1),
        plant(original(9,-1,1)),plant(pair(10,7,0,2)),plant(pair(9,6,0,3),True),
        plant(pair(8,7,0,2)),original(8,0,-1),original(8,0,-3),
    ]

# Repères du lecteur, indices à partir de zéro. Premier indice = buste,
# suivants = jambes. Pour les poses entières, un seul indice suffit.
SOURCES = [
    [9],[10],[57,6],[57,6,30],[58,5,30],[0,5,36],
    [1,5,25],[2,6,25],[3,6,25],[4,6,25],[4,5,25],[5,5,36],
    [5,5,30],[6,6,30],[6],[7],[7,8],[8],
    [9,9,8],[10,7,8],[9,6,8],[8,7,8],[8],[8],
]
