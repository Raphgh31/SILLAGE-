"""Generate the standalone backflip comparison from the two archived atlases."""
from pathlib import Path
from PIL import Image
from io import BytesIO
from base64 import b64encode

def strip(path,count=34):
    atlas=Image.open(path)
    sheet=Image.new('RGBA',(count*160,112))
    for j in range(count):
        x,y=(251+j)%7*160,(251+j)//7*112
        sheet.paste(atlas.crop((x,y,x+160,y+112)),(160*j,0))
    data=BytesIO()
    sheet.save(data,format='PNG')
    return 'data:image/png;base64,'+b64encode(data.getvalue()).decode()

page="""<!doctype html><html lang="fr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sillage · Salto arrière</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#191725;color:#fff4ec;font:16px system-ui;min-height:100svh;display:grid;place-items:center}
main{width:min(1100px,94vw);padding:24px 0}header,section,nav{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
header{justify-content:space-between}b,a{color:#ffbfcb;letter-spacing:.08em}h1{font-size:clamp(23px,4vw,36px);margin:14px 0 20px}
figure{margin:0;flex:1;min-width:min(360px,100%);background:#676c7a;border-radius:12px;overflow:hidden}
figcaption{padding:10px 16px;background:#312c43}canvas{width:100%;image-rendering:pixelated;display:block}
nav{margin:14px 0}button,select{color:inherit;background:#39324b;padding:10px 14px;border:0;border-radius:8px;font:inherit;cursor:pointer}
button:hover{background:#58496a}#play{background:#ffbfcb;color:#24172a;min-width:104px}
input{width:100%;accent-color:#ffc2cb;margin:20px 0 0}output{font-variant-numeric:tabular-nums;margin-left:auto}
@media(max-width:780px){canvas{max-height:28vh;object-fit:contain}nav{gap:7px}button,select{padding:8px}}
</style>
<main><header><b>SILLAGE</b><a href="./index.html">Jouer à la V27</a></header>
<h1>Salto arrière</h1>
<section><figure><figcaption>01　V26</figcaption><canvas width="248" height="148"></canvas></figure>
<figure><figcaption>02　<b>V27</b></figcaption><canvas width="248" height="148"></canvas></figure></section>
<input type="range" min="0" max="33" value="0" aria-label="Pose">
<nav><button id="play">Pause</button><button id="prev" aria-label="Pose précédente">←</button><button id="next" aria-label="Pose suivante">→</button>
<select aria-label="Vitesse"><option value="1">× 1</option><option value=".5" selected>× 0,5</option><option value=".25">× 0,25</option></select>
<button id="flip">Inverser</button><output></output></nav></main>
<script>
const q=s=>document.querySelector(s), slider=q('input'), canvases=[...document.querySelectorAll('canvas')]
const imgs=['OLD_ATLAS','NEW_ATLAS'].map(src=>{let im=new Image();im.src=src;return im})
let t=0,last=0,playing=true,side=1
function draw(){
 const i=Math.min(33,Math.floor(t/20)), u=Math.min(1,Math.max(0,(t-60)/480))
 slider.value=i;q('output').value='Pose '+String(i+1).padStart(2,'0')+' / 34'
 canvases.forEach((canvas,j)=>{
  const c=canvas.getContext('2d')
  c.setTransform(side,0,0,1,124,0);c.clearRect(-124,0,248,148)
  c.fillStyle='#504f60';c.fillRect(-124,138,248,10)
  c.fillStyle='#9997aa';c.fillRect(-124,138,248,1)
  c.drawImage(imgs[j],i*160,0,160,112,Math.round(56-112*u)-66,44-Math.round(216*u*(1-u)),160,112)
 })
}
function play(on){playing=on;q('#play').textContent=on?'Pause':'Lecture'}
function seek(i){play(false);t=((i+34)%34)*20;draw()}
slider.oninput=()=>seek(+slider.value)
q('#prev').onclick=()=>seek(+slider.value-1)
q('#next').onclick=()=>seek(+slider.value+1)
q('#play').onclick=()=>play(!playing)
q('#flip').onclick=()=>{side*=-1;draw()}
function frame(now){
 if(playing){t=(t+(last?now-last:0)*+q('select').value)%960;draw()}
 last=now;requestAnimationFrame(frame)
}
Promise.all(imgs.map(im=>im.decode())).then(()=>requestAnimationFrame(frame))
</script></html>"""
Path('../output/salto-v27.html').write_text(page.replace('OLD_ATLAS',strip('../versions/v26/atlas.png')).replace('NEW_ATLAS',strip('../versions/v27/atlas.png')))

