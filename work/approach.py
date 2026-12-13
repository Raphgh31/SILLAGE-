"""Run, compress, leap, catch with the hand, plant, sprint.
World coordinates in sprite pixels, wall x=0, floor y=0. One tick is 1/240 s.
"""
from math import sin, cos, radians, hypot, sqrt
from hover import np, Image, pal
from salto import draw

# Tick, hip, lean, lead ankle, free knee/ankle, shoe angles,
# cape/hair angles, catching wrist relative to hip, free elbow and wrist.
KEYS = np.array([
 (0, -97,-30,43,   7,25,  -9,11,-22,19,   0,32,   3,  1,  4, 20,-14, -10,-7,-17,-12),
 (6, -88,-24,51,  -2,19,  -5,14,-20,17,   0,38,  11, 10,  6, 18,-10, -12,-9,-18,-16),
 (11,-82,-22,55,  -8,17,   3,14,-11,19,   0,33,  16, 15, 10, 17, -8, -13,-9,-20,-16),
 (18,-74,-30,43, -16,25,  12, 8,  0,17,   0,12,   1,  4, 15, 20,-16, -11,-7,-19,-12),
 (25,-67,-47,34, -18,23,  14, 2,  7,15,  29, 0, -13, -9,  6, 22,-21, -11,-5,-19, -8),
 (34,-58,-62,31, -18,19,  15,-3, 10,11,  41,-9, -23,-20, -8, 24,-24, -10,-4,-18, -6),
 (43,-49,-70,29, -14,17,  14,-6, 12, 8,  30,-30,-16,-15,-17, 26,-24, -10,-4,-17, -3),
 (49,-43,-72,29,  -9,18,  14,-8, 16, 6,  18,-50, -6, -4,-12, 27,-22,  -9,-4,-16, -2),
 (55,-37,-71,30,  -3,20,  14,-6, 20, 4,  10,-68,  3,  7, -3, 28,-20,  -8,-3,-14,  1),
 (60,-32,-68,29,   3,21,  13,-10,22,-3,   1,-80,  9, 14,  8, 28,-21,  -7,-3,-12,  3),
 (64,-28,-64,25,   6,23,   9,-13,22, -5, -7,-86, 17, 25, 24, 24,-24,  -5,-3, -9,  5),
 (68,-25,-61,19,   7,24,   4,-15,20, -7,-12,-90, 18, 27, 30, 21,-27,  -3,-3, -5,  6),
 (74,-23,-60,14,   8,23,   3,-15,18, -8,-16,-90,  9, 17, 26, 19,-28,   0,-3,  2,  6),
 (80,-24,-61, 8,   9,22,   4,-15,19, -7,-23,-90, -5,  1, 15, 20,-27,   3,-4,  8,  3),
 (86,-26,-62, 0,  10,21,   7,-14,21, -4,-29,-90,-24,-23, -5, 22,-24,   5,-6, 13, -2),
 (92,-28,-64,-10, 11,20,   9,-13,23,-12,-38,-90,-41,-40,-20, 24,-25,   6,-8, 15, -8),
 (98,-29,-67,-22, 10,20,  10,-12,24, -6,-47,-90,-57,-56,-39, 16,-12,   6,-8, 14,-12),
 (105,-30,-73,-32, 8,21,  14, -6,25,  4,-59,-90,-74,-72,-100, 2,  2,   6,-7, 13,-15),
 (112,-31,-84,-37, 7,21,  15,  1,26, 15,-70,-90,-94,-50,-167,-12,11,   7,-6, 14,-15),
],dtype=float)

def sample(i):
    # Hermite interpolation in joint space before quantisation.
    j=np.searchsorted(KEYS[:,0],i,side='right')-1
    a,b,c,d=KEYS[[max(0,j-1),j,j+1,min(len(KEYS)-1,j+2)]]
    span=c[0]-b[0]
    t=(i-b[0])/span
    return b+(c-b)*t*t*(3-2*t)+span*t*(1-t)*((1-t)*(c-a)/(c[0]-a[0])-t*(d-b)/(d[0]-b[0]))

def frame(i):
    _,x,y,a,u,v,k,l,m,n,shoe,free,cape,bend,tip,wx,wy,ex,ey,tx,ty=sample(i)
    x,y=round(x),round(y)
    def local(x,y):
        c,s=cos(radians(a)),sin(radians(a))
        return x*c+y*s,y*c-x*s
    if i<=18:u,v=-90-x,-5-y
    if i>=65:m,n=-5-x,-68-y;free=-90
    def solve(u,v,radius):
        r=hypot(u,v)
        h=sqrt(max(0,radius**2-r*r/4))
        return u/2+v*h/r,v/2-u*h/r
    # Planted leg at takeoff becomes the trailing leg after the leap.
    front=(*local(*solve(u,v,15.4)),*local(u,v))
    if i>=60:
        mix=min(1,(i-60)/8)
        ku,lu=solve(m,n,15.5)
        k+=mix*(ku-k);l+=mix*(lu-l)
    back=(*local(k,l),*local(m,n))
    pin=60<=i<=92
    if pin:wx,wy=-4-x,-89-y
    # Bend the catching elbow down and away from the face under load.
    sx=2*cos(radians(a))+13*sin(radians(a))
    sy=2*sin(radians(a))-13*cos(radians(a))
    dx,dy=wx-sx,wy-sy
    r=hypot(dx,dy)
    h=sqrt(max(0,11**2-r*r/4))
    elbow=local(sx+dx/2-dy*h/r,sy+dy/2+dx*h/r)
    far=(elbow,local(wx,wy),local(wx+2,wy-1))
    key=(a,0,0,front,back,(ex,ey,tx,ty),-a*.54,bend-a,cape+22-a)
    # The cape gathers into the narrow fall of the wall sprint as the torso rights itself.
    g=min(1,max(0,(i-86)/26));g=g*g*(3-2*g)
    f=draw(key,(bend,tip,22),second_arm=far,point=(shoe-a,free-a),narrow=.5,drape=(1-.45*g,1+.12*g))
    if pin:
        # Flat palm, fingers together pointing up.
        X,Y=66-x,57-y-89
        f[Y-5:Y+2,X-3:X]=8
        f[Y-6,X-2:X]=8
        f[Y-2:Y+2,X-4]=9
    f[:,66-x:]=0
    f[57-y:,:]=0
    return f,(x,y)

def build():
    sheet=Image.new('RGBA',(8*160,14*112))
    track=[]
    for i in range(112):
        f,hip=frame(i)
        track.append(hip)
        sheet.paste(Image.fromarray(pal[f]),(i%8*160,i//8*112))
    return sheet,track
