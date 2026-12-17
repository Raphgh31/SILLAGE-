// V59 · Le Bretteur, seconde arène de la salle grise.
// Copie des 79 images du GIF de référence (work/duel.py), sur la même grille que
// l'héroïne : un pixel du GIF = un pixel du jeu. Chaque geste du GIF devient une
// phase : garde, coupe céleste, balayage tournant, concentration, ruée, salto,
// frappe au sol et retour en garde. Les gestes s'orientent vers l'héroïne par
// effet miroir. Dans le GIF, la ruée reste sur place : en jeu, elle traverse
// l'arène à grande vitesse. Le salto retombe là où se trouvait l'héroïne.
// V60 · Le Bretteur à ×1,5 : un pixel du GIF = 1,5 pixel de l'héroïne (102 px de haut).
const DUEL=meta.duel,DUEL_L=3440,DUEL_R=4600,DUEL_HP=28,DUEL_START=3960,DS=1.5
// [images, durée par image en ms, sens d'origine (+1 droite, -1 gauche)]
const MOVES={
 guard:{frames:[0,1,2,1],ms:150,face:1},
 ready:{frames:[2],ms:0,face:1},
 arc:{frames:[3,4,5,6,7,8,9,10,11],ms:70,face:1,hit:[4,9],step:[3,5,22]},
 sweep:{frames:[12,13,14,15,16,17,18,19,20,21],ms:60,face:-1,hit:[12,16],step:[13,18,-34]},
 focus:{frames:[22,23,24,25,26,27,28,29,30,31,32,33,34,35],ms:60,face:1},
 // Contact de la ruée : le corps allongé et son nuage cyan (44 px de haut), sans l'anneau ni les traînées.
 dash:{frames:[36,37,38,39,40,41,42,43,44,45,46,47,48,49,50],ms:[70,70,50,50,50,50,50,50,50,50,50,50,50,50,50],face:-1,body:[37,50],box:[-48,-46,32,-2]},
 brake:{frames:[22,23],ms:90,face:1},
 salto:{frames:[51,52,53,54,55,56,57,58,59,60,61],ms:70,face:-1,hit:[53,61],body:[53,61]},
 slam:{frames:[62,63,64,65,66,67,68,69,70,71],ms:70,face:-1,hit:[63,66]},
 back:{frames:[72,73,74,75,76,77,78],ms:66,face:1},
 stagger:{frames:[22,23],ms:300,face:1}
}
const duel={state:'idle',x:DUEL_START,s:-1,face:-1,move:null,k:0,t:0,frame:0,wait:0,hp:DUEL_HP,lag:DUEL_HP,lagWait:0,
 hurt:-1,recoil:0,bar:0,seen:0,plan:[],parries:[],hits:[],from:0,to:0,hold:0,tell:0,glint:0,struck:new Set(),clock:0,staggered:-99}