# Compare by elapsed time, preserving each version's actual takeoff.
TIMES=[round(start+span*i/count) for start,span,count in [(0,100,6),(100,440,26),(540,140,8)] for i in range(count)]
v28=page.replace('V27','V28').replace('V26','V27').replace('max="33"','max="39"')
v28=v28.replace('function draw(){','const times='+str(TIMES)+';function draw(){')
v28=v28.replace('const i=Math.min(33,Math.floor(t/20)), u=Math.min(1,Math.max(0,(t-60)/480))','const i=times.findLastIndex(ms=>ms<=t)')
v28=v28.replace(' / 34',' / 40').replace('((i+34)%34)*20','times[(i+40)%40]')
v28=v28.replace('const c=canvas', '''const start=j?100:60, u=Math.min(1,Math.max(0,(t-start)/(540-start)))
  const pose=j?i:Math.min(33,Math.floor(t/20))
  const c=canvas''').replace('imgs[j],i*160','imgs[j],pose*160')
Path('../output/salto-v28.html').write_text(v28.replace('OLD_ATLAS',strip('../versions/v27/atlas.png')).replace('NEW_ATLAS',strip('../versions/v28/atlas.png',40)))

# Both versions use the same timeline. Isolate the follow-through on demand.
v29=v28.replace('V28','V29').replace('V27','V28').replace('j?100:60','100').replace('j?i:Math.min(33,Math.floor(t/20))','i')
v29=v29.replace('<button id="flip">','<button id="tail">Dès la pose 13</button><button id="flip">')
v29=v29.replace('function frame(now){', '''let startAt=0
q('#tail').onclick=()=>{
 startAt=startAt?0:times[12]
 q('#tail').textContent=startAt?'Salto entier':'Dès la pose 13'
 t=startAt;play(true)
}
function frame(now){''').replace('t=(t+(last?now-last:0)*+q(\'select\').value)%960;draw()', 't+=(last?now-last:0)*+q(\'select\').value;if(t>=960)t=startAt;draw()')
Path('../output/salto-v29.html').write_text(v29.replace('OLD_ATLAS',strip('../versions/v28/atlas.png',40)).replace('NEW_ATLAS',strip('../versions/v29/atlas.png',40)))

# Compare at equal elapsed time. The frame controls follow the new timeline.
from backflip import PLAY as new_times, RISE as height
import json
from itertools import accumulate
PLAY=list(accumulate([0]+json.loads(Path('../versions/v30/data.json').read_text())['back_ms'][:-1]))
RISE=64
v30=v29.replace('V29','V30').replace('V28','V29')
v30=v30.replace('const times='+str(TIMES),'const oldTimes='+str(TIMES)+', times='+str(PLAY))
v30=v30.replace('(540-start)','((j?680:540)-start)').replace('const pose=i','const pose=j?i:oldTimes.findLastIndex(ms=>ms<=t)')
v30=v30.replace('216*u',f'(j?{4*RISE}:216)*u').replace('t>=960','t>=1110')
v30=v30.replace('148','160').replace('138,248','150,248').replace('44-Math.round','56-Math.round')
v30=v30.replace('value="1"','value="1" selected').replace('value=".5" selected','value=".5"')
v30=v30.replace('01　V29','V29　54 px · 680 ms').replace('02　<b>V30</b>','<b>V30</b>　64 px · 830 ms')
v30=v30.replace("'Pose '+String(i+1)","Math.min(830,Math.round(t))+' ms · V30 · '+String(i+1)")
Path('../output/salto-v30.html').write_text(v30.replace('OLD_ATLAS',strip('../versions/v29/atlas.png',40)).replace('NEW_ATLAS',strip('../versions/v30/atlas.png',40)))

