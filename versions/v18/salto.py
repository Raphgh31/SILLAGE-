"""Forward somersault. Joint positions in sprite pixels relative to the hips.
Toss, fold, spin and reach each have their own spacing. No runtime rotation.
"""
from hover import src, np, Image, ImageDraw
from math import cos,sin,radians,hypot,pi

# Lean, hip offset, lead knee/ankle, far knee/ankle, elbow/wrist, chin tilt,
# angle of hair and of cloth relative to the spine (positive trails upward).
KEYS = [
 ( 16,-4, 5, (10, 7, 5,21),(-5,11,-14,22),(-6,-4, 3,-2),  5, 15,-25),
 ( 23,-5, 6, (12, 2, 4,16),(-2,12,-13,21),(-3,-3, 7,-3), 10,-12,-43),
 ( 36,-6, 6, (12,-3, 3,10),( 3,11,-10,17),( 2,-3,12,-5), 14,-24,-48),
 ( 54,-7, 5, (12,-5, 3, 8),( 8, 7, -6,11),( 5,-4,14,-9), 18,-16,-36),
 ( 76,-8, 3, (13,-5, 5, 8),(12, 1,  0, 8),( 4,-4,13,-5), 22, -9,-25),
 (101,-8,-1, (13,-5, 5, 8),(12,-4,  1, 6),( 3,-4,12,-4), 23, -5,-16),
 (129,-6,-5, (13,-5, 5, 8),(12, 0, -3, 5),( 3,-4,12,-4), 24,  0,-10),
 (158,-3,-7, (13,-5, 5, 8),(11,-3, -4, 2),( 3,-4,12,-4), 24,  5, -6),
 (188, 1,-8, (13,-5, 5, 8),(11,-3, -4, 2),( 3,-4,12,-4), 24,  8, -4),
 (218, 5,-7, (13,-5, 5, 8),(11,-3, -4, 2),( 3,-4,12,-4), 23, 10, -5),
 (247, 7,-4, (13,-5, 5, 8),(12, 0, -3, 5),( 3,-4,12,-4), 22, 10, -5),
 (274, 8, 0, (13,-5, 5, 8),(12,-2,  0, 7),( 3,-4,12,-4), 18,  8, -8),
 (298, 7, 3, (12,-4, 4, 9),(11, 4, -2,10),( 5,-4,15,-6), 13,  6,-14),
 (319, 5, 5, (12,-3, 5,10),( 8, 9, -5,14),( 2,-4,11,-2),  7,  4,-20),
 (336, 3, 6, (12, 1, 9,15),( 4,12, -6,21),(-3,-4,-1, 5),  2,  3,-23),
 (349, 1, 6, (10, 6,11,20),( 0,13, -7,25),(-6,-5,-9, 4), -2,  6,-20),
 (357, 0, 5, ( 9, 9, 4,23),( 0,13, -9,24),(-8,-7,-15,0), -3, 21, -2),
 (363,-1, 4, ( 8,10, 0,24),( 2,12, -8,23),(-9,-9,-17,-5),-3, 34,  9),
]
MS=[36,34,32,31,30,29,28,28,28,28,28,29,30,32,34,36,38,40]

# Absolute tangent controls in degrees (unwrapped) and length in pixels.
FLOW = [
    (18,143,22), (-17,111,24), (-14, 86,26), ( 10, 50,27),
    (41, 28,27), ( 69, 13,26), ( 95, 14,25), (120, 43,25),
    (150,73,25), (180,112,26), (212,151,26), (246,195,27),
    (281,239,27),(310,282,27), (328,348,26), (346,408,25),
    (367,464,23),(393,526,21),
]

