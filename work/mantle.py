"""Two-hand mantle. Coordinates in sprite pixels relative to the lip.
Hip, shoulder, leading knee/ankle, trailing knee/ankle, elbow, cape and hair tips.
The leading foot takes the load at x=12; the hands stay fixed until release."""
from hover import src, Image, ImageDraw, np
from math import hypot
KEYS=[
(-17,14,-14,-2, -7,22,-7,34, -22,26,-27,39, -9,6, -32,18,-34,3),
(-17,18,-14,2, -7,25,-7,37, -22,30,-26,44, -9,8, -33,19,-34,5),
(-18,22,-15,6, -8,28,-7,41, -21,35,-24,49, -8,10,-33,22,-34,8),
(-19,24,-15,8, -8,29,-7,43, -21,38,-23,52, -7,11,-32,26,-33,12),
(-20,25,-15,9, -8,29,-7,43, -22,39,-24,53, -7,12,-31,30,-32,15),
(-20,24,-15,8, -8,27,-7,41, -23,38,-26,52, -7,12,-29,33,-31,17),
(-19,21,-14,5, -8,23,-7,38, -24,34,-29,49, -8,11,-30,32,-29,17),
(-18,17,-13,1, -7,18,-7,33, -24,30,-31,44, -9,10,-31,29,-28,15),
(-17,12,-11,-5,-7,12,-7,27, -24,24,-33,38, -10,7,-33,24,-27,12),
(-16,6,-9,-11, -7,5,-7,20, -23,18,-34,30, -10,2,-34,18,-26,7),
(-15,0,-6,-16, -6,-3,-7,12, -22,12,-33,22, -9,-4,-35,12,-25,2),
(-14,-6,-3,-20, -4,-11,-8,5, -21,6,-34,18, -8,-9,-36,6,-24,-4),
(-12,-11,0,-24, 1,-18,-7,-3, -19,1,-32,12, -7,-13,-36,0,-23,-10),
(-10,-15,3,-26, 5,-22,-3,-7, -17,-3,-31,7, -6,-15,-35,-5,-21,-15),
(-7,-18,6,-27, 9,-23,3,-8, -14,-6,-28,3, -5,-16,-30,-11,-19,-20),
(-3,-19,10,-27, 13,-21,8,-6, -10,-7,-23,-1, -3,-16,-27,-17,-16,-24),
(1,-19,14,-27, 16,-19,12,-4, -6,-7,-20,-4, -1,-15,-23,-22,-13,-27),
(5,-18,18,-27, 19,-17,12,-4, -2,-7,-15,-4, 1,-15,-19,-26,-9,-30),
(9,-18,22,-28, 22,-16,12,-4, 3,-7,-12,-6, 5,-16,-15,-29,-5,-33),
(13,-19,26,-30, 25,-15,12,-4, 9,-8,-7,-8, 10,-19,-11,-32,-1,-36),
(17,-22,29,-33, 27,-14,12,-4, 17,-10,1,-11, 14,-24,-8,-34,2,-39),
(21,-25,32,-36, 28,-14,12,-4, 26,-13,9,-12, 18,-30,-5,-36,5,-42),
(25,-28,35,-39, 27,-15,12,-4, 35,-19,19,-12, 22,-36,-2,-38,9,-45),
(29,-30,39,-41, 23,-17,12,-4, 42,-25,33,-11, 26,-41,2,-39,14,-47)]
MS=[17,17,20,24,28,23,20,18,17,17,17,17,17,17,18,20,24,24,21,19,18,17,17,17]
TRACK=[(x,max(0,y+29)) for x,y,*_ in KEYS]
def draw(i):
    x,y,a,b,k,l,m,n,u,v,w,z,e,g,cx,cy,hx,hy=KEYS[i]
    ox,oy=TRACK[i]
    f=Image.new('L',(160,112)); d=ImageDraw.Draw(f)
    def pt(X,Y):return round(66+X-ox),round(94+Y-oy)
    def poly(col,*p):d.polygon([pt(*q) for q in p],col)
    def limb(col,p,q,r,s):
        dx,dy=q[0]-p[0],q[1]-p[1]
        length=max(1,hypot(dx,dy))
        def off(t,h):return p[0]+dx*t-dy*h/length,p[1]+dy*t+dx*h/length
        poly(col,off(-.09,0),off(0,r),off(.8,s),off(1.08,s*.8),off(1.08,-s*.8),off(.8,-s),off(0,-r))
    def leg(K,L,M,N,far):
        limb(9 if far else 8,(x,y),(K,L),4,3.2)
        limb(2 if far else 3,((x+2*K)/3,(y+2*L)/3),(K,L),3.7,3.4)
        limb(2,(K,L),(M,N),3.3,1.9)
        if not far:limb(3,(K,L),(.34*K+.66*M,.34*L+.66*N),3,2.1)
        toe=2 if far and 6<=i<=21 else 6
        poly(2,(M-2,N-1),(M+1,N-2),(M+toe,N+2),(M+toe,N+3),(M-2,N+3))
    def arm(far):
        release=13 if far else 18
        if far:
            E,G=a+8,b+10
            if i<release:E,G=e+7,g-2
        else:E,G=e,g
        if i<release:
            X,Y=(7 if far else 0),-3
            poly(9 if far else 8,(X-2,-1),(X,-4),(X+4,-4),(X+6,-2),(X+6,-1),(X,-1),(X-1,2),(X-2,2))
        else:
            X,Y=([(14,-4),(19,-6),(25,-10),(31,-15),(35,-21),(40,-23),(44,-26),(47,-30),(49,-33),(51,-36),(53,-38)] if far else
                 [(1,-5),(2,-9),(4,-17),(6,-26),(9,-35),(13,-42)])[i-release]
            limb(8,(X,Y),(X+.28*(X-E),Y+.28*(Y-G)),2,1.2)
        limb(9 if far else 8,(a,b),(E,G),2.6,2.2)
        limb(3,(E,G),(X,Y),2.6,1.9)
        limb(1,((E+X)/2,(G+Y)/2),(X,Y),2.2,1.9)
    def fabric(start,end,colors,hair=False):
        X,Y=start;dx,dy=end[0]-X,end[1]-Y
        length=hypot(dx,dy)
        def q(t,r):
            bend=r-(3 if hair else 4)*4*t*(1-t)
            return X+t*dx-dy*bend/length,Y+t*dy+dx*bend/length
        def strip(col,points):poly(col,*[q(t,r) for t,r in points])
        strip(colors[0],[(0,-4),(.45,-4),(.85,-3),(1,0),(.73,3),(.4,4),(0,4)])
        strip(colors[1],[(0,1),(.4,-1),(.8,0),(1,3),(.81,3),(.52,4),(0,5)])
        if hair:
            strip(7,[(0,-3),(.35,-2),(.68,-3),(.93,-2),(1,0),(.8,-1),(.6,-1),(.35,0),(0,1)])
        else:
            strip(5,[(0,-3),(.5,-4),(.9,-4),(.75,-2),(.4,-1),(0,1)])
    leg(u,v,w,z,True)
    arm(True)
    limb(4,(x,y),(a,b),5.4,5.6)
    limb(5,(x,y),(a,b),3.9,4.2)
    leg(k,l,m,n,False)
    poly(10,(x-5,y-3),(x+1,y-5),(x+6,y-2),(x+3,y+3),(x-4,y+3))
    fabric((a,b),(cx,cy),(4,5))
    arm(False)
    H,J=a+(3 if i<8 else 5),b-9
    limb(8,(a,b),(H,J),2.8,3)
    fabric((H-3,J),(hx,hy),(6,7),True)
    for X in range(77,94):
        for Y in range(41,60):
            col=src[30,Y,X]
            if col in (6,7) or (X>=78 and Y<55 and col in (8,9,11)):
                d.point(pt(H+X-84,J+Y-48),int(col))
    return np.array(f)
def mantle():
    assert len(KEYS)==len(MS)
    return [draw(i) for i in range(len(KEYS))]
