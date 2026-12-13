"""Backward layout. All angles are unwrapped, relative to the spine.
Interpolate joint angles, preserving bone lengths before pixel snapping.
"""
from salto import draw
from math import sin, cos, radians, atan2, acos, degrees, hypot
import numpy as np

# Separate the grounded load, ballistic flight and landing. Sample joints
# before rasterization at nearly 60 Hz. Keep contacts at 100 and 540 ms.
TIMES=[round(start+span*i/count) for start,span,count in
       [(0,100,6),(100,440,26),(540,140,8)] for i in range(count)]
MS=np.diff(TIMES+[680]).tolist()
# frame, spine, near/far upper arm and
# forearm (from downward), head, hair root/mid/end, hem, hip height
KEYS=np.array([
 [0, 12, 32,  1,-36,-95,-10,-14,-13,-15,-40,29],
 [2, 46, 77, 89, 49, 80,-28,-28,-20,-12,-30,21],
 [3, 54, 80, 95, 62, 96,-32,-34,-23,-10,-28,19],
 [4, 33, 38,  9,  1,-42,-23,-25,-14,-10,-38,24],
 [5,  4,-44,-83,-78,-119,-10,-18,-12,-7,-51,32],
 [7,-30,-96,-126,-127,-162,-13,-36,-23,-10,-57,35],
 [9,-68,-137,-134,-105,-90,-21,-48,-32,-13,-62,36],
 [11,-104,-124,-127,-133,-147,-18,-54,-40,-20,-65,37],
 [13,-135,-119,-130,-165,-184,-12,-55,-43,-26,-68,38],
 [16,-170,-116,-134,-194,-211, -3,-51,-41,-30,-68,38],
 [18,-191,-107,-125,-190,-202,  4,-42,-31,-21,-61,38],
 [20,-216,-92,-113,-159,-173, 12,-37,-20,-12,-55,38],
 [22,-248,-56,-81,-116,-143, 15,-30,-12,4,-48,37],
 [25,-303, -6,-39,-65,-100,-3,-19,-4,15,-36,35],
 [27,-330, 20,-8,-52,-91,-21,-10,8,23,-24,31],
 [29,-320, 38,12,-47,-90,-26,3,17,26,-20,22],
 [31,-340,37,1,-56,-107,-17,-10,2,18,-34,26],
 [33,-354,18,-17,-48,-114,-6,-22,-12,1,-47,31],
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
 [5,-11,53,18,28, 0],
 [6,  0,58,27,19,19],
 [7,  8,86,40,13,31],
 [9, 36,125,65, 9,43],
 [11,34,98,63,14,45],
 [13,17,54,46,22,44],
 [16, -3,20,20,24,44],
 [18,-15,17, 7,28,43],
 [20,-30,19,-9,24,41],
 [22,-40,14,-20,19,37],
 [24,-39,12,-19,27,30],
 [26,-36,25,-20,31,11],
 [27,-36,38,-21,36,0],
],float)

def flex(line,k):
    return line-degrees(atan2(SHIN*sin(radians(k)),THIGH+SHIN*cos(radians(k))))

def backflip():
    frames=[]
    for ms in TIMES:
        i=ms/20
        _,angle,e,f,g,h,nod,hair,bend,tip,cape,height=sample(i)
        # The free knee leads while the other foot finishes pushing.
        _,lead,b,trail,d,extension=sample(max(5,min(27,i)),LINES)
        shift=np.interp(i,[0,2,3,4,5,6],[0,-4,-5,-3,0,0])
        arch=np.interp(i,[5,7,9,11,14,17],[0,.58,1,.9,.42,0])
        a,c=flex(lead,b),flex(trail,d)
        def leg(t,k):
            knee=bone(0,0,t,THIGH)
            return (*knee,*bone(*knee,t+k,SHIN))
        # Fix the leading ankle in world space while the hips sink.
        # Solve the two bone triangle for a forward-facing knee.
        if i<=5 or i>=27:
            depth=(np.interp(i,range(6),[25,20,16,15,20,28]) if i<=5 else
                   np.interp(i,range(27,34),[28.5,25,22,22.5,24.5,26,27.5]))
            def planted(x):
                r=hypot(x,depth)
                k=degrees(acos((r*r-THIGH**2-SHIN**2)/(2*THIGH*SHIN)))
                t=degrees(atan2(-x,depth)-atan2(SHIN*sin(radians(k)),THIGH+SHIN*cos(radians(k))))
                return t-angle+(0 if i<=5 else -360),k
            a,b=planted((5 if i<=5 else 3)-shift)
            c,d=planted(-11-shift if i<=5 else np.interp(i,range(27,34),[-5,-9,-11,-11,-11,-10,-9]))
        # Blend from flat soles to a pointed instep aligned with each shin.
        weight=np.interp(i,[5,7,9,23,25,27],[0,.8,1,1,.71,0])
        feet=tuple((1-weight)*(-angle-360*round(-angle/360))+weight*(axis+extension)
                   for axis in (a+b,c+d))
        elbow=bone(-3,-13,e,10)
        arm=(*elbow,*bone(*elbow,f,10))
        far=bone(2,-13,g,10)
        key=(angle,shift,37-height,leg(a,b),leg(c,d),arm,nod,hair,cape)
        im=draw(key,(angle+bend,angle+tip,26),second_arm=(far,bone(*far,h,10),bone(*far,h,13)),point=feet,arch=arch)
        # Match the soles to the floor at takeoff and compression.
        if i<=5 or i>=27:
            dy=93-np.where(im==2)[0].max()
            im=np.roll(im,dy,axis=0)
        frames.append(im)
    return frames
