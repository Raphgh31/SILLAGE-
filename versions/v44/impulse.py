"""Dash au sol et en vol (V44). Angles mesurés dans le sens horaire depuis l'axe x du monde, en degrés."""
from math import sin, cos, radians, hypot, sqrt
from hover import np, Image, pal
from salto import draw

# Un dash = une foulée explosive. Départ ramassé, poussée de la jambe d'appui,
# glisse tenue buste penché (~45°), freinage sur le pied avant.
# tick, spine, pelvis dy, trailing thigh/shin, driving thigh/shin,
# rear shoulder/forearm, leading shoulder/forearm, cape, mid hair, ends.
GLIDE=[56,7, 160,168, 36,112, 66,14, 160,176, 24,-10,-14]
keys=np.array([
 [0, 24,6,   96,132, 66,110, 100,140, 88,-10, 16,10,20],
 [9, 36,13, 118,146, 60,118, 130,110, 124,150, 22,16,24],
 [17,50,9,  150,160, 46,112, 84,30, 150,172, 18,0,0],
 [23]+GLIDE,
 [33,55,7, 158,167, 38,113, 68,16, 158,175, 30,-14,-8],
 [44,52,7, 156,166, 40,114, 70,18, 156,174, 21,-6,-12],
 [56,32,6, 132,152, 66,98, 96,56, 124,150, 22,8,8],
 [66,20,8, 108,140, 78,106, 104,92, 98,122, 26,18,28],
 [76,15,2,  86,118, 52,114, 100,150, 61,-39, 43,55,81],
],float)
air_keys=keys.copy()
air_keys[0]=[0,22,3, 82,126, 58,112, 104,140, 80,-20, 20,16,24]
air_keys[1]=[9,30,0, 12,96, -6,84, 112,116, 104,146, 22,18,26]
ground_keys=keys.copy()
ground_keys[0]=[0,18,4, 91,112, 55,110, 108,149, 63,-47, 21,19,54]
ground_keys[-1]=[76,10,2, 85,119, 62,105, 96,135, 80,-40, 24,21,39]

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
