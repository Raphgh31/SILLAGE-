"""Backward layout. All angles are unwrapped, relative to the spine.
Interpolate joint angles, preserving bone lengths before pixel snapping.
"""
from salto import draw
from math import sin, cos, radians, atan2, acos, degrees, hypot
import numpy as np

MS=[20]*34
# frame, spine, near/far thigh and knee flexion, near/far upper arm and
# forearm (from downward), head, hair root/mid/end, hem, toe, hip height
KEYS=np.array([
 [0,  13,-55,74,-12,41,   22,-15,-50,-118,  -9,-12,-15,-18,-38,0,27],
 [2,  16,-67,96,-22,62,   42, 16,-24, -77, -12, -6,-12,-16,-31,0,23],
 [3,  -1,-25,38,  6,20,  -20,-64,-68,-124,  -9,-20,-16,-10,-48,8,31],
 [5, -24,  6, 8, 24, 4,  -88,-122,-134,-156,-14,-42,-23,-10,-61,24,36],
 [8, -66, 14, 4, 36, 3, -146,-167,-178,-190,-16,-59,-38,-14,-73,34,37],
 [11,-111,12, 3, 39, 3, -169,-180,-201,-211,-12,-61,-48,-26,-79,38,38],
 [14,-158, 6, 3, 33, 2, -162,-177,-194,-201, -6,-52,-41,-28,-70,38,39],
 [16,-188,-6, 3, 21, 2, -143,-162,-177,-186,  2,-43,-32,-20,-64,38,39],
 [19,-227,-32,4, -7, 4, -107,-129,-148,-154, 12,-37,-20,-12,-55,34,38],
 [22,-265,-46,6,-23, 8,  -57,-82,-107,-126, 16,-30,-12,  4,-48,28,37],
 [25,-306,-42,8,-20,12,   -6,-39, -65,-100, -3,-19, -4, 15,-36,16,35],
 [27,-330,-52,32,-21,25,  20, -8, -52,-91, -21,-10,  8, 23,-24,0,31],
 [29,-325,-84,92,-34,61,  38, 12, -47,-90, -26,  3, 17, 26,-20,0,22],
 [31,-340,-64,74,-20,44,  37,  1, -56,-107,-17,-10,  2, 18,-34,0,26],
 [33,-354,-34,40, -2,22,  18,-17, -48,-114, -6,-22,-12,  1,-47,0,31],
],float)

def sample(i):
    times=KEYS[:,0]
    j=min(len(times)-2,np.searchsorted(times,i,side='right')-1)
    a,b,c,d=KEYS[[max(0,j-1),j,j+1,min(len(times)-1,j+2)]]
    h=c[0]-b[0]; t=(i-b[0])/h
    return b+(c-b)*t*t*(3-2*t)+h*t*(1-t)*((1-t)*(c-a)/(c[0]-a[0])-t*(d-b)/(d[0]-b[0]))

def bone(x,y,a,length):
    return x-length*sin(radians(a)), y+length*cos(radians(a))

def backflip():
    frames=[]
    for i in range(len(MS)):
        _,angle,a,b,c,d,e,f,g,h,nod,hair,bend,tip,cape,toe,height=sample(i)
        # Open the arms around the head, stagger the two wrists.
        spread=np.interp(i,[4,8,11,14,16,19,23],[0,.55,1,1,.75,.35,0])
        e+=spread*41; f+=spread*36
        g-=spread*19; h-=spread*28
        cape+=np.interp(i,[3,7,10,14,19],[0,19,31,24,0])
        def leg(t,k):
            knee=bone(0,0,t,13)
            return (*knee,*bone(*knee,t+k,15))
        # Fix the leading ankle in world space while the hips sink.
        # Solve the two bone triangle for a forward-facing knee.
        if i>=27:
            depth=[27.5,24,21,21.5,23,25,26][i-27]
            def planted(x):
                r=hypot(x,depth)
                k=degrees(acos((r*r-13**2-15**2)/(2*13*15)))
                t=degrees(atan2(-x,depth)-atan2(15*sin(radians(k)),13+15*cos(radians(k))))
                return t-angle-360,k
            a,b=planted(3)
            c,d=planted([-4,-9,-11,-11,-11,-10,-9][i-27])
        elbow=bone(-3,-13,e,10)
        arm=(*elbow,*bone(*elbow,f,10))
        far=bone(2,-13,g,10)
        key=(angle,0,37-height,leg(a,b),leg(c,d),arm,nod,hair,cape)
        im=draw(key,(angle+bend,angle+tip,26),second_arm=(far,bone(*far,h,10),bone(*far,h,13)),point=toe)
        # Match the soles to the floor at takeoff and compression.
        if i<=3 or i>=27:
            dy=93-np.where(im==2)[0].max()
            im=np.roll(im,dy,axis=0)
        frames.append(im)
    return frames
