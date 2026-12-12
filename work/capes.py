"""Run from work/ on V12. Indexed wall costumes for a separate playable study."""
from follow import hold, np, Image, ImageDraw
from hover import pal
from pathlib import Path
import base64, json, math, io
out=Path('../etudes/capes')
out.mkdir(parents=True,exist_ok=True)
atlas=Image.open('atlas.png').convert('RGBA')
ids=json.loads(Path('data.json').read_text())['wall_rest']
def cell(i):
    x,y=i%7*160,i//7*112
    return atlas.crop((x,y,x+160,y+112))
# Each fabric cross section gives height, leading edge and trailing edge.
# The inner surface, folded along the bias, has its own independent path.
cuts=[
('Référence V12',0,0,[]),
('Fil de soie',1,1,[(52,69,79),(60,69,79),(68,72,80),(74,74,79),(80,74,76),(83,73,73)]),
('Revers long',2,1.4,[(52,69,79),(60,69,80),(68,71,81),(73,72,81),(77,71,78),(81,68,72),(82,67,69)]),
('Pli couché',3,1,[(52,69,79),(60,69,81),(67,71,82),(72,74,82),(77,78,81),(80,80,80)]),
('Élan',4,2.4,[(52,69,79),(59,69,81),(65,70,82),(69,70,81),(72,68,79),(75,63,75),(77,57,70),(78,59,65)]),
('Croissant',2,2,[(52,69,79),(60,69,80),(68,72,82),(72,72,82),(76,69,80),(79,64,76),(80,61,73),(82,65,68)]),
('Ressac',5,2.5,[(52,69,79),(60,69,81),(67,71,81),(72,70,79),(76,66,74),(80,65,70),(83,67,71),(84,69,72)]),
('Ourlet levé',6,2,[(52,69,79),(60,69,81),(68,72,82),(73,73,82),(76,70,80),(78,64,77),(80,60,74),(81,64,71)]),
('Double pan',7,1.6,[(52,69,79),(60,69,81),(68,71,82),(73,71,82),(78,68,81),(82,64,79),(84,62,64)]),
('Fente courte',8,1,[(52,69,79),(60,69,80),(66,70,81),(71,72,82),(76,71,82),(80,68,81),(81,67,68)]),
('Plissé',9,1.5,[(52,69,79),(60,69,80),(67,71,81),(73,71,82),(80,70,82),(83,68,80),(85,67,69)]),
('Enroulée',10,1.4,[(52,69,79),(60,69,81),(68,71,82),(74,74,82),(78,73,80),(81,70,76),(83,68,72),(84,69,70)]),
('Sillage court',4,1.7,[(52,69,79),(60,69,81),(66,70,82),(69,69,81),(72,65,78),(74,61,74),(75,63,70)]),
('Chute libre',11,1.6,[(52,69,79),(60,69,80),(66,71,81),(72,72,81),(79,71,80),(85,73,79),(88,76,78)]),
('Vague basse',6,2.7,[(52,69,79),(60,69,80),(68,71,81),(74,72,81),(78,70,79),(81,66,76),(83,61,71),(84,64,68)]),
('Contrepli',12,1.8,[(52,69,79),(60,69,81),(67,71,82),(72,72,81),(78,69,78),(81,66,74),(83,64,68),(84,63,64)])]
from envol import models,flight
cuts.extend(models)
from raccord import panels,adapt
cuts.extend(panels)
def costume(n,j):
    k=min(7,j)
    a=hold(k,max(0,j-7))
    assert np.array_equal(pal[a],np.array(cell(ids[j])))
    if not n:return a
    if n<16:name,fold,amp,curve=cuts[n]
    b=a.copy()
    dy=[0,1,2,2,1,0,0,0][k]
    hip=[71,72,73,73,73,73,73,73][k]
    boot=Image.new('L',(160,112))
    ImageDraw.Draw(boot).polygon((hip-3,65+dy,hip,64+dy,79,67,82,66,82,73,80,73,hip,68+dy),2)
    cloth=np.isin(a,[4,5,12])
    cloth[:49+dy]=False
    b[cloth]=np.array(boot)[cloth]
    if n>=28:return adapt(n,j,a,cloth,boot,hip,dy)
    if n>=16:return flight(n,j,a,cloth,boot,hip,dy)
    phase=(j-7)*math.pi/6
    end=curve[-1][0]
    lift=[-6,-4,-1,1,2,1,0,0][k]
    for y in range(49+dy,end+lift+1):
        h=52+max(0,y-52-dy)*(end-52)/(end+lift-52-dy)
        u=max(0,(h-64)/(end-64))
        wave=amp*math.sin(phase+2.6*(1-u)) if k==7 else [-1.4,-.9,.15,.9,1.1,.55,.12,0][k]
        xoff=(hip-73)*(1-u)+wave*u**1.4
        l,r=[round(np.interp(h,*[np.array(curve)[:,i] for i in [0,col]])+xoff) for col in (1,2)]
        if y<=64+dy:
            xs=np.flatnonzero(cloth[y])
            if len(xs):l=xs[0]
            if y<=53+dy:r=xs[-1]
            if y<52+dy:l=xs[0]
        r=min(82,r)
        l=min(l,r)
        if fold in (7,8,9) and h>=66:
            forks={
                7:[(66,71,76,77,81),(71,71,77,78,82),(75,69,76,78,82),(79,66,72,78,81),(82,62,68,76,78),(84,60,61,75,73)],
                8:[(66,70,75,76,81),(73,72,77,78,82),(76,71,76,78,82),(79,69,73,79,81),(81,67,68,80,79)],
                9:[(66,71,75,76,81),(74,71,76,77,82),(79,70,75,77,82),(83,68,73,76,80),(85,67,68,75,75)]}
            keys=np.array(forks[fold])
            l,leftend,rightstart,r=[round(np.interp(h,keys[:,0],keys[:,i])+xoff*(1 if i<=2 else .5)) for i in range(1,5)]
            r=min(r,82)
        for x in range(l,r+1):
            if a[y,x] and not cloth[y,x]:continue
            v=(x-l+.5)/(r-l+1)
            t=(h-52)/(end-52)
            # Broad purple lining. The highlights stay attached to the shoulder.
            edge={1:.2,2:.54-.36*t,3:.66-.62*t,4:.65-.36*t,5:.25+.36*u,
                  6:.32,7:.43,8:.55,9:.32,10:.64-.52*t,11:.42-.21*t,12:.6-.37*t}[fold]
            c=4 if v<edge else 5
            if fold in (2,4,6,10,12) and t>.35 and v>1-(t-.35)*.52:c=4
            if fold in (1,3,11) and .25<t<.87 and abs(v-(.52+.22*t))<.095*math.sin((t-.25)*5):c=12
            if fold in (5,10) and u>.58 and v<(u-.58)*1.6:c=5
            if fold in (7,8,9) and h>=66:
                if x<=leftend:
                    c=5 if x>l+(leftend-l)*(.7 if fold==8 else .29) else 4
                elif x>=rightstart:
                    c=4 if fold!=9 or x<rightstart+2 else 5
                else:continue
            if fold in (7,8,9) and 57<h<66 and v>1-(h-57)*.045:c=4
            if y<=51+dy:
                c=4 if x<hip-1 else 5
            if fold==12 and .13<t<.94 and abs(v-(.45+.22*math.sin(3*t)))<.125:c=4
            if fold==6 and u>.75 and v<.4:c=5
            if y<56+dy and x<70+hip-73:c=4
            b[y,x]=c
    if n in (5,7,14):
        # Small raised lip on the windward side.
        yy=end+lift-(2 if n!=7 else 1)
        xx=np.where(np.isin(b[yy],[4,5,12]))[0][0]
        for z in range(1,6):
            for m in range([0,2,2,2,2,1][z]):
                y=yy-[0,0,1,1,2,3][z]+m
                if not a[y,xx-z]:b[y,xx-z]=5 if z>2 or m==0 else 4
    # Remove loose pixels left by rounding at the ends of the tapers.
    for y in range(92,64,-1):
        for x in np.flatnonzero(np.isin(b[y],[4,5,12])):
            if np.count_nonzero(b[y-1:y+2,x-1:x+2])==1:b[y,x]=0
    assert np.all(a[~cloth & (a!=0)]==b[~cloth & (a!=0)]) and not b[:,83:].any()
    return b
strip=Image.new('RGBA',(19*64,len(cuts)*72))
for n in range(len(cuts)):
    for j in range(19):
        strip.paste(Image.fromarray(pal[costume(n,j)]).crop((26,21,90,93)),(j*64,n*72))
def url(im):
    stream=io.BytesIO()
    im.save(stream,'PNG')
    return 'data:image/png;base64,'+base64.b64encode(stream.getvalue()).decode()
game=Path('../output/index.html').read_text()
assert game.count('if(gallery.open){')>=1
game=game.replace('if(gallery.open){\n if(playing)', 'if(document.getElementById("studio").open){}else if(gallery.open){\n if(playing)')
ui=Path('capes.html').read_text().replace('@sources@',json.dumps([r[1] for r in panels])).replace('@cloth@',url(strip)).replace('@names@',json.dumps([r[0] for r in cuts]))
(out/'index.html').write_text(game.replace('</body>',ui+'</body>'))
