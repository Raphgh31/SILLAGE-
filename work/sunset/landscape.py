from PIL import Image,ImageDraw,ImageColor
import numpy as np,math,random as r
r.seed(13249);np.random.seed(500)
R=r.randint;U=r.uniform;C=r.choice
W=1280;H=360;cx=640
def init():
 global im,d,line,box,poly,oval
 im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);line=d.line;box=d.rectangle;poly=d.polygon;oval=d.ellipse
def save(n):
 im.save(n+'.png',optimize=True)
def rgb(c):return np.array(ImageColor.getrgb(c) if isinstance(c,str) else c)
def mix(a,b,x):return tuple(np.round(rgb(a)*(1-x)+rgb(b)*x).astype(int))
def grad(stops):
 for (a,c),(b,e) in zip(stops,stops[1:]):
  for y in range(a,b):line((0,y,W,y),mix(c,e,(y-a)/(b-a)))
def nois(n,amp):
 base=np.random.uniform(-1,1,n);return np.interp(np.arange(W),np.linspace(0,W,n+1),np.r_[base,base[0]])*amp
def haze(x,y,rad,c,power):
 a=np.array(im)
 yy,xx=np.mgrid[:H,:W]
 g=(power*np.exp(-((xx-x)**2+(yy-y)**2)/(rad**2)))[:,:,None]
 a[:,:,:3]=np.clip(a[:,:,:3]*(1-g)+rgb(c)*g,0,255)
 im.paste(Image.fromarray(a))
init()
grad([(0,'#332e62'),(36,'#67518c'),(77,'#ad71a1'),(117,'#f28b91'),(154,'#ffb08c'),(192,'#ffdeae'),(220,'#ffccaf'),(225,'#feaba5'),(241,'#cd85a6'),(275,'#986387'),(360,'#38294d')])
sx=747; sy=142
haze(sx,sy,145,'#ffae79',.39)
haze(sx,sy,58,'#ffda88',.76)
for _ in range(240):
 x=R(0,W-1);y=R(0,89)
 c=mix(im.getpixel((x,y))[:3],'#fff4e1',U(.12,.75)*(1-y/110));d.point((x,y),c)
 if R(1,21)==1:
  line((x-1,y,x+1,y),c);line((x,y-2,x,y+2),c)
oval((sx-27,sy-27,sx+27,sy+27),'#fff9cf')
for y in [152,158,159,165]:line((sx-25,y,sx+25,y),'#ffdf9a')
for j in range(2500):
 x=R(0,W-1);y=R(219,274);l=R(1,15)
 c=mix(im.getpixel((x,y))[:3],C(['#fff9db','#ffbc9b','#483568']),U(.08,.38))
 line((x,y,x+l,y),c)
for y in range(219,268):
 for i in range(7):
  x=round(r.gauss(sx,21+(y-219)*.4))
  c=mix(im.getpixel((x,y))[:3],C(['#fff6b8','#ffca9d']),U(.4,1)*(1-(y-219)/54))
  line((x,y,x+R(1,18),y),c)
