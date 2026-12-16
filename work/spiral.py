"""Six dessins pour la pirouette. Cellules et palette natives de Sillage."""
from math import hypot
from hover import Image,ImageDraw,np,pal,src
from feline import landing_leg

# Hanches, épaules, genoux/chevilles et bouts des bottes.
# Le genou relevé des deux profils encadre le passage de dos.
legs=[
 ((65,56),(62,42), (79,52,73,66,86),(63,70,58,83,44)),
 ((68,56),(55,47), (61,68,76,71,-20),(81,58,92,67,7)),
 ((68,56),(59,45), (68,70,80,79,18),(82,59,90,72,48)),
 ((66,56),(69,42), (55,65,57,79,55),(79,62,88,74,45)),
 ((66,56),(70,42), (80,53,71,66,72),(59,69,67,81,35)),
 ((66,56),(69,42), (78,60,71,73,53),(61,70,63,84,38))]
# Coude, main et pointe blanche. Le bras libre ne porte rien.
arms=[
 ((64,29),(74,23),(99,26), (74,47),(71,38)),
 ((49,55),(42,63),(23,80), (58,36),(66,28)),
 ((54,54),(46,60),(24,74), (65,36),(74,29)),
 ((75,51),(84,54),(110,50), (57,37),(46,31)),
 ((80,46),(90,40),(114,46), (60,45),(50,48)),
 ((79,48),(87,42),(108,28), (61,47),(52,46))]
cloth=[
 [(63,41),(48,49),(39,46),(31,39),(39,54),(53,55),(65,47)],
 [(55,47),(71,42),(86,36),(96,28),(91,39),(72,46),(59,49)],
 [(58,44),(72,46),(91,41),(102,47),(92,47),(77,55),(62,51)],
 [(67,42),(79,48),(93,55),(95,63),(86,58),(72,56),(63,48)],
 [(71,41),(57,45),(41,43),(29,48),(39,48),(54,53),(69,49)],
 [(68,41),(53,45),(40,43),(34,36),(38,48),(52,52),(68,47)]]
# Masques des têtes indexées, points d'ancrage dans le dessin source et dans le tour.
heads=[
 (8,(44,24,82,45),(69,37),(63,35),False),
 (11,(54,40,95,58),(84,48),(50,41),True),
 (15,(63,29,100,53),(70,37),(54,37),False),
 (16,(61,29,100,55),(70,37),(68,35),True),
 (11,(54,40,95,58),(84,48),(74,36),False),
 (8,(44,24,82,45),(69,37),(71,35),False)]
# Bord extérieur et retour intérieur des accents, comme les aplats 12 et 19.
ribbons={
 1:[[(23,80),(-3,50),(20,6),(89,13)],[(89,13),(38,14),(21,42),(42,63)]],
 2:[[(24,74),(9,63),(15,39),(32,30)],[(32,30),(20,47),(32,56),(46,60)]],
 3:[[(110,50),(103,78),(39,84),(12,57)],[(12,57),(41,72),(79,62),(84,54)]],
 4:[[(114,46),(116,55),(99,68),(86,67)],[(86,67),(96,61),(93,51),(90,40)]]}
def curve(points):
    a,b,c,d=np.array(points)
    return [tuple(np.rint(a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3).astype(int)) for t in np.linspace(0,1,65)]

def frame(i):
    im=Image.new('L',(160,112)); d=ImageDraw.Draw(im)
    hip,shoulder,front,back=legs[i]
    elbow,hand,tip,free,palm=arms[i]
    def poly(k,*points):
        d.polygon([(round(x),round(y)) for x,y in points],k)
    def segment(k,a,b,widths):
        x,y=a; dx,dy=b[0]-x,b[1]-y
        length=hypot(dx,dy)
        def edge(t,r):
            return x+t*dx-r*dy/length,y+t*dy+r*dx/length
        poly(k,*[edge(t,r) for t,r in widths],*[edge(t,-r) for t,r in widths[::-1]])
    def shoe(a,angle,k,*points):
        from math import radians,cos,sin
        c,s=cos(radians(angle)),sin(radians(angle))
        poly(k,*[(a[0]+x*c-y*s,a[1]+x*s+y*c) for x,y in points])
    def leg(key,far):
        x,y,u,v,a=key
        def at_hip(k,start,end,widths):
            segment(k,hip if start==(0,0) else start,end,widths)
        landing_leg(at_hip,shoe,(x,y),(u,v),far,a)
    def arm(j,w,far):
        segment(9 if far else 8,shoulder,j,[(-.1,2),(.18,2.55),(.8,2),(1.05,1.8)])
        segment(1 if far else 3,j,w,[(-.12,2),(.13,2.55),(.67,2.15),(.96,1.75)])
        segment(1,j,w,[(.68,2.1),(1,1.85)])
        x,y=w
        poly(9 if far else 8,(x-2,y),(x,y-2),(x+2,y-1),(x+2,y+1),(x-1,y+2))
    def head():
        idx,(l,t,r,b),(ox,oy),(x,y),flip=heads[i]
        for v in range(t,b):
            for u in range(l,r):
                k=src[idx,v,u]
                if k not in (6,7,8,9,11):continue
                if idx==11 and v>51 and u<72:continue
                if idx in (15,16) and v>=46 and k in (8,9,11):continue
                d.point((x+(ox-u if flip else u-ox),y+v-oy),int(k))
    def streak():
        if i in ribbons:
            a,b=ribbons[i]
            poly(11,*curve(a),*curve(b))
        segment(11,hand,tip,[(.05,1.4),(.45,1.5),(.82,1),(1,0)])
        segment(1,hand,tip,[(-.18,1),(.025,1)])
        segment(1,hand,tip,[(.06,2.8),(.11,2.8)])
    if i in (1,2,4):streak()
    leg(back,True)
    arm(free,palm,True)
    segment(4,hip,shoulder,[(-.1,5),(.35,3.8),(.77,5.2),(1.12,4)])
    segment(5,hip,shoulder,[(.13,3),(.55,3.3),(.88,4.2),(1.17,2)])
    leg(front,False)
    segment(10,hip,shoulder,[(-.18,3),(-.02,5),(.15,4.6)])
    a,b,c,e,f,g,h=cloth[i]
    poly(4,a,b,c,e,f,g,h)
    poly(5,a,b,c,e,((e[0]+f[0])/2,(e[1]+f[1])/2),((c[0]+f[0])/2,(c[1]+f[1])/2),((g[0]+b[0])/2,(g[1]+b[1])/2),h)
    head()
    if i==2:
        segment(9,(59,45),(65,36),[(0,2.1),(1,1.8)])
        segment(1,free,palm,[(-.06,2.2),(.4,2.4),(.85,1.8)])
    if i==3:
        # Une mèche masque la joue au passage de dos.
        poly(6,(75,33),(72,42),(59,45),(51,40),(61,42),(64,34))
        poly(7,(73,32),(72,39),(65,42),(53,40),(59,39),(63,33))
        # Passage de dos, le pan du manteau coupe la ligne des épaules.
        poly(4,(62,40),(70,43),(65,53),(54,53),(44,48),(54,49))
        poly(5,(61,42),(68,45),(61,51),(46,49),(55,48))
    if i not in (1,2,4):streak()
    arm(elbow,hand,False)
    return np.array(im)

def append(sheet):
    out=Image.new('RGBA',(1280,sheet.height+112))
    out.paste(sheet)
    for i in range(6):
        out.paste(Image.fromarray(pal[frame(i)]),(160*i,sheet.height))
    return out
