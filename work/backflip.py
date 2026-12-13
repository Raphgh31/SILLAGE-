"""Backward layout. All angles are unwrapped, relative to the spine.
Interpolate joint angles, preserving bone lengths before pixel snapping.
"""
from salto import draw
from math import sin, cos, radians, atan2, acos, pi, degrees, hypot
import numpy as np

# Sample joint curves separately from the playback clock. Ease into the
# deepest crouch and let the wrists finish swinging before the push.
RISE=120
LOAD=[0,.34,.72,1.14,1.56,1.95,2.25,2.5,2.74,2.96,3.22,3.6,4.06,4.53]
FLIGHT=42
RECOVERY=12
TAKEOFF=len(LOAD)
CONTACT=TAKEOFF+FLIGHT
SAMPLES=LOAD+[5+22*n/FLIGHT for n in range(FLIGHT)]+[27+7*n/RECOVERY for n in range(RECOVERY)]

def flight_start(n):
    u=n/FLIGHT
    return round(240+820*(u-.14*sin(2*pi*u)/(2*pi)))

PLAY=([0,17,34,51,68,85,102,120,139,158,177,194,210,225]
      +[flight_start(n) for n in range(FLIGHT)]
      +[round(1060+210*n/RECOVERY) for n in range(RECOVERY)])
MS=np.diff(PLAY+[1270]).tolist()
assert len(SAMPLES)==len(MS)==68 and PLAY[TAKEOFF]==240 and PLAY[CONTACT]==1060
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
 [15,-158,-97,-119,-191,-216, -2,-48,-40,-25,-68,40],
 [17,-181,-73,-105,-197,-230, 9,-40,-28,-14,-65,41],
 [19,-210,-61,-100,-176,-207, 16,-29,-16,0,-58,42],
 [21,-247,-52,-83,-139,-177, 19,-17,-4,14,-48,42],
 [23,-289,-14,-44,-103,-136,  1, -8,12,30,-33,39],
 [25,-326, 38, 17, -96,-133,-15,  1,25,44,-18,36],
 [27,-350, 78,109,-117,-149,-10,  9,38,53,-10,34],
 [28,-340, 92,114,-123,-151,-15, 12,43,58,-14,26],
 [29.5,-311,79,99,-122,-145,-29,-21,18,53,-21,18],
 [31,-321, 63,57,-109,-149,-28,-38,-8,19,-34,21],
 [32.5,-344,31,10,-70,-127,-15,-36,-18,2,-47,29],
 [33.5,-357,10,-22,-48,-108,-5,-26,-19,-4,-51,32],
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
 [13,18,55,44,32,44],
 [15,25,60,41,57,44],
 [17,29,71,45,68,44],
 [19,12,76,28,73,43],
 [21,-14,68,2,65,41],
 [23,-35,57,-20,54,39],
 [25,-37,43,-24,39,34],
 [26,-29,41,-14,27,24],
 [27,-21,52, 1,17,17],
 [28,-39,78, 0,13,14],
 [29,-68,97, 0,13, 5],
],float)

# Extra neck extension. Eyes lead the shoulders, then find the floor
# before the supporting foot unfolds. Return to the original landing.
LOOK=np.array([[0,0],[3,0],[4,-5],[5,-19],[7,-36],[9,-39],[12,-37],
               [15,-35],[18,-40],[20,-43],[22,-33],[24,-14],[26,0],[34,0]],float)

def flex(line,k):
    return line-degrees(atan2(SHIN*sin(radians(k)),THIGH+SHIN*cos(radians(k))))

def backflip():
    frames=[]
    for i in SAMPLES:
        _,angle,e,f,g,h,nod,hair,bend,tip,cape,height=sample(i)
        # The free knee leads while the other foot finishes pushing.
        _,lead,b,trail,d,extension=sample(max(5,min(29,i)),LINES)
        shift=np.interp(i,[0,2,3,4,5,6],[0,-4,-5,-3,0,0])
        # Keep the landing foot under the weight as the pelvis travels back.
        shift+=np.interp(i,[21,24,27,28,29.5,31,33.5],[0,2,1,-1,-4,-3,0])
        arch=np.interp(i,[5,7,9,11,14,17],[0,.58,1,.9,.42,0])
        arch+=np.interp(i,[13,16,19,22,25,27,29.5,33.5],[0,.8,.42,-.42,-.22,.25,-.45,0])
        a,c=flex(lead,b),flex(trail,d)
        def leg(t,k):
            knee=bone(0,0,t,THIGH)
            return (*knee,*bone(*knee,t+k,SHIN))
        # Fix the leading ankle in world space while the hips sink.
        # Solve the two bone triangle for a forward-facing knee.
        if i<=5 or i>=27:
            depth=(np.interp(i,range(6),[25,20,16,15,20,28]) if i<=5 else
                   np.interp(i,[27,28,29,29.6,30.5,31.5,32.5,33.5],[29.5,22,16,14,15,20,25,28]))
            def planted(x):
                r=hypot(x,depth)
                k=degrees(acos((r*r-THIGH**2-SHIN**2)/(2*THIGH*SHIN)))
                t=degrees(atan2(-x,depth)-atan2(SHIN*sin(radians(k)),THIGH+SHIN*cos(radians(k))))
                return t-angle+(0 if i<=5 else -360),k
            if i<=5:
                a,b=planted(5-shift)
                c,d=planted(-11-shift)
            else:
                c,d=planted(-5-shift)
                # The free foot settles after the supporting leg.
                if i>=28:
                    t,k=planted(8-shift)
                    w=min(1,(i-28)/1.8)
                    a,b=a+(t-a)*w,b+(k-b)*w
        # Blend from flat soles to a pointed instep aligned with each shin.
        weights=[np.interp(i,[5,7,9,end-2,end],[0,.8,1,1,0]) for end in (29.7,27)]
        feet=tuple((1-weight)*(-angle-360*round(-angle/360))+weight*(axis+extension)
                   for axis,weight in zip((a+b,c+d),weights))
        elbow=bone(-3,-13,e,10)
        arm=(*elbow,*bone(*elbow,f,10))
        far=bone(2,-13,g,10)
        key=(angle,shift,37-height,leg(a,b),leg(c,d),arm,nod,hair,cape)
        look=sample(i,LOOK)[1] if 3<i<26 else 0
        narrow=np.interp(i,[11,15,24,27],[0,1,1,0])
        im=draw(key,(angle+bend,angle+tip,26),second_arm=(far,bone(*far,h,10),bone(*far,h,13)),point=feet,arch=arch,look=look,narrow=narrow)
        # Match the soles to the floor at takeoff and compression.
        if i<=5 or i>=27:
            dy=93-np.where(im==2)[0].max()
            im=np.roll(im,dy,axis=0)
        frames.append(im)
    return frames
