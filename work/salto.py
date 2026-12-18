"""Forward somersault. Joint positions in sprite pixels relative to the hips.
Toss, fold, spin and reach each have their own spacing. No runtime rotation.
"""
from hover import src, np, Image, ImageDraw
from math import cos,sin,radians,hypot,pi

# Lean, hip offset, lead knee/ankle, far knee/ankle, elbow/wrist, chin tilt,
# angle of hair and of cloth relative to the spine (positive trails upward).
KEYS = [
 ( 14,-4, 5, (10, 6, 3,20),(-4,11,-14,22),(-6,-5, 2,-4),  4, 15,-25),
 ( 20,-5, 6, (11, 3, 3,17),(-2,12,-13,21),(-3,-4, 6,-3),  8, -5,-36),
 ( 29,-6, 6, (12, 0, 3,13),( 2,12,-11,19),( 0,-3,10,-4), 11,-17,-44),
 ( 47,-7, 5, (13,-3, 4,10),( 7, 9, -8,14),( 3,-3,13,-5), 15,-18,-46),
 ( 68,-8, 3, (13,-5, 5, 8),(11, 4, -4,10),( 5,-4,14,-6), 19,-12,-39),
 ( 92,-8, 0, (12,-6, 4, 7),(12, 0, -2, 8),( 5,-5,14,-7), 22, -7,-28),
 (120,-7,-4, (12,-6, 4, 7),(12,-2, -2, 6),( 4,-6,13,-8), 25, -2,-17),
 (151,-4,-7, (11,-7, 3, 6),(12,-4, -2, 5),( 3,-6,12,-9), 27,  3,-10),
 (184, 0,-8, (10,-8, 2, 6),(11,-5, -3, 4),( 2,-6,11,-9), 28,  7, -4),
 (217, 5,-7, (11,-7, 3, 6),(11,-5, -4, 3),( 2,-6,12,-8), 26, 10,  0),
 (248, 7,-4, (12,-6, 4, 7),(12,-4, -3, 4),( 3,-5,13,-6), 23, 12,  2),
 (276, 8, 0, (13,-4, 5, 8),(12,-2, -2, 6),( 4,-4,14,-5), 19, 11,  0),
 (300, 7, 4, (13,-2, 7,11),(11, 2, -3, 9),( 4,-3,14,-3), 14,  7, -6),
 (321, 5, 6, (12, 1, 9,14),( 8, 8, -5,14),( 1,-3, 9, 1),  8,  3,-14),
 (339, 3, 6, (11, 4,10,18),( 4,11, -7,20),(-3,-4,-1, 5),  3,  3,-21),
 (353, 1, 5, (10, 7, 8,21),( 1,13, -8,24),(-7,-6,-12,2), -1, 10,-15),
 (359, 0, 5, ( 9, 9, 4,23),( 0,13, -9,24),(-8,-7,-15,0), -3, 21, -2),
 (363,-1, 4, ( 8,10, 0,24),( 2,12, -8,23),(-9,-9,-17,-5),-3, 34,  9),
]
# 33 display intervals at 60 Hz. Hold the two silhouettes at the
# boundaries and sample every refresh during the fast part of the roll.
TICKS=[0,2,*range(3,30,2),30,31]
EXPOSURES=[0,*range(2,32),33]
MS=[b*1000//60-a*1000//60 for a,b in zip(EXPOSURES,EXPOSURES[1:])]

# Absolute tangent controls in degrees (unwrapped) and length in pixels.
FLOW = [
    (18,143,22), (-17,111,24), (-14, 86,26), ( 10, 50,27),
    (41, 28,27), ( 69, 13,26), ( 95, 14,25), (120, 43,25),
    (150,73,25), (180,112,26), (212,151,26), (246,195,27),
    (281,239,27),(310,282,27), (328,348,26), (346,408,25),
    (367,464,23),(393,526,21),
]

def draw(key,flow,*,second_arm=None,point=0,arch=0,look=0,narrow=0,palm=None,drape=(1,1),leg_art=None):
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
    def trail(origin,theta,c,*pts,cloth=False):
        # Drape gathers the cape into a narrower, longer fall. (1,1) is the authored shape.
        if cloth:pts=[(u*drape[1],13-(13-v)*drape[0]) for u,v in pts]
        poly(c,*[(origin[0]+x,origin[1]+y) for x,y in (turn(u+(max(0,-u-12)/20)**2*fold*5,v+(max(0,-u-12)/20)**2*fold*10,theta) for u,v in pts)])
    neck=(-1,-14)
    # A folded lining follows the shoulder, the hem lags behind the head.
    trail(neck,cape-21*fold,4,(1,-2),(-9,0),(-18,3),(-26,5),(-32,13),(-24,12),(-13,10),(-4,5),(2,5),cloth=True)
    trail(neck,cape-21*fold,5,(1,-2),(-9,-1),(-18,1),(-26,2),(-32,6),(-34,12),(-28,7),(-19,6),(-11,6),(-4,3),cloth=True)
    def leg(points,far):
        x,y,u,v=points
        knee=(x,y);ankle=(u,v)
        if leg_art:
            leg_art(segment,trail,knee,ankle,far,point[int(far)])
            return
        if second_arm:
            def taper(color,start,end,profile):
                segment(color,start,end,[(t,w*(1-.15*narrow)) for t,w in profile])
            # Taper the thigh to a distinct knee and leave daylight behind it.
            taper(9 if far else 8,(0,0),knee,
                    [(-.06,2.4),(.19,3.55),(.45,3.35),(.68,2.5),(.74,2.15)])
            taper(2 if far else 3,(0,0),knee,
                    [(.59,3.12),(.76,2.83),(.98,2.16),(1.12,1.66)])
            taper(2,knee,ankle,
                    [(-.1,1.6),(.07,2.05),(.3,2.68),(.48,2.4),(.85,1.48),(1.05,1.38)])
            if not far:
                taper(3,knee,ankle,[(-.07,1.6),(.22,2.14),(.42,1.95),(.79,1.05)])
            trail(ankle,point[int(far)],2,(-1.6,-1.7),(1.3,-1.5),(1.9,.7),
                  (5.8,2.5),(6,3.7),(3.8,4),(-1.2,2.6),(-1.7,1))
            return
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
    if second_arm:
        elbow,wrist,hand=second_arm
        limb(9,(2,-13),elbow,2.6,2)
        limb(1,elbow,wrist,2.3,1.8)
        limb(9,wrist,hand,1.9,1.2)
    else:
        limb(9,(2,-13),(10,-10),2.6,2)
        limb(1,(10,-10),(16,-14+nod*.4+reach*3),2.5,2)
        limb(8,(16,-14+nod*.4+reach*3),(19,-16+nod*.45+reach*4),2,1.2)
    bow=2.7*arch
    poly(4,(-4,-15),(3,-15),(5+bow,-9),(4+bow*.7,-4),(5,0),(-5,0),(-4+bow,-7),(-6+bow*.5,-11))
    poly(5,(-5,-14),(3,-14),(4+bow,-9),(2+bow*.7,-4),(-4+bow*.5,-3),(-3+bow,-9))
    leg(front,False)
    poly(10,(-5,-3),(3,-3),(5,-1),(2,2),(-2,3),(-5,1))
    def near_arm():
        limb(8,(-3,-13),(ex,ey),2.6,2)
        limb(3,(ex,ey),(wx,wy),2.5,1.8)
        limb(1,((ex+wx)/2,(ey+wy)/2),(wx,wy),2.1,1.9)
        hand=(wx+2,wy-3)
        if second_arm:
            hand=(wx+.33*(wx-ex),wy+.33*(wy-ey))
        limb(8,(wx,wy),palm or hand,1.9,1.2)
    if not second_arm:near_arm()
    # Fringe and facial highlights sampled from the run, pose 30.
    cx,cy=1+nod*.09-arch*2,-21+nod*.09
    # Turn around the base of the skull, carrying the roots with it.
    if look:
        dx,dy=turn(0,-5,look)
        cx+=dx
        cy+=dy+5
        nod+=look
        hair+=.45*look
    limb(8,(0,-13),(cx,cy),2.7,3)
    # The roots turn with the skull. The middle and ends follow on
    # different arcs, curling back up as the character opens out.
    rx,ry=turn(-3,-1,look*.65)
    root=at(cx+rx,cy+ry)
    bend,tip,length=flow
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
        radius=6.55-5.0*t-.65*t**3-.46*sin(pi*t)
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
    # Two smaller locks share the roots, but leave the main sweep
    # at different points. The changing bend drives their delayed lift.
    phase=radians(angle+.23*(bend-tip))
    for sign,stop,lift,lag in (
        (-1, .84+.055*cos(phase*2), 1.65+.95*sin(phase*2-.5), .7),
        ( 1, .73+.07*sin(phase+1), 1.25+.85*cos(phase*2+.6), 2.2)):
        filament=Image.new("L",im.size)
        path=[]
        for i,(x,y,nx,ny,r) in enumerate(samples):
            t=i/80
            if t<.14 or t>stop:continue
            u=(t-.14)/(stop-.14)
            # Pull away gradually, then turn the ends back into the flow.
            width=1.22-.68*u
            offset=sign*(r-.95+lift*sin(pi*u*.72)+1.85*u*u
                         +.68*sin(phase*2+lag-5*u))
            sx=x+nx*offset
            sy=y+ny*offset
            path.append((round(sx),round(sy)))
            for py in range(round(sy)-2,round(sy)+3):
                for px in range(round(sx)-2,round(sx)+3):
                    if shade[py,px] or hypot(px-sx,py-sy)>width:continue
                    shade[py,px]=6 if sign>0 and u<.56 else 7
        ImageDraw.Draw(filament).line(path,7)
        shade[shade==0]=np.asarray(filament)[shade==0]
    if second_arm:
        # A fine wisp releases from the upper contour, then curls back.
        wisp=Image.new("L",im.size)
        path=[]
        for i in range(32,74):
            x,y,nx,ny,r=samples[i]
            u=(i-32)/44
            gap=(3.9+.85*sin(phase+.3))*sin(pi*u*.64)-.6
            path.append((round(x-nx*(r+gap)),round(y-ny*(r+gap))))
        ImageDraw.Draw(wisp).line(path,7)
        shade[shade==0]=np.asarray(wisp)[shade==0]
    mask=Image.fromarray(shade.astype('uint8'))
    im.paste(mask,mask=mask.point(lambda c:255 if c else 0))
    if second_arm:near_arm()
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

def middle(values,i):
    # Cubic Hermite in joint space, before snapping any point to the grid.
    # Account for the shorter exposure on either side of the main arc.
    a,b,c,d=values[i-1:i+3]
    h=TICKS[i+1]-TICKS[i]
    left=(c-a)*h/(TICKS[i+1]-TICKS[i-1])
    right=(d-b)*h/(TICKS[i+2]-TICKS[i])
    return (b+c)/2+(left-right)/8

def somersault():
    assert len(KEYS)==len(TICKS)==len(FLOW)
    frames=[]
    for i,(key,flow) in enumerate(zip(KEYS,FLOW)):
        frames.append(draw(key,flow))
        if i and i+1<len(KEYS) and TICKS[i+1]-TICKS[i]==2:
            mid=[middle(np.array(track),i) for track in zip(*KEYS)]
            frames.append(draw(mid,middle(np.array(FLOW),i)))
    assert len(frames)==len(MS)
    return frames

# With a running start the torso is already pitched forward. Draw the
# arm through and gather the trailing foot before joining the same roll.
def running_entry():
    return [draw(key,flow) for key,flow in [
        ((44,-6,5,(10,2, 4,16),(-4,12,-7,26),(-10,-8,-18,-3),-10,-49,-34),(-10, 4,27)),
        ((43,-6,5,(11,1, 4,15),(-3,12,-8,24),( -9,-7,-15, 1), -7,-47,-35),(-12,10,27)),
        ((44,-6,5,(12,0, 4,14),(-1,12,-9,22),( -7,-5,-10, 4), -3,-44,-36),(-10,17,27)),
        ((47,-7,5,(13,-1,4,12),( 2,12,-9,19),( -4,-4,  1, 5),  2,-39,-37),( -3,23,27)),
        ((52,-7,5,(13,-3,4,10),( 6,10,-8,15),(  0,-3,  9, 1),  9,-30,-38),(  9,28,27)),
        ((59,-8,4,(13,-4,5, 9),( 9, 7,-6,12),(  3,-3, 13,-3), 15,-20,-39),( 25,29,27)),
    ]]
