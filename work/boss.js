// V57 · Boss de la salle grise.
// Le boss est la copie des 77 images du GIF de référence (work/boss.py), affichée
// à deux pixels de jeu par pixel d'origine, devant le gris exact du GIF.
// Il attend bras croisés. Deux secondes après être apparu à l'écran, il joue
// l'animation entière. Quand il ouvre les mains (image 3), puis pendant la
// transformation (image 34), il fait tomber des météorites selon des motifs
// annoncés au sol. Les deux coups au sabre le touchent depuis les corniches.
const BOSS=meta.boss,ROCKS=meta.meteors
// V60 · Le Gardien et ses pierres à ×1,5 : un pixel du GIF = 1,5 pixel de l'héroïne.
const ARENA_L=2280,ARENA_R=3400,BX=2800,BY=-135,BP=1.5,GS=1.5
const BOSS_HP=30,HEARTS=5,REST=[2.9,1.9]
const bossTest=new URLSearchParams(location.search)
const boss={state:'dormant',frame:0,clock:0,watch:0,time:0,hp:BOSS_HP,lag:BOSS_HP,lagWait:0,hurt:-1,recoil:0,cycle:0,rest:0,seen:0,bar:0}
let meteors=[],blasts=[],sparks=[],waves=[],events=[]
let hearts=HEARTS,invuln=0,quake=[0,0],shakeTime=0,shakePower=0,downTime=0,veil=0
let attackCount=0,struck=new Set()
let seed=0x51a6e
function rand(){
 seed=seed+0x6D2B79F5|0
 let t=Math.imul(seed^seed>>>15,1|seed)
 t=t+Math.imul(t^t>>>7,61|t)^t
 return ((t^t>>>14)>>>0)/4294967296
}
const pick=list=>list[Math.floor(rand()*list.length)]
const PAL={ink:'#1d1d1c',deep:'#2b2a2f',slate:'#3c3d42',mauve:'#644e54',warm:'#79635e',
 orange:'#f58831',gold:'#fab438',pale:'#fadc99',edge:'#c4652a',ember:'#8c4a36',
 teal:'#419275',cyan:'#52d8bc',spark:'#b1fcfb',bolt:'#78f7ef',glow:'#52698e'}

// ---- Feuilles d'images -------------------------------------------------------
let whiteCells=[],sheetData=null
function bossSheet(){
 if(sheetData)return sheetData
 const c=document.createElement('canvas')
 c.width=imgs.boss.width;c.height=imgs.boss.height
 const x=c.getContext('2d');x.drawImage(imgs.boss,0,0)
 sheetData=x.getImageData(0,0,c.width,c.height)
 return sheetData
}
// Pixel plein : loin du gris du GIF. Les halos restent hors de la silhouette.
function solidAt(d,i){
 return d[i+3]&&Math.max(Math.abs(d[i]-BOSS.grey),Math.abs(d[i+1]-BOSS.grey),Math.abs(d[i+2]-BOSS.grey))>30
}
const movingMasks=[]
function hurtMask(){
 const f=boss.frame
 if(movingMasks[f])return movingMasks[f]
 const {data,width}=bossSheet(),pts=[]
 for(let y=0;y<BOSS.h;y++)for(let x=0;x<BOSS.w;x++)if(solidAt(data,((Math.floor(f/BOSS.cols)*BOSS.h+y)*width+f%BOSS.cols*BOSS.w+x)*4))pts.push([x,y])
 return movingMasks[f]=pts
}
// Silhouette blanche de l'image courante, comme les éclairs blancs du GIF.
function whiteCell(f){
 if(whiteCells[f])return whiteCells[f]
 const {data,width}=bossSheet(),c=document.createElement('canvas')
 c.width=BOSS.w;c.height=BOSS.h
 const x=c.getContext('2d'),img=x.createImageData(BOSS.w,BOSS.h),o=img.data
 const sx=f%BOSS.cols*BOSS.w,sy=Math.floor(f/BOSS.cols)*BOSS.h
 for(let y=0;y<BOSS.h;y++)for(let i=0;i<BOSS.w;i++){
  const k=((sy+y)*width+sx+i)*4,j=(y*BOSS.w+i)*4
  if(solidAt(data,k)){o[j]=o[j+1]=o[j+2]=255;o[j+3]=255}
 }
 x.putImageData(img,0,0)
 return whiteCells[f]=c
}
let backdrop=null
function arenaBackdrop(){
 if(backdrop)return backdrop
 // Une cellule pour 10 pixels du jeu, étirée en douceur : gris plein autour du boss.
 const c=document.createElement('canvas'),W=(ARENA_R-ARENA_L)/10,H=78
 c.width=W;c.height=H
 const x=c.getContext('2d'),img=x.createImageData(W,H),d=img.data
 for(let j=0;j<H;j++)for(let i=0;i<W;i++){
  const wx=ARENA_L+i*10+5,wy=-780+j*10+5
  const h=Math.min(1,Math.max(0,(wx-ARENA_L)/170),Math.max(0,(ARENA_R-wx)/110))
  const v=Math.min(1,Math.max(0,(-20-wy)/100))
  const a=h*h*(3-2*h)*v*v*(3-2*v),k=(j*W+i)*4
  d[k]=d[k+1]=d[k+2]=BOSS.grey;d[k+3]=Math.round(a*255)
 }
 x.putImageData(img,0,0)
 return backdrop=c
}
const groups={}
for(const [n,m] of ROCKS.entries()){(groups[m.kind+m.d]??=[]).push(n)}
// Les tailles de jeu (14, 20, 29) désignent des pierres de 28, 40 et 58 pixels de diamètre.
function rockCell(m){return ROCKS[m.group]}

