from pathlib import Path
import subprocess as sp
import os
root=Path(__file__).resolve().parents[1]
os.chdir(root/'work/captures')
def run(*a):
 sp.run(['ffmpeg','-nostdin','-loglevel','error','-y','-threads','2',*a],check=True)
def join(title,scenes):
 names=scenes.split()
 args=[];graph=''
 for i,n in enumerate(names):
  args+=['-i',n+'.mp4']
  graph+=f'[{i}:v]trim=end_frame=120,setpts=PTS-STARTPTS[v{i}];[{i}:a]atrim=duration=2,asetpts=PTS-STARTPTS[a{i}];'
 graph+=''.join(f'[v{i}][a{i}]' for i in range(len(names)))+f'concat=n={len(names)}:v=1:a=1[v][a]'
 run(*args,'-filter_complex',graph,'-map','[v]','-map','[a]','-threads','2','-preset','veryfast','-crf','16','-movflags','+faststart',title+'.mp4')
for v in ['66','67']:
 join('suite'+v,' '.join(v+x for x in 'fauche-double bastion-bris bastion-coeur scarabees-double'.split()))
for name,speed in [('comparatif',1),('ralenti',4)]:
 # Coupe du ciel et du sol, sans changer l'échelle de la grille.
 graph=''
 for i,v in enumerate(['66','67']):
  graph+=f"[{i}:v]crop=680:480:140:160,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='SILLAGE   /   V{v}':fontcolor=white:fontsize=19:box=1:boxcolor=black@0.65:boxborderw=9:x=22:y=24[c{i}];"
 graph+=f"[c0][c1]hstack=inputs=2,setpts={speed}*PTS[v]"
 run('-i','suite66.mp4','-i','suite67.mp4','-filter_complex',graph,'-map','[v]',*(['-map','1:a','-c:a','copy'] if speed==1 else ['-an']),'-r','60' if speed==1 else '15','-threads','2','-crf','16','-preset','veryfast','-movflags','+faststart',name+'.mp4')
for name,scenes in {'sabre':'scarabees-double fauche-double bastion-bloc bastion-coeur','blessures':'fauche-recu bastion-recu scarabees-double','bastion':'bastion-bloc bastion-bris bastion-coeur bastion-recu bastion-mort','fauche':'fauche-double fauche-rupture fauche-saut fauche-recu fauche-mort','fatals':'scarabees-mort duel-mort fauche-mort bastion-mort boss-mort'}.items():
 join(name,' '.join('67'+s for s in scenes.split()))
for name in 'comparatif ralenti sabre blessures bastion fauche fatals'.split():
 path=Path(name+'.mp4')
 print(name,sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',path]).decode().strip())
 path.replace(root/'output'/(name+'-impacts-v67.mp4'))
