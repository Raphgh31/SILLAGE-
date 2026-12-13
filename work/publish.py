from wallrun import wallrun, TRACK as ASCENT, MS as CLIMB_MS
from backflip import backflip, TAKEOFF, CONTACT, RISE, MS as BACK_MS
from mantle import mantle, MS as GRIP_MS, TRACK as GRIP_TRACK
from turn import turn, MS as TURN_MS
from air import *
from vault import vault, TRACK, MS as VAULT_MS
from salto import somersault, MS, running_entry
from follow import hold,finish
from vertical import vertical_jump, FLIGHT_MS, SOURCES
from zipfile import ZipFile,ZIP_DEFLATED,ZipInfo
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
restids=list(range(130,138))+list(range(143,154))
returnids=list(range(138,143))
flipids=list(range(154,154+len(MS)))
entry=running_entry()
entryids=list(range(154+len(MS),154+len(MS)+len(entry)))
vaultids=list(range(191,191+len(TRACK)))
turnids=list(range(215,215+len(TURN_MS)))
gripids=list(range(227,227+len(GRIP_MS)))
poses=np.array([*src,*[idle(j) for j in range(24)],*[glide(j) for j in range(8)],*jump(),*[brace(j) for j in range(6)],*verticalposes,*[hold(i) for i in range(8)],*finish(),*[hold(7,i) for i in range(1,12)],*somersault(),*entry,*vault(),*turn(),*mantle(),*backflip(),*wallrun()])
def sheet(ids,cols):
 out=Image.new('RGBA',(cols*160,112*((len(ids)+cols-1)//cols)))
 for j,i in enumerate(ids):out.paste(Image.fromarray(pal[poses[i]]),(j%cols*160,j//cols*112))
 return out
sheet(range(len(poses)),7).save('atlas.png')
meta=json.load(open('baseline/data.json'))
meta['clips']['repos']=idleids
meta['clips']['saut']=jumpids
meta['clips']['mur']=restids
meta['wall_rest']=restids
meta['wall_motion']={'entry':7,'entry_ms':48,'loop_ms':100}
meta['return_clip']=returnids
meta['clips']['vertical']=verticalids
meta['clips']['salto']=flipids
meta['salto_ms']=MS
meta['clips']['voltige']=vaultids
meta['clips']['virage']=turnids
meta['clips']['suspension']=gripids
backids=list(range(251,251+len(BACK_MS)))
meta['clips']['esquive']=backids
climbids=list(range(319,319+len(ASCENT)))
meta['clips']['ascension']=climbids
meta['wall_run']={'rise':ASCENT,'ms':CLIMB_MS,'duration':sum(CLIMB_MS)}
meta['back_ms']=BACK_MS
meta['back_contacts']=[TAKEOFF,CONTACT]
meta['back_rise']=RISE
meta['mantle']={'ms':GRIP_MS,'track':GRIP_TRACK}
meta['turn_ms']=TURN_MS
meta['vault']={'ms':VAULT_MS,'track':TRACK}
meta['salto_run']=entryids+flipids[len(entryids):]
assert len(SOURCES)==len(verticalids)
# Durées de référence pour une impulsion maintenue. Les rebonds conservent
# la répartition uniforme des 12 poses de la salle validée.
run_ms=[90,100,42,38,38,38,42,88,98,98,84,72]
landing_ms=[24,28,32,28,24,24]
assert len(run_ms)==len(jumpids) and sum(run_ms)==sum(FLIGHT_MS)==828
assert len(FLIGHT_MS)+len(landing_ms)==len(verticalids)
meta['run_jump_ms']=run_ms
meta['vertical']={'sources':SOURCES,'flight':len(FLIGHT_MS),'flight_ms':FLIGHT_MS,'landing_ms':landing_ms}
meta['maintien']=holdids
meta['idle_ms']=100
meta['hover']={'base':8,'entry':[4,5,6,7],'offsets':[round(lift(j*2*pi/24)) for j in range(24)]}
meta['slide']={'min_ms':480,'max_ms':1200,'enter_ms':160,'exit_ms':160,'hold_frame_ms':60}
Path('data.json').write_text(json.dumps(meta,indent=2))
s=Path('baseline/lire.txt').read_text().replace('La pose 10 est figée à l’arrêt en attendant une animation de repos.','')
s+="""
ANIMATIONS DE JEU
Course murale   319 à 348   /   86 px de course rapide, puis maintenir vers une grande paroi. Deux appuis sur 420 ms. Saut pour rebondir.
Lévitation   63 à 86   /   24 dessins de 100 ms pour une boucle de 2,4 s. La silhouette reprend la pose 8 de l’atlas, celle de la capture. Les mèches, le pan violet et les jambes suivent le flottement. La main reste solidaire de l’avant-bras. Le point d’ancrage reste au sol. Après un déplacement, les poses 4 à 7 précèdent la boucle. Le fichier repos.png comprend déjà la hauteur de chaque dessin, de 6 à 11 pixels entre la botte et le point d’ancrage au sol. Le jeu adoucit la trajectoire entre les dessins et anime l’ombre séparément.

Maintien de glissade   87 à 94   /   8 variantes de la pose 54 avec les cheveux au vent, à 60 ms par dessin. Après les poses 50 à 53, le jeu passe par la pose 54 puis prolonge la phase au sol en fonction de la durée d’appui. Les poses 55 à 58 assurent le redressement. Les 9 poses de la vidéo sont conservées dans glissade.png.

La glissade dure au minimum 0,48 s et au maximum 1,2 s, dont 0,16 s pour se relever. Maintenir Croix, K, Maj ou la commande tactile de glissade. Relâcher avant le prochain départ.

Saut en course   95 à 106   /   12 poses adaptées du film. En jeu, la vitesse verticale détermine la pose. La course varie de 246 à 316 px/s. Les poses 3 à 7 occupent 198 ms sur les 828 ms du lecteur. Le rebond mural garde les mêmes dessins à intervalles uniformes.
Appui mural   130 à 137 et 143 à 153   /   Regard vers le prochain saut dès le contact. La main reste fixe, la cape retombe sur la jambe arrière. Après 7 images de 48 ms, les deux pans de la cape 59 se décalent d’un pixel sur 12 temps de 100 ms. Le pan court atteint son déplacement maximal deux images avant le pan long. La prise reste fixe pendant 1,4 s. Sauter pour rebondir ou pousser le stick vers le vide pour lâcher. À la fin de la prise, la chute reprend.

Saut vertical   113 à 129   /   11 poses en vol puis 6 poses de réception à l’arrêt. Cette version conserve les poses 1 à 3 et 11 à 24 de la V2, numérotées à partir de 1 dans le lecteur. Les pixels restent identiques. La réception dure 160 ms, interrompue immédiatement par une commande. Les durées de la planche correspondent au saut maintenu sur terrain plat. En jeu, le rythme suit la vitesse verticale et la distance au sol.

Attaque simple   /   0 à 18 puis 138 à 142. Un deuxième appui avant 760 ms conserve la suite 19 à 25 de l’enchaînement. Maintenir le bouton donne un seul coup.

Salto avant   154 à 184, départ en course 185 à 190   /   Variante visuelle du saut normal, tirée au départ avec une probabilité de 25 %. Même trajectoire sur place et en course que le saut correspondant. Les rebonds muraux conservent leurs poses.

Voltige   191 à 214   /   Courir vers les deux marches à droite. La main prend le rebord puis le bras se déplie pour hisser le corps. 24 poses sur 466 ms. En l’air, pousser vers le mur quand les mains sont au niveau du rebord pour monter directement.

Virage glissé   215 à 226   /   Inverser le stick pendant la course. 12 poses en 210 ms. Les commandes restent disponibles pendant le pivot.

Salto arrière   251 à 318   /   L2 ou I au sol. 68 poses sur 1 270 ms. Décollage à 240 ms, sommet à 650 ms, contact à 1 060 ms. Hauteur de 120 px et recul maximal de 208 px.
Franchissement suspendu   227 à 250   /   Pousser vers le rebord en l’air. 24 poses sur 464 ms. La voltige au sol reste identique.

Salle d’essai   /   Espace ou ↑ pour sauter, J pour attaquer, K pour glisser, R pour revenir au départ. Sur DualSense, Triangle pour sauter, Carré ou Rond pour attaquer, Croix pour glisser et Options pour recommencer. Prendre appui contre un mur en l’air puis appuyer de nouveau sur le bouton de saut.

Les numéros du présent fichier correspondent aux indices de l’atlas à partir de zéro. Dans la planche illustrée, la numérotation commence à 1 pour chaque mouvement.
"""
Path('lire.txt').write_text(s)
subprocess.run([sys.executable,'plate.py'],check=True)
with ZipFile('baseline/Planches.zip') as old,ZipFile('../output/Planches.zip','w',ZIP_DEFLATED) as z:
 # Keep the exported archive and embedded HTML stable between identical builds.
 def add(name,data):
  info=ZipInfo(name)
  info.create_system=3
  z.writestr(info,data,compress_type=ZIP_DEFLATED)
 for name in old.namelist():
  if name not in ['atlas.png','data.json','lire.txt','Planche.png']:add(name,old.read(name))
 for name in ['atlas.png','data.json','lire.txt']:add(name,Path(name).read_bytes())
 add('Planche.png',Path('../output/Planche.png').read_bytes())
 def put(im,name):
  b=io.BytesIO();im.save(b,format='PNG');add(name,b.getvalue())
 put(sheet(idleids,6),'repos.png')
 put(sheet(holdids,4),'maintien.png')
 put(sheet(jumpids,6),'saut.png')
 put(sheet(list(range(19))+returnids,6),'attaque-simple.png')
 put(sheet(restids,4),'appui-mural.png')
 put(sheet(verticalids,6),'saut-vertical.png')
 put(sheet(flipids,6),'salto.png')
 put(sheet(meta['salto_run'],6),'salto-course.png')
 put(sheet(vaultids,6),'voltige.png')
 put(sheet(turnids,6),'virage.png')
 put(sheet(gripids,6),'suspension.png')
 put(sheet(backids,6),'esquive.png')
 put(sheet(climbids,6),'course-murale.png')
 for i in climbids+backids+gripids+turnids+vaultids+entryids+flipids+idleids+holdids+jumpids+wallids+verticalids+restids+returnids:put(sheet([i],1),'poses/%02d.png'%i)
subprocess.run([sys.executable,'build.py'],check=True)