// ---- Commandes de combat ------------------------------------------------------
function bossVisible(){
 const sx=BX+5+Math.round(wide/2-cam)
 const top=base-VIEW*.75,bottom=base+VIEW*.25
 return sx>30&&sx<wide-30&&BY-100>top&&BY-100<bottom
}
function bossReset(){
 Object.assign(boss,{state:'dormant',frame:0,clock:0,watch:0,hp:BOSS_HP,lag:BOSS_HP,lagWait:0,hurt:-1,recoil:0,cycle:0,rest:0,seen:0,bar:0})
 meteors=[];blasts=[];sparks=[];waves=[];events=[]
 hearts=HEARTS;invuln=0;downTime=0;veil=0;shakeTime=0;struck.clear()
 seed=0x51a6e
}
function later(delay,fn){events.push({at:boss.time+delay,fn})}
function startCast(){
 boss.state='cast';boss.clock=0;boss.frame=0;boss.seen=1
 bossSound('rumble',.8)
}
// Motifs : la première vague à l'ouverture des mains, la seconde pendant la transformation.
const arenaX=x=>clamp(x,ARENA_L+70,ARENA_R-40)
function phase2(){return boss.hp<=BOSS_HP/2}
function rockKind(d){
 const r=rand()
 if(d>=29&&r<.3)return 'anneau'
 if(d>=20&&r<.55&&r>=.3)return 'cristal'
 return r<.78?'magma':'rune'
}
function waveOne(){
 const k=boss.cycle%3, side=rand()<.5?-1:1, lean=side*(.24+rand()*.2)
 if(k===0){
  // Rideau : six ou sept chutes simultanées, une seule brèche loin du joueur.
  const n=phase2()?10:9,step=(ARENA_R-60-(ARENA_L+90))/(n-1)
  const slots=Array.from({length:n},(_,i)=>ARENA_L+90+i*step)
  const far=slots.map((x,i)=>[Math.abs(Math.abs(x-px)-240),i]).sort((a,b)=>a[0]-b[0])[0][1]
  slots.forEach((x,i)=>{
   if(i===far)return
   rain(x+(rand()-.5)*20,20,rockKind(20),lean+(rand()-.5)*.06,1.25+(rand()-.5)*.08)
  })
 }else if(k===1){
  // Traque : chaque pierre vise la position du joueur au moment de son départ.
  const n=phase2()?6:5
  for(let i=0;i<n;i++)later(i*.3,()=>rain(arenaX(px+vx*.25),i%2?14:20,rockKind(20),lean*(i%2?1:-1),1))
 }else{
  // Tenaille : deux colonnes avancent depuis les bords et s'arrêtent avant le joueur.
  const stop=110,gap=118
  const target=arenaX(px)
  let i=0
  for(let x=ARENA_L+80;x<target-stop;x+=gap,i++)later(i*.12,()=>rain(x,14,'magma',.34,1))
  i=0
  for(let x=ARENA_R-50;x>target+stop;x-=gap,i++)later(i*.12,()=>rain(x,14,'rune',-.34,1))
  later(.95,()=>rain(arenaX(px),20,rockKind(20),lean*.5,1.05))
 }
}
function waveTwo(){
 const k=boss.cycle%3
 if(k===1){
  // Averse : petites pierres éparses autour du joueur, jamais deux voisines à la fois.
  const n=phase2()?13:10,recent=[]
  for(let i=0;i<n;i++){
   later(i*.17,()=>{
    let x=0
    for(let tries=0;tries<8;tries++){
     x=arenaX(px+(rand()-.5)*640)
     if(recent.every(r=>Math.abs(r-x)>120))break
    }
    recent.push(x);if(recent.length>3)recent.shift()
    rain(x,rand()<.3?20:14,rockKind(14),(rand()<.5?-1:1)*(.12+rand()*.36),.95+rand()*.2)
   })
  }
 }else{
  // Grand bloc : long avertissement, onde de choc au sol qu'il faut sauter.
  const x=arenaX(px)
  rain(x,29,rand()<.5?'anneau':pick(['magma','cristal']),(rand()<.5?-1:1)*(.1+rand()*.14),1.45)
  later(.5,()=>{rain(ARENA_L+100,14,'magma',.38,1);rain(ARENA_R-70,14,'rune',-.38,1)})
  if(phase2())later(.8,()=>rain(arenaX(px+(rand()<.5?-1:1)*160),20,rockKind(20),0,1))
 }
}
// Trajectoire droite, de plus en plus rapide. Le point d'impact est connu au départ.
function impactPoint(x,lean){
 const ux=Math.sin(lean),uy=Math.cos(lean),top=-500
 const sx=x-ux/uy*(0-top),sy=top
 let lx=sx,ly=sy,b=null
 for(let s=0;s<1400;s+=3){
  const qx=sx+ux*s,qy=sy+uy*s
  b=blocks.find(k=>qx>=k.l&&qx<=k.r&&qy>=k.t&&qy<=k.b)
  if(b)break
  lx=qx;ly=qy
 }
 const onTop=b&&ly<=b.t+.5
 return {sx,sy,lx,ly:onTop?b.t:ly,top:onTop,block:b}
}
function rain(x,d,kind,lean,time){
 if(boss.state==='gone'||boss.state==='dying')return
 const L=impactPoint(x,lean)
 const list=groups[kind+d*2]||groups['magma'+d*2],nd=d
 d*=GS
 const dist=Math.hypot(L.lx-L.sx,L.ly-L.sy)
 meteors.push({kind,d,nd,group:pick(list),sx:L.sx,sy:L.sy,lx:L.lx,ly:L.ly,top:L.top,block:L.block,
  t:0,T:time*Math.min(1.2,Math.max(.75,dist/520)),spin:(7+rand()*7)*(rand()<.5?-1:1),f0:rand()*12,lean,
  chips:Array.from({length:nd>=20?3:2},()=>({a:rand()*6.28,r:.6+rand()*.5,s:2+rand()*3,f:Math.floor(rand()*8),big:rand()<.4}))})
 if(meteors.length%3===1)bossSound('whoosh',.5)
}
// ---- Boucle -------------------------------------------------------------------
function playerBox(){
 const h=(mode==='slide'&&slideHeight)||mode==='low'?LOW:BODY
 return {l:px-HALF+5,r:px+HALF-5,t:py-h+6,b:py}
}
function circleHits(cx,cy,r,box){
 const x=clamp(cx,box.l,box.r),y=clamp(cy,box.t,box.b)
 return (x-cx)**2+(y-cy)**2<r*r
}
function hurtPlayer(from,source='lame',kind='blessure'){
 if(invuln>0||downTime>0||gallery.open)return
 const beforeHit=mode
 hearts--;invuln=1.4;scarHud=4
 const side=Math.sign(px-from)||-dir
 vault=null;corner=null;impulse=null;spin=null;feline=null;flipping=false
 mode='air';ground=false;wall=wallGrace=lastWall=spentWall=0;releasedFace=null
 age=airTime=entryLeft=landing=0;runningJump=compactLanding=false;launchRise=0;slideHeight=false;risingAt=Infinity
 vx=side*200;vy=-310;launchLock=.24;queued='';jumpRequest=0;followUp=false;dir=-side
 feedback(kind,px-side*8,py-39,side,source,'héroïne',1,beforeHit,'chair')
 hits.last.origin=[from,py-39]
 bossSound('hurt',.52)
 if(hearts<=0)downTime=1.1
}
function respawn(){
 // Reprise à l'entrée de l'arène où l'on est tombé ; l'autre combat reste en l'état.
 // V63 : sur la terrasse du Fauche-Astre, retour à son entrée, porte ouverte.
 // V66 : dans le passage du Bastion, retour à son entrée, le Fauche-Astre reste vaincu.
 const keepFury=furyLeft,inBa=px>BA_L-20,inFa=px>FA_L-20&&!inBa,inDuel=px>DUEL_L-40&&!inFa&&!inBa,inRoom=px<ARENA_L-120
 const keepFa={...fa}
 const keepBoss={...boss},keepDuel={...duel}
 resetRoom()
 furyLeft=keepFury
 // Hors des arènes (couloir des Scarabraises) : retour au départ de la salle.
 if(inRoom){Object.assign(boss,keepBoss);Object.assign(duel,keepDuel);duel.struck=new Set()}
 else if(inBa){Object.assign(boss,keepBoss);Object.assign(duel,keepDuel);duel.struck=new Set();Object.assign(fa,keepFa);fa.struck=new Set();faDoor(true);baDoor(true);px=cam=BA_L+70;dir=1}
 else if(inFa){Object.assign(boss,keepBoss);Object.assign(duel,keepDuel);duel.struck=new Set();faDoor(true);px=cam=FA_L+70;dir=1}
 else if(inDuel){Object.assign(boss,keepBoss);px=cam=DUEL_L+40;dir=1}
 else{Object.assign(duel,keepDuel);duel.struck=new Set();px=cam=ARENA_L+90;dir=1}
 hearts=HEARTS
}
function shake(time,power){shakeTime=Math.max(shakeTime,time);shakePower=Math.max(shakeTime>time?shakePower:0,power)}
function slashBox(){
 if(mode!=='attack')return null
 const cut=pose===12||pose===13?1:pose===19||pose===20?2:0
 if(!cut)return null
 // Arcs blancs mesurés dans l'atlas (poses 12 et 19), élargis de la traîne lumineuse.
 const [a,b,top,bottom]=cut===1?[-6,60,-100,-22]:[-6,94,-76,-22]
 const l=dir>0?px+a:px-b,r=dir>0?px+b:px-a
 return {cut,l,r,t:py+top,b:py+bottom}
}
function strikeBoss(){
 if(boss.state==='dying'||boss.state==='gone')return
 const s=slashBox()
 if(!s)return
 const key=attackCount*4+s.cut
 if(struck.has(key))return
 const bob=bossBob(),ox=BX-BOSS.anchor[0]*BP,oy=BY-BOSS.anchor[1]*BP+bob*BP
 if(s.r<=ox||s.l>=ox+BOSS.w*BP||s.b<=oy||s.t>=oy+BOSS.h*BP)return
 let hit=null
 for(const [x,y] of hurtMask()){
  const wx=ox+x*BP,wy=oy+y*BP
  if(wx+BP>s.l&&wx<s.r&&wy+BP>s.t&&wy<s.b){
   hit=contact(s,{l:wx,r:wx+BP,t:wy,b:wy+BP})
   if(hit)break
  }
 }
 if(!hit)return
 struck.add(key);if(struck.size>40)struck.clear(),struck.add(key)
 blade(boss,s,hit,'Gardien','astre',1);boss.hurt=0;boss.recoil=dir;boss.lagWait=.45
 if(boss.state==='dormant'){boss.watch=Math.max(boss.watch,1.6)}

 if(!boss.hp){
  boss.state='dying';boss.clock=0;events=[];meteors=[];waves=[];blasts=[]
  bossSound('flash',1)
 }
}
function burst(x,y,side){
 for(let i=0;i<11;i++){
  const a=-Math.PI/2+side*(.2+rand()*1.3)*(rand()<.8?1:-1)
  const v=90+rand()*190
  sparks.push({x,y,vx:Math.cos(a)*v*(side>0?1:1),vy:Math.sin(a)*v-40,t:0,life:.28+rand()*.24,big:rand()<.35})
 }
}
function bossBob(){return Math.round(Math.sin(boss.time*Math.PI*2/3.2)*1.4)}
function bossTick(dt){
 if(!BOSS)return
 boss.time+=dt
 invuln=Math.max(0,invuln-dt)
 if(shakeTime>0){
  shakeTime=Math.max(0,shakeTime-dt)
  const k=shakePower*Math.min(1,shakeTime/.14)
  quake=[Math.round(Math.sin(shakeTime*84)*k),Math.round(Math.sin(shakeTime*125)*k*.6)]
 }else{quake=[0,0];shakePower=0}
 if(boss.hurt>=0&&(boss.hurt+=dt)>.2)boss.hurt=-1
 if(boss.lagWait>0)boss.lagWait-=dt
 else boss.lag+=(boss.hp-boss.lag)*(1-Math.exp(-dt*5))
 veil=0
 if(downTime>0){
  downTime-=dt
  if(downTime<=0){respawn();return}
 }
 const visible=bossVisible()
 boss.bar+=((boss.seen&&boss.state!=='gone'&&px>ARENA_L-300?1:0)-boss.bar)*(1-Math.exp(-dt*6))
 if(boss.state==='dormant'){
  boss.frame=0
  boss.watch=visible?boss.watch+dt:0
  if(boss.watch>=2)startCast()
 }else if(boss.state==='cast'){
  const before=boss.frame
  boss.clock+=dt
  boss.frame=Math.min(BOSS.frames-1,Math.floor(boss.clock*1000/BOSS.ms))
  const crossed=n=>before<n&&boss.frame>=n
  if(crossed(BOSS.opens)){waveOne();bossSound('zap',.7)}
  for(const n of [7,9,11,13,17])if(crossed(n))bossSound('zap',.5)
  if(crossed(29))bossSound('flash',.8)
  if(crossed(34))waveTwo()
  if(crossed(68))bossSound('zap',.6)
  const v=BOSS.veil[boss.frame]
  if(v)veil=v
  if(boss.clock*1000>=BOSS.frames*BOSS.ms){
   boss.state='rest';boss.frame=0;boss.rest=REST[+phase2()];boss.cycle++
  }
 }else if(boss.state==='rest'){
  boss.frame=0;boss.rest-=dt
  if(boss.rest<=0){
   if(visible)startCast()
   else{boss.state='dormant';boss.watch=0}
  }
 }else if(boss.state==='dying'){
  boss.clock+=dt
  if(boss.clock>.82&&boss.clock<1.1)veil=.62*(1-(boss.clock-.82)/.28)
  if(boss.clock>1.9){boss.state='gone'}
 }
 for(let i=events.length-1;i>=0;i--){
  if(boss.time>=events[i].at){const e=events[i];events.splice(i,1);e.fn()}
 }
 const box=playerBox()
 for(const m of meteors){
  m.t+=dt
  const s=Math.min(1,m.t/m.T),e=.38*s+.62*s*s
  m.x=m.sx+(m.lx-m.sx)*e;m.y=m.sy+(m.ly-m.sy)*e
  if(circleHits(m.x,m.y,m.d*.82,box))hurtPlayer(m.x,'météore','charge')
  if(s>=1)impact(m)
 }
 meteors=meteors.filter(m=>m.t<m.T)
 for(const b of blasts){
  b.t+=dt
  if(b.t<.13&&circleHits(b.x,b.y-b.d*.5,b.d*1.25,box))hurtPlayer(b.x,'explosion')
  for(const c of b.chips){
   c.vy+=1300*dt;c.x+=c.vx*dt;c.y+=c.vy*dt
   if(c.y>b.y&&c.vy>0&&b.top&&Math.abs(c.x-b.x)<400){c.y=b.y;c.vy*=-.34;c.vx*=.6}
  }
  for(const p of b.embers){p.vy+=260*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.vx*=1-dt*2}
 }
 blasts=blasts.filter(b=>b.t<1.3)
 for(const w of waves){
  w.t+=dt
  const reach=w.t*300
  for(const side of [-1,1]){
   const x=w.x+side*reach
   if(w.t<1.3&&x>w.l&&x<w.r&&ground&&Math.abs(py-w.y)<1&&Math.abs(px-x)<14)hurtPlayer(w.x,'onde')
  }
 }
 waves=waves.filter(w=>w.t<1.5)
 for(const p of sparks){p.t+=dt;p.vy+=380*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.vx*=1-dt*3}
 sparks=sparks.filter(p=>p.t<p.life)
 strikeBoss()
}
function impact(m){
 const b={x:m.lx,y:m.ly,d:m.d,kind:m.kind,top:m.top,t:0,
  spikes:Array.from({length:m.nd>=29?12:m.nd>=20?9:7},()=>({a:-Math.PI*(.07+rand()*.86),l:.9+rand()*1.3,w:.22+rand()*.14})),
  chips:Array.from({length:m.nd>=29?9:m.nd>=20?6:4},()=>{const a=-Math.PI*(.12+rand()*.76),v=120+rand()*260;return {x:m.lx,y:m.ly-4,vx:Math.cos(a)*v,vy:Math.sin(a)*v,f:Math.floor(rand()*8),big:rand()<.45}}),
  embers:Array.from({length:14},()=>{const a=-Math.PI*(.1+rand()*.8),v=60+rand()*180;return {x:m.lx+(rand()-.5)*m.d,y:m.ly-2,vx:Math.cos(a)*v,vy:Math.sin(a)*v,c:rand()<.5}}),
  smoke:Array.from({length:m.nd>=20?6:4},()=>({x:(rand()-.5)*m.d*1.6,r:.5+rand()*.6,v:20+rand()*30,dl:.05+rand()*.15})),
  cracks:Array.from({length:4},(_,i)=>({side:i%2?1:-1,len:m.d*(1+rand()),j:Array.from({length:8},()=>Math.round((rand()-.5)*2))}))}
 blasts.push(b)
 if(Math.abs(m.lx-px)<155)feedback(m.nd>=29?'sol':'projectile',m.lx,m.ly,Math.sign(px-m.lx),'météore','sol',0,'chute','roche')
 bossSound('boom',m.nd>=29?1:m.nd>=20?.75:.5)
 if(m.nd>=29&&m.top&&m.block){
  waves.push({x:m.lx,y:m.ly,l:m.block.l,r:m.block.r,t:0})
  bossSound('wave',.7)
 }
}
// ---- Dessin -------------------------------------------------------------------
// Calque de pixels : chaque effet s'écrit pixel par pixel dans une image à la
// résolution du jeu, puis se pose en une fois. Rien n'est plus gros qu'un pixel.
const layer={c:null,x:null,img:null,u32:null,w:0,h:0,used:false}
const inks=new Map()
function ink(hex,a){
 const q=Math.round(clamp(a,0,1)*15),key=hex+q
 let v=inks.get(key)
 if(v===undefined){
  const n=parseInt(hex.slice(1,7),16),al=hex.length>7?parseInt(hex.slice(7,9),16)/255:1
  v=((Math.round(q/15*al*255)<<24)|((n&255)<<16)|(n&0xff00)|(n>>16&255))>>>0
  inks.set(key,v)
 }
 return v
}
function layerReady(){
 if(!layer.c){layer.c=document.createElement('canvas');layer.x=layer.c.getContext('2d')}
 if(layer.w!==W.width||layer.h!==W.height){
  layer.c.width=layer.w=W.width;layer.c.height=layer.h=W.height
  layer.img=layer.x.createImageData(layer.w,layer.h);layer.u32=new Uint32Array(layer.img.data.buffer)
 }
}
// Taille du point en points du canvas : 3 pour le Gardien et le Bretteur (×1,5).
function dot(x,y,c,a=1,k=3){
 if(a<=0)return
 const cx=Math.floor(x*scale/k)*k,cy=Math.floor(y*scale/k)*k
 if(cx<0||cy<0||cx+k>layer.w||cy+k>layer.h)return
 const v=ink(c,a)
 for(let j=0;j<k;j++){const row=(cy+j)*layer.w+cx;for(let i=0;i<k;i++)layer.u32[row+i]=v}
 layer.used=true
}
function flushLayer(){
 if(!layer.used)return
 layer.x.putImageData(layer.img,0,0);g.drawImage(layer.c,0,0)
 layer.u32.fill(0);layer.used=false
}
function bossBack(ox,oy){
 if(!BOSS||ox+ARENA_R<0||ox+ARENA_L>wide)return
 const b=arenaBackdrop()
 g.imageSmoothingEnabled=true
 g.drawImage(b,Math.round((ox+ARENA_L)*scale),Math.round((oy-780)*scale),Math.round((ARENA_R-ARENA_L)*scale),Math.round(780*scale))
 g.imageSmoothingEnabled=false
 if(!(veil&&boss.state==='cast'))drawBoss(ox,oy)
}
function drawBoss(ox,oy){
 if(boss.state==='gone')return
 const f=boss.frame,{w,h,cols}=BOSS,[ax,ay]=BOSS.anchor
 const recoil=boss.hurt>=0&&boss.hurt<.1?boss.recoil:0
 const x=Math.round((ox+BX-ax*BP+recoil*BP)*scale),y=Math.round((oy+BY-ay*BP+bossBob()*BP)*scale)
 const dw=Math.round(w*BP*scale),dh=Math.round(h*BP*scale)
 if(boss.state==='dying'){
  const c=boss.clock
  const white=c>.82||Math.floor(c/.08)%2===0
  g.save()
  if(c>.82){g.globalAlpha=Math.max(0,1-(c-.82)/.9);g.translate(0,-Math.round((c-.82)*24*scale))}
  g.drawImage(white?whiteCell(0):imgs.boss,white?0:0,0,w,h,x,y,dw,dh)
  g.restore()
  return
 }
 const white=boss.hurt>=0&&boss.hurt<.035*hits.flash
 if(white)g.drawImage(whiteCell(f),0,0,w,h,x,y,dw,dh)
 else g.drawImage(imgs.boss,f%cols*w,Math.floor(f/cols)*h,w,h,x,y,dw,dh)
}
function drawMarks(ox,oy){
 layerReady()
 for(const m of meteors){
  if(!m.top)continue
  const k=Math.min(1,m.t/m.T),half=m.d*1.25,y=oy+m.ly-1
  const blink=k>.78&&Math.floor(m.t*16)%2
  for(let x=-half;x<=half;x++){
   const edge=Math.abs(x)/half
   if(k<.4&&Math.round(x)%3)continue
   const c=k<.4?PAL.ember:k<.75?(edge>.7?PAL.ember:PAL.orange):(edge<.3&&!blink?PAL.pale:edge<.7?PAL.gold:PAL.orange)
   dot(ox+m.lx+x,y,c,k<.4?.55+k:1)
   if(k>.6&&edge<.55)dot(ox+m.lx+x,y-1,PAL.orange,(k-.6)*1.6)
  }
 }
 flushLayer()
}

