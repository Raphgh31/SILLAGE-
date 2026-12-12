"""Saut vertical, à la grille de la salle. Coordonnées locales avant décalage du bassin."""
import numpy as np
from hover import idle
from math import pi

# (genou arrière, cheville arrière), (genou avant, cheville avant),
# hauteur du bassin (+ vers le bas), inclinaison, main, pointe des cheveux, ourlet.
# La jambe éclairée se replie pendant que la jambe d'ombre finit sa poussée.
KEYS = [
 ((68,70,62,78), (74,72,72,86),  0,0, 0, 0,  0),
 ((67,72,61,81), (73,73,71,87),  0,0,-1, 2,  4),
 ((65,73,60,84), (73,73,70,87), -1,0,-2, 4,  9),
 ((64,74,60,86), (74,72,69,86), -1,0,-3, 5, 14),
 ((64,74,61,86), (76,70,69,84), -1,0,-4, 6, 18),
 ((64,74,61,86), (77,68,70,81), -1,0,-4, 6, 20),
 ((64,74,60,86), (78,66,71,79),  0,0,-4, 5, 20),
 ((65,73,59,85), (79,64,72,77),  0,1,-3, 4, 18),
 ((65,73,58,84), (79,63,72,76),  0,1,-2, 3, 15),
 ((65,72,57,83), (79,63,72,76),  0,1,-1, 1, 11),
 ((65,72,57,83), (79,64,72,77),  0,1, 0,-1,  6),
 ((65,72,58,84), (78,66,71,79),  0,1, 1,-3,  1),
 ((65,73,59,85), (77,68,70,81),  0,0, 2,-5, -4),
 ((65,74,60,86), (76,70,69,83),  0,0, 2,-7, -7),
 ((64,74,60,87), (75,71,69,85),  0,0, 2,-8,-10),
 ((64,74,60,87), (74,72,70,86),  0,0, 1,-9,-11),
 ((64,74,60,87), (73,73,71,87),  0,0, 0,-9,-12),
 ((64,74,60,87), (73,73,71,87),  0,1,-1,-8,-11),
 # Réception sans déplacement. Les semelles restent au niveau 93.
 ((65,74,60,89), (74,73,71,89),  0,2,-1,-7, -8),
 ((68,72,60,85), (77,72,71,85),  4,4, 0,-4, -3),
 ((69,71,60,83), (79,71,71,83),  6,5, 2, 1,  4),
 ((68,71,61,81), (77,72,72,84),  3,3, 2, 4,  8),
 ((68,70,62,79), (75,72,72,86),  0,1, 1, 3,  5),
 ((68,70,63,78), (74,72,72,86), -3,0, 0, 1,  1),
]
FLIGHT = 18
# Lift removed from idle(0) so its torso, grip and fringe line up at the seam.
REF = np.roll(idle(0),5,axis=0)
Y,X=np.indices(REF.shape)
def stroke(a, points, c):
    """Fill tapered pixel clusters through the joint centres, no antialiasing."""
    for (x,y,r),(u,v,s) in zip(points,points[1:]):
        t=np.clip(((X-x)*(u-x)+(Y-y)*(v-y))/((u-x)**2+(v-y)**2),0,1)
        a[(X-x-(u-x)*t)**2+(Y-y-(v-y)*t)**2 <= (r+(s-r)*t)**2]=c

def leg(a,j,near,contact):
    x,y,u,v=j
    hip=66 if near else 64
    light=3 if near else 2
    # Calf, narrow ankle, heel and pointed toe. The sole rolls flat at contact.
    stroke(a,[(x,y,3.05),(x+.38*(u-x)-.35,y+.38*(v-y),2.96),(u,v,2.08)],2)
    if contact:
        boot=['2222','22222','222222','22 22222','22  22222']
    else:
        boot=['22222','222222','2 2222','  22222','   2222','    222','    22']
    for dy,row in enumerate(boot):
        for dx,p in enumerate(row):
            if p!=' ':a[v+dy,u-2+dx]=2
    if not near:
        stroke(a,[(u,v-1,1.5),(u+1,v+2,1.42)],3)
    # Shorts, exposed thigh, then the asymmetric high edge of the boot.
    def at(t,r):return (hip+(x-hip)*t,60+(y-60)*t,r)
    stroke(a,[at(0,4.2),at(.37,4.1)],10)
    stroke(a,[at(.36,4.05),at(.66,3.78)],8 if near else 9)
    stroke(a,[at(.65,3.76),at(.88,3.6),at(1,3.05)],light)
    if near:
        stroke(a,[(x+.4,y,2.77),(x+.32*(u-x)+.65,y+.32*(v-y),2.18)],3)

def vertical(i):
    back,front,offset,lean,hand,hair,hem=KEYS[i]
    a=np.zeros_like(REF)
    # Back panel of the coat pivots at the shoulder and streams down on ascent.
    for x in range(41,63):
        k=min(1,(62-x)/21)
        wave=2.6*np.sin(np.pi*k)*(hem/12)+1.5*np.sin(np.pi*k*2)*np.sin(.6*i)
        top=round(43-2*k+hem*k**1.5+wave)
        bot=round(55-11*k**3+hem*k**1.5+wave)
        a[top:bot+1,x]=4
        a[top:top+round((bot-top+1)*(k**2)),x]=5
    grounded=18<=i<=20
    leg(a,back,False,grounded)
    leg(a,front,True,grounded)
    # Keep both hands attached. Only the elbow-to-wrist angle changes.
    for x in range(49,87):
        for y in range(43,60):
            c=REF[y,x]
            if not c or (x<56 and c in (4,5,6,7)):continue
            if x<61 and y==58 and c in (4,5):continue
            dy=round(hand*min(1,max(0,(x-70)/6))) if y>=47 else 0
            a[y+dy,x]=c
    # Face and crown travel together. The ends lift past the apex with a delay.
    for x in range(47,82):
        k=max(0,(65-x)/17)
        dy=round(hair*k**1.5 + 2.2*np.sin(k*pi)*np.sin(i*.48-1))
        for y in range(18,46):
            c=REF[y,x]
            if not c or (y>=43 and c not in (6,7)):continue
            if x>73 and (y>=40 or x>=77):continue
            if y<29 and x >= 58 and hair<0:continue
            a[y+dy,x]=c
    # The loose end curls up past the cheek and never separates from the fringe.
    for j in range(7):
        y=42+round((min(hair*.46,2)-3)*(j/6)**2)
        a[min(y,42):max(y+1,43+round((min(hair*.46,2)-3)*(max(0,j-1)/6)**2)),73+j]=7
        if j<6:a[y,74+j]=7
    # A thin lock picks up the updraft behind the crown.
    if hair<-2:
        t=(-hair-2)/7
        root=28+round(hair*.52+2*np.sin(i*.48-1))
        for j in range(1,round(10*t)+2):
            u=54+round(.05*j*j)
            y=root-j
            a[y,u-2:u+max(1,3-j//4)]=7
        if t>.5:
            for j in range(round(6*t)):
                a[root-j+1,51-round(j*.35):53-round(j*.35)]=6 if j<3 else 7
    for y in range(60):
        dx=round(lean*min(1,(60-y)/24))
        if dx:a[y]=np.roll(a[y],dx)
    return np.roll(a,offset,axis=0)

def vertical_jump():
    return [vertical(i) for i in range(len(KEYS))]
