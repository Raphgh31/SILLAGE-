"""One-hand vault. All joints are in native pixels relative to the ledge.
The hand is pinned to the same corner throughout the load and push."""
from hover import src, Image, ImageDraw, np
from math import hypot,sin
# Hip in world space, shoulder, two knees and ankles, free elbow and
# wrist, support elbow and wrist (offsets from hip except planted hand).
KEYS=[
(-52,26,10,-10, 11,7,5,21, -6,12,-16,25, -2,-10,-12,-14, 14,0,24,-2),
(-46,25,10,-10, 12,5,3,18, -5,12,-16,25, -3,-9,-13,-12, 16,-2,26,-6),
(-40,22,10,-11, 13,2,5,15, -4,13,-15,24, -4,-7,-14,-8, 18,-5,28,-10),
(-35,17,10,-12, 14,0,6,13, -3,13,-15,22, -4,-5,-14,-5, 19,-8,30,-15),
(-30,12,10,-13, 14,-2,6,11, -2,14,-14,22, -4,-4,-14,-2, 20,-10,31,-15),
(-26,8,9,-14, 14,-2,7,11, -1,14,-13,22, -3,-3,-12,1, 17,-9,0,0),
(-23,7,9,-14, 14,-2,7,11, 0,14,-12,22, -2,-2,-10,4, 15,-7,0,0),
(-21,7,9,-13, 12,-2,6,11, 1,14,-11,23, 0,-1,-7,7, 13,-5,0,0),
(-19,6,9,-13, 12,-3,6,10, 2,14,-10,23, 2,-1,-3,8, 11,-4,0,0),
(-17,4,9,-13, 12,-5,5,8, 3,14,-10,22, 4,-2,5,8, 9,-3,0,0),
(-15,1,9,-13, 12,-7,3,6, 3,13,-10,21, 6,-4,11,-4, 8,-2,0,0),
(-13,-4,10,-12, 12,-9,1,3, 3,12,-11,19, 10,-4,19,-4, 7,-2,0,0),
(-10,-9,11,-11, 13,-8,2,3, 2,12,-12,17, 14,-4,24,-6, 7,-1,0,0),
(-7,-14,11,-9, 14,-6,5,5, 1,12,-14,15, 17,-4,27,-8, 8,0,0,0),
(-3,-19,10,-8, 14,-3,8,8, -2,11,-17,12, 18,-5,28,-10, 8,3,0,0),
(1,-23,10,-9, 14,-1,11,12, -5,10,-20,9, 19,-6,29,-12, 7,2,2,18),
(6,-27,9,-10, 13,1,14,16, -7,9,-22,6, 19,-7,29,-13, 5,1,-2,14),
(11,-30,8,-11, 12,4,15,19, -8,8,-23,4, 18,-8,28,-14, 2,0,-6,11),
(16,-32,7,-12, 10,7,15,22, -9,8,-24,3, 17,-8,27,-14, 0,-2,-10,7),
(22,-33,7,-12, 8,10,13,25, -9,8,-24,4, 17,-8,27,-14, -2,-4,-13,2),
(28,-32,8,-11, 6,12,9,28, -9,9,-24,5, 17,-7,27,-13, -3,-6,-15,-3),
(34,-30,9,-10, 6,12,3,26, -8,10,-23,7, 17,-5,24,-12, -3,-8,-16,-7),
(40,-29,10,-10, 8,11,-3,25, -7,11,-21,10, 16,-3,25,-7, -2,-10,-15,-11),
(46,-30,10,-10, 10,9,-4,23, -6,11,-20,13, 15,-1,25,-4, -2,-11,-14,-14),
]
MS=[17,17,17,17,18,22,23,24,24,24,23,22,21,20,19,18,17,17,17,17,18,19,18,17]
# Atlas origin follows the hips. In the first half, anchor y is the
# lower floor, then the effective collision box rises to the new floor.
TRACK=[(k[0],max(0,min(56,k[1]+30)) if k[0]<11 else 0) for k in KEYS]
def draw(i):
    hx,hy,sx,sy,*j=KEYS[i]
    ox,oy=TRACK[i]
    f=Image.new('L',(160,112)); d=ImageDraw.Draw(f)
    def pt(x,y):return round(66+hx-ox+x),round(94+hy-oy+y)
    def poly(c,*points):d.polygon([pt(*p) for p in points],c)
    def bone(c,a,b,widths):
        x,y=a;u,v=b
        length=max(.01,hypot(u-x,v-y))
        nx,ny=(y-v)/length,(u-x)/length
        pairs=[]
        for t,w in widths:
            X,Y=x+(u-x)*t,y+(v-y)*t
            pairs.append(((X+nx*w,Y+ny*w),(X-nx*w,Y-ny*w)))
        poly(c,*([l for l,r in pairs]+[r for l,r in reversed(pairs)]))
    def limb(c,a,b,w,r):
        bone(c,a,b,[(-.06,.72*w),(.06,w),(.86,r),(1.05,.75*r)])
    def leg(key,far):
        x,y,u,v=key
        limb(9 if far else 8,(0,0),(x,y),4,3)
        limb(2 if far else 3,(.6*x,.6*y),(x,y),3.7,3.2)
        bone(2,(x,y),(u,v),[(-.1,2.7),(.26,3.4),(.85,2),(1.05,1.9)])
        if not far:limb(3,(x,y),(.35*x+.65*u,.35*y+.65*v),3,2.2)
        toe=-1 if u<x-8 else 4
        poly(2,(u-2,v-1),(u+1,v-2),(u+toe+2,v+2),(u+toe+2,v+3),(u+toe-2,v+3),(u-2,v+1))
    def arm(key,pin=False):
        x,y,u,v=key
        if pin:u,v=1-hx,-3-hy
        limb(8,(sx,sy),(x,y),2.6,2.1)
        limb(3,(x,y),(u,v),2.6,1.9)
        limb(1,((x+u)/2,(y+v)/2),(u,v),2.15,1.9)
        if pin:
            poly(8,(-2-hx,-2-hy),(1-hx,-4-hy),(5-hx,-3-hy),(7-hx,-1-hy),(-1-hx,-1-hy),(-1-hx,2-hy),(-2-hx,1-hy))
        else:
            dx,dy=u-x,v-y
            m=max(hypot(dx,dy),1)
            limb(8,(u,v),(u+4*dx/m,v+4*dy/m),1.85,1.2)
    leg(j[4:8],True)
    arm(j[8:12])
    limb(4,(0,0),(sx,sy),5,5.4)
    limb(5,(1,-2),(sx,sy-1),3.4,4.4)
    leg(j[:4],False)
    poly(10,(-5,-2),(0,-5),(6,-1),(3,4),(-2,3))
    # Sample the original running mantle. Motion travels to the hem
    # after the torso has already started to rise.
    bend=[0,1,2,3,4,5,5,4,3,3,4,6,8,10,12,13,13,11,8,4,1,-2,-3,-2][i]
    for x in range(38,76):
        t=(76-x)/38
        for y in range(50,63):
            c=src[30,y,x]
            if c in (4,5):d.point(pt(sx+x-76,sy+y-56+t*bend+1.6*t*sin(i*.42-4*t)),int(c))
    arm(j[12:16],5<=i<=14)
    # Keep the face and fringe from frame 30. The tail follows the lift.
    cx,cy=sx+6,sy-8
    limb(8,(sx,sy),(cx,cy),2.4,3.2)
    for x in range(58,94):
        t=max(0,(79-x)/21)
        for y in range(41,61):
            c=src[30,y,x]
            if c in (6,7) or (x>=78 and y<55 and c in (8,9,11)):
                d.point(pt(cx+x-84,cy+y-48+t*(bend*.68-2+2*sin(.45*i-3*t))),int(c))
    return np.array(f)
def vault():
    assert len(KEYS)==len(MS)
    return [draw(i) for i in range(len(KEYS))]
