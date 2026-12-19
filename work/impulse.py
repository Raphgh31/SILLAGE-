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


# Le torse accompagne la translation. La jambe libre dessine la foulée.
# Même chronologie pour comparer les silhouettes à portée constante.
def score(style,ground):
    lanes=np.array([
      [0,14,4,91,112,55,110,108,149,63,-47,21,19,54],
      [8,22,6,104,121,42,115,91,62,107,115,23,17,40],
      [17,28,8,121,134,25,109,66,2,145,163,22,8,21],
      [25,31,6,142,153,16,108,52,-9,156,173,16,0,9],
      [36,31,5,148,162,20,104,49,-12,162,178,11,-7,-4],
      [45,30,5,138,165,27,97,54,-7,157,175,15,-5,-11],
      [51,28,6,126,160,40,83,67,13,144,167,19,0,-6],
      [56,25,7,111,151,47,78,79,31,131,157,22,6,1],
      [63,19,7,90,137,55,92,94,83,107,123,26,13,12],
      [70,14,4,80,121,65,99,102,133,81,12,26,20,27],
      [76,10,2,85,119,62,105,96,135,80,-40,24,21,39]
    ],float)
    for row in lanes:
        t=row[0]
        w=min(1,t/19,(76-t)/21)
        if style=='A':
            row[1:11]+=w*np.array([6,0,-16,11,-23,18,-16,-23,-24,-19])
        elif style=='B':
            row[1:11]+=w*np.array([2,4-7*sin(t/76*3.14159),7,8,17,26,27,37,8,2])
        elif style=='C':
            row[1:11]+=w*np.array([-9,4,-8,-18,14,-33,-31,10,-7,6])
        if not ground:
            row[2]=2-2*w
            row[3:6]+=[-16*(1-w),11,-10]
            row[6]+=17
            row[11:]-=[4,5,8]
    return lanes

scores={(v,g):score(v,g) for v in 'ABCF' for g in (False,True)}
def frame(i,ground=False,style='F',track=None,entry=None):
    keys=(ground_keys if ground else air_keys) if style=='V68' else scores[style,ground]
    j=np.searchsorted(keys[:,0],i,'right')-1
    p,b,c,q=keys[[max(0,j-1),j,j+1,min(len(keys)-1,j+2)]]
    span=c[0]-b[0]
    t=(i-b[0])/span
    _,a,y,u,v,k,l,e,h,w,z,cloth,hair,tip=b+(c-b)*t*t*(3-2*t)+span*t*(1-t)*((1-t)*(c-p)/(c[0]-p[0])-t*(q-b)/(q[0]-b[0]))
    if entry:
        # Variations d'entrée uniquement. Raccord exact à la poussée commune.
        weight=(1-i/17)**2
        if entry=='run':
            a+=9*weight; k-=29*weight; l+=12*weight
            e-=42*weight; h-=101*weight; hair-=17*weight; tip-=35*weight
        elif entry=='turn':
            a-=17*weight; y+=3*weight; k+=21*weight
            w+=36*weight; z+=94*weight; tip+=48*weight
        elif entry=='land':
            y+=5*weight; a+=8*weight; l+=20*weight; tip-=32*weight
        elif entry=='cut':
            e-=71*weight; h-=114*weight; w+=30*weight; z+=68*weight
        elif entry=='fall':
            u-=39*weight; v-=35*weight; k-=24*weight; tip-=71*weight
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
        elif i<24 and style!='V68':
            # Décoller en déroulant la cheville, sans saut du genou à 18.
            blend=(i-17)/7
            blend=blend**2*(3-2*blend)
            release=plant(-17.475-(i-17)*.72)
            front=tuple(m+(n-m)*blend for m,n in zip(release,front))
            shoes[0]=-a+blend*(shoes[0]+a)
        if i>=51:
            w=min(1,(i-51)/5)
            target=plant(4+12*((76-max(i,56))/20)**2)
            back=tuple(m+(n-m)*w for m,n in zip(back,target))
            shoes[1]+=w*(-a-shoes[1])
    if track is not None:
        def world(x,y0):
            c,s=cos(radians(a)),sin(radians(a))
            return [round(x*c-y0*s,2),round(y+x*s+y0*c-37,2)]
        track.append([[0,round(y-37,2)],world(*front[2:]),world(*back[2:]),
                      world(*front[:2]),world(*back[:2]),world(0,-18)])
    pose=(a,0,y,front,back,(*elbow,*hand),-a*.54,hair-a,cloth+22-a)
    stretch=max(0,min(1,(a-55)/23))
    sprite=draw(pose,(hair,tip,23+5*stretch),second_arm=(far,fist,extend(fist,z,3)),
                point=shoes,narrow=.5,drape=(.94-.18*stretch,1.16+.2*stretch))
    if ground:sprite[94:,:]=0
    return sprite

def build(style="F",track=None):
    sheet=Image.new('RGBA',(8*160,19*112))
    for i in range(152):
        sheet.paste(Image.fromarray(pal[frame(i%76,i>=76,style,track)]),(i%8*160,i//8*112))
    return sheet


def entries(tracks):
    sheet=Image.new('RGBA',(8*160,11*112))
    for n,name in enumerate(('run','turn','land','cut','fall')):
        tracks[name]=[]
        for i in range(17):
            j=n*17+i
            pixels=frame(i,name!='fall','F',tracks[name],name)
            sheet.paste(Image.fromarray(pal[pixels]),(j%8*160,j//8*112))
    return sheet
