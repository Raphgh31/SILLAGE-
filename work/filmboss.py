"""Films des combats, à vitesse réelle et au ralenti, avec le son.

Servir output sur le port 3000 (ou définir SILLAGE_URL), puis :
  python filmboss.py [secondes] [sortie.mp4]            Gardien des météores
  ARENE=duel python filmboss.py [secondes] [sortie.mp4] Bretteur
Le personnage est piloté par un petit automate. Contre le Gardien, il esquive
les impacts annoncés, saute les ondes de choc et monte frapper le boss sur la
corniche haute pendant les pauses. Contre le Bretteur, il garde ses distances,
saute la ruée et l'onde, recule devant la coupe et frappe pendant les retours
en garde. Le canvas est à la résolution du jeu : le film l'agrandit ×2 au plus
proche voisin, chaque pixel du jeu devient un carré de 2 × 2. Les images sont calculées pas à pas
(1/240 s), indépendamment de la vitesse de la machine.
FRAMES=dossier enregistre aussi quelques images fixes pour contrôle.
"""
import os, sys, base64, subprocess, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

SECONDS = float(sys.argv[1]) if len(sys.argv) > 1 else 24
ARENA = os.getenv('ARENE', 'boss')
START = 3480 if ARENA == 'duel' else 2190
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[1] / 'output' / ('duel-v60.mp4' if ARENA == 'duel' else 'boss-v60.mp4')
FRAMES = os.getenv('FRAMES')
SLOW = os.getenv('SLOW')  # "debut:fin" en secondes : passage repris au quart de la vitesse

BOT = r"""
(()=>{
 const held=new Set()
 const press=(k,on)=>{if(on&&!held.has(k)){held.add(k);keys.add(k);if(k==='Space')jumpPress()}if(!on&&held.has(k)){held.delete(k);keys.delete(k)}}
 let plan='enter',cool=0,attackAt=-1,jumpAt=-1
 // Zone dangereuse : point d'impact élargi du côté d'où vient la pierre.
 function zones(soon){
  const z=[]
  for(const m of meteors){
   if(!m.top||Math.abs(m.ly-py)>2||m.T-m.t>soon)continue
   const lean=(m.sx-m.lx)/(m.ly-m.sy)*90,r=m.d*1.3+HALF+8
   z.push([m.lx-r+Math.min(0,lean),m.lx+r+Math.max(0,lean),m.T-m.t])
  }
  return z
 }
 function danger(x,soon){return zones(soon).some(([l,r])=>x>l&&x<r)}
 function safeTarget(){
  const z=zones(1.7)
  let best=px,cost=1e9
  for(let x=ARENA_L+40;x<ARENA_R-30;x+=6){
   if(blocks.some(b=>b.t<py-1&&b.b>py-BODY&&x+HALF>b.l&&x-HALF<b.r))continue
   const travel=Math.abs(x-px)/300
   if(z.some(([l,r,t])=>x>l&&x<r))continue
   // Le chemin ne doit pas croiser une zone sur le point de tomber.
   if(z.some(([l,r,t])=>Math.min(px,x)<r&&Math.max(px,x)>l&&t<travel*((Math.min(Math.abs(l-px),Math.abs(r-px)))/Math.max(1,Math.abs(x-px)))+.12))continue
   if(travel<cost){cost=travel;best=x}
  }
  return best
 }
 window.botStep=(time)=>{
  cool-=1/60
  let want=0,jump=false,attack=false
  const casting=boss.state==='cast'||meteors.length||events.length
  if(plan==='enter'){want=px<2400?1:0;if(px>=2400)plan='fight'}
  else if(casting){
   // Esquive : rester hors des zones annoncées, sauter les ondes.
   if(danger(px,1.6)){const x=safeTarget();want=Math.abs(x-px)>4?Math.sign(x-px):0}
   for(const w of waves){const r=w.t*300;for(const s of [-1,1]){const x=w.x+s*r;if(Math.abs(px-x)<70&&(px-x)*s>0&&ground)jump=true}}
   plan=py<-140?'strike':'fight'
  }else{
   // Pause : monter sur la corniche haute de gauche puis frapper.
   if(py>-50){want=px<2462?1:px>2482?-1:0;if(Math.abs(px-2472)<12&&ground)jump=true;if(!ground&&vy<0)want=1}
   else if(py>-150){want=px<2604?1:0;if(px>2580&&ground)jump=true}
   else{want=px<2734?1:px>2748?-1:0;if(Math.abs(px-2741)<8&&ground&&mode==='idle'&&cool<=0){attack=true;cool=.9;attackAt=time}}
  }
  if(attackAt>=0&&time-attackAt>.2&&time-attackAt<.26)attack=true
  press('ArrowRight',want>0);press('ArrowLeft',want<0)
  press('Space',jump)
  if(want===0&&!jump&&py<-160&&ground&&dir<0&&mode==='idle')press('ArrowRight',true)
  if(attack&&mode!=='air')action('attack')
 }
})()
"""


