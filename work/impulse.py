"""Ground and air dash. Joint angles measured clockwise from world x, in degrees."""
from math import sin, cos, radians, hypot, sqrt
from hover import np, Image, pal
from salto import draw

# tick, spine, pelvis dy, trailing thigh/shin, driving thigh/shin,
# rear shoulder/forearm, leading shoulder/forearm, cape, mid hair, ends.
keys=np.array([
 [0, 46, 5, 122,141, 23,142, 128,174, 47,-42, -4,-27,-38],
 [6, 35, 4, 101,157,  3,126, 112,155, 60,-61,  1,-12,-21],
 [11,33, 6,  75,164,-31, 98, 102,139, 65,-78,  8,  6,  0],
 [15,56, 3, 117,176,-23,102, 150,203, 30,-45, 16, 13, 19],
 [20,80, 0, 164,179,  4,139, 188,209,  3,-14, 28, -5, 14],
 [24,83,-1, 180,178, 82,165, 186,201, -5, -6, 35,-14,-13],
 [31,79,-2, 175,184, 111,176, 184,193, -2, -8, 31, -8,-20],
 [38,77,-2, 169,180, 93,167, 174,196,  4,-16, 28,  3,  4],
 [44,72,-1, 155,173, 40,150, 164,191, 12,-26, 34,  9, 17],
 [51,54, 0, 123,157, -6,111, 139,162, 34,-53, 26, 16, 28],
 [60,41, 0, 125,149, 24,139, 128,170, 45,-46, 18, 20, 33],
 [68,27, 1, 101,135, 36,125, 108,158, 53,-44, 27, 37, 58],
 [76,15, 2,  86,118, 52,114, 100,150, 61,-39, 43, 55, 81],
],float)

# Separate launch and catch. The middle of the stride is airborne in both.
air_keys=keys
ground_keys=keys.copy()
ground_keys[:4]=[
 [0, 17, 4,  91,112, 55,110, 108,149, 63,-47, 21, 19, 54],
 [6, 37,10,  94,146, 23,115, 128,169, 50,-61, 10,  8, 30],
 [11,49,15, 101,157, -7,100, 147,188, 39,-67,  2,-10, 10],
 [15,62,12, 118,152,-16,103, 164,203, 22,-46, 11, -7,-10]]
ground_keys[4:9,2]=[8,6,5,6,8]
ground_keys[9:]=[
 [51,49,11, 132,160, -9, 68, 153,174, 42,-55, 28, 10, 18],
 [60,31,14, 107,154, 19, 71, 122,166, 72,-36, 16, 11, 37],
 [68,25,10,  97,133, 34, 87,  95,143, 82,-43,  6,  0, 18],
 [76,10, 2,  85,119, 62,105,  96,135, 80,-40, 24, 21, 39]]
ground_keys=np.insert(ground_keys,10,[56,38,10,119,164,9,65,136,172,54,-38,22,18,34],axis=0)

def frame(i,ground=False):
    keys=ground_keys if ground else air_keys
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
    front,back=leg(u,v),leg(k,l)
    shoes=[v-71-a,l-82-a]
    def plant(dx):
        # Bend at the knee while the ankle stays on a fixed world point.
        dy=32-round(y)
        r=hypot(dx,dy)
        h=sqrt(max(0,15.5**2-r*r/4))
        def local(x,y):
            c,s=cos(radians(a)),sin(radians(a))
            return x*c+y*s,y*c-x*s
        return (*local(dx/2+dy*h/r,dy/2-dx*h/r),*local(dx,dy))
    if ground:
        if i<=17:
            front=plant(-4-.7*i-max(0,i-14)**2*.175)
            shoes[0]=-a
        if i>=51:
            w=min(1,(i-51)/5)
            target=plant(4+12*((76-max(i,56))/20)**2)
            back=tuple(m+(n-m)*w for m,n in zip(back,target))
            shoes[1]+=w*(-a-shoes[1])
    pose=(a,0,y,front,back,(*elbow,*hand),-a*.54,hair-a,cloth+22-a)
    stretch=max(0,min(1,(a-55)/23))
    sprite=draw(pose,(hair,tip,23+5*stretch),second_arm=(far,fist,extend(fist,z,3)),
                point=shoes,narrow=.5,drape=(.94-.18*stretch,1.16+.2*stretch))
    if ground:sprite[94:,:]=0
    return sprite

def build():
    sheet=Image.new('RGBA',(8*160,19*112))
    for i in range(152):
        sheet.paste(Image.fromarray(pal[frame(i%76,i>=76)]),(i%8*160,i//8*112))
    return sheet