# Same scale and takeoff point, with room for the longer arc.
current=list(accumulate([0]+json.loads(Path('../versions/v31/data.json').read_text())['back_ms'][:-1]))
v31=v30.replace('V30','V31').replace('V29','V30')
v31=v31.replace('54 px · 680 ms','64 × 112 px · 830 ms').replace('64 px · 830 ms','120 × 208 px · 890 ms')
v31=v31.replace('oldTimes='+str(TIMES)+', times='+str(PLAY),'oldTimes='+str(PLAY)+', times='+str(current))
v31=v31.replace('j?680:540','j?740:680').replace('j?256:216',f'j?{4*height}:256')
v31=v31.replace('56-112*u','104-(j?208:112)*u').replace('56-Math.round','126-Math.round')
v31=v31.replace('width="248" height="160"','width="336" height="230"').replace('124,0','168,0').replace('248,160','336,230').replace('-124,150,248','-168,220,336')
v31=v31.replace('t>=1110','t>=1170').replace('Math.min(830','Math.min(890').replace('href="./index.html"','href="./index.html?salto"')
Path('../output/salto-v31.html').write_text(v31.replace('OLD_ATLAS',strip('../versions/v30/atlas.png',40)).replace('NEW_ATLAS',strip('../versions/v31/atlas.png',40)))

# Compare the longer anticipation and suspension on a shared clock.
v32=v31.replace('V31','V32').replace('V30','V31')
v32=v32.replace('120 × 208 px · 890 ms','68 poses · 1 270 ms').replace('64 × 112 px · 830 ms','40 poses · 890 ms')
v32=v32.replace('oldTimes='+str(PLAY)+', times='+str(current),'oldTimes='+str(current)+', times='+str(new_times))
v32=v32.replace('const start=100','const start=j?240:100').replace('j?740:680','j?1060:740')
v32=v32.replace('j?480:256','480').replace('j?208:112','208').replace('t>=1170','t>=1550').replace('Math.min(890','Math.min(1270')
v32=v32.replace('max="39"','max="67"').replace(' / 40',' / 68').replace('(i+40)%40','(i+68)%68')
v32=v32.replace('Dès la pose 13','Décollage seul').replace('let startAt=0','let startAt=0,loadOnly=false').replace('startAt=startAt?0:times[12]','loadOnly=!loadOnly').replace("startAt?'Salto entier'", "loadOnly?'Salto entier'").replace('if(t>=1550)','if(t>=(loadOnly?400:1550))')
Path('../output/salto-v32.html').write_text(v32.replace('OLD_ATLAS',strip('../versions/v31/atlas.png',40)).replace('NEW_ATLAS',strip('../versions/v32/atlas.png',68)))

# Compare poses at identical times, either in the world or centered on the hips.
v33=v32.replace('V32','V33').replace('V31','V32')
v33=v33.replace('40 poses · 890 ms','Original').replace('68 poses · 1 270 ms','Regard et jambes')
v33=v33.replace('j?240:100','240').replace('j?1060:740','1060').replace('const pose=j?i:oldTimes.findLastIndex(ms=>ms<=t)','const pose=i')
v33=v33.replace('<button id="tail">Décollage seul','<button id="zoom">Vue entière</button><button id="tail">Rotation seule')
v33=v33.replace('let startAt=0,loadOnly=false',"""let startAt=0,loadOnly=false,zoomed=true
q('#zoom').onclick=()=>{
 zoomed=!zoomed
 q('#zoom').textContent=zoomed?'Vue entière':'Gros plan'
 draw()
}""")
v33=v33.replace('loadOnly=!loadOnly','loadOnly=!loadOnly;startAt=loadOnly?times[15]:0').replace('Décollage seul','Rotation seule').replace('loadOnly?400','loadOnly?1060')
v33=v33.replace('  c.fillStyle=', '''  c.imageSmoothingEnabled=false
  if(zoomed){
   c.drawImage(imgs[j],pose*160,0,160,112,-132,1,320,224)
   return
  }
  c.fillStyle=''',1)
Path('../output/salto-v33.html').write_text(v33.replace('OLD_ATLAS',strip('../versions/v32/atlas.png',68)).replace('NEW_ATLAS',strip('../versions/v33/atlas.png',68)))

# Hold the last upright pose briefly between landings for visual comparison.
v34=v33.replace('V33','V34').replace('V32','V33')
v34=v34.replace('Regard et jambes','Réception').replace('Rotation seule','Réception seule')
v34=v34.replace('times[15]','times[50]').replace('loadOnly?1060','loadOnly?1400')
Path('../output/salto-v34.html').write_text(v34.replace('OLD_ATLAS',strip('../versions/v33/atlas.png',68)).replace('NEW_ATLAS',strip('atlas.png',68)))
