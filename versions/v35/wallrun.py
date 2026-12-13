"""Two alternating wall steps. World-space contact heights are measured
from the approach floor. Local joints are resolved before rasterization."""
from math import sin,cos,radians,hypot,sqrt
import numpy as np
from salto import draw
from backflip import bone,sample

TRACK=[0,3,6,9,12,15,18,21,24,27,30,33,36,39,42,45,48,51,54,57,60,62,64,66,68,69,70,71,72,72]
MS=[14]*len(TRACK)

# phase, pelvis x and height, lean, near arm, far arm, hair, cloth
BODY=np.array([
 [0,-5,27,27, 29,  1,-75,-124,-20,-42],
 [3,-4,28,12, 12,-37,-65,-128,-25,-51],
 [7,-6,29,-4,-57,-115,-12,-68,-36,-60],
 [11,-7,30,-9,-81,-134,26,-18,-44,-63],
 [15,-5,29,-4,-32,-86,-27,-73,-45,-66],
 [19,-6,30,-8, 25,-10,-78,-132,-52,-68],
 [22,-4,32,-10, 4,-44,-75,-124,-56,-71],
 [25,0,34,-8,-38,-92,-54,-112,-61,-78],
 [29,4,36,-8,-56,-107,-43,-102,-68,-83],
],float)

# x, local height. During each push the sole stays fixed in world space.
NEAR=np.array([[0,10,17],[2,13,22],[9,13,-1],[11,8,2],[13,-1,8],
 [15,-4,15],[17,0,23],[19,8,30],[21,13,30],[29,13,20]],float)
FAR=np.array([[0,-24,5],[2,-22,4],[4,-17,9],[6,-10,17],[8,-1,25],
 [10,10,28],[11,13,25],[19,13,1],[21,5,4],[23,-3,10],[26,-4,20],[29,0,25]],float)

def wallrun():
    frames=[]
    for i,rise in enumerate(TRACK):
        _,x,h,lean,e,f,g,j,hair,cape=sample(i,BODY)
        def local(X,Y):
            a=radians(lean)
            return (X-x)*cos(a)+(h-Y)*sin(a),(h-Y)*cos(a)-(X-x)*sin(a)
        def leg(track,plant):
            _,u,v=sample(i,track)
            if plant: u,v=13,plant-rise
            dx,dy=u-x,h-v
            length=hypot(dx,dy)
            # Knee rises toward the face of the wall.
            half=(length*length+14**2-16.5**2)/(2*length)
            lift=sqrt(max(0,14**2-half**2))
            kx=x+(half*dx+lift*dy)/length
            ky=h-(half*dy-lift*dx)/length
            # Open the hip as the free leg swings out toward the next jump.
            if track is NEAR:
                kx=min(12,kx)
                if i>=23:
                    kx=np.interp(i,[23,25,27,29],[12,7,1,-2])
                    ky=np.interp(i,[23,25,27,29],[39,34,29,25])
            if track is FAR and i>=22:
                kx=np.interp(i,[22,24,27,29],[7,1,-8,-10])
                ky=np.interp(i,[22,24,27,29],[24,22,25,30])
            return (*local(kx,ky),*local(u,v))
        front=leg(NEAR,28 if i<=9 else 92 if i>=21 else None)
        back=leg(FAR,58 if 11<=i<=19 else None)
        elbow=bone(-3,-13,e,10)
        far=bone(2,-13,g,10)
        def inside(p):
            xx,yy=p
            ca,sa=cos(radians(lean)),sin(radians(lean))
            over=max(0,x+xx*ca-yy*sa-13)
            return xx-over*ca,yy+over*sa
        elbow=inside(elbow)
        wrist=inside(bone(*elbow,f,10))
        if i>=22:
            elbow=local(np.interp(i,[22,25,29],[-4,-9,-11]),h-9)
            wrist=local(np.interp(i,[22,25,29],[3,-12,-19]),h-6)
        arm=(*elbow,*wrist)
        far=inside(far)
        second=(far,inside(bone(*far,j,10)),inside(bone(*far,j,13)))
        if i>=22:
            second=(local(7, h+6),local(13,116-rise),local(15,119-rise))
        a=np.interp(i,[0,9,13,17,21,29],[-90,-90,-8,8,-90,-90])
        b=np.interp(i,[0,6,11,19,24,29],[0,20,-90,-90,8,28])
        key=(lean,x,37-h,front,back,arm,-lean*.7-24,hair,cape)
        im=draw(key,(hair*.8,hair*.48,26),second_arm=second,
                point=(a-lean,b-lean),narrow=.65)
        im[:,83:]=0
        frames.append(im)
    return frames
