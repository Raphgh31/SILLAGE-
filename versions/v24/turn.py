"""Running U-turn, facing the exit. Coordinates from the ground anchor.
Hips, shoulder, head, near knee/ankle, far knee/ankle, elbows/wrists."""
from hover import src, Image, ImageDraw, np
from math import hypot
MS=[16,17,17,17,20,20,18,17,17,17,17,17]
KEYS=[
 ( 1,-30, -7,-43,-13,-50, -10,-19,-19,-4,  8,-17, 22,-17, -15,-34,-23,-39,   5,-45,16,-48),
 ( 0,-27, -5,-41,-10,-49, -10,-17,-21,-4,  9,-15, 21,-10, -16,-35,-24,-42,   7,-42,18,-42),
 (-2,-24, -4,-38, -7,-47, -13,-16,-23,-4, 10,-15, 18, -4, -16,-36,-23,-45,   8,-38,19,-34),
 (-3,-21, -2,-35, -2,-44, -15,-15,-24,-4, 11,-15, 13, -4, -15,-37,-21,-44,  10,-32,20,-28),
 (-3,-19,  1,-33,  5,-41, -16,-14,-24,-4, 12,-15,  7, -4, -12,-34,-22,-40,  12,-27,22,-26),
 (-2,-18,  5,-31, 10,-39, -15,-12,-23,-4, 12,-15,  1, -4,  -8,-32,-20,-35,  15,-23,25,-25),
 ( 0,-19,  9,-31, 15,-38, -12,-11,-22,-4, 13,-16, -5, -4,  -3,-32,-16,-32,  18,-22,27,-26),
 ( 1,-21, 12,-32, 18,-39,  -8,-11,-21,-7, 11,-17,-10, -4,   0,-32,-13,-34,  21,-23,29,-29),
 ( 2,-24, 13,-34, 19,-41,   2,-11,-14,-13, 6,-18,-15, -4,   1,-34,-11,-38,  22,-26,29,-34),
 ( 2,-27, 13,-37, 19,-44,   8,-14, -6,-12, 1,-16,-20, -4,   1,-38,-11,-43,  22,-30,28,-39),
 ( 1,-29, 12,-39, 18,-46,  13,-19,  1,-11,-6,-17,-24, -5,   0,-40,-12,-46,  21,-33,26,-43),
 ( 0,-30, 11,-41, 17,-48,  15,-23,  6, -9,-10,-19,-26,-10, -1,-42,-13,-48,  20,-35,24,-46)]
# Quadratic control and tip offsets. The hem crosses after the head.
CAPE=[(18,-3,36,2),(17,-2,35,6),(15,0,31,11),(12,4,24,17),
      (4,8,10,22),(-7,9,-7,23),(-14,7,-22,21),(-18,6,-31,15),
      (-19,6,-35,9),(-19,4,-37,3),(-19,5,-38,-2),(-19,4,-38,-3)]
HAIR=[(13,5,26,0),(13,6,25,4),(12,8,22,10),(9,9,15,16),
      (0,10,2,20),(-10,9,-12,19),(-14,8,-21,14),(-15,6,-25,9),
      (-15,6,-27,3),(-15,5,-28,-2),(-14,6,-27,-4),(-14,7,-26,-2)]
def draw(i):
    x,y,a,b,h,k,*j=KEYS[i]
    f=Image.new('L',(160,112)); d=ImageDraw.Draw(f)
    def pt(x,y):return round(66+x),round(93+y)
    def poly(c,*points):d.polygon([pt(*p) for p in points],c)
    def limb(c,p,q,w,r):
        u,v=q[0]-p[0],q[1]-p[1]
        l=max(1,hypot(u,v))
        def off(t,z):return p[0]+t*u-z*v/l,p[1]+t*v+z*u/l
        poly(c,off(-.09,0),off(0,w),off(.8,r),off(1.09,.7*r),
             off(1.09,-.7*r),off(.8,-r),off(0,-w))
    def leg(key,near):
        u,v,m,n=key
        mid=((x+2*u)/3,(y+2*v)/3)
        limb(8 if near else 9,(x,y),(u,v),4,3.3)
        limb(3 if near else 2,mid,(u,v),3.7,3.4)
        limb(2,(u,v),(m,n),3.3,1.8)
        if near:limb(3,(u,v),(.32*u+.68*m,.32*v+.68*n),3,2)
        toe=-1 if near and i<9 else 1
        poly(2,(m-2*toe,n-1),(m+2*toe,n-1),(m+3*toe,n+1),
             (m+6*toe,n+2),(m+6*toe,n+4),(m-2*toe,n+4))
    def arm(key):
        u,v,m,n=key
        limb(8,(a,b),(u,v),2.6,2.1)
        limb(3,(u,v),(m,n),2.7,2)
        limb(1,((m+u)/2,(n+v)/2),(m,n),2.3,2)
        limb(8,(m,n),(m+.34*(m-u),n+.34*(n-v)),1.9,1.15)
    def ribbon(start,curve,stops,c):
        u,v,m,n=curve
        def point(t,r):
            dx,dy=u*(1-2*t)+m*t,v*(1-2*t)+n*t
            l=max(1,hypot(dx,dy))
            return (start[0]+2*t*(1-t)*u+t*t*m-r*dy/l,
                    start[1]+2*t*(1-t)*v+t*t*n+r*dx/l)
        poly(c,*[point(t,r) for t,r in stops])
    leg(j[4:8],False)
    arm(j[12:])
    ribbon((a,b),CAPE[i],[(0,-4),(.45,-4),(.8,-4),(1,-2),(.94,1),(.72,4),(.45,4),(0,5)],4)
    ribbon((a,b),CAPE[i],[(0,-3),(.45,-2),(.78,-3),(1,-2),(.91,2),(.72,4),(.45,4),(0,5)],5)
    limb(4,(x,y),(a,b),5.2,5.6)
    limb(5,(x,y),(a,b-1),3.6,4)
    leg(j[:4],True)
    poly(10,(x-6,y-2),(x,y-5),(x+6,y-2),(x+4,y+3),(x-3,y+3))
    arm(j[8:12])
    limb(8,(a,b),(h,k),2.6,3)
    curve=HAIR[i]
    ribbon((h,k),curve,[(0,-5),(.42,-3),(.8,-2),(1,0),(.72,3),(.38,5),(0,5)],6)
    ribbon((h,k),curve,[(0,-5),(.38,-4),(.76,-2),(1,-3),(.88,-1),(.63,1),(.37,0),(0,3)],7)
    ribbon((h,k),curve,[(0,2),(.5,2),(.78,4),(.97,2),(.83,5),(.72,5),(.38,3),(0,5)],7)
    for X in range(77,94):
        for Y in range(41,60):
            c=src[30,Y,X]
            if c in (6,7) or (X>=78 and Y<55 and c in (8,9,11)):
                d.point(pt(h+(X-84)*(-1 if i<4 else 1),k+Y-48),int(c))
    if i==3:
        # A single front-facing breakdown between the two profiles.
        poly(8,(h-4,k),(h+4,k),(h+3,k+5),(h,k+6),(h-3,k+5))
        poly(7,(h-6,k-4),(h+5,k-4),(h+6,k),(h+1,k-1),(h-2,k+2),(h-2,k),(h-5,k+2))
        d.line([pt(h-5,k),pt(h-5,k+7)],7)
        d.line([pt(h+4,k),pt(h+5,k+7)],7)
    return np.array(f)
def turn():
    assert len(KEYS)==len(CAPE)==len(HAIR)==len(MS)
    return [draw(i) for i in range(len(KEYS))]
