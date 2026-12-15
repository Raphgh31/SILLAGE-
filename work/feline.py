"""Réception V50. Coordonnées monde en pixels de l'atlas, sol à y=94.
Les clés datées en 60es de seconde précèdent la résolution des articulations.
"""
from math import cos,sin,radians,hypot,sqrt
from hover import Image,np,pal
from salto import draw

# temps, bassin xy, inclinaison, tête absolue, chevilles xy, angle des bottes,
# poignet au sol xy, bras libre (deux angles), cape, chevelure racine/milieu/pointe
fall=[
 (-5,65,56, 8, 8, 72,85,54,76,45,63, 72,55,176,210, 58,48,68,95),
 (-2,65,57,15,12, 72,87,49,78,25,55, 78,61,169,193, 52,40,65,98),
 (0,65,60,24,16, 72,89,46,79,0,45, 82,64,160,174, 45,32,61,90)]
still=[
 (2,63,69,46,29, 72,89,41,84,0,49, 84,79,170,182, 38,15,48,80),
 (4,61,76,65,42, 72,89,36,86,0,51, 85,91,188,198, 31,0,25,64),
 (6,60,79,71,48, 72,89,36,86,0,51, 85,91,195,206, 18,-18,-9,34),
 (9,60,78,69,40, 72,89,36,86,0,51, 85,91,187,190, 5,-32,-53,-13),
 (13,60,78,66,23, 72,89,36,86,0,51, 85,91,169,160, 1,-24,-48,-66),
 (17,61,77,64,10, 72,89,36,86,0,51, 85,91,153,140, 5,-15,-24,-51),
 (20,62,74,55,5, 72,89,39,86,0,51, 84,86,139,123, 6,-11,-17,-36),
 (24,64,67,35,0, 72,89,46,84,0,45, 78,75,121,104, 0,-12,-30,-44),
 (28,65,59,15,-3, 71,88,54,82,16,53, 65,63,93,42, -4,-9,-23,-53),
 (32,66,54,4,-2, 70,83,59,76,50,73, 55,52,61,-22, 7,3,-7,-45),
 (36,66,53,3,0, 70,82,60,74,59,78, 54,50,48,-18, 19,11,8,-20)]
run=[
 (2,63,69,48,25, 62,89,40,83,0,37, 89,79,175,187, 39,14,43,74),
 (4,61,76,66,32, 52,86,37,76,32,18, 89,91,187,198, 31,1,16,53),
 (5,62,77,68,28, 47,85,39,72,40,14, 84,91,190,202, 25,-10,0,32),
 (6,64,75,65,18, 42,83,42,70,46,8, 79,91,182,192, 19,-16,-15,8),
 (8,66,67,56,7, 41,78,59,76,39,12, 77,77,162,165, 13,-15,-22,-9),
 (10,66,61,51,2, 39,71,72,86,16,0, 84,60,158,179, 14,-13,-18,-21),
 (12,66,57,48,1, 41,66,75,87,6,0, 89,49,163,187, 18,-10,-15,-25)]
def joint(x,y,u,v,r,sign):
    dx,dy=u-x,v-y
    d=hypot(dx,dy)
    w=sign*sqrt(max(0,r*r-d*d/4))/max(d,.01)
    return (x+u)/2+dy*w,(y+v)/2-dx*w

def landing_leg(segment,trail,knee,ankle,far,angle):
    # Profils en demi-largeurs de pixels. Cuisse pleine, galbe haut du
    # mollet, cheville resserrée et talon découpé comme sur la foulée 31.
    hip=(0,0)
    segment(9 if far else 8,hip,knee,
            [(-.06,2.7),(.18,4.05),(.4,4.1),(.62,3.55),(.8,2.85)])
    segment(2 if far else 3,hip,knee,
            [(.52,3.65),(.73,3.4),(.98,2.9),(1.13,2.15)])
    segment(2,knee,ankle,
            [(-.12,2.1),(.06,2.55),(.29,3.15),(.48,2.85),(.84,1.95),(1.07,1.75)])
    if not far:
        segment(3,knee,ankle,[(-.07,1.95),(.2,2.55),(.41,2.32),(.73,1.22)])
    trail(ankle,angle,2,(-2.2,-2),(1.9,-1.7),(2.3,.15),(4.5,1.4),
          (6.6,1.9),(6.9,3.8),(2.8,4),(.2,3),(-.5,4),(-2,3.7),(-2.2,1.3))