DUEL_BOT = r"""
(()=>{
 const held=new Set()
 const press=(k,on)=>{if(on&&!held.has(k)){held.add(k);keys.add(k);if(k==='Space')jumpPress()}if(!on&&held.has(k)){held.delete(k);keys.delete(k)}}
 let cool=0,second=-1
 window.botStep=(time)=>{
  cool-=1/60
  const d=duel.x-px,dist=Math.abs(d),side=Math.sign(d)||1,mv=duel.move,f=duel.frame
  let want=0,jump=false,attack=false
  const open=duel.state==='act'&&(mv==='back'||mv==='brake'||mv==='stagger'||(mv==='arc'&&f>=9)||(mv==='sweep'&&f>=19)||(mv==='slam'&&f>=67)||mv==='focus')
  if(duel.state==='idle')want=dist>150?side:0
  else if(open){want=dist>80?side:0;if(dist<100&&cool<=0&&ground&&mode!=='attack'){attack=true;cool=.55;second=time}}
  else if(duel.state==='tell'&&(duel.pending==='arc'||duel.pending==='sweep'))want=dist<260?-side:0
  else if(duel.state==='tell'&&duel.pending==='salto')want=-side
  else if(mv==='salto'){const away=Math.sign(px-duel.to)||-side;want=Math.abs(px-duel.to)<150?away:0}
  else if(mv==='dash'){if(ground&&dist<220&&f>=38)jump=true}
  else if(mv==='slam'){for(const w of shocks)for(const sd of [-1,1]){const x=w.x+sd*(39+w.t*400);if(Math.abs(px-x)<70&&(px-x)*sd>0&&ground)jump=true}}
  else if(duel.state==='guard')want=dist>270?side:dist<170?-side:0
  if(px<DUEL_L+20)want=Math.max(want,0);if(px>DUEL_R-20)want=Math.min(want,0)
  if(second>=0&&time-second>.12&&time-second<.15)attack=true
  press('ArrowRight',want>0);press('ArrowLeft',want<0);press('Space',jump)
  if(attack&&(mode==='idle'||mode==='run'||mode==='attack')){if(mode!=='attack')dir=side;action('attack')}
 }
})()
"""

with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None, args=['--no-sandbox'])
    p = br.new_page(viewport={'width': 1280, 'height': 720})
    p.goto(os.getenv('SILLAGE_URL', 'http://127.0.0.1:3000') + ('/?duel' if ARENA == 'duel' else '/?boss'))
    p.wait_for_function('last>0')
    p.evaluate("""()=>{
     resetRoom();px=cam=%d
     window.ac57=new OfflineAudioContext(1,24000*Math.ceil(%f+2),24000)
     const demo=createMix(ac57)
     let time=0
     fx=(kind,gain=1)=>demo.play(kind,gain,time)
     window.filmAudio={ctx:ac57,out:demo.out,time:()=>time}
     window.film=()=>{
      const result=[],c=document.querySelector('canvas')
      for(let j=0;j<20;j++){
       botStep(time)
       const hp=boss.hp,dh=duel.hp,h=hearts
       for(let n=0;n<4;n++){tick(1/240);time+=1/240}
       if(boss.hp<hp||duel.hp<dh)(window.hits??=[]).push('coup '+time.toFixed(2))
       if(hearts<h)(window.hits??=[]).push('touché '+time.toFixed(2))
       render();result.push(c.toDataURL('image/png').split(',')[1])
      }
      return result
     }
     window.requestAnimationFrame=()=>0
    }""" % (START, SECONDS))
    p.evaluate(DUEL_BOT if ARENA == 'duel' else BOT)
    p.wait_for_timeout(80)
    v = Path(tmp) / 'video.mp4'
    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '60', '-i', '-',
                             '-vf', 'scale=1280:720:flags=neighbor', '-pix_fmt', 'yuv420p', '-preset', 'fast', '-crf', '16', str(v)], stdin=subprocess.PIPE)
    n = 0
    for _ in range(int(SECONDS * 3)):
        for frame in p.evaluate('film()'):
            data = base64.b64decode(frame)
            proc.stdin.write(data)
            if FRAMES and n % 30 == 0:
                Path(FRAMES).mkdir(parents=True, exist_ok=True)
                (Path(FRAMES) / f'f{n:05d}.png').write_bytes(data)
            n += 1
    proc.stdin.close()
    assert proc.wait() == 0
    print(p.evaluate("JSON.stringify({boss:boss.hp,duel:duel.hp,hearts,state:boss.state,duelState:duel.state,hits:window.hits})"))
    audio = p.evaluate("""async()=>{
      const a=(await ac57.startRendering()).getChannelData(0)
      let bytes=''
      for(const v of a){const s=Math.max(-32767,Math.min(32767,Math.round(v*32767)));bytes+=String.fromCharCode(s&255,(s>>8)&255)}
      return btoa(bytes)
    }""")
    real = Path(tmp) / 'real.mp4'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(v), '-f', 's16le', '-ar', '24000', '-ac', '1', '-i', '-',
                    '-shortest', '-c:v', 'copy', '-c:a', 'aac', str(real)], input=base64.b64decode(audio), check=True)
    if SLOW:
        a, b = SLOW.split(':')
        slow = Path(tmp) / 'slow.mp4'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', a, '-to', b, '-i', str(v),
                        '-vf', 'setpts=4*PTS,drawtext=text=\'Ralenti ×0,25\':x=24:y=h-48:fontsize=26:fontcolor=white:box=1:boxcolor=black@0.45:boxborderw=8',
                        '-r', '60', '-an', '-pix_fmt', 'yuv420p', '-crf', '16', str(slow)], check=True)
        silent = Path(tmp) / 'slowa.mp4'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(slow), '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono',
                        '-shortest', '-c:v', 'copy', '-c:a', 'aac', str(silent)], check=True)
        lst = Path(tmp) / 'list.txt'
        lst.write_text(f"file '{real}'\nfile '{silent}'\n")
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst),
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-c:a', 'aac', '-movflags', '+faststart', str(OUT)], check=True)
    else:
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(real), '-c', 'copy', '-movflags', '+faststart', str(OUT)], check=True)
    print(OUT)
