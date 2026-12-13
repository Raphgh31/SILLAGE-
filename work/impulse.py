"""Air stride. Joint angles measured clockwise from world x, in degrees."""
from math import sin, cos, radians
from hover import np, Image, pal
from salto import draw

# tick, spine, pelvis dy, trailing thigh/shin, driving thigh/shin,
# rear shoulder/forearm, leading shoulder/forearm, cape, mid hair, ends.
keys=np.array([
 [0, 46, 5, 122,141, 23,142, 128,174, 47,-42, -4,-27,-38],
 [6, 35, 4, 101,157,  3,126, 112,155, 60,-61,  1,-12,-21],
 [12,35, 3,  78,168,-24,105, 121,151, 53,-69,  7,  8,  4],
 [16,49, 2, 104,164,-29, 94, 144,179, 32,-51, 14,  9, 18],
 [23,65,-1, 147,165,-14,116, 167,200,  7,-20, 26, -6,  6],
 [30,69,-2, 161,167,  1,142, 175,194, -2,-10, 30, -3,-12],
 [39,66,-2, 159,172, 12,151, 168,184,  2,-14, 33,  6,  3],
 [49,57,-1, 145,168, 18,143, 148,175, 19,-29, 26, 10, 21],
 [60,41, 0, 125,149, 24,139, 128,170, 45,-46, 18, 20, 33],
 [68,27, 1, 101,135, 36,125, 108,158, 53,-44, 27, 37, 58],
 [76,15, 2,  86,118, 52,114, 100,150, 61,-39, 43, 55, 81],
],float)

def frame(i):
    j=np.searchsorted(keys[:,0],i,'right')-1
    p,b,c,q=keys[[max(0,j-1),j,j+1,min(len(keys)-1,j+2)]]
    span=c[0]-b[0]
    t=(i-b[0])/span
    _,a,y,u,v,k,l,e,h,w,z,cloth,hair,tip=b+(c-b)*t*t*(3-2*t)+span*t*(1-t)*((1-t)*(c-p)/(c[0]-p[0])-t*(q-b)/(q[0]-b[0]))
    def extend(origin,angle,length):
        r=radians(angle-a)
        return origin[0]+length*cos(r),origin[1]+length*sin(r)
    def chain(start,angle,lower,length):
        joint=extend(start,angle,length)
        return joint,extend(joint,lower,length)
    def leg(top,low):
        knee,foot=chain((0,0),top,low,15)
        return (*knee,*foot)
    elbow,hand=chain((-3,-13),e,h,10)
    far,fist=chain((2,-13),w,z,10.5)
    pose=(a,0,y,leg(u,v),leg(k,l),(*elbow,*hand),-a*.54,hair-a,cloth+22-a)
    return draw(pose,(hair,tip,23),second_arm=(far,fist,extend(fist,z,3)),
                point=(v-71-a,l-82-a),narrow=.5,drape=(.94,1.16))

def build():
    sheet=Image.new('RGBA',(8*160,10*112))
    for i in range(76):
        sheet.paste(Image.fromarray(pal[frame(i)]),(i%8*160,i//8*112))
    return sheet
