from PIL import Image,ImageDraw,ImageFont
import json
a=Image.open('atlas.png')
meta=json.load(open('data.json'));ix=meta['starts']
W=3120;H=30000
im=Image.new('RGB',(W,H),'#1c182c');d=ImageDraw.Draw(im)
def text(x,y,t,k,c='#fff3e7',font='-Bold',anchor='lm'):
 f=ImageFont.truetype('polices/DejaVuSans'+font+'.ttf',k)
 d.text((x,y),t,c,font=f,anchor=anchor)
def mono(x,y,t,k=28,c='#d9cbe1',anchor='lm'):text(x,y,t,k,c,'Mono',anchor)
logo=Image.open('logo.png').resize((500,85),0)
im.paste(logo,(84,70),logo)
text(87,252,'Planche d’animation',78)
mono(W-90,121,'16 MOUVEMENTS     /     327 POSES',37,'#ffb3b0','rm')
mono(W-90,251,'MINUTAGE DU JEU     /     ÉCHELLE ×3',33,'#f1deec','rm')
def section(n,y,title,frames):
 line='#574562';accent='#ffb3b4'
 d.line((90,y,3030,y),line,3)
 mono(90,y+72,f'{n:02d}',35,accent)
 text(182,y+71,title,50)
 ms=100 if n==4 else 60 if n==5 else 80 if n==7 else 40
 duration='9 poses du film    /    0,48 à 1,20 s en jeu' if n==2 else ('%02d poses    /    %.2f s'%(len(frames),len(frames)*ms/1000)).replace('.',',')
 if n==7:
  wm=meta['wall_motion']
  timings=[wm['entry_ms']]*wm['entry']+[wm['loop_ms']]*(len(frames)-wm['entry'])
  duration='Appui direct    /    boucle de cape de 1,20 s'
 if n==6:
  timings=meta['run_jump_ms']
  duration='12 poses    /    saut maintenu'
 if n==16:
  timings=meta['wall_run']['ms']
  duration='30 poses    /    420 ms'
 if n==15:
  timings=meta['back_ms']
  duration=f'{len(frames)} poses    /    {sum(timings)} ms'
 if n==14:
  timings=meta['mantle']['ms']
  duration=f'{len(frames)} poses    /    {sum(timings)} ms'
 if n==13:
  timings=meta['turn_ms']
  duration=f'{len(frames)} poses    /    {sum(timings)} ms'
 if n==12:
  timings=meta['vault']['ms']
  duration='24 poses    /    466 ms'
 if n==11:
  timings=meta['salto_ms'][:6]
  duration='6 poses    /    suite au dessin 07 du salto'
 if n==10:
  timings=meta['salto_ms']
  duration=f'{len(frames)} poses    /    {sum(timings)} ms'
 if n==8:
  timings=meta['vertical']['flight_ms']+meta['vertical']['landing_ms']
  duration='11 poses en vol    /    6 à la réception'
 mono(3025,y+72,duration,33,accent,'rm')
 y+=145
 for j,i in enumerate(frames):
  x=90+(j%6)*492;v=y+(j//6)*382
  d.rounded_rectangle((x,v,x+479,v+368),radius=15,fill='#5a627e' if j%2==0 else '#555d78')
  d.line((x,v+294,x+479,v+294),'#717993',2)
  d.rectangle((x+195,v+292,x+201,v+296),'#ffa9b1')
  q=a.crop((160*(i%7),112*(i//7),160*(i%7+1),112*(i//7+1))).resize((480,336),0)
  if n in (12,14):
   dx,dy=meta['vault' if n==12 else 'mantle']['track'][j]
   d.rectangle((x+3*(66-dx),v+12+3*(94-dy),x+478,v+310),'#41465a')
  im.paste(q,(x,v+12),q)
  mono(x+20,v+336,'%02d'%(j+1),29,'#fff1e0')
  mono(x+459,v+336,('F %03d–%03d'%(ix[i],ix[i+1]-1)) if i<63 else ('%04d ms'%(sum(timings[:j]) if n in (6,7,8,10,11,12,13,14,15,16) else j*ms)),25,'#f2ebff','rm')
 return y+((len(frames)+5)//6)*382+54
y=section(1,345,'Course',range(26,38))
y=section(2,y,'Glissade',range(50,59))
def notes(x,y,title,body):
 mono(x,y,title,32,'#ffb3b4')
 for j,l in enumerate(body):text(x,y+64+j*51,l,33,'#e1d6e5','')
notes(1620,y-315,'LECTURE',['Les nombres à gauche indiquent l’ordre des poses.','À droite, F donne les images du premier film, à partir de 0.','Le trait rose repère le point d’ancrage au sol.'])
y=section(3,y,'Enchaînement d’attaques',range(26))
notes(1120,y-315,'DEUX CADRAGES',['Le second film complète les arcs blancs des poses 13, 14 et 20.','Le premier film fournit le personnage et les deux autres mouvements.','Les couleurs sont estimées à partir des vidéos compressées.'])
y=section(4,y,'Lévitation au repos',range(63,87))
y=section(5,y,'Glissade maintenue',range(87,95))
notes(1120,y-315,'ANIMATIONS DE JEU',['La lévitation part de la pose de la capture et suit une boucle de 2,4 s.','Le temps indique le début de chaque pose dans la boucle.','Le maintien prolonge la cinquième pose de la glissade.'])
y=section(6,y,'Saut en course',range(95,107))
y=section(7,y,'Appui mural',meta['clips']['mur'])
y=section(8,y,'Saut vertical',meta['clips']['vertical'])
y=section(9,y,'Retour après un seul coup',meta['return_clip'])
y=section(10,y,'Salto avant',meta['clips']['salto'])
y=section(11,y,'Salto après une course',meta['salto_run'][:6])
y=section(12,y,'Voltige',meta['clips']['voltige'])
y=section(13,y,'Virage glissé',meta['clips']['virage'])
y=section(14,y,'Franchissement suspendu',meta['clips']['suspension'])
y=section(15,y,'Salto arrière',meta['clips']['esquive'])
y=section(16,y,'Course murale',meta['clips']['ascension'])
print(y)
im=im.crop((0,0,W,y+26));im.save('../output/Planche.png')
