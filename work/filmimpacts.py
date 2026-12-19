"""Depuis la racine, servir le dépôt en local sur 3011, puis python work/filmimpacts.py 67 bastion-bris fauche-saut. Sorties dans work/captures/."""
from playwright.sync_api import sync_playwright
import base64,subprocess,sys
from pathlib import Path
import os
v=sys.argv[1]
folder=Path(__file__).resolve().parent/'captures'
folder.mkdir(exist_ok=True)
os.chdir(folder)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page(viewport={'width':960,'height':640})
 p.on('pageerror',lambda e: print(e))
 p.add_init_script('window.requestAnimationFrame=()=>0')
 for scene in sys.argv[2:]:
  q=scene.split('-')[0]
  p.goto('http://127.0.0.1:3011/'+('versions/v66' if v=='66' else 'output')+'/index.html?'+q)
  p.wait_for_function('Object.values(imgs).every(i=>i.complete)&&Object.keys(imgs).length>3',polling=50,timeout=30000)
  p.evaluate("""([q,s])=>{
  resetRoom()
  let target={fauche:fa,bastion:ba,duel:duel,boss,scarabees:scarabs[0]}[q]
  px=cam=(target.x||BX)-55;py=base=q==='boss'?-170:0;dir=1
  if(q==='duel'){duel.state='act';startMove('stagger')}
  if(q==='bastion'){baObserve(3)
   if(['bloc','bris'].includes(s)){ba.state='garde';baPlay('gardeTiens');ba.guardUntil=5;ba.guardHits=s==='bris'?4:0}
   if(s==='coeur'){ba.state='bris';baPlay('bris');ba.k=3}
   if(s==='recu')baStart('pilon')
  }
  if(q==='fauche'){faGuard(3);fa.cool.recul=0;if(s==='saut'){fa.chainHits=6;fa.chainLast=0}if(s==='recu')faStart('fauchage')}
  if(s==='rupture'){faStart('frappe');fa.k=4;fa.posture=3}
  if(s==='mort')target.hp=1
  const ac=new OfflineAudioContext(1,24000*2,24000),demo=createMix(ac)
  let time=0
  window.filmAudio={ctx:ac,out:demo.out,time:()=>time}
  fx=(k,l=1)=>demo.play(k,l,time)
  window.step=i=>{
   time=i/60
   if(i===18&&s!=='recu')action('attack')
   if(i===26&&s==='double')action('attack')
   if(typeof impactFrame==='function')impactFrame(1/60);else for(let j=0;j<4;j++)tick(1/240)
   render()
   return W.toDataURL().split(',')[1]
  }
  window.stats=()=>[target.hp,hearts,target.state,typeof hits!=='undefined'?hits.last:null]
  }""",[q,scene.split('-')[-1]])
  dst=v+scene+'.mp4'
  f=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-r','60','-i','-','-c:v','libx264','-threads','3','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','temp.mp4'],stdin=subprocess.PIPE)
  for i in range(120):
   f.stdin.write(base64.b64decode(p.evaluate('step',i)))
  f.stdin.close();assert f.wait()==0
  a=p.evaluate("""async()=>{let b='';for(let v of (await filmAudio.ctx.startRendering()).getChannelData(0)){let n=Math.max(-32767,Math.min(32767,Math.round(v*32767)));b+=String.fromCharCode(n&255,n>>8&255)}return btoa(b)}""")
  subprocess.run(['ffmpeg','-loglevel','error','-y','-i','temp.mp4','-f','s16le','-ar','24000','-i','-','-c:v','copy','-c:a','aac',dst],input=base64.b64decode(a),check=True)
  print(scene,p.evaluate('stats()'),flush=True)