function trail(m,ox,oy){
 const ux=m.lx-m.sx,uy=m.ly-m.sy,len=Math.hypot(ux,uy)||1
 const dx=ux/len,dy=uy/len,nx=-dy,ny=dx
 const s=Math.min(1,m.t/m.T),speed=.38+1.24*s
 const n=Math.round(Math.pow(m.d,.72)*(5.2+3.4*speed))
 for(let i=n-1;i>=0;i--){
  const q=i/n
  const hw=m.d*.86*Math.pow(1-q,.85)*(1+.12*Math.sin(m.t*31+i*.45))
  const wob=Math.sin(m.t*17+i*.28)*q*m.d*.35
  const cx=m.x-dx*(m.d*.45+i)+nx*wob,cy=m.y-dy*(m.d*.45+i)+ny*wob
  for(let j=-hw;j<=hw;j++){
   const k=Math.abs(j)/Math.max(1,hw)
   if(k>.82&&((i*7+Math.round(j)*3)%11===0))continue
   let c
   if(q>.78)c=PAL.slate
   else if(k<.34&&q<.42)c=PAL.pale
   else if(k<.62&&q<.6)c=PAL.gold
   else if(q<.66)c=PAL.orange
   else c=q<.72?PAL.edge:PAL.ember
   if(m.kind==='rune'&&k>.68&&q<.6&&(i%6<2))c=i%12<6?PAL.cyan:PAL.teal
   dot(ox+cx+nx*j,oy+cy+ny*j,c,q>.78?.5*(1-q)/.22:1)
  }
 }
 // Étincelles qui décrochent de la traîne.
 for(let i=0;i<5;i++){
  const p=(m.t*(1.6+i*.21)+i*.29)%1
  const back=m.d*.8+p*m.d*3.4,off=Math.sin(i*2.3+m.t*5)*m.d*.9*p
  dot(ox+m.x-dx*back+nx*off,oy+m.y-dy*back+ny*off,i%2?PAL.gold:PAL.orange,1-p)
 }
}
function drawRock(m,ox,oy){
 const r=rockCell(m),C=r.c
 let f=Math.floor(m.f0+m.t*Math.abs(m.spin))
 f=((m.spin<0?-f:f)%r.n+r.n)%r.n
 if(r.crown){
  // La couronne de cristaux traîne derrière la chute, avec un léger balancement.
  const want=Math.atan2(m.sy-m.ly,m.sx-m.lx)+Math.sin(m.t*7)*.28
  let best=0,err=9
  r.crown.forEach((a,i)=>{const e=Math.abs(Math.atan2(Math.sin(a-want),Math.cos(a-want)));if(e<err){err=e;best=i}})
  f=best
 }
 const k=GS*scale
 g.drawImage(imgs.meteors,f*C,r.y,C,C,Math.round((ox+m.x)*scale-C*k/2),Math.round((oy+m.y)*scale-C*k/2),C*k,C*k)
}
function chipCell(big,f,x,y,ox,oy,a=1){
 const r=ROCKS[groups[big?'eclat11':'eclat8'][0]],C=r.c
 g.globalAlpha=a
 const k=GS*scale
 g.drawImage(imgs.meteors,(f%r.n)*C,r.y,C,C,Math.round((ox+x)*scale-C*k/2),Math.round((oy+y)*scale-C*k/2),C*k,C*k)
 g.globalAlpha=1
}
function drawBlast(b,ox,oy){
 const t=b.t,d=b.d,X=ox+b.x,Y=oy+b.y
 // Lueur et fissures sur la surface touchée.
 if(b.top){
  const glow=Math.max(0,1-t/.8),half=d*(1.1+t*1.4)
  for(let x=-half;x<=half;x++){
   const e=Math.abs(x)/half
   if(glow>0)dot(X+x,Y-1,e<.35?PAL.gold:e<.7?PAL.orange:PAL.ember,glow*(1-e*.6))
  }
  const crack=Math.max(0,1-t/1.25)
  if(crack>0)for(const c of b.cracks){
   for(let i=0;i<c.len;i++){
    const j=c.j[Math.floor(i/c.len*8)]
    dot(X+c.side*(d*.4+i),Y+1+j,i<c.len*.4?PAL.gold:PAL.orange,crack*(1-i/c.len*.7))
   }
  }
 }
 // Éclair blanc puis couronne de flammes.
 if(t<.07){
  const r=d*(.7+t*8)
  for(let y=-r;y<=0;y++)for(let x=-r;x<=r;x++)if(x*x+y*y<r*r)dot(X+x,Y-1+y,x*x+y*y<r*r*.4?'#fffdf2':PAL.pale)
 }
 const life=t<.08?t/.08:Math.max(0,1-(t-.08)/.36)
 if(life>0)for(const s of b.spikes){
  const L=d*s.l*1.15*life,W=d*s.w*1.6*(.6+.4*life),ca=Math.cos(s.a),sa=Math.sin(s.a)
  for(let u=0;u<L;u++){
   const half=W*(1-u/L)
   for(let v=-half;v<=half;v++){
    const k=Math.abs(v)/Math.max(1,half)
    const c=k<.35&&u<L*.6?PAL.pale:k<.7?PAL.gold:PAL.orange
    dot(X+ca*u-sa*v,Y-1+sa*u+ca*v,c)
   }
  }
 }
 if(t<.3){
  const r=d*.95*(1-t/.3)
  for(let y=-r;y<=0;y++)for(let x=-r;x<=r;x++){
   const q=(x*x+y*y)/(r*r)
   if(q<1)dot(X+x,Y-1+y,q<.3?PAL.pale:q<.65?PAL.gold:PAL.orange)
  }
 }
 // Fumée, braises et éclats de roche.
 for(const s of b.smoke){
  const q=(t-s.dl)/1.05
  if(q<0||q>1)continue
  const r=4+d*s.r*q,cx=X+s.x*(1+q),cy=Y-6-s.v*q*1.6-d*.3*q
  for(let y=-r;y<=r;y++)for(let x=-r;x<=r;x++)if(x*x+y*y<r*r)dot(cx+x,cy+y,y<-r*.3?PAL.mauve:PAL.slate,.62*(1-q))
 }
 for(const p of b.embers){
  if(t>.9)continue
  if(Math.floor(t*30+p.x)%3===0)continue
  dot(ox+p.x,oy+p.y,p.c?PAL.gold:PAL.orange,1-t/.9)
 }
 for(const c of b.chips)chipCell(c.big,c.f+Math.floor(t*14),c.x,c.y,ox,oy,Math.min(1,(1.3-t)/.4))
}
function drawWaves(ox,oy){
 for(const w of waves){
  const reach=w.t*300,fade=Math.max(0,1-w.t/1.3)
  for(const side of [-1,1]){
   const x=w.x+side*reach
   if(x<w.l||x>w.r)continue
   for(let k=0;k<8;k++){
    const h=(14-k*1.2)*fade*(1+.2*Math.sin(w.t*40+k))
    for(let y=0;y<h;y++)dot(ox+x-side*k,oy+w.y-1-y,y<h*.35?PAL.gold:y<h*.75?PAL.orange:PAL.edge,fade)
   }
   for(let k=8;k<70;k++)if((k+Math.floor(w.t*40))%9>2)dot(ox+x-side*k,oy+w.y-1,PAL.ember,fade*(1-k/70))
  }
 }
}
function drawSparks(ox,oy){
 // Étincelles cyan des images 69 à 76 : cœur clair, halo bleu d'un pixel.
 for(const p of sparks){
  const q=p.t/p.life,a=1-q*q,x=ox+p.x,y=oy+p.y
  for(const [dx,dy] of [[-1,0],[2,0],[0,-1],[1,-1],[0,2],[1,2]])dot(x+dx,y+dy,PAL.glow,.55*a)
  for(const [dx,dy] of [[0,0],[1,0],[0,1],[1,1]])dot(x+dx,y+dy,q<.35?PAL.spark:PAL.bolt,a)
  if(p.big&&q<.5){dot(x-3,y,PAL.bolt,a);dot(x+4,y,PAL.bolt,a);dot(x,y-3,PAL.bolt,a);dot(x,y+4,PAL.bolt,a)}
 }
}
function bossFront(ox,oy){
 if(!BOSS)return
 layerReady()
 for(const m of meteors)trail(m,ox,oy)
 flushLayer()
 for(const m of meteors){
  drawRock(m,ox,oy)
  const ux=m.lx-m.sx,uy=m.ly-m.sy,l=Math.hypot(ux,uy)||1
  for(const c of m.chips){
   const back=m.d*(1.1+c.r)+Math.sin(m.t*c.s+c.a)*4
   chipCell(c.big,c.f+Math.floor(m.t*10),m.x-ux/l*back+Math.cos(c.a+m.t*c.s)*m.d*.7,m.y-uy/l*back+Math.sin(c.a+m.t*c.s)*m.d*.7,ox,oy)
  }
 }
 for(const b of blasts)drawBlast(b,ox,oy)
 drawWaves(ox,oy)
 drawSparks(ox,oy)
 duelFront(ox,oy)
 scarabFront(ox,oy)
 faucheFront(ox,oy)
 bastionFront(ox,oy)
 flushLayer()
 duelVeil(ox,oy)
 if(veil){
  // Flash du GIF (images 29 à 32) : voile plein écran, puis le boss par-dessus.
  g.globalAlpha=veil*hits.flash;g.fillStyle='rgb('+BOSS.veil_rgb+','+BOSS.veil_rgb+','+BOSS.veil_rgb+')'
  g.fillRect(0,0,W.width,W.height);g.globalAlpha=1
  if(boss.state==='cast')drawBoss(ox,oy)
 }
 drawHits(ox,oy)
 drawHud()
 if(downTime>0){
  g.globalAlpha=clamp(1-downTime/1.1,0,1)*.92;g.fillStyle='#131416';g.fillRect(0,0,W.width,W.height);g.globalAlpha=1
 }
}
// Interface au pixel : jauge de l'adversaire en vue et cœurs du joueur.
// Chaque adversaire s'inscrit dans foes avec sa jauge, sa vie et ses couleurs.
const foes=[{bar:()=>boss.bar,hp:()=>boss.hp,lag:()=>boss.lag,max:BOSS_HP,fill:PAL.orange,top:PAL.gold,chip:PAL.pale}]
const HEART=['.##...##.','####.####','#########','#########','.#######.','..#####..','...###...','....#....']
function drawHud(){
 const foe=foes.reduce((a,f)=>f.bar()>a.bar()?f:a,foes[0]),a=foe.bar()
 const css=W.width/innerWidth/scale,under=Math.round(70*css)
 const wideScreen=innerWidth>=900
 g.save()
 if(a>.02){
  g.globalAlpha=a
  const w=Math.min(190,Math.round(wide*.28)),x=Math.round((wide-w)/2),y=wideScreen?Math.round(20*css):under+3
  rect(x-1,y-1,w+2,6,PAL.ink)
  rect(x,y,w,4,PAL.deep)
  rect(x,y,Math.round(w*foe.lag()/foe.max),4,foe.chip)
  const fill=Math.round(w*foe.hp()/foe.max)
  rect(x,y,fill,4,foe.fill)
  rect(x,y,fill,1,foe.top)
  for(let i=1;i<4;i++)rect(x+Math.round(w*i/4),y,1,4,'#1d1d1c88')
 }
 // Cœurs du joueur, sous l'en-tête, dès qu'un combat est engagé.
 const shown=Math.max(...foes.map(f=>f.bar()),heartsShown())
 if(shown>.02){
  g.globalAlpha=shown
  const hy=under+(wideScreen?2:10)
  for(let i=0;i<HEARTS;i++){
   const full=i<hearts,hx=8+i*11
   HEART.forEach((row,j)=>{for(let k=0;k<9;k++)if(row[k]==='#'){
    const edge=j===0||k===0||k===8||HEART[j-1]?.[k]!=='#'||row[k-1]!=='#'||row[k+1]!=='#'||HEART[j+1]?.[k]!=='#'
    rect(hx+k,hy+j,1,1,edge?'#104059':full?(j<3&&k>0&&k<3?'#fffaf2':'#f0e6d2'):'#1040594d')
   }})
  }
 }
 g.restore()
}
// Clignotement du joueur pendant l'invulnérabilité.
function playerAlpha(){return invuln>0&&Math.floor(invuln*16)%2?.35:1}
// Vue : dans l'arène, la caméra garde le boss et le sol dans le cadre.
// Le cadre glisse vers le boss, dans la limite déjà fixée autour du joueur.
function arenaFocus(x){
 // Cadre tiré vers le centre du Gardien (torse et cape).
 // Dans l'arène du Bretteur, le cadre garde les deux duellistes.
 // Dans le passage, le cadre garde aussi le Bastion.
 if(px>BA_L-40)return ba.state==='off'||ba.state==='gone'||ba.state==='wait'?x:x+(ba.x-x)*.3
 // Sur la terrasse, le cadre garde l'héroïne et le Fauche-Astre.
 if(px>FA_L-40)return fa.state==='off'||fa.state==='gone'||fa.state==='wait'?x:x+(fa.x-x)*.35
 if(px>DUEL_L-40)return duel.state==='gone'?x:x+(duel.x-x)*.4
 return x+(BX+38-x)*.45*arenaWeight()*(boss.state==='gone'?0:1)
}
function arenaWeight(){return BOSS?clamp((px-ARENA_L+120)/240,0,1)**2:0}
function arenaBase(goal){
 const w=arenaWeight()
 // Sol au-dessus de la barre d'aide, boss dans le cadre, quelle que soit la hauteur de vue.
 return goal+(clamp(48-VIEW*.25,py-100,py+250)-goal)*w
}

