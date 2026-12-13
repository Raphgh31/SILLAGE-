"""Backward layout. All angles are unwrapped, relative to the spine.
Interpolate joint angles, preserving bone lengths before pixel snapping.
"""
from salto import draw
from math import sin, cos, radians, atan2, acos, degrees, hypot
import numpy as np

MS=[20]*34
# frame, spine, near/far upper arm and
# forearm (from downward), head, hair root/mid/end, hem, hip height
KEYS=np.array([
 [   0,  13,  22, -15, -50,-118,  -9, -12, -15, -18, -38,  27],
 [   2,  16,  42,  16, -24, -77, -12,  -6, -12, -16, -31,  23],
 [   3,  -1, -20, -64, -68,-124,  -9, -20, -16, -10, -48,  31],
 [   5, -24, -88,-122,-134,-156, -14, -42, -23, -10, -61,  36],
 [   8, -66,-146,-167,-178,-190, -16, -59, -38, -14, -73,  37],
 [  11,-111,-169,-180,-201,-211, -12, -61, -48, -26, -79,  38],
 [  14,-158,-162,-177,-194,-201,  -6, -52, -41, -28, -70,  39],
 [  16,-188,-143,-162,-177,-186,   2, -43, -32, -20, -64,  39],
 [  19,-227,-107,-129,-148,-154,  12, -37, -20, -12, -55,  38],
 [  22,-265, -57, -82,-107,-126,  16, -30, -12,   4, -48,  37],
 [  25,-306,  -6, -39, -65,-100,  -3, -19,  -4,  15, -36,  35],
 [  27,-330,  20,  -8, -52, -91, -21, -10,   8,  23, -24,  31],
 [  29,-325,  38,  12, -47, -90, -26,   3,  17,  26, -20,  22],
 [  31,-340,  37,   1, -56,-107, -17, -10,   2,  18, -34,  26],
 [  33,-354,  18, -17, -48,-114,  -6, -22, -12,   1, -47,  31],
],float)

def sample(i,keys=KEYS):
    times=keys[:,0]
    j=min(len(times)-2,np.searchsorted(times,i,side='right')-1)
    a,b,c,d=keys[[max(0,j-1),j,j+1,min(len(times)-1,j+2)]]
    h=c[0]-b[0]; t=(i-b[0])/h
    return b+(c-b)*t*t*(3-2*t)+h*t*(1-t)*((1-t)*(c-a)/(c[0]-a[0])-t*(d-b)/(d[0]-b[0]))

def bone(x,y,a,length):
    return x-length*sin(radians(a)), y+length*cos(radians(a))

THIGH,SHIN=14,16.5

# Each ankle follows a separate arc relative to the spine. Resolve the
# knee between hip and ankle, so flexion does not swing the foot sideways.
# frame, lead line, lead bend, trailing line, trailing bend, toe extension
LINES=np.array([
 [0,-15,75,10,46, 0],
 [2,-13,95,13,66, 0],
 [3, -7,48,19,37, 4],
 [5,  3,21,25,29,29],
 [8, 11,13,34,32,41],
 [11,11,17,36,39,43],
 [14, 6,23,29,36,45],
 [17,-10,28,12,26,44],
 [20,-33,22,-11,15,40],
 [22,-40,14,-20,19,37],
 [24,-39,12,-19,27,30],
 [26,-36,25,-20,31,11],
 [27,-36,38,-21,36,0],
],float)

def flex(line,k):
    return line-degrees(atan2(SHIN*sin(radians(k)),THIGH+SHIN*cos(radians(k))))

def backflip():
    frames=[]
    for i in range(len(MS)):
        _,angle,e,f,g,h,nod,hair,bend,tip,cape,height=sample(i)
        # Open the arms around the head, stagger the two wrists.
        spread=np.interp(i,[4,8,11,14,16,19,23],[0,.55,1,1,.75,.35,0])
        e+=spread*41; f+=spread*36
        g-=spread*19; h-=spread*28
        cape+=np.interp(i,[3,7,10,14,19],[0,19,31,24,0])
        _,lead,b,trail,d,extension=sample(min(27,i),LINES)
        a,c=flex(lead,b),flex(trail,d)
        def leg(t,k):
            knee=bone(0,0,t,THIGH)
            return (*knee,*bone(*knee,t+k,SHIN))
        # Fix the leading ankle in world space while the hips sink.
        # Solve the two bone triangle for a forward-facing knee.
        if i<=3 or i>=27:
            depth=([24,22,21,26.5][i] if i<=3 else
                   [28.5,25,22,22.5,24.5,26,27.5][i-27])
            def planted(x):
                r=hypot(x,depth)
                k=degrees(acos((r*r-THIGH**2-SHIN**2)/(2*THIGH*SHIN)))
                t=degrees(atan2(-x,depth)-atan2(SHIN*sin(radians(k)),THIGH+SHIN*cos(radians(k))))
                return t-angle+(0 if i<=3 else -360),k
            a,b=planted(3)
            c,d=planted(-9 if i<=3 else [-5,-9,-11,-11,-11,-10,-9][i-27])
        # Blend from flat soles to a pointed instep aligned with each shin.
        weight=np.interp(i,[3,5,7,23,25,27],[0,.8,1,1,.71,0])
        feet=tuple((1-weight)*(-angle-360*round(-angle/360))+weight*(axis+extension)
                   for axis in (a+b,c+d))
        elbow=bone(-3,-13,e,10)
        arm=(*elbow,*bone(*elbow,f,10))
        far=bone(2,-13,g,10)
        key=(angle,0,37-height,leg(a,b),leg(c,d),arm,nod,hair,cape)
        im=draw(key,(angle+bend,angle+tip,26),second_arm=(far,bone(*far,h,10),bone(*far,h,13)),point=feet)
        # Match the soles to the floor at takeoff and compression.
        if i<=3 or i>=27:
            dy=93-np.where(im==2)[0].max()
            im=np.roll(im,dy,axis=0)
        frames.append(im)
    return frames
