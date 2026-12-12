from hover import *
def jump():
 # Frames timed to take-off, rising, apex and descent. Keep the pelvis stable.
 steps=[(29,0,0),(30,1,1),(58,0,-1),(0,0,0),(1,0,0),(2,0,0),(3,0,0),(4,-1,2),(5,-1,3),(6,-2,2),(7,-2,0),(8,-2,0)]
 return [np.roll(src[i],(y,x),(0,1)) for i,x,y in steps]
def brace(j):
 a=np.zeros_like(src[25],dtype='uint8');b=src[25].copy()
 b[b==11]=7
 b[37:51,68:71]=0
 b[50:52,69:70]=7
 b[52,69]=6;b[51,69:72]=6;b[53,69:71]=7
 # Hold the leading hand flush with the wall at column 82.
 a[27:54,23:83]=b[39:66,42:102]
 # Air behind the character lifts the tips of the mantle.
 for x in range(23,47):
  rows=np.where(np.isin(a[:,x],[4,5]))[0]
  if len(rows):
   dy=round((47-x)/24*(2.2*sin(j*pi/3-(47-x)*.10)-2))
   values=a[rows,x];a[rows,x]=0;a[rows+dy,x]=values
 a[39:42,51:53]=6
 a[:,5:77]=a[:,:72].copy();a[47:50,76:80]=3
 f=Image.fromarray(a);d=ImageDraw.Draw(f)
 def shape(c,*v):d.polygon(v,c)
 shape(10,50,51,60,50,64,53,61,59,54,60,50,57)
 shape(9,57,54,62,53,70,50,73,55,64,60,59,60)
 shape(2,67,51,73,49,76,51,76,56,78,62,80,65,82,66,82,75,79,75,77,70,72,65,70,56)
 shape(3,68,51,73,50,75,53,75,56,71,58,68,56)
 shape(8,52,55,58,55,66,58,65,63,59,63,53,61)
 shape(3,63,57,72,57,74,59,74,66,77,74,79,78,82,78,82,87,80,87,77,81,69,72,67,64,61,63)
 d.line((67,64,69,64,70,63),2)
 d.line((76,79,77,82),2)
 for y in range(47,54):
  for x in range(45,63):
   if b[y+12,x+14] in (6,7):d.point((x,y),int(b[y+12,x+14]))
 return np.array(f)
if __name__=='__main__':
 out=Image.new('RGB',(1080,4*258),'#969696')
 for i,a in enumerate(jump()+[brace(j) for j in range(4)]):
  p=Image.fromarray(pal[a]).crop((20,10,110,96)).resize((270,258),0);x=i%4*270;y=i//4*258;out.paste(p,(x,y),p)
  if i>=12: ImageDraw.Draw(out).rectangle((x+189,y,x+269,y+257),'#484848')
 out.save('testair.png')
