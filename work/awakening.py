"""Réveil de Fury. Conserver la phase des pas et la trajectoire du saut."""
from math import cos,sin,radians,pi,ceil
from hover import Image,np,pal
from salto import draw

# 60 Hz. Bassin, buste, regard, angles des deux bras, cape, trois tangentes des mèches.
REST=[
 (0,54, 7, 0,135,169, 47,-26,34, 3,-14,116),
 (4,57,15,12,120,115, 64,-55,19,  1,16,50),
 (8,59,23,22, 89, 11, 72,-88, 8,-14,-8,24),
 (10,59,22,19,84,-10, 70,-88, 7,-16,-20,2),
 (14,52,-5,-16,132,128,40,-14,31,16, 1,-24),
 (17,48,-12,-23,155,152,23,-4,30,48,33,  5),
 (21,47,-10,-15,163,151,25, 9,40,61,72, 46),
 (26,50,-3,-6,154,148,34, 3,38,36,66,100),
 (32,54, 6, 0,136,163,49,-25,30,4,-6,86),
 (36,54, 7, 0,135,169,47,-26,34,3,-14,116)]
# Puissance du geste, bras, inclinaison de la tête, cape, cheveux.
AIR=[(0,0,131,160,50,-28,0,23,15,24,45),
     (3,.32,101,70,69,-69,10,9,-4,9,37),
     (7,.93,152,152,28,-8,-16,29,25,5,0),
     (10,1,175,164,9,-12,-24,48,51,43,9),
     (14,.86,167,151,18,0,-13,51,46,67,61),
     (19,.32,143,145,38,-8,-4,30,22,48,79),
     (23,0,131,160,50,-28,0,23,15,24,45)]
RUN=[(0,0),(3,.52),(6,1),(10,.92),(15,.47),(20,0)]
def curve(keys,t):
    a=np.asarray(keys,float)
    j=min(len(a)-2,np.searchsorted(a[:,0],t,'right')-1)
    p,b,c,q=a[[max(j-1,0),j,j+1,min(j+2,len(a)-1)]]
    span=c[0]-b[0]
    u=(t-b[0])/span
    return (b+(c-b)*u*u*(3-2*u)+span*u*(1-u)*((1-u)*(c-p)/(c[0]-p[0])-u*(q-b)/(q[0]-b[0])))[1:]

atlas=np.asarray(Image.open('atlas.png').convert('RGBA'))
def lower(i,hip):
    x,y=i%7*160,i//7*112
    cell=atlas[y:y+112,x:x+160]
    Y,X=np.indices((112,160))
    # Écarter les mains et la cape en conservant la taille et la botte haute.
    mask=(Y>=hip-2)&(cell[:,:,3]>0)&((X<78)|(Y>=hip+6))
    if i==95:mask&=~((X<59)&(Y<65))
    legs=np.zeros_like(cell)
    for k in (2,3,8,9,10,11):
        select=mask&(cell==pal[k]).all(-1)
        if k in (8,9,11):select&=(X>=52)&(X<78)
        legs[select]=pal[k]
    return legs

def upper(x,y,a,head,e,f,g,h,cloth,root,mid,tip):
    def reach(start,theta,length):
        r=radians(theta-a)
        return start[0]+length*cos(r),start[1]+length*sin(r)
    elbow=reach((-3,-13),e,10)
    hand=reach(elbow,f,10)
    far=reach((2,-13),g,10)
    wrist=reach(far,h,10)
    pose=(a,x-66,y-57,(0,)*4,(0,)*4,(*elbow,*hand),head-a,root-a,cloth-a)
    return draw(pose,(mid,tip,25),second_arm=(far,wrist,reach(wrist,h,3)),
                point=(0,0),drape=(.91,1.13),leg_art=lambda *args:None)

def sprite(i,t):
    if i==63:
        hip=54
        y,*angles=curve(REST,t)
        body=upper(66,y,*angles)
    elif i<38:
        j=i-26
        hip=y=[64,63,65,64,62,61,62,63,64,65,64,62][j]
        w,=curve(RUN,t)
        swing=cos((j+.4)*pi/6)
        body=upper(66,y,46+18*w,8+14*w,112+56*swing,49+112*swing,
                   112-56*swing,49-112*swing,28+9*w,-10+10*w,-18+18*w,-24+31*w)
    else:
        j=i-95 if i<113 else i-113
        hip=y=([65,63,61,61,61,61,61,62,62,61,59,60] if i<113 else
               [60,60,59,62,63,60,62,61,59,60,61])[j]
        w,e,f,g,h,head,cloth,root,mid,tip=curve(AIR,t)
        lean=([46,45,39,36,36,36,36,31,18,8,6,6] if i<113 else
              [6,6,16,19,18,18,8,8,7,6,6])[j]
        a=lean*(1-w)-12*w
        body=upper(66,y,a,head+lean*.2*(1-w),e,f,g,h,cloth,root,mid,tip)
    legs=np.roll(lower(i,hip),round(y)-hip,axis=0)
    out=pal[body].copy()
    mask=legs[:,:,3]>0
    out[mask]=legs[mask]
    return Image.fromarray(out)

def append(sheet):
    groups=[([63],37),(range(26,38),11),([*range(95,107),*range(113,124)],12)]
    count=sum(len(ids)*n for ids,n in groups)
    out=Image.new('RGBA',(1280,sheet.height+ceil(count/8)*112))
    out.paste(sheet)
    k=0
    for ids,n in groups:
        for i in ids:
            for j in range(n):
                im=sprite(i,j if i==63 else j*2)
                out.paste(im,(k%8*160,sheet.height+k//8*112))
                k+=1
    return out