// ---- Sons de synthèse ----------------------------------------------------------
const bossAudio={}
function bossSound(kind,level=1,info=null){
 // Les films du jeu passent un contexte hors ligne et leur propre horloge.
 const film=window.filmAudio
 if(!film&&(!mix||muted||document.hidden||!ctx||ctx.state!=='running'))return
 const ac=film?film.ctx:ctx,now=film?film.time():ac.currentTime
 if(!bossAudio.noise){
  const b=ac.createBuffer(1,ac.sampleRate*2,ac.sampleRate),d=b.getChannelData(0)
  let s=12345
  for(let i=0;i<d.length;i++){s=(s*16807)%2147483647;d[i]=s/1073741823.5-1}
  bossAudio.noise=b
 }
 const out=ac.createGain();out.gain.value=level*.9;out.connect(film?film.out:mix.out)
 const env=(gain,peak,attack,dur)=>{
  gain.gain.setValueAtTime(.0001,now)
  gain.gain.exponentialRampToValueAtTime(peak,now+attack)
  gain.gain.exponentialRampToValueAtTime(.0001,now+dur)
 }
 const noise=(dur,type,f0,f1,q,peak,attack=.004)=>{
  const src=ac.createBufferSource(),f=ac.createBiquadFilter(),gn=ac.createGain()
  src.buffer=bossAudio.noise;f.type=type;f.Q.value=q
  f.frequency.setValueAtTime(f0,now);f.frequency.exponentialRampToValueAtTime(f1,now+dur)
  env(gn,peak,attack,dur);src.connect(f).connect(gn).connect(out)
  src.start(now,Math.random()*1.2,dur+.05)
 }
 const tone=(dur,type,f0,f1,peak,attack=.004)=>{
  const o=ac.createOscillator(),gn=ac.createGain()
  o.type=type;o.frequency.setValueAtTime(f0,now);o.frequency.exponentialRampToValueAtTime(f1,now+dur)
  env(gn,peak,attack,dur);o.connect(gn).connect(out);o.start(now);o.stop(now+dur+.05)
 }
 if(kind==='contact'){
  const {hz,type,material}=info
  const metal=['bloc','bris','parade','armure'].includes(type)
  noise(.054,'bandpass',metal?5500:2800,640,1.1,.42)
  tone(.14,'sine',hz,hz*.43,.48)
  if(metal)tone(.21,'triangle',hz*2.7,hz*2.4,.15)
  if(type==='bris'||type==='mort'||type==='final')noise(.26,'lowpass',2200,140,.9,.42)
  if(type==='noyau'||material==='astre')tone(.36,'sine',hz*3,hz*2.9,.26)
  if(material==='braise')noise(.13,'highpass',3500,1700,.7,.18)
 }
 else if(kind==='boom'){noise(.75,'lowpass',1500,80,.8,.9);tone(.5,'sine',78,32,.9);noise(.3,'bandpass',2600,700,1.3,.22)}
 else if(kind==='rumble'){noise(1.7,'lowpass',180,55,.9,.45,.5);tone(1.6,'sine',48,38,.22,.4)}
 else if(kind==='zap'){noise(.1,'highpass',4200,2600,.8,.32);tone(.08,'square',1400,520,.06)}
 else if(kind==='flash'){noise(1,'lowpass',3600,160,.6,.6,.03);tone(.9,'sine',96,30,.55,.02)}
 else if(kind==='hit'){tone(.17,'triangle',1180,1020,.3);tone(.24,'sine',640,590,.24);noise(.06,'highpass',4200,3800,.7,.32);tone(.13,'sine',120,58,.45)}
 else if(kind==='hurt'){noise(.26,'lowpass',950,140,.7,.75);tone(.25,'sine',170,68,.5)}
 else if(kind==='whoosh'){noise(.9,'bandpass',420,1500,1.6,.22,.4)}
 else if(kind==='wave'){noise(.65,'lowpass',520,110,.8,.5,.03)}
 // Bretteur : lame, toupie, concentration, ruée, frappe, parade, alerte, étoiles.
 else if(kind==='swish'){noise(.28,'bandpass',900,3400,1.3,.5,.05);noise(.12,'highpass',5200,3000,.7,.18,.02)}
 else if(kind==='spin'){noise(.42,'bandpass',600,2400,1.6,.45,.08);tone(.3,'triangle',300,700,.08,.05)}
 else if(kind==='charge'){noise(.8,'bandpass',300,2200,2.5,.22,.5);tone(.8,'sine',220,660,.08,.4)}
 else if(kind==='rush'){noise(.55,'bandpass',1800,400,1.1,.6,.02);tone(.3,'sine',90,45,.35)}
 else if(kind==='slam'){noise(.8,'lowpass',2200,70,.7,.95,.005);tone(.55,'sine',70,30,1)}
 else if(kind==='clang'){tone(.32,'square',1560,1490,.07);tone(.4,'triangle',2350,2280,.16);tone(.28,'sine',780,760,.2);noise(.05,'highpass',5000,5000,.6,.35)}
 else if(kind==='growl'){noise(.7,'lowpass',260,700,1.2,.4,.2);tone(.6,'sawtooth',70,110,.05,.3)}
 else if(kind==='glint'){tone(.22,'sine',2640,3520,.08,.02);tone(.18,'sine',3960,3960,.04,.04)}
 else if(kind==='star'){tone(.14,'sine',1760,1320,.07);noise(.08,'highpass',4500,4500,.7,.08)}
}
