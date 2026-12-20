"""V72. Freinage depuis le repos, clés à 60 images/s dans le repère du sprite."""
from math import cos,sin,radians
from feline import joint,landing_leg
from hover import np,Image,pal
from salto import draw

# temps, bassin, buste, tête, chevilles avant et arrière, angles des bottes,
# poignet, bras éloigné, cape, racine, milieu et pointe des cheveux
keys=np.array([
 (0,66,61,52,15, 73,82,43,87,20,13, 75,65,151,175, 16,-5,-9,-7),
 (1,65,64,43,11, 81,85,46,87,6,12, 77,64,157,178, 15,-7,-13,-10),
 (3,63,69,26,6, 85,89,47,87,-6,9, 80,62,165,184, 12,-9,-16,-13),
 (5,62,71,20,5, 85,89,46,88,-4,0, 81,63,156,180, 9,-6,-10,-20),
 (7,62,71,18,3, 85,89,46,88,-2,0, 80,64,142,166, 12,0,2,-12),
 (9,63,69,15,1, 85,89,48,88,0,4, 79,62,126,150, 18,9,15,5),
 (11,65,64,10,0, 81,86,52,86,12,20, 77,58,112,151, 24,13,22,22),
 (13,66,58,6,0, 75,84,58,81,32,44, 80,52,117,150, 35,1,16,42),
 (15,66,54,4,0, 71,82,60,75,56,70, 82,48,130,158, 39,-13,28,106)
],float)

def frame(i):
    _,x,y,a,head,u,v,m,n,h,k,wx,wy,e,f,cloth,root,mid,tip=[np.interp(i,keys[:,0],col) for col in keys.T]
    C,S=cos(radians(a)),sin(radians(a))
    def local(X,Y):
        return (X-x)*C+(Y-y)*S,(Y-y)*C-(X-x)*S
    def leg(X,Y):
        return (*local(*joint(x,y,X,Y,15,1)),*local(X,Y))
    def extend(start,deg,r):
        return start[0]+r*cos(radians(deg-a)),start[1]+r*sin(radians(deg-a))
    elbow=joint(x-3*C+13*S,y-3*S-13*C,wx,wy,10,-1)
    far=extend((2,-13),e,10)
    wrist=extend(far,f,10)
    pose=(a,x-66,y-57,leg(u,v),leg(m,n),(*local(*elbow),*local(wx,wy)),head-a,root-a,cloth-a)
    cell=draw(pose,(mid,tip,np.interp(i,[0,10,15],[25,25,19])),second_arm=(far,wrist,extend(wrist,f,3)),
              point=(h-a,k-a),leg_art=landing_leg,drape=(.86,1.12))
    cell[94:]=0
    return Image.fromarray(pal[cell])

def append(sheet):
    out=Image.new('RGBA',(1280,sheet.height+224))
    out.paste(sheet)
    for i in range(16):
        out.paste(frame(i),(160*(i%8),sheet.height+112*(i//8)))
    return out
