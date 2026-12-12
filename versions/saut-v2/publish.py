from air import *
from vertical import vertical_jump, FLIGHT, SOURCES
from zipfile import ZipFile,ZIP_DEFLATED
import json,io,subprocess,sys
def glide(j):
 f=src[54].copy()
 for x in range(28,57):
  k=(57-x)/29
  dy=round(k*(2.45*sin(j*pi/4-3*k)-.65))
  mask=np.isin(src[54,:,x],[6,7])
  rows=np.where(mask)[0]
  if not len(rows):continue
  # The trailing hair overlaps the mantle
  f[rows,x]=np.where(rows>=79,4,0)
  f[rows+dy,x]=src[54,rows,x]
 return f
idleids=list(range(63,87))
holdids=list(range(87,95))
jumpids=list(range(95,107))
wallids=list(range(107,113))
verticalposes=vertical_jump()
verticalids=list(range(113,113+len(verticalposes)))
poses=np.array([*src,*[idle(j) for j in range(24)],*[glide(j) for j in range(8)],*jump(),*[brace(j) for j in range(6)],*verticalposes])
def sheet(ids,cols):
 out=Image.new('RGBA',(cols*160,112*((len(ids)+cols-1)//cols)))
 for j,i in enumerate(ids):out.paste(Image.fromarray(pal[poses[i]]),(j%cols*160,j//cols*112))
 return out
sheet(range(len(poses)),7).save('atlas.png')
meta=json.load(open('baseline/data.json'))
meta['clips']['repos']=idleids
meta['clips']['saut']=jumpids
meta['clips']['mur']=wallids
meta['clips']['vertical']=verticalids
assert len(SOURCES)==len(verticalids)
meta['vertical']={'sources':SOURCES,'flight':FLIGHT,'frame_ms':46,'landing_ms':[24,28,32,28,24,24]}
meta['maintien']=holdids
meta['idle_ms']=100
meta['hover']={'base':8,'entry':[4,5,6,7],'offsets':[round(lift(j*2*pi/24)) for j in range(24)]}
meta['slide']={'min_ms':480,'max_ms':1600,'enter_ms':160,'exit_ms':160,'hold_frame_ms':60}
Path('data.json').write_text(json.dumps(meta,indent=2))
s=Path('baseline/lire.txt').read_text().replace('La pose 10 est figée à l’arrêt en attendant une animation de repos.','')
s+="""
ANIMATIONS DE JEU
Lévitation   63 à 86   /   24 dessins de 100 ms pour une boucle de 2,4 s. La silhouette reprend la pose 8 de l’atlas, celle de la capture. Les mèches, le pan violet et les jambes suivent le flottement. La main reste solidaire de l’avant-bras. Le point d’ancrage reste au sol. Après un déplacement, les poses 4 à 7 précèdent la boucle. Le fichier repos.png comprend déjà la hauteur de chaque dessin, de 6 à 11 pixels entre la botte et le point d’ancrage au sol. Le jeu adoucit la trajectoire entre les dessins et anime l’ombre séparément.

Maintien de glissade   87 à 94   /   8 variantes de la pose 54 avec les cheveux au vent, à 60 ms par dessin. Après les poses 50 à 53, le jeu passe par la pose 54 puis prolonge la phase au sol en fonction de la durée d’appui. Les poses 55 à 58 assurent le redressement. Les 9 poses de la vidéo sont conservées dans glissade.png.

La glissade dure au minimum 0,48 s et au maximum 1,6 s, dont 0,16 s pour se relever. Maintenir Croix, K, Maj ou la commande tactile de glissade. Relâcher avant le prochain départ.

Saut en course   95 à 106   /   12 poses adaptées du film. En jeu, la vitesse verticale détermine la pose. Le saut de course se déclenche à 316 px/s au sol et à chaque rebond mural.
Appui mural   107 à 112   /   6 poses de 80 ms. La main avant et les bottes se calent contre le mur. Le personnage peut se propulser vers le mur opposé.

Saut vertical   113 à 136   /   18 poses en vol puis 6 poses de réception à l’arrêt. Les poses 57 et 58 amorcent la poussée. Les poses 0 à 6 donnent le mouvement du buste. Les appuis des poses 5, 6, 25, 30 et 36 rapprochent les talons. Les poses 7 à 10 accompagnent la réception. Le lecteur indique les indices de l’atlas d’origine pour chaque dessin. Le repli des jambes suit la vitesse verticale. La réception dure 160 ms, interrompue immédiatement par une commande. Le lecteur montre un saut long, à 46 ms par pose en vol. Le saut bref et les changements de hauteur adaptent le rythme en jeu.

Salle d’essai   /   Espace ou ↑ pour sauter, J pour attaquer, K pour glisser, R pour revenir au départ. Sur DualSense, Triangle pour sauter, Carré ou Rond pour attaquer, Croix pour glisser et Options pour recommencer. Prendre appui contre un mur en l’air puis appuyer de nouveau sur le bouton de saut.

Les numéros du présent fichier correspondent aux indices de l’atlas à partir de zéro. Dans la planche illustrée, la numérotation commence à 1 pour chaque mouvement.
"""
Path('lire.txt').write_text(s)
subprocess.run([sys.executable,'plate.py'],check=True)
with ZipFile('baseline/Planches.zip') as old,ZipFile('../output/Planches.zip','w',ZIP_DEFLATED) as z:
 for name in old.namelist():
  if name not in ['atlas.png','data.json','lire.txt','Planche.png']:z.writestr(name,old.read(name))
 for name in ['atlas.png','data.json','lire.txt']:z.write(name)
 z.write('../output/Planche.png','Planche.png')
 def put(im,name):
  b=io.BytesIO();im.save(b,format='PNG');z.writestr(name,b.getvalue())
 put(sheet(idleids,6),'repos.png')
 put(sheet(holdids,4),'maintien.png')
 put(sheet(jumpids,6),'saut.png')
 put(sheet(wallids,6),'appui-mural.png')
 put(sheet(verticalids,6),'saut-vertical.png')
 for i in idleids+holdids+jumpids+wallids+verticalids:put(sheet([i],1),'poses/%02d.png'%i)
subprocess.run([sys.executable,'build.py'],check=True)