let stars=[],shocks=[],flecks=[]
foes.push({bar:()=>duel.bar,hp:()=>duel.hp,lag:()=>duel.lag,max:DUEL_HP,fill:'#2f9a7c',top:'#7ff0e0',chip:'#e8fbff'})
// Herse : elle tombe à l'entrée quand le duel s'engage et se relève à la fin.
const GATE={l:3404,r:3426,t:-260,b:0,arena:true,gate:true}
function gate(on){
 const i=blocks.indexOf(GATE)
 if(on&&i<0){
  blocks.push(GATE);shake(.2,2);bossSound('slam',.45)
  for(let k=0;k<12;k++)flecks.push({x:3415+(rand()-.5)*30,y:-2,vx:(rand()-.5)*160,vy:-30-rand()*70,t:0,life:.5+rand()*.3,c:rand()<.5})
 }
 if(!on&&i>=0)blocks.splice(i,1)
}
function duelReset(){
 gate(false)
 Object.assign(duel,{state:'idle',x:DUEL_START,s:-1,face:-1,move:null,k:0,t:0,frame:0,wait:0,hp:DUEL_HP,lag:DUEL_HP,lagWait:0,
  hurt:-1,recoil:0,bar:0,seen:0,plan:[],parries:[],hits:[],hold:0,tell:0,glint:0,clock:0,staggered:-99,last:''})
 duel.struck=new Set();stars=[];shocks=[];flecks=[]
}
function duelPhase2(){return duel.hp<=DUEL_HP/2}
function duelVisible(){
 const sx=duel.x+Math.round(wide/2-cam)
 return sx>20&&sx<wide-20&&px>GATE.r+HALF+4
}
// Sens vers l'héroïne, figé au début de chaque geste.
function towards(){return Math.sign(px-duel.x)||duel.s}
function msOf(m,i){return Array.isArray(m.ms)?m.ms[i]:m.ms}
function startMove(name,tell=0){
 const m=MOVES[name]
 duel.move=name;duel.k=0;duel.t=0;duel.s=towards();duel.face=m.face*duel.s
 duel.tell=tell;duel.frame=m.frames[0];duel.struck.clear()
 if(name==='dash'){
  // La ruée dépasse l'héroïne pour finir derrière elle.
  const dist=clamp(Math.abs(px-duel.x)+140,260,520)
  duel.from=duel.x;duel.to=clamp(duel.x+duel.s*dist,DUEL_L+30,DUEL_R-30)
 }
 if(name==='salto'){
  duel.from=duel.x;duel.to=clamp(px+vx*.25,DUEL_L+30,DUEL_R-30)
  if(Math.abs(duel.to-duel.from)>400)duel.to=duel.from+Math.sign(duel.to-duel.from)*400
 }
 if(name==='arc')bossSound('swish',.9)
 if(name==='sweep')bossSound('spin',.9)
 if(name==='focus')bossSound('charge',.7)
 if(name==='salto')bossSound('swish',.6)
}
// Plans : une suite de gestes, chacun précédé de son avertissement.
function plan(list){duel.plan=list.slice();nextMove()}
function nextMove(){
 const step=duel.plan.shift()
 if(!step){duel.state='guard';duel.move=null;duel.wait=duelPhase2()?.45+rand()*.3:.75+rand()*.45;return}
 duel.state='act'
 const [name,tell]=step
 if(tell){duel.state='tell';duel.tell=tell;duel.pending=name;duel.s=towards();duel.face=duel.s;duel.frame=2;duel.glint=0;bossSound('glint',.6);return}
 startMove(name)
}
// Choix pondérés selon la distance ; le geste qui vient d'être joué perd des
// chances, pour un combat qui se lit plutôt qu'il ne se récite.
const PLANS={
 arc:[['arc',.5],['back']],
 sweep:[['sweep',.45],['back']],
 salto:[['salto',.5],['slam'],['back']],
 dash:[['focus'],['dash'],['brake']],
 rush:[['focus'],['dash'],['salto',.15],['slam'],['back']],
 cross:[['arc',.45],['sweep',.45],['back']],
 feint:[['feint',.55]],
 full:[['arc',.5],['sweep',.45],['focus'],['dash'],['salto',.15],['slam'],['back']]
}
function decide(){
 const d=Math.abs(px-duel.x),p2=duelPhase2()
 // Seconde phase : l'animation entière du GIF, enchaînée, environ une fois sur trois.
 if(p2&&duel.last!=='full'&&rand()<.33){duel.last='full';return plan(PLANS.full)}
 const options=d<115?[['sweep',4],['arc',3],['salto',2],['feint',1]]:
  d<250?[['arc',4],[p2?'cross':'sweep',2.5],['salto',3],[p2?'rush':'dash',1.5],['feint',1]]:
  d<440?[['salto',4],[p2?'rush':'dash',4],['feint',.6]]:[[p2?'rush':'dash',1]]
 const weight=([n,w])=>n===duel.last?w*.3:w
 let x=rand()*options.reduce((a,o)=>a+weight(o),0)
 for(const o of options)if((x-=weight(o))<=0){duel.last=o[0];return plan(PLANS[o[0]])}
 duel.last=options[0][0];plan(PLANS[options[0][0]])
}
function duelStep(dt){
 const name=duel.move,m=MOVES[name]
 const before=duel.k
 duel.t+=dt*1000
 while(duel.k<m.frames.length&&duel.t>=msOf(m,duel.k)){duel.t-=msOf(m,duel.k);duel.k++}
 if(name==='guard'){duel.k%=m.frames.length}
 const k=Math.min(duel.k,m.frames.length-1),f=m.frames[k]
 duel.frame=f
 // Déplacements : pas en avant de la coupe, recul du balayage, ruée et salto.
 if(m.step){
  const [a,b,dist]=m.step,i0=m.frames.indexOf(a),i1=m.frames.indexOf(b)
  if(k>=i0&&k<=i1)duel.x=clamp(duel.x+duel.s*dist*DS*dt*1000/((i1-i0+1)*msOf(m,0)),DUEL_L+30,DUEL_R-30)
 }
 if(name==='dash'&&k>=1){
  const total=m.ms.slice(1).reduce((a,b)=>a+b,0),done=m.ms.slice(1,k).reduce((a,b)=>a+b,0)+duel.t
  const u=clamp(done/total,0,1),e=u<.85?u/.85*.93:.93+.07*(1-(1-(u-.85)/.15)**2)
  duel.x=duel.from+(duel.to-duel.from)*e
  if(before<2&&k>=2){bossSound('rush',.9);for(let i=0;i<10;i++)flecks.push({x:duel.from,y:-2,vx:-duel.s*(40+rand()*120),vy:-20-rand()*60,t:0,life:.5+rand()*.3,c:rand()<.5})}
 }
 if(name==='salto'){
  const total=m.frames.length*m.ms,u=clamp((duel.k*m.ms+duel.t)/total,0,1)
  duel.x=duel.from+(duel.to-duel.from)*(u*u*(3-2*u))
 }
 if(name==='slam'&&before<1&&duel.k>=1){
  // Image 63 : impact. L'onde de poussière file au sol des deux côtés.
  shake(.25,3);bossSound('slam',1)
  shocks.push({x:duel.x,t:0})
 }
 if(name==='slam'&&f===62)veilDuel=1
 if(name==='arc'&&before<2&&duel.k>=2&&duelPhase2())fallStars()
 if(duel.k>=m.frames.length&&name!=='guard'){
  if(name==='stagger'){plan([['sweep',.45],['back']]);return}
  nextMove()
 }
}
let veilDuel=0
function fallStars(){
 // Seconde phase : les étoiles de la coupe céleste retombent devant le bretteur.
 for(let i=0;i<6;i++){
  const x=clamp(duel.x+duel.s*(60+i*50+rand()*26),DUEL_L+10,DUEL_R-10)
  stars.push({x,y:-180-rand()*40,vy:20+rand()*20,t:0,delay:i*.12,land:0})
 }
}
function duelBox(){
 const b=DUEL.bodies[duel.frame]||DUEL.bodies[0]
 return mirrorBox(b)
}
function mirrorBox(b){
 return duel.face>0?{l:duel.x+b[0]*DS,r:duel.x+b[2]*DS,t:b[1]*DS,b:b[3]*DS}:{l:duel.x-b[2]*DS,r:duel.x-b[0]*DS,t:b[1]*DS,b:b[3]*DS}
}
const overlap=(a,b)=>a.l<b.r&&a.r>b.l&&a.t<b.b&&a.b>b.t
function duelTick(dt){
 if(!DUEL)return
 duel.clock+=dt;veilDuel=0
 if(duel.hurt>=0&&(duel.hurt+=dt)>.2)duel.hurt=-1
 if(duel.lagWait>0)duel.lagWait-=dt
 else duel.lag+=(duel.hp-duel.lag)*(1-Math.exp(-dt*5))
 duel.bar+=((duel.seen&&duel.state!=='gone'&&px>DUEL_L-160?1:0)-duel.bar)*(1-Math.exp(-dt*6))
 duel.parries=duel.parries.filter(t=>duel.clock-t<3)
 duel.hits=duel.hits.filter(t=>duel.clock-t<1.8)
 const visible=duelVisible()
 if(duel.state==='idle'){
  duel.move='guard';duelStep(dt);duel.s=towards();duel.face=duel.s
  duel.seen=visible?duel.seen+dt:duel.seen&&px>DUEL_L-160?duel.seen:0
  // Engagement : il salue d'une levée de sabre (images 72 à 78), puis se met en garde.
  if(duel.seen>=1){duel.seen=1;gate(true);bossSound('glint',.8);plan([['back']])}
 }else if(duel.state==='guard'){
  duel.move='guard';duelStep(dt);duel.s=towards();duel.face=duel.s
  if(px<DUEL_L-160){duel.state='idle';duel.seen=0}
  else if((duel.wait-=dt)<=0)decide()
 }else if(duel.state==='tell'){
  duel.frame=2;duel.glint+=dt
  if(duel.glint>=duel.tell){
   // Feinte : la lame scintille, puis il reste en garde.
   if(duel.pending==='feint'){nextMove();duel.wait=.25+rand()*.2}
   else{duel.state='act';startMove(duel.pending)}
  }
 }else if(duel.state==='act'){
  duelStep(dt)
 }else if(duel.state==='dying'){
  duel.frame=22;duel.t+=dt
  if(duel.t>.8&&duel.t<1.08)veilDuel=.5*(1-(duel.t-.8)/.28)
  if(duel.t>1.8){duel.state='gone';gate(false)}
 }
 // Étoiles qui tombent, ondes de poussière et éclats.
 const box=playerBox()
 for(const s of stars){
  s.t+=dt
  if(s.t<s.delay||s.land)continue
  s.vy+=320*dt;s.y+=s.vy*dt
  if(s.y>=-1){s.y=-1;s.land=s.t;bossSound('star',.35)}
  else if(circleHits(s.x,s.y,4,box))hurtPlayer(s.x)
 }
 stars=stars.filter(s=>!s.land||s.t-s.land<.35)
 for(const w of shocks){
  w.t+=dt
  for(const side of [-1,1]){
   const x=w.x+side*(39+w.t*400)
   if(w.t<.62&&ground&&py>-2&&Math.abs(px-x)<12)hurtPlayer(w.x)
  }
 }
 shocks=shocks.filter(w=>w.t<.8)
 for(const p of flecks){p.t+=dt;p.vy+=240*dt;p.x+=p.vx*dt;p.y=Math.min(-1,p.y+p.vy*dt);p.vx*=1-dt*2.5}
 flecks=flecks.filter(p=>p.t<p.life)
 if(duel.state==='gone'||duel.state==='dying'||duel.state==='idle')return
 // Coups portés par le bretteur : lames et arcs relevés image par image.
 const m=duel.move&&MOVES[duel.move]
 if(duel.state==='act'&&m){
  const f=duel.frame
  let hurt=false
  if(m.hit&&f>=m.hit[0]&&f<=m.hit[1])hurt=DUEL.blades[f].some(b=>overlap(mirrorBox(b),box))
  if(!hurt&&m.body&&f>=m.body[0]&&f<=m.body[1]&&(m.box||DUEL.bodies[f]))hurt=overlap(mirrorBox(m.box||DUEL.bodies[f]),box)
  if(hurt)hurtPlayer(duel.x)
 }
 // Coups de l'héroïne : parés en garde, portés pendant les gestes.
 strikeDuel()
}
function strikeDuel(){
 const s=slashBox()
 if(!s)return
 const key=attackCount*4+s.cut
 if(duel.struck.has('p'+key))return
 const body=mirrorBox(DUEL.bodies[duel.frame]||DUEL.bodies[0])
 if(!overlap(s,body))return
 duel.struck.add('p'+key)
 const hx=clamp(dir>0?s.r:s.l,body.l,body.r),hy=clamp((s.t+s.b)/2,body.t,body.b)
 if(duel.state==='guard'||duel.state==='tell'){
  // Parade : étincelle, recul de l'héroïne, et riposte après deux parades.
  duel.parries.push(duel.clock)
  bossSound('clang',1);shake(.08,1)
  for(let i=0;i<9;i++)flecks.push({x:hx,y:hy,vx:-dir*(60+rand()*160),vy:-60-rand()*120,t:0,life:.25+rand()*.2,spark:true})
  moveX(-dir*16,BODY)
  if(duel.parries.length>=2){duel.parries=[];plan([['sweep',.45],['back']])}
  return
 }
 duel.hp=Math.max(0,duel.hp-1);duel.hurt=0;duel.recoil=dir;duel.lagWait=.45
 duel.hits.push(duel.clock)
 burst(hx,hy,dir);shake(.09,2);bossSound('hit',1)
 if(!duel.hp){duel.state='dying';duel.t=0;duel.plan=[];bossSound('flash',1);return}
 // Quatre coups en moins de 1,8 s : il chancelle (au plus une fois toutes les 7 s),
 // puis se dégage d'un balayage. Sinon, trois coups suffisent à déclencher la riposte.
 if(duel.move==='stagger'||duel.move==='slam')return
 if(duel.hits.length>=4&&duel.clock-duel.staggered>7){
  duel.hits=[];duel.staggered=duel.clock;duel.plan=[];duel.state='act';startMove('stagger')
 }else if(duel.hits.length>=3&&duel.clock-duel.staggered>1){
  duel.hits=[];plan([['sweep',.45],['back']])
 }
}
// ---- Dessin --------------------------------------------------------------------
let duelBackdrop=null
function duelBackdropCanvas(){
 if(duelBackdrop)return duelBackdrop
 // Fond du GIF, ligne par ligne jusqu'au sol (une colonne pour 10 pixels de
 // large), fondu vers la salle au-dessus et à l'entrée de l'arène.
 const H=DUEL.floor.length+140,C=(DUEL_R-3400)/10,c=document.createElement('canvas')
 c.width=C;c.height=H
 const x=c.getContext('2d'),img=x.createImageData(C,H),d=img.data
 for(let i=0;i<C;i++){
  const u=Math.min(1,Math.max(0,(i*10+5-20)/160)),hx=u*u*(3-2*u)
  for(let j=0;j<H;j++){
   const row=j-140,v=row<0?DUEL.grey:DUEL.floor[row],a=row<0?Math.max(0,1+row/140):1,k=(j*C+i)*4
   d[k]=d[k+1]=d[k+2]=v;d[k+3]=Math.round(255*hx*Math.min(1,a*a*(3-2*a)))
  }
 }
 x.putImageData(img,0,0)
 return duelBackdrop=c
}
const duelWhite=[]
function duelWhiteCell(f){
 if(duelWhite[f])return duelWhite[f]
 const c=document.createElement('canvas'),src=document.createElement('canvas')
 c.width=src.width=DUEL.w;c.height=src.height=DUEL.h
 const sx=src.getContext('2d');sx.drawImage(imgs.duel,f%DUEL.cols*DUEL.w,Math.floor(f/DUEL.cols)*DUEL.h,DUEL.w,DUEL.h,0,0,DUEL.w,DUEL.h)
 const data=sx.getImageData(0,0,DUEL.w,DUEL.h),o=c.getContext('2d').createImageData(DUEL.w,DUEL.h)
 for(let i=0;i<data.data.length;i+=4){
  const d=data.data
  if(d[i+3]&&Math.max(Math.abs(d[i]-DUEL.grey),Math.abs(d[i+1]-DUEL.grey),Math.abs(d[i+2]-DUEL.grey))>30){o.data[i]=o.data[i+1]=o.data[i+2]=o.data[i+3]=255}
 }
 c.getContext('2d').putImageData(o,0,0)
 return duelWhite[f]=c
}
function duelBack(ox,oy){
 if(!DUEL||ox+DUEL_R<0||ox+3400>wide)return
 const b=duelBackdropCanvas(),top=(-(DUEL.floor.length-1)-140)*DS
 g.imageSmoothingEnabled=true
 // Une ligne du fond du GIF = 3 points du canvas, alignée sur les pieds.
 g.drawImage(b,0,0,b.width,b.height,Math.round((ox+3400)*scale),Math.round((oy+top)*scale),Math.round((DUEL_R-3400)*scale),b.height*DS*scale)
 g.imageSmoothingEnabled=false
 if(!veilDuel)drawDuel(ox,oy)
}
function drawDuel(ox,oy){
 if(duel.state==='gone')return
 const f=duel.frame,{w,h,cols}=DUEL,[ax,ay]=DUEL.anchor
 g.save()
 g.translate(Math.round((ox+duel.x+(duel.hurt>=0&&duel.hurt<.1?duel.recoil*DS:0))*scale),Math.round(oy*scale))
 // Chaque pixel du GIF devient un carré de 3 points du canvas.
 g.scale(duel.face<0?-DS*scale:DS*scale,DS*scale)
 if(duel.state==='dying'){
  const c=duel.t
  if(c>.8){g.globalAlpha=Math.max(0,1-(c-.8)/.9);g.translate(0,-Math.round((c-.8)*16))}
  if(c>.8||Math.floor(c/.08)%2===0)g.drawImage(duelWhiteCell(f),-ax,-ay)
  else g.drawImage(imgs.duel,f%cols*w,Math.floor(f/cols)*h,w,h,-ax,-ay,w,h)
 }else if(duel.hurt>=0&&duel.hurt<.07)g.drawImage(duelWhiteCell(f),-ax,-ay)
 else g.drawImage(imgs.duel,f%cols*w,Math.floor(f/cols)*h,w,h,-ax,-ay,w,h)
 g.restore()
}
function duelMarks(ox,oy){
 // Ombre d'arrivée du salto et points d'impact des étoiles.
 if(duel.state==='act'&&duel.move==='salto'){
  const u=clamp((duel.k*70+duel.t)/770,0,1),half=Math.round(21+24*u)
  for(let x=-half;x<=half;x++)if(Math.abs(x)<half*.6||(x+Math.floor(duel.clock*30))%3)dot(ox+duel.to+x,oy-1,Math.abs(x)<half*.3?'#e8fbff':'#7ff0e0',.35+.6*u)
 }
 if(duel.state==='tell'&&duel.pending==='salto'){
  for(let x=-10;x<=10;x++)dot(ox+clamp(px,DUEL_L+30,DUEL_R-30)+x,oy-1,'#7ff0e0',.3)
 }
 for(const s of stars){
  if(s.land)continue
  const k=clamp((s.t-s.delay+.6)/1.2,0,1)
  for(let x=-3;x<=3;x++)dot(ox+s.x+x,oy-1,Math.abs(x)<2?'#e8fbff':'#52d8bc',.3+.6*k)
 }
}
function duelFront(ox,oy){
 if(!DUEL)return
 // Scintillement d'alerte à la pointe de la lame, avant chaque geste.
 if(duel.state==='tell'){
  const [tx,ty]=DUEL.tip,x=ox+duel.x+(duel.face>0?tx:-tx)*DS,y=oy+ty*DS,p=Math.min(1,duel.glint/Math.max(.1,duel.tell))
  const r=Math.round(2+4*Math.sin(p*Math.PI))
  for(let i=-r;i<=r;i++){dot(x+i,y,'#ffffff',1-Math.abs(i)/(r+1));dot(x,y+i,'#ffffff',1-Math.abs(i)/(r+1))}
  dot(x-1,y-1,'#7ff0e0');dot(x+1,y-1,'#7ff0e0');dot(x-1,y+1,'#7ff0e0');dot(x+1,y+1,'#7ff0e0')
 }
 for(const s of stars){
  if(s.t<s.delay)continue
  const x=ox+s.x,y=oy+s.y
  if(s.land){
   const q=(s.t-s.land)/.35
   for(let i=1;i<6;i++){const a=1-q;dot(x-i*q*2,y-i*.6,'#7ff0e0',a);dot(x+i*q*2,y-i*.6,'#7ff0e0',a)}
   continue
  }
  dot(x,y,'#ffffff');dot(x-1,y,'#52d8bc',.7);dot(x+1,y,'#52d8bc',.7);dot(x,y-1,'#52d8bc',.7)
  for(let i=1;i<5;i++)dot(x,y-1-i,'#52698e',.5*(1-i/5))
 }
 for(const w of shocks){
  const q=w.t/.8
  for(const side of [-1,1]){
   const x=w.x+side*(39+w.t*400),h=Math.round(21*(1-q))
   for(let k=0;k<9;k++)for(let y=0;y<h-k*.8;y++)dot(ox+x-side*k,oy-1-y,y<h*.4?'#efe7d9':y<h*.8?'#c9bfae':'#9c9486',(1-q)*.95)
  }
 }
 for(const p of flecks){
  const a=1-p.t/p.life
  if(p.spark){dot(ox+p.x,oy+p.y,'#fff6d8',a);dot(ox+p.x-1,oy+p.y,'#ffb23a',a*.7)}
  else dot(ox+p.x,oy+p.y,p.c?'#d9cfbf':'#a79f92',a*.8)
 }
}
function duelVeil(ox,oy){
 // Image 62 du GIF : flash blanc plein écran, le bretteur par-dessus.
 if(veilDuel){
  g.globalAlpha=veilDuel;g.fillStyle='rgb('+DUEL.veil_rgb+','+DUEL.veil_rgb+','+DUEL.veil_rgb+')'
  g.fillRect(0,0,W.width,W.height);g.globalAlpha=1
  drawDuel(ox,oy)
 }
}
