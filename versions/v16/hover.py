from PIL import Image,ImageDraw
from math import sin,cos,pi
import numpy as np
from pathlib import Path
src=np.load('baseline/c.npy')
pal=np.array([[0,0,0,0]]+[list(i)+[255] for i in [[3,1,10],[36,36,39],[70,71,75],[110,83,133],[179,150,206],[211,142,146],[253,206,209],[251,228,219],[213,175,161],[174,208,238],[250,250,250],[150,122,176]]],dtype='uint8')
# Separate palette entries keep the lighter wall shadows local to model 59.
pal=np.vstack((pal,np.array([[109,80,129,255],[133,100,154,255],
    [153,113,172,255],[166,125,189,255],[144,106,163,255]],dtype='uint8')))
def lift(t):
 return 7.35-2.45*cos(t)+.32*sin(2*t)
def idle(i):
 t=2*pi*i/24
 ref=src[8].copy()
 # Match the colour of the lock and remove compression specks
 ref[24,56]=7;ref[30,50]=6;ref[37,76]=7
 ref[50,59]=8
 f=ref.copy()
 yy,xx=np.indices(ref.shape)
 # Separate the trailing scarf at its seam, keeping the shoulder and elbow in place.
 cape=(xx<=55)&(yy>=42)&(yy<=54)&np.isin(ref,[4,5])
 hair=(xx<=62)&(yy<=43)&np.isin(ref,[6,7])
 f[cape|hair]=0
 # The underside of the hair overlaps the mantle
 f[43:45,54:61]=4
 f[44:46,59:61]=ref[44:46,59:61]
 for x in range(41,56):
  rows=np.where(cape[:,x])[0]
  if not len(rows):continue
  k=min(1,(56-x)/15)
  dy=round(k*(2.85*sin(t-2.35*k+.35)+1.2*sin(2*t-3.1*k)))
  if x<=51:
   f[rows+dy,x]=ref[rows,x]
  else:
   top=rows.min()+dy
   f[top:rows.min(),x]=4
   f[rows,x]=ref[rows,x]
   f[rows.min():top,x]=0
 # Locks follow the motion of the body with more lag towards the ends.
 for x in range(48,63):
  rows=np.where(hair[:,x])[0]
  if not len(rows):continue
  k=min(1,(63-x)/14)
  shift=round(k*(1.9*sin(t-1.6*k)+.86*sin(2*t-2.1*k+.2)))
  f[rows+shift,x]=ref[rows,x]
 # Animated top curl, rooted at the crown
 f[:29,50:61]=0
 tip=round(1.7*sin(t-.45)+.65*sin(2*t-.3))
 length=round(1.45*sin(t-1.5))
 stem=54
 for j in range(6+length):
  y=29-j
  k=j/(5+length)
  right=round(54+(3+tip)*(k**1.65))
  width=round(3.75-2.2*k)
  f[y,right-width+1:right+1]=7
  stem=right
 f[28,59:61]=7;f[27,58]=7
 if length>0:f[27,59]=7
 # Hook of the fringe in front of the cheek
 f[40:43,74:82]=0
 f[41,73]=7
 delta=round(1.7*sin(t-1.2)+.55*sin(2*t-.45))
 for j in range(6):
  y=42+round((delta-2)*(j/5)**1.55)
  f[y,74+j]=7
  if j<5:f[y,75+j]=7
 # Two independent joint arcs, measured from the knee down. Far boot tucks back first.
 f[71:82,60:70]=0
 f[75:93,70:81]=0
 f[82:93,69]=0
 for xa,xb,ya,yb,amp,lag in [(61,70,71,82,2.4,.15),(70,81,75,93,2.2,1.3)]:
  for y in range(ya,yb):
   k=(y-ya)/(yb-ya-1)
   swing=sin(t-lag)+.17*sin(2*t-lag)
   dx=round(k*amp*swing) if xa!=61 else round(k*(1.55*swing-1))
   dest=y
   if xa==61 and swing<-.55 and y==77:continue
   if xa==61 and swing<-.55 and y>77:dest-=1
   if y>=82:xa=69
   row=ref[y,xa:xb]
   cols=np.where(row>0)[0]
   f[dest,xa+dx+cols]=row[cols]
 # The grip, wrist and forearm move as a unit with the torso.
 # Save the sampled height in the atlas. Rendering interpolates this height at display rate.
 return np.roll(f,-round(lift(t)),axis=0)
if __name__=='__main__':
 from scipy.ndimage import label
 out=Image.new('RGB',(6*54*4,4*92*4),'#637086')
 d=ImageDraw.Draw(out)
 for i in range(24):
  a=idle(i);l,n=label(a!=0,structure=np.ones((3,3)));print(i,a.astype(bool).sum(),np.where(a)[0].max(),np.bincount(l.ravel())[1:])
  p=Image.fromarray(pal[a]).crop((37,5,91,97)).resize((216,368),0)
  x=i%6*216;y=i//6*368;out.paste(p,(x,y),p)
  d.text((x+10,y+8),str(i));d.line((x,y+356,x+215,y+356),'#a29bbb')
 out.save('hovercheck.png')