def draw(key):
    angle,hx,hy,front,back,arm,nod,hair,cape=key
    im=Image.new('L',(160,112)); d=ImageDraw.Draw(im)
    def turn(x,y,a):
        c,s=cos(radians(a)),sin(radians(a))
        return x*c-y*s,y*c+x*s
    def at(x,y):
        u,v=turn(x,y,angle)
        return round(66+hx+u),round(57+hy+v)
    def poly(c,*points):
        d.polygon([at(*p) for p in points],c)
    def segment(c,a,b,widths):
        x,y=a;u,v=b
        length=max(.01,hypot(u-x,v-y))
        nx,ny=(y-v)/length,(u-x)/length
        pts=[]
        for t,w in widths:
            px,py=x+t*(u-x),y+t*(v-y)
            pts.append(((px+w*nx,py+w*ny),(px-w*nx,py-w*ny)))
        poly(c,*([p for p,q in pts]+[q for p,q in reversed(pts)]))
    def limb(c,a,b,r,s):
        segment(c,a,b,[(-.07,r*.68),(.07,r),(.82,s),(1.06,s*.78)])
    fold=max(0,min(1,(angle-15)/80,(355-angle)/80))
    def trail(origin,theta,c,*pts):
        poly(c,*[(origin[0]+x,origin[1]+y) for x,y in (turn(u+(max(0,-u-12)/20)**2*fold*5,v+(max(0,-u-12)/20)**2*fold*10,theta) for u,v in pts)])
    neck=(-1,-14)
    # A folded lining follows the shoulder, the hem lags behind the head.
    trail(neck,cape-21*fold,4,(1,-2),(-9,0),(-18,3),(-26,5),(-32,13),(-24,12),(-13,10),(-4,5),(2,5))
    trail(neck,cape-21*fold,5,(1,-2),(-9,-1),(-18,1),(-26,2),(-32,6),(-34,12),(-28,7),(-19,6),(-11,6),(-4,3))
    def leg(points,far):
        x,y,u,v=points
        knee=(x,y);ankle=(u,v)
        limb(9 if far else 8,(0,0),knee,4,3)
        segment(2 if far else 3,(x*.62,y*.62),knee,[(0,3.8),(.65,3.6),(1.18,2.4)])
        segment(2,knee,ankle,[(-.12,2.7),(.26,3.6),(.78,2.1),(1.08,1.9)])
        if not far:segment(3,knee,ankle,[(-.09,2.6),(.25,2.9),(.67,1.8)])
        # Point the toes along the shin when folding.
        t=max(0,min(1,(10-y)/16))
        trail(ankle,26*t,2,(-2,-2),(2,-2),(3,1),(5,3),(5,4),(-1,4),(-2,2))
    leg(back,True)
    ex,ey,wx,wy=arm
    reach=max(0,(angle-319)/44)
    limb(9,(2,-13),(10,-10),2.6,2)
    limb(1,(10,-10),(16,-14+nod*.4+reach*3),2.5,2)
    limb(8,(16,-14+nod*.4+reach*3),(19,-16+nod*.45+reach*4),2,1.2)
    poly(4,(-4,-15),(3,-15),(5,-9),(4,-4),(5,0),(-5,0),(-4,-7),(-6,-11))
    poly(5,(-5,-14),(3,-14),(4,-9),(2,-4),(-4,-3),(-3,-9))
    leg(front,False)
    poly(10,(-5,-3),(3,-3),(5,-1),(2,2),(-2,3),(-5,1))
    limb(8,(-3,-13),(ex,ey),2.6,2)
    limb(3,(ex,ey),(wx,wy),2.5,1.8)
    limb(1,((ex+wx)/2,(ey+wy)/2),(wx,wy),2.1,1.9)
    limb(8,(wx,wy),(wx+2,wy-3),1.9,1.2)
    # Fringe and facial highlights sampled from the run, pose 30.
    cx,cy=1+nod*.09,-21+nod*.09
    limb(8,(0,-13),(cx,cy),2.7,3)
    # The roots turn with the skull. The middle and ends follow on
    # different arcs, curling back up as the character opens out.
    root=at(cx-3,cy-1)
    bend,tip,length=FLOW[KEYS.index(key)]
    x,y=root
    samples=[]
    for i in range(81):
        t=i/80
        theta=(angle+hair+9*sin(pi*t))*(1-t)**2+2*t*(1-t)*bend+t*t*tip
        theta+=(17+15*t+6*sin(2*pi*t))*sin(pi*angle/360)**2
        u,v=turn(-1,0,theta)
        if i:
            x+=u*length/80
            y+=v*length/80
        radius=6.7-2.5*t-2.9*t**4
        samples.append((x,y,v,-u,radius))
    # Distance to the lock centreline in native pixels. The curl
    # narrows to a soft tip while the underside stays in shadow.
    yy,xx=np.mgrid[:112,:160]
    depth=np.full(xx.shape,-100.)
    shade=np.zeros_like(xx)
    for i,(x,y,nx,ny,r) in enumerate(samples):
        t=i/80
        dist=r-np.hypot(xx-x,yy-y)
        side=((xx-x)*nx+(yy-y)*ny)/r
        inside=(dist>=0)&(dist>depth)
        strand=-.12+.27*sin(t*pi)
        dark=(side>.47+.2*t)|((t>.19)&(t<.83)&(abs(side-strand)<.105*sin((t-.19)*pi/.64)))
        shade[inside]=np.where(dark[inside],6,7)
        depth[inside]=dist[inside]
    mask=Image.fromarray(shade.astype('uint8'))
    im.paste(mask,mask=mask.point(lambda c:255 if c else 0))
    # Inverse sample the face only, avoiding holes at diagonal angles.
    X,Y=at(cx,cy)
    for y in range(Y-12,Y+13):
        for x in range(X-12,X+13):
            u,v=turn(x-X,y-Y,-angle-nod)
            i,j=round(84+u),round(48+v)
            if 77<=i<=92 and 41<=j<=56:
                c=src[30,j,i]
                if c in (6,7,8,9,11) and (j<53 or i>=81):d.point((x,y),int(c))
    return np.array(im)

def somersault():
    assert len(KEYS)==len(MS)==len(FLOW)
    return [draw(k) for k in KEYS]