def frame(i,sprint=False):
    keys=np.array(fall+(run if sprint else still),float)
    j=min(len(keys)-2,np.searchsorted(keys[:,0],i,'right')-1)
    p,b,c,q=keys[[max(0,j-1),j,j+1,min(len(keys)-1,j+2)]]
    span=c[0]-b[0]
    t=(i-b[0])/span
    _,x,y,a,head,u,v,m,n,h,k,wx,wy,e,f,cloth,root,mid,tip=b+(c-b)*t*t*(3-2*t)+span*t*(1-t)*((1-t)*(c-p)/(c[0]-p[0])-t*(q-b)/(q[0]-b[0]))
    C,S=cos(radians(a)),sin(radians(a))
    def local(X,Y):
        return (X-x)*C+(Y-y)*S,(Y-y)*C-(X-x)*S
    def leg(X,Y,length=15):
        return (*local(*joint(x,y,X,Y,length,1)),*local(X,Y))
    sx,sy=x-3*C+13*S,y-3*S-13*C
    elbow=joint(sx,sy,wx,wy,10,-1)
    def extend(start,deg,r):
        return start[0]+r*cos(radians(deg-a)),start[1]+r*sin(radians(deg-a))
    far=extend((2,-13),e,10)
    wrist=extend(far,f,10)
    contact=4<=i<=(6 if sprint else 17)
    if contact:wy=91
    # Garder le pan de cape au-dessus du mollet.
    cloth+=np.interp(i,[0,4,7,10,12] if sprint else [0,4,7,13,20,28],
                     [0,13,17,7,0] if sprint else [0,13,28,21,14,0])
    # Raccourci de perspective au pli du genou. Garder la pointe au sol.
    rear=15-np.interp(i,[0,4,9,17,21,26],[0,.8,1,1,.6,0]) if not sprint else 15
    back=leg(m,n,rear)
    if not sprint:
        # Amener le genou au sol sans déplacer le bassin ni la paume.
        weight=np.interp(i,[1,3,5,6,15,17,20,23],[0,.3,.9,1,1,.85,.25,0])
        target=(*local(52,91),*local(38,85))
        back=tuple(r+(s-r)*weight for r,s in zip(back,target))
    pose=(a,x-66,y-57,leg(u,v),back,(*local(*elbow),*local(wx,wy)),head-a,root-a,cloth-a)
    cell=draw(pose,(mid,tip,25),second_arm=(far,wrist,extend(wrist,f,3)),
              point=(h-a,k-a),palm=local(wx+3,93) if contact else None,
              leg_art=landing_leg,drape=(.82,1.14))
    if contact:
        w=round(wx)
        cell[92,w-1:w+4]=8
        cell[93,w-1:w+6]=8
        cell[93,w+3]=9
    # La mèche de tempe passe devant la joue après la compression.
    lift=np.interp(i,[2,6,9,12] if sprint else [2,6,10,16,24],
                   [0,4,2,0] if sprint else [0,4,6,4,0])
    if lift>0:
        cx,cy=1+(head-a)*.09,-21+(head-a)*.09
        X,Y=round(x+cx*C-cy*S),round(y+cx*S+cy*C)
        for t in range(2,5+round(lift)):
            u=X+round(4+lift*.5*sin(t*.31))
            cell[Y+t,u]=7
            if t<3+lift:cell[Y+t,u-1]=6
    cell[94:]=0
    return cell

def append(sheet):
    out=Image.new('RGBA',(1280,sheet.height+7*112))
    out.paste(sheet)
    frames=[frame(i) for i in range(-5,37)]+[frame(i,True) for i in range(13)]
    for j,cell in enumerate(frames):
        out.paste(Image.fromarray(pal[cell]),(160*(j%8),sheet.height+112*(j//8)))
    return out