save('sky')
init()
def cloud(x,y,w,h,top,bot,glint):
 # rim and broken horizontal streamers
 for k in range(34):
  a=x+R(-w,w);b=y+R(-int(h*.48),int(h*.2));l=R(2,w//2+2)
  line((a,b,a+l,b),C([bot,glint,bot]))
 bars=[0]*w*2
 for k in range(32):
  a=R(0,2*w-1);hh=max(1,int(h*U(.22,.96)*(1-abs(a-w)/w)**.67))
  ww=R(1+hh//2,hh*2+2)
  for u in range(max(a-ww,0),min(a+ww,2*w)):
   bars[u]=max(bars[u],round(hh*(1-((u-a)/ww)**2)**.5))
 for a,hh in enumerate(bars):
  u=x+a-w;v=y-hh
  if hh<2:continue
  line((u,v,u,y),bot)
  if hh>=4:line((u,v,u,y-int(hh*.43)-1),top)
  if R(0,4):line((u,y,u+R(0,3),y),glint)
  if R(0,4)==1: line((u,y-int(hh*.43),u+R(1,12),y-int(hh*.43)),bot)
for x,y,w,h in [(323,76,106,43),(434,83,60,20),(515,89,51,13),(390,106,94,12),(902,92,95,32),(1012,72,86,42),(824,102,67,13),(940,120,105,19),(283,133,91,16),(138,78,101,45),(1102,100,95,28)]:
 col=im
 cloud(x,y,w,h,*(['#975b92','#d87999','#ffaf9b'] if y<90 else ['#d57c99','#ff9593','#ffc090']))
for x,y,w,h in [(546,128,65,6),(605,110,41,5),(842,145,67,6),(685,147,30,3),(392,146,69,7),(642,79,31,4),(723,101,29,3),(503,63,38,5),(815,52,68,6),(543,100,31,3)]:
 cloud(x,y,w,h,'#fa9b9d','#ffab94','#ffd098')
save('clouds')
def pine(x,y,h,c):
 line((x,y,x,y-h),c)
 for j in range(2,h):
  m=int((1+j*.21)*U(.40,1.3));b=y-h+j
  line((x-m,b+1,x+int(m*U(.5,1.4)),b),c)
def ridge(pts,base,c1,c2,amp,trees=0):
 q=np.interp(np.arange(W),*zip(*pts))
 q+=sum(nois(n,amp*f) for n,f in [(35,.75),(95,.45),(240,.27),(596,.15),(1280,.08)])
 q=np.round(q).astype(int)
 for x,y in enumerate(q):
  if y>=base:continue
  line((x,y,x,base),c1)
  if trees and r.random()<.49:pine(x,y+3,R(4,trees+4),c1)
 for y in range(min(q),base+1):
  c=mix(c1,c2,((y-min(q))/(base-min(q)))**2)
  for a,b in zip(*[iter(np.where(np.diff(np.r_[False,q<=y,False]))[0])]*2):line((int(a),y,int(b-1),y),c)
 return q
init()
q=ridge([(0,184),(270,157),(333,170),(406,147),(475,164),(515,143),(545,152),(599,135),(605,135),(652,166),(691,180),(724,184),(789,166),(827,134),(847,153),(935,133),(1010,182),(1120,139),(1280,184)],219,'#ad6994','#ffb19a',7)
for x,y in enumerate(q):
 if R(0,3) and y<q[(x+7)%W]-2:
  w=R(1,9);line((x,y,x+w,y+int(w*.69)),mix('#ffb298','#bb7698',U(.05,.8)))
save('far')
init()
ridge([(0,218),(238,143),(385,157),(450,181),(501,173),(547,190),(613,174),(720,202),(770,194),(829,183),(915,151),(941,159),(1010,132),(1130,176),(1280,218)],219,'#69508a','#dd8e9f',7,4)
save('mid')
init()
def pagoda(x,y,s,levels,p='#453364',hi='#a45c89',wall='#744774'):
 def pts(*ls):return [(round(x+i*s),round(y+j*s)) for i,j in zip(ls[::2],ls[1::2])]
 def ln(c,*ls):line(pts(*ls),c)
 def pg(c,*ls):poly(pts(*ls),c)
 for i in range(levels):
  a=20-i*2;b=a*.57;h=13 if i==0 else 10
  pg(p,-b-1,0,b+1,0,b+1,-h,-b-1,-h)
  pg(wall,-b+2,-1,b-2,-1,b-2,-h,-b+2,-h)
  for j in range(-int(b)+2,int(b),3):
   if r.random()<.72:ln(C(['#fd9b83','#ffbf80','#ffda91']),j,-4,j,-7)
  ln(p,-b-2,-2,b+2,-2)
  ln(hi,-b,-1,b,-1)
  b2=b-4 if i<levels-1 else 0
  l=h+6 if i<levels-1 else h+11
  pg(p,-a,-h-3,-a+3,-h,-b,-h+2,b,-h+2,a-3,-h,a,-h-3,a-4,-h-2,b+1,-h-3,b2,-l,-b2,-l,-b-1,-h-3,-a+4,-h-2)
  ln(hi,-a+2,-h-2,-b,-h-3,-b2,-l)
  ln('#fb9f8c',b2,-l,b,-h-3,a-3,-h-2,a,-h-3)
  for m in (-1,1):
   ln(p,a*m,-h-2,a*m,-h-5)
   ln(p,(a-3)*m,-h,(a-3)*m,-h+3)
  y-=round(h*s)
 ln(p,0,-10,0,-27)
 for i in range(4):ln(p,-2,-12-i*2,2,-12-i*2)
def houses(x,y):
 for j in range(25):
  a=x+R(-55,55);b=y+R(-4,7);w=R(4,12)
  box((a-w+3,b-6,a+w-3,b+6),'#653e6a')
  poly([(a-w,b-5),(a-w+4,b-9),(a+w-5,b-9),(a+w,b-5)],'#44325a')
  for l in range(a-w+4,a+w-3,3):
   if R(0,2):line((l,b-4,l,b-2),C(['#ffcc89','#e57980']))
for x,y,s,l in [(451,182,1.05,4),(497,200,.58,2),(931,200,.49,3),(160,192,.65,2),(1098,182,.85,3)]:
 pagoda(x,y,s,l)
houses(467,203);houses(940,209);houses(1142,200);houses(176,207)
q=ridge([(0,234),(84,207),(140,197),(241,180),(335,141),(416,180),(454,183),(485,199),(525,206),(557,215),(573,227),(860,228),(881,216),(909,211),(964,180),(1043,165),(1134,192),(1240,231),(1280,234)],223,'#352959','#805079',5,9)
for i in range(280):
 x=R(0,W-1);y=q[x]
 if y<211:
  pine(x,y+8,R(7,29),'#473362')
  if R(0,4)==1: line((x,y+R(6,9),x+1,y+8),'#f69a7f')
for _ in range(650):
 x=R(0,W-1)
 if q[x]>222:continue
 y=R(224,246);line((x,y,x+R(2,17),y),C(['#9b5b81','#96567a','#cf7790'])+('%02x'%max(30,225-(y-224)*9)))
save('island')
init()
def branch(x,y,theta,l,w,depth,spring=False):
 end=(x+l*math.cos(theta),y+l*math.sin(theta))
 mx=(x+end[0])*.5+R(-6,6);my=(y+end[1])*.5+R(-7,7)
 ink='#241c41' if w>3 else '#352147'
 line([(x,y),(mx,my),end],ink,max(1,int(w)))
 if w>2:line([(x,y-1),(mx,my-w*.33),(end[0],end[1]-w*.37)],'#653050',max(1,int(w*.11)))
 if depth:
  for i,t in enumerate([-.55,.43,.04]):
   a,b=(mx,my) if i==0 else end
   branch(a,b,theta+t+U(-.31,.31),l*U(.48,.78),w*.62,depth-1,spring)
 elif R(0,6):
  buds.append(end)
def sakura(x,y,t,l,w,dep):
 global buds
 buds=[]
 branch(x,y,t,l,w,dep)
 for j,col in enumerate(['#46204b','#762b53','#af3d62','#e75f7a','#ff9d98']):
  for a,b in buds:
   if j and r.random()<j*.15:continue
   for k in range(12-j*2):
    q=R(1,6-j);u=a+R(-11,11);v=b+R(-7,7)+j*1.5
    if j<2:oval((u-q*1.7,v-q,u+q*1.7,v+q),col)
    else:box((u-q,v-q//2,u+q,v+q//2),col)
   if j>1:
    for _ in range(6):d.point((a+R(-16,16),b+R(-8,14)),col)
sakura(191,289,-1.28,103,23,4)
sakura(201,143,-.27,88,10,3)
sakura(1010,21,2.95,75,11,3)
sakura(1060,248,-1.92,100,24,4)
sakura(100,166,-.9,120,21,4)
poly([(1047,240),(1068,238),(1098,291),(1060,291)],'#241c41');poly([(92,157),(113,155),(80,286),(37,286)],'#241c41');save('tree')
init()
for a in [300,410,799,958,1160,90]:
 for _ in range(R(24,60)):
  x=round(r.gauss(a,13));y=273;h=R(2,18)
  line((x,y,x+R(-6,6),y-h),C(['#39264b','#602f56','#774065']))
  if R(0,5)==0:line((x,y-h,x+1,y-h-3),'#ffa290')
for x in [358,895,1120,158]:
 y=272
 def rect(i,j,w,h,c):box((x+i,y+j,x+i+w-1,y+j+h-1),c)
 b='#281d3c';l='#78405c'
 rect(-9,-5,19,6,b);rect(-7,-8,15,3,l)
 rect(-5,-19,11,12,b);rect(-4,-18,2,10,l)
 rect(-9,-20,19,3,b);rect(-8,-21,17,1,'#c5596a')
 rect(-7,-34,15,13,b);rect(-5,-33,11,11,'#ff815e')
 rect(-4,-32,9,9,'#ffce78');rect(-3,-31,6,6,'#fff0ab')
 rect(-1,-33,1,11,l);rect(-5,-28,11,1,l)
 poly([(x-13,y-35),(x-8,y-37),(x,y-42),(x+8,y-37),(x+13,y-35),(x+9,y-33),(x-9,y-33)],b)
 line((x-11,y-36,x,y-42,x+11,y-36),l)
 rect(-2,-45,5,4,b);rect(-1,-47,3,3,l)
 rect(-2,-46,3,1,'#eb867d')
 from PIL.ImageChops import add
 glow=np.zeros((H,W,4),dtype='uint8')
 yy,xx=np.mgrid[:H,:W];glow[:,:,:3]=[255,128,60]
 glow[:,:,3]=np.round(np.exp(-((xx-x)**2+(yy-y+28)**2)/220)*77).astype('uint8')
 im.alpha_composite(Image.fromarray(glow))
save('lamps')
init()
grad([(271,'#e9908f'),(273,'#844363'),(277,'#9b5b79'),(284,'#794764'),(287,'#372444'),(308,'#241831'),(341,'#171427'),(360,'#161326')])
for y,h,b,col in [(271,4,43,'#754362'),(276,9,68,'#643258'),(286,11,60,'#2c1e39'),(298,14,54,'#211731'),(313,14,76,'#20162e'),(328,13,51,'#1a1428')]:
 a=-20
 while a<W:
  w=R(b//2,b+b//2);c=mix(col,'#f59694',U(.02,.31 if y<290 else .09))
  line((a,y,a+w-1,y),('#ffb38f' if y==271 else c))
  line((a,y+1,a-3,y+h),col,2)
  line((a-1,y+h,a+w-4,y+h),col)
  for _ in range(R(6,20)):
   x=a+R(1,w);v=y+R(1,h)
   line((x,v,x+R(0,8),v),C([col,c]))
  if y==286:
   line((a+1,y+1,a+w-1,y+1),'#a3556b')
   box((a+2,y+2,a+w-3,y+3),'#573150')
  a+=w
for i in range(500):
 x=R(0,W);y=R(271,289)
 line((x,y,x+R(0,2),y),C(['#ffaba3','#ee727e','#cc5270','#ac5171']))
for i in range(120):
 x=R(0,W);y=R(288,320)
 for j in range(R(2,19)):
  x+=R(-1,1);y+=1
  line((x,y,x+R(1,4),y),C(['#1a1328','#211631']))
save('road')
