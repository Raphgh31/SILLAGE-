"""First wall stride, in native pixels. The wall is x=0, ground y=0.
Key the pelvis, arms and free leg independently. Solve the loaded knee
from the ankle so the toe can stay planted while the weight passes it.
"""
from math import sin, cos, radians, hypot, sqrt
from hover import np, Image, pal
from salto import draw

# hip world, torso inclination, lead ankle relative to hip, trailing knee
# and ankle, boot angles, cape direction, hair bend and tip
KEYS = [
 (-89,-30, 46,  1,16, -10,11,-22,21,  17, 26,  2,  4, -5),
 (-82,-32, 44,  3,14,  -9,12,-20,26,  12, 27,  0,  5,  0),
 (-76,-35, 40,  6,12,  -9,13,-21,25,   7, 33, -4, -1,  4),
 (-70,-39, 35, 10,10, -10,12,-22,22,   3, 40, -8, -8,  4),
 (-64,-43, 29, 13, 8, -10,12,-24,20,  -6, 43,-13,-13,  1),
 (-58,-47, 22, 16, 5,  -9,13,-24,19, -16, 43,-18,-17, -4),
 (-53,-51, 15, 19, 2,  -7,14,-22,19, -31, 39,-23,-21, -6),
 (-48,-55,  8, 22,-2,  -5,15,-20,19, -45, 32,-28,-26,-10),
 (-43,-59,  2, 24,-6,  -2,15,-17,20, -60, 23,-34,-32,-14),
 (-39,-63, -4, 26,-9,   1,15,-13,22, -74, 14,-41,-38,-20),
 (-35,-67,-10, 28,-11,  4,15, -9,24, -85,  7,-47,-45,-27),
 (-32,-70,-16, 27,-11,  7,14, -4,25, -90, -3,-53,-52,-34),
 (-30,-74,-22, 25, -7,  9,13,  0,26, -90,-15,-59,-59,-42),
 (-29,-78,-28, 24, -3, 11,11,  4,25, -90,-28,-66,-66,-51),
 (-29,-83,-34, 24,  2, 11,10,  6,23, -90,-42,-73,-73,-61),
 (-30,-89,-40, 25,  8, 10, 9,  6,22, -90,-57,-80,-80,-72),
 (-31,-95,-45, 26, 14,  8, 9,  5,22, -90,-70,-86,-86,-81),
]

def frame(t):
    x,y,a,u,v,k,l,m,n,shoe,free,cape,bend,tip=t
    # Inverse transform joints into torso coordinates for the sprite renderer.
    def local(x,y):
        c,s=cos(radians(a)),sin(radians(a))
        return x*c+y*s,y*c-x*s
    r=hypot(u,v)
    h=sqrt(max(0,15.6**2-r*r/4))
    knee=local(u/2+v*h/r,v/2-u*h/r)
    front=(*knee,*local(u,v))
    back=(*local(k,l),*local(m,n))
    f=(46-a)/91
    swing=sin(f*3.14159)
    arm=(-10+6*swing,-7+5*swing,-16+15*swing,-12+15*swing)
    far=((10+2*swing,-12-3*swing),(12,-21-4*swing),(13,-24-4*swing))
    key=(a,0,0,front,back,arm,-a*.55,bend-a,cape+22-a)
    return draw(key,(bend,tip,22),second_arm=far,point=(shoe-a,free-a),narrow=.5)

def build():
    # One sample per simulation step, including the exact foot lock.
    sheet=Image.new('RGBA',(8*160,8*112))
    track=[]
    for i in range(64):
        j,r=divmod(i,4)
        t=np.array(KEYS[j])+(np.array(KEYS[j+1])-KEYS[j])*r/4
        x,y=map(round,t[:2])
        if i>=44:t[3:5]=(-5-x,-81-y)
        track.append((x,y))
        cell=Image.fromarray(pal[frame(t)])
        sheet.paste(cell,(i%8*160,i//8*112))
    return sheet,track
