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

# Ground-space keys, measured from the contact line (positive heights).
# hips x/h, spine, near knee/ankle, rear knee/ankle, elbow/wrist, far arm.
# The planted wrist and front boot stay fixed while the pelvis settles.
LAND=[
 ( 1,34,12, (13,27, 7,14),(-1,20,-5,5),(-8,40,-14,32),(-99,-122)),
 ( 0,26,24, (14,22,10, 7),(-1,12,-9,5),(-3,30, -3,20),(-75,-108)),
 (-2,18,37, (12,18,10, 5),(-1, 5,-15,6),( 3,19,  8,10),( -9,-65)),
 (-4,12,48, ( 9,19,10, 5),(-3, 3,-18,6),( 7,13, 13, 3),( 63, 23)),
 (-5,10,49, ( 8,18,10, 5),(-4, 3,-19,6),( 6,12, 13, 3),( 83, 25)),
 (-5,10,47, ( 8,18,10, 5),(-4, 3,-19,6),( 6,12, 13, 3),( 91, 23)),
 (-5,11,45, ( 8,18,10, 5),(-4, 3,-19,6),( 6,13, 13, 3),( 90, 20)),
 (-4,13,43, ( 9,19,10, 5),(-3, 3,-18,6),( 7,14, 13, 6),( 80, 14)),
 (-3,17,38, (10,20,10, 5),( 0, 5,-16,6),( 6,18, 10, 9),( 53,-19)),
 (-2,23,28, (12,21,10, 5),( 1,10,-13,5),( 0,25,  5,15),(-33,-90)),
 (-1,28,16, (12,21, 9, 5),( 1,14,-10,5),(-3,31,  1,21),(-48,-110)),
 ( 0,32, 6, (11,21, 8, 5),( 2,18, -8,5),(-5,35, -1,25),(-48,-110)),
]

def landing(n):
    x,height,lean,front,rear,arm,(g,h)=LAND[n]
    angle=lean-360
    def local(X,Y):
        r=radians(lean)
        return (X-x)*cos(r)+(height-Y)*sin(r), (height-Y)*cos(r)-(X-x)*sin(r)
    def pair(points):
        return (*local(*points[:2]),*local(*points[2:]))
    nod=[-10,-15,-24,-33,-34,-32,-31,-30,-28,-22,-12,-6][n]
    # The roots settle first. Tips follow the impact two beats later.
    hair,bend,tip,cape=np.array([
        [9,38,53,-10],[2,39,62,-17],[-16,32,63,-29],[-37,15,54,-40],
        [-52,-7,34,-52],[-60,-24,14,-54],[-62,-38,-2,-54],
        [-59,-40,-10,-53],[-52,-35,-13,-51],[-42,-30,-12,-48],
        [-33,-25,-10,-48],[-26,-19,-4,-51]])[n]
    far=bone(2,-13,g,10)
    key=(angle,x,37-height,pair(front),pair(rear),pair(arm),nod,hair,cape)
    toes=([14,7,0,0,0,0,0,0,0,0,0,0][n]-lean,
          [0,0,15,15,15,15,15,15,15,0,0,0][n]-lean)
    frame=draw(key,(angle+bend,angle+tip,26),
                second_arm=(far,bone(*far,h,10),bone(*far,h,13)),
                point=toes,palm=local(17,2) if 3<=n<=6 else None)

    # Two short, asymmetric puffs in the existing highlight colour.
    # Draw only in empty pixels, outside the foot and palm.
    if 3<=n<=7:
        drift,peak,span=[(0,1,6),(3,3,10),(7,4,10),(12,2,7),(17,1,4)][n-3]
        for side,origin in [(-1,43),(1,86)]:
            width=span-(side==1)
            for t in range(width):
                x=origin+side*(drift+t)
                h=max(1,round(peak*(t+1)/width))
                frame[94-h:94,x]=11
            if peak>1:
                frame[93-peak,origin+side*(drift+width+2)]=11
    return frame

def backflip():
    frames=[]
    for n,i in enumerate(SAMPLES):
        if n>=CONTACT:
            frames.append(landing(n-CONTACT))
            continue
        _,angle,e,f,g,h,nod,hair,bend,tip,cape,height=sample(i)
        # Bring the near arm down before the boot touches.
        sweep=max(0,(i-25)/2)
        e-=28*sweep
        f-=71*sweep
        g+=16*sweep
        h+=25*sweep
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
        if i<=5:
            depth=np.interp(i,range(6),[25,20,16,15,20,28])
            def planted(x):
                r=hypot(x,depth)
                k=degrees(acos((r*r-THIGH**2-SHIN**2)/(2*THIGH*SHIN)))
                return flex(degrees(atan2(-x,depth)),k)-angle,k
            a,b=planted(5-shift)
            c,d=planted(-11-shift)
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
        if i<=5:
            dy=93-np.where(im==2)[0].max()
            im=np.roll(im,dy,axis=0)
        frames.append(im)
    return frames
